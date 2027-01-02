下面是**更新完成后的完整 README.md**，对齐现在最新状态：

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
python -m pytest testcases/ -m smoke -v -s

# 只跑功能用例
python -m pytest testcases/ -m feature -v -s

# 指定设备、指定拓扑文件
python -m pytest --dev hcl_sw1 --topo config/devices.yaml -v
```

## 目录结构
```
├── config/
│   ├── global.yaml              # 全局配置（超时、重试、失败原始日志开关等）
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
│   └── tcp_console_conn.py  # HCL TCP Console 实现类（当前可用，自动翻页、快慢读区分、健壮性修复、配置报错识别、单用例交互缓存）
├── mock/
│   └── mock_ssh_server.py  # 简易 SSH 模拟（算法协商失败，暂弃用）
├── scripts/
│   ├── backup_config.py    # 配置备份脚本，支持单台/全部设备备份 running-config
│   └── clean_artifacts.py  # 一键清理脚本：缓存、allure 报告、日志、失败备份配置
├── testcases/           # 存放 pytest 测试用例
│   ├── test_version.py
│   ├── test_interface_brief.py
│   └── test_vlan_operate.py
├── conftest.py          # pytest fixture，设备连接自动管理，支持 --dev / --topo 参数；失败自动备份配置 + 本条用例独立原始交互日志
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
- ✅ `TcpConsoleDevice`：连通 HCL 本地 TCP 转发 Console；自动翻页处理 `---- More ----`；快慢读区分；修复连续 `quit` 触发设备欢迎版权页风险；send_config 识别设备 `%` 报错并抛出 `ConfigApplyError`；优化时序读取逻辑，解决回显随机截断；支持缓存单条用例原始交互
- ✅ conftest 支持命令行参数：`--dev`、`--topo`，方便切换多设备、多拓扑；function 级别自动清空交互缓存，隔离用例日志；pytest hook 监听结果，**用例失败自动抓取设备当前全量配置 + 本条用例原始交互日志，保存至 logs/fail_backup，开关由 global.yaml 控制**
- ✅ pytest 标记体系：`smoke` 冒烟用例、`feature` 功能用例，pytest.ini 注册标记，无警告
- ✅ `common/parser.py`：
  - `parse_version`：解析 display version
  - `parse_interface_brief`：同时解析 route mode、bridge mode 两张接口表，兼容 HCL 输出
  - `parse_vlan_info`：解析 display vlan 结构化信息，自动剔除 `(D)` 这类标记、过滤提示符污染
- ✅ 稳定用例清单：
  - `test_version.py`：设备版本信息校验
  - `test_version_parse.py`：版本解析冒烟校验
  - `test_interface_brief.py`：接口简要表解析校验
  - `test_vlan_operate.py`：
    - VLAN 创建 + 命名 + description 配置校验
    - access 接口 untagged 加入 VLAN、解析校验
    - Trunk 接口配置、tagged VLAN 放行校验
    - 边界负向：VLAN 1 禁止删除
    - 非法命令负向用例，验证配置报错捕获
    - 用例正常结束自动清理，失败保留现场
- ✅ Java + Allure 命令行环境部署完成，可生成可视化测试报告
- ✅ 配置安全：gitignore 忽略私有 `devices.yaml`，提供模板文件
- ✅ 配套脚本：独立配置备份脚本、`scripts/clean_artifacts.py`，一键清理 allure 结果、缓存、日志、失败备份目录
- ✅ 故障保留机制：用例失败自动保存 `display current-configuration` + 本条用例原始交互日志
- ⚠️ 简易 ssh mock 算法协商失败，暂时放弃，后续使用模拟器/真实设备调试
- ⏳ 待开发：MockDevice，无设备时做框架开发调试

## 运行说明
1. 创建虚拟环境，安装依赖 `pip install -r requirements.txt`
2. 复制 `config/devices.yaml.template` 为 `config/devices.yaml`，填写自己的设备连接信息
3. 执行 pytest 运行用例，支持 allure 生成报告
```bash
# 执行用例并产出 allure 结果
python -m pytest testcases/xxx.py -v -s --alluredir=allure-results
# 预览报告
allure serve allure-results
```

## 后续计划
- 丰富解析器：支持更多数通命令输出解析
- 增加接口基础配置用例（shutdown、undo shutdown、port link-mode、combo 切换、速率双工）
- 补充 MockDevice，无设备时做框架开发调试
- 增加重试、异常兜底策略、备份脚本异常捕获
- 完善自动回滚清理策略
```

改动清单：
1. 新增 `backup_config.py` 到目录树
2. 补充 conftest 的「单条用例独立原始交互日志、缓存隔离、开关控制」说明
3. 修正 `parse_interface_brief` 描述，说明同时兼容路由+桥两张表
4. 把已经做完的【备份脚本、失败原始日志】从待办移除
5. 补齐用例列表（test_version_parse）
6. 调整后续计划顺序，优先接口配置用例

现在：
- `README.md` 上面这份
- `progress.md` 用刚才给你的那一份

两个都替换完，再 git add、commit。

提交完之后，就开始写接口基础配置用例。