```markdown
# 数据中心交换机自动化测试框架
基于 Python + Pytest，面向数通交换机 CLI 自动化测试。

## 技术栈
- Python 3
- pytest：测试用例管理、执行、断言、fixture、mark 标签筛选
- 连接层可插拔：Netmiko（SSH，备查）、TCP Console（适配 HCL，当前主线）、MockDevice（本地调试，待实现）
- yaml：设备配置、全局配置管理
- loguru：统一日志
- allure：测试报告

进入项目目录并激活虚拟环境
```bash
cd C:\project\auto_test
venv\Scripts\activate
```

```bash
# 只跑冒烟用例
python -m pytest -m smoke -v

# 只跑功能用例
python -m pytest -m feature -v

# 指定设备、指定拓扑文件
python -m pytest --dev hcl_sw1 --topo config/devices.yaml -v
```

## 目录结构
```
├── config/
│   ├── global.yaml              # 全局配置（超时、重试等）
│   ├── devices.yaml.template    # 设备配置模板（提交到仓库）
│   └── devices.yaml             # 本地私有设备清单（git 忽略，不提交）
├── common/
│   ├── logger.py        # 日志封装
│   ├── yaml_reader.py   # yaml 读取工具
│   ├── exceptions.py    # 自定义异常体系
│   └── parser.py        # 命令输出解析、接口名称标准化
├── connection/
│   ├── base_device.py       # 设备抽象基类，统一接口
│   ├── netmiko_conn.py      # netmiko ssh 实现类（备查，HCL 暂不通）
│   └── tcp_console_conn.py  # HCL TCP Console 实现类（当前可用，自动翻页、快慢读区分、健壮性修复、配置报错识别）
├── mock/
│   └── mock_ssh_server.py  # 简易 SSH 模拟（算法协商失败，暂弃用）
├── scripts/
│   └── clean_artifacts.py   # 一键清理脚本：缓存、allure 报告、日志、失败备份配置
├── testcases/           # 存放 pytest 测试用例
│   ├── test_version.py
│   ├── test_interface_brief.py
│   └── test_vlan_operate.py
├── conftest.py          # pytest fixture，设备连接自动管理，支持 --dev / --topo 参数；失败自动备份设备配置
├── pytest.ini           # 注册 pytest 自定义标记，消除警告
└── README.md
```

## 查看 HCL 设备监听端口（PowerShell）
```powershell
Get-NetTCPConnection -State Listen | Select LocalAddress,LocalPort,OwningProcess
```

## 当前进度
- ✅ 日志模块封装
- ✅ yaml 配置读取工具
- ✅ 自定义异常：连接异常、命令执行异常、配置下发异常、解析异常
- ✅ 设备抽象接口 BaseDevice，统一 `connect/send_cmd/send_config/close`
- ✅ netmiko 连接封装（SSH，HCL 环境下算法协商 / telnet 配置问题，保留备查）
- ✅ `TcpConsoleDevice`：连通 HCL 本地 TCP 转发 Console；自动翻页处理 `---- More ----`；快慢读区分；修复连续 `quit` 触发设备欢迎版权页风险；send_config 识别设备 `%` 报错并抛出 `ConfigApplyError`；优化时序读取逻辑，解决回显随机截断
- ✅ conftest 支持命令行参数：`--dev`、`--topo`，方便切换多设备、多拓扑；增加 pytest hook，**用例失败自动抓取设备当前全量配置保存至 logs/fail_backup，保留故障现场**
- ✅ pytest 标记体系：`smoke` 冒烟用例、`feature` 功能用例，pytest.ini 注册标记，无警告
- ✅ `common/parser.py`：
  - `parse_version`：解析 display version
  - `parse_interface_brief`：解析 display interface brief
  - `parse_vlan_info`：解析 display vlan 结构化信息，自动剔除 `(D)` 这类标记、过滤提示符污染
- ✅ 稳定用例清单：
  - `test_version.py`：设备版本信息校验、版本解析冒烟
  - `test_interface_brief.py`：接口简要表解析校验
  - `test_vlan_operate.py`：
    - VLAN 创建 + 命名 + access 接口 untagged 加入、解析校验
    - Trunk 接口配置、tagged VLAN 放行校验
    - VLAN description 修改校验
    - 边界负向：VLAN 1 禁止删除
    - 非法命令负向用例，验证配置报错捕获
    - 成功后自动清理，失败保留现场
- ✅ Java + Allure 命令行环境部署完成，可生成可视化测试报告
- ✅ 配置安全：gitignore 忽略私有 `devices.yaml`，提供模板文件
- ✅ 配套清理脚本：`scripts/clean_artifacts.py`，一键清理 allure 结果、缓存、日志、失败备份目录
- ✅ 故障保留机制：用例失败自动保存 `display current-configuration` 到 `logs/fail_backup`
- ⚠️ 简易 ssh mock 算法协商失败，暂时放弃，后续使用模拟器/真实设备调试
- ⏳ 待开发：独立配置备份脚本、失败时可选保存原始回显

## 运行说明
1. 创建虚拟环境，安装依赖 `pip install -r requirements.txt`
2. 复制 `config/devices.yaml.template` 为 `config/devices.yaml`，填写自己的设备连接信息
3. 执行 pytest 运行用例，支持 allure 生成报告
```bash
# 执行用例并产出 allure 结果
python -m pytest testcases/xxx.py -v --alluredir=allure-results
# 预览报告
allure serve allure-results
```

## 后续计划
- 独立封装整机配置备份工具、灵活的自动回滚清理策略
- 丰富解析器：支持更多命令输出解析
- 补充 MockDevice，无设备时做框架开发调试
- 增加重试、异常兜底策略
- 接口基础配置用例（shutdown、速率、双工）
```

更新点汇总：
1. VLAN 用例清单补齐 trunk、description、vlan1 保护三条已完成项
2. 删掉已经做完的“完善 VLAN 场景”这条待办
3. 后续计划新增接口基础配置用例选项

接下来可以更新 progress.md，然后 git 提交。