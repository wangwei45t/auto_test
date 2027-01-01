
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
├── testcases/           # 存放 pytest 测试用例
├── conftest.py          # pytest fixture，设备连接自动管理，支持 --dev / --topo 参数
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
- ✅ `TcpConsoleDevice`：连通 HCL 本地 TCP 转发 Console；自动翻页处理 `---- More ----`；快慢读区分；修复连续 `quit` 触发设备欢迎版权页风险；send_config 识别设备 `%` 报错并抛出异常
- ✅ conftest 支持命令行参数：`--dev`、`--topo`，方便切换多设备、多拓扑
- ✅ pytest 标记体系：`smoke` 冒烟用例、`feature` 功能用例，pytest.ini 注册标记
- ✅ `common/parser.py`：
  - `parse_version`：解析 display version
  - `parse_interface_brief`：解析 display interface brief
  - `parse_vlan_info`：解析 display vlan 结构化信息
- ✅ 稳定用例：设备版本校验、接口简要表校验、VLAN 创建+名称校验+接口加入 vlan+清理、非法配置异常校验，全部结构化字典断言
- ✅ Java + Allure 命令行环境部署完成，可生成可视化测试报告
- ✅ 配置安全：gitignore 忽略私有 `devices.yaml`，提供模板文件
- ⚠️ 简易 ssh mock 算法协商失败，暂时放弃，后续使用模拟器/真实设备调试
- ⏳ 待开发：更多 VLAN 边界场景、配置备份脚本、用例失败保留现场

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
- 完善 VLAN 场景：tag/untagged 更多边界校验
- 增加配置备份、用例异常兜底自动回滚清理
- 丰富解析器：支持更多命令输出解析
- 补充 MockDevice，无设备时做框架开发调试
- 增加重试、异常兜底策略
```

### 提交命令（Git Bash）
```bash
git add .
git commit -m "docs: 更新 progress、README，同步标记筛选、send_config 报错捕获、多设备参数、配置模板安全防护"
git push origin main
```

提交完毕之后，咱们就可以继续往下写新的场景了。

你是打算继续写 VLAN 相关的其他用例，还是先写配置备份脚本？