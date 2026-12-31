# 项目进展：network_auto_test
目标：pytest + scrapli 通用交换机自动化框架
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
2026-12-31：新增 `TcpConsoleDevice`，通过 HCL 本地 TCP 端口连接 Console，成功下发 `display version`；排查确认本机 HCL 版本不暴露虚拟 COM，记录端口排查 PowerShell 命令；更新 README；关闭设备分页 `screen-length 0`，解决 More 分页阻塞。
## 2026-12-31
1. 环境：Java + Allure 命令行部署完成，allure 可视化报告可用
2. 连接层优化：tcp_console_conn 增加自动翻页逻辑，处理 HCL ---- More ----
3. 新增 common/parser.py：接口名称标准化（GE/10GE/25GE/100GE/FGE、逻辑口）、display interface brief 解析函数
4. 改造 test_interface_brief：不再模糊匹配字符串，使用解析后的字典做断言，校验 MGE、InLoop 等
5. 现有用例：版本校验、接口简要表，两条全部通过，allure 报告正常生成
2026-12-31：使用 netmiko + hp_comware_telnet 成功连通 HCL 模拟器，执行第一条 `display version` 测试用例，PASS
2026-12-31：更换连接方案为 netmiko，使用 hp_comware_telnet 对接 HCL telnet，第一条 display version 测试用例执行通过。
2026-12-31：新增 parser 解析模块，实现 display version 结构化解析，增加解析断言用例，执行 PASS
2026-12-31：适配 HCL 的接口前缀，完善 display interface brief 解析；3 条测试用例全部执行通过，成功收集 allure 结果。
2026-12-31：Allure 命令行配置完成，成功生成网页测试报告，3 条用例全部展示在报告中。

# 一、当前已完成（现状）

1. 项目基础：`C:\project\auto_test` 目录搭建，Git 仓库托管，虚拟环境、Python、pytest、Allure、loguru、pyyaml 依赖就绪
2. 基础工具层
   - `common/logger.py`：统一日志封装
   - `common/yaml_reader.py`：yaml 读取工具
   - `common/parser.py`：命令输出解析、接口名称标准化（GE/10GE/25GE/100GE/FGE、逻辑口），已完成 `display interface brief` 解析
3. 设备连接层
   - `connection/base_device.py`：设备基类（初步）
   - `connection/netmiko_conn.py`：SSH 连接实现（HCL 算法兼容问题暂不使用）
   - `connection/tcp_console_conn.py`：HCL TCP Console 实现，支持自动翻页处理 `---- More ----`
4. 测试调度 & 用例
   - `conftest.py`：pytest fixture，自动建立、释放设备连接
   - 两条可用用例：设备版本校验、接口简要表结构化校验
   - 可以正常执行、生成 Allure 可视化报告
5. 配套文档：README、progress.md 持续更新，`.gitignore` 规划中
6. 学习验证：使用 HCL 模拟器作为调试环境，简易 mock SSH 因为算法协商问题暂时搁置

# 二、接下来短期要做（框架优化，优先，还不碰 Web、拓扑画图）

目标：把底层做成稳定、规范、可对外调用的测试引擎，为后续平台铺垫

1. 完善 `base_device.py`：改成标准抽象基类，强制所有连接方式统一实现 `connect/send_cmd/send_config/close`
2. 新增 `common/exceptions.py`：自定义业务异常（连接失败、命令执行失败、解析异常等），替换裸 Exception
3. 全局配置：`global.yaml` 统一存放超时、重试、等待时间，代码从配置读取，不再写死
4. 补齐 `send_config` 方法：支持批量下发配置，识别设备返回的报错提示，抛出对应异常
5. 优化 `conftest.py`：支持多设备选择、pytest 标记（冒烟 / 功能用例）、用例失败保留现场信息
6. 完善 `.gitignore` + 配置模板：区分提交到仓库的模板文件和本地私有配置（账号密码不进 Git）
7. 补充工具：配置备份、清理旧报告日志等小工具
8. 后续再写 VLAN 这类配置类正向用例，带上校验、清理回滚逻辑

# 三、中长期规划（未来展望，面试亮点，暂时不编码）

在这套稳定的 pytest 测试引擎之上搭建轻量自动化测试平台，整体架构解耦：引擎独立，Web 只是调度展示层

1. Git 分发方案：框架 / 用例通过 Git 版本管理，执行节点拉取最新代码执行
2. Web 调度后台（FastAPI）
   - 任务管理：新建任务、选择设备、选择用例集、定时执行
   - 任务状态管理：排队、运行、成功、失败，历史记录保存
   - 页面直接展示 Allure 报告、实时日志
   - 异步任务队列，避免页面阻塞；设备资源锁，防止多任务抢占同一台设备
3. 可视化拓扑驱动能力
   - 前端拓扑画布绘制逻辑组网（Leaf/Spine/Border 等角色、节点、端口连线）
   - 拓扑保存为 yaml，交给框架读取
   - 用例增加拓扑依赖声明，平台提前校验：判断当前拓扑是否满足用例执行条件，过滤不能跑的用例
4. 扩展能力：权限、告警、更多命令解析、固件升级测试、批量执行等

如果你需要，我把这一段压缩成适合写在 README “进度 / 规划” 里的精简版本。