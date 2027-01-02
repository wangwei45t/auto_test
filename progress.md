```markdown
# 项目进展：network_auto_test
目标：pytest + scrapli 通用交换机自动化框架（当前主线：TcpConsoleDevice 对接 HCL）
阶段计划：Mock骨架 → HCL验证 → cEOS适配 → 优化拔高

## Day1
- 今日目标：项目目录初始化、git初始化、虚拟环境创建、基础依赖准备
- 完成内容：
  1. 在 C:\project\auto_test 建好全部目录与空文件
  2. git init、创建 venv 虚拟环境
- 待解决问题：
- 明日计划：
  1. 安装依赖包
  2. 编写 common 公共模块：日志、yaml 读取

## 2026-12-31
1. 新增 `TcpConsoleDevice`，通过 HCL 本地 TCP 端口连接 Console，成功下发 `display version`；排查确认本机 HCL 版本不暴露虚拟 COM，记录端口排查 PowerShell 命令；更新 README；关闭设备分页 `screen-length 0`，解决 More 分页阻塞。
2. 环境：Java + Allure 命令行部署完成，allure 可视化报告可用
3. 连接层优化：tcp_console_conn 增加自动翻页逻辑，处理 HCL ---- More ----；后续迭代快慢读区分、修复连续 quit 触发欢迎版权页问题，健壮优先
4. 新增 `common/parser.py`：
   - `parse_version`：解析 display version
   - `parse_interface_brief`：解析 display interface brief，适配 GE/10GE/25GE/100GE/FGE、MGE、InLoop 等接口
   - `parse_vlan_info`：解析 display vlan 结构化输出
5. 新增 `common/exceptions.py`：自定义异常体系（DeviceConnectError、CommandExecuteError、ConfigApplyError、ParseError）
6. 改造用例：由模糊字符串匹配改为结构化解析结果断言
7. 历史尝试：netmiko + hp_comware_telnet 连通 HCL，display version PASS；后续因 Telnet 服务配置、Console 交互风险，转为 TcpConsoleDevice 作为稳定主线，netmiko 保留备查
8. 新增 VLAN 正向用例：创建 VLAN、设置 VLAN 名称、校验、删除清理；3 条用例稳定 PASS，Allure 报告正常收集展示
9. 新增 VLAN access 用例：接口加入 VLAN（untagged），结构化校验 + finally 兜底自动回滚清理；优化 parser 的 vlan 解析，支持多行端口、剔除 (D) 状态标记、过滤提示符污染

## 2027-01-01（框架加固迭代）
1. `send_config` 加固：识别 H3C `%` 开头设备报错，主动抛出 `ConfigApplyError`，新增非法配置冒烟校验用例
2. `conftest.py` 改造：支持 `--dev` 指定设备、`--topo` 指定拓扑 yaml 路径，多设备扩展能力就绪
3. 用例标记体系：全部用例增加 `@pytest.mark.smoke` / `@pytest.mark.feature`；新增 pytest.ini 注册标记，消除 pytest 警告
4. 配置安全防护：.gitignore 增加忽略 `config/devices.yaml`；新增 `config/devices.yaml.template` 模板提交仓库，防止私有连接信息泄露
5. 执行方式扩展：支持按标签筛选执行冒烟/功能用例

## 2027-01-02
1. 解决 HCL Console 时序难点：HCL 会先输出提示符、业务内容延迟推送，重写读取逻辑；抓到提示符后继续接收数据，连续多次无新数据才判定输出结束，彻底解决 display vlan 随机截断、解析为空的问题
2. 稳定基线验证：VLAN 整套用例稳定 PASS，解析结果可靠；策略坚持健壮优先，适当牺牲速度换取可复现性
3. 补齐 VLAN 完整场景（test_vlan_operate.py）：
   - VLAN 创建 + 命名 + access 接口 untagged 加入、解析校验
   - Trunk 接口配置、tagged VLAN 放行校验
   - VLAN description 修改校验
   - 边界负向：VLAN 1 禁止删除
   - 非法命令负向用例，验证 ConfigApplyError 捕获生效
   - 自带 finally 兜底清理，保证用例正常跑完后环境回滚
4. 新增故障保留机制：pytest hook 监听用例执行结果，**用例失败时自动执行 display current-configuration，保存配置文件到 logs/fail_backup**，保留故障现场便于排查；使用全局变量方案规避不同版本 pytest stash / cached_setup 兼容报错
5. 配套脚本更新：`scripts/clean_artifacts.py` 增加对 logs/fail_backup 的清理，一键清理缓存、报告、日志、失败备份
6. 基线保持不变：不改动原有 test_version / test_interface_brief、TcpConsoleDevice、parser 等老代码
7. 同步更新 README、progress.md，准备提交入库

# 一、当前已完成（现状）
1. 项目基础：`C:\project\auto_test` 目录搭建，Git 仓库托管，虚拟环境、Python、pytest、Allure、loguru、pyyaml 依赖就绪
2. 基础工具层
   - `common/logger.py`：统一日志封装
   - `common/yaml_reader.py`：yaml 读取工具
   - `common/exceptions.py`：业务自定义异常
   - `common/parser.py`：多命令结构化解析
3. 设备连接层
   - `connection/base_device.py`：设备抽象基类，统一 `connect/send_cmd/send_config/close`
   - `connection/netmiko_conn.py`：SSH 实现（HCL 适配问题，留存备查）
   - `connection/tcp_console_conn.py`：HCL TCP Console 稳定实现，自动翻页、时序收尾逻辑、规避 quit 触发登录页风险；配置下发可识别设备报错
4. 测试调度 & 用例
   - `conftest.py`：pytest fixture，自动建立、释放设备连接；支持命令行参数选择设备、拓扑文件；失败自动备份配置
   - 用例打标记：smoke（冒烟快速回归）、feature（功能配置），支持筛选执行
   - 稳定用例：版本校验、接口简要表校验、VLAN 全套正向+边界负向、非法配置异常校验
   - 正常执行、收集结果、生成 Allure 可视化报告
5. 配套脚本：一键清理脚本，清理 allure 报告、缓存、会话日志、失败备份配置
6. 配套文档：README、progress.md 持续更新，`.gitignore` + 设备配置模板落地
7. 学习验证：HCL 模拟器作为调试环境；简易 mock SSH 算法协商问题暂时搁置

# 二、接下来短期要做（框架优化，优先，暂不碰 Web、拓扑画图）
目标：把底层做成稳定、规范、可对外调用的测试引擎，为后续平台铺垫
1. 补充工具：整机配置备份脚本封装
2. 持续扩充 parser，覆盖更多数通命令
3. 新增接口基础配置用例（shutdown、速率、双工）
4. 优化失败现场：可选保存原始回显日志，不止保存配置

# 三、中长期规划（未来展望，面试亮点，暂时不编码）
在这套稳定的 pytest 测试引擎之上搭建轻量自动化测试平台，引擎与 Web 调度解耦
1. Git 分发：框架、用例版本管理，执行节点拉取最新代码执行
2. Web 调度后台（FastAPI）
   - 任务管理：新建任务、选择设备、选择用例集、定时执行
   - 任务状态：排队、运行、成功、失败，保存历史记录
   - 页面展示 Allure 报告、实时日志
   - 异步队列 + 设备资源锁，防止抢占同一台设备
3. 可视化拓扑驱动
   - 前端画布绘制逻辑组网（Leaf/Spine/Border 等），拓扑保存为 yaml
   - 用例增加拓扑依赖，平台提前校验是否满足执行条件
4. 扩展能力：权限、告警、更多命令解析、固件升级测试、批量执行等
```

直接覆盖 `progress.md`，然后 git add + commit 提交。
提交完之后，咱们就可以走下一步：写独立配置备份脚本。