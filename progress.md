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
1. 新增独立配置备份脚本，支持单台、全部设备配置备份，保存设备 running-config
2. 故障保留机制升级：用例失败自动保存设备配置 + **本条用例独立原始交互日志 raw.log**；增加 `save_raw_log_on_fail` 开关放在 global.yaml，可控制是否输出原始交互日志
3. conftest 优化：增加 function 级 autouse fixture，每条用例执行前清空 raw 缓存，保证失败保存的原始交互日志只属于当前用例，不会串上一条用例输出
4. 修复 `parse_interface_brief`：适配 H3C 同时输出 route mode、bridge mode 两张接口表，可同时解析路由接口、桥接接口，HCL 模拟器回归验证通过
5. 稳定基线回归：全部 smoke 冒烟用例一次性全部 PASS（版本校验、接口简要表解析、版本解析、非法配置负向用例）
6. 配套脚本更新：`scripts/clean_artifacts.py` 增加对 logs/fail_backup 的清理，一键清理缓存、报告、日志、失败备份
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
   - `connection/tcp_console_conn.py`：HCL TCP Console 稳定实现，自动翻页、时序收尾逻辑、规避 quit 触发登录页风险；配置下发可识别设备报错；支持单条用例原始交互缓存收集
4. 测试调度 & 用例
   - `conftest.py`：pytest fixture，自动建立、释放设备连接；支持命令行参数选择设备、拓扑文件；失败自动备份配置 + 原始交互日志
   - 用例打标记：smoke（冒烟快速回归）、feature（功能配置），支持筛选执行
   - 稳定用例：版本校验、接口简要表校验、VLAN 全套正向+边界负向、非法配置异常校验
   - 正常执行、收集结果、生成 Allure 可视化报告
5. 配套脚本：配置备份脚本、一键清理脚本，清理 allure 报告、缓存、会话日志、失败备份配置
6. 配套文档：README、progress.md 持续更新，`.gitignore` + 设备配置模板落地
7. 学习验证：HCL 模拟器作为调试环境；简易 mock SSH 算法协商问题暂时搁置

# 二、接下来短期要做（框架优化，优先，暂不碰 Web、拓扑画图）
目标：把底层做成稳定、规范、可对外调用的测试引擎，为后续平台铺垫
1. 持续扩充 parser，覆盖更多数通命令
2. 新增接口基础配置用例（shutdown、undo shutdown、port link-mode、combo 切换、速率双工）
3. 完善备份、清理脚本异常处理（设备不可达时捕获异常，不中断整套执行）
4. 统一预处理 raw 回显：过滤 Console 控制字符、告警日志行，降低 parser 解析复杂度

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

直接覆盖你原来的 `progress.md` 就行。
提交的时候带上这个变更。

提交完之后，我们就开始写接口基础配置的用例。