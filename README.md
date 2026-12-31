
# 数据中心交换机自动化测试框架
基于 Python + Pytest，面向数通交换机 CLI 自动化测试。

## 技术栈
- Python 3
- pytest：测试用例管理、执行、断言
- 连接层可插拔：Netmiko（SSH）、TCP Console（适配 HCL）、MockDevice（本地调试）
- yaml：设备配置、全局配置管理
- loguru：统一日志
- allure：测试报告

cd C:\project\auto_test

venv\Scripts\activate

## 目录结构
```
├── config/
│   ├── global.yaml      # 全局配置（超时、重试等）
│   └── devices.yaml     # 设备清单、连接信息
├── common/
│   ├── logger.py        # 日志封装
│   └── yaml_reader.py   # yaml 读取工具
├── connection/
│   ├── base_device.py       # 设备抽象基类，统一接口
│   ├── netmiko_conn.py      # netmiko ssh 实现类
│   └── tcp_console_conn.py  # HCL TCP Console 实现类（当前可用）
├── mock/
│   └── mock_ssh_server.py  # 简易 SSH 模拟（算法协商失败，暂弃用）
├── testcases/           # 存放 pytest 测试用例
└── README.md
```
查看hcl设备的串口号
PS C:\Windows\system32> Get-NetTCPConnection -State Listen | Select LocalAddress,LocalPort,OwningProcess

## 当前进度
- ✅ 日志模块封装
- ✅ yaml 配置读取工具
- ✅ 设备抽象接口 BaseDevice，统一 `connect/send_cmd/send_config/close`
- ✅ netmiko 连接封装（SSH，HCL 环境下算法协商问题暂时不通）
- ✅ 新增 `TcpConsoleDevice`，成功连通 HCL 本地 TCP 转发 Console
- ✅ 在 HCL 交换机配置 `screen-length 0` 关闭分页，规避 `---- More ----`
- ⚠️ 简易 ssh mock 算法协商失败，暂时放弃，后续使用模拟器/真实设备调试
- ⏳ 待开发：pytest fixture、测试用例、结果报告、命令解析、配置回滚逻辑

## 运行说明
1. 创建虚拟环境，安装依赖
2. 修改 `config/devices.yaml`，切换对应连接方式（SSH / TCP Console）
3. 执行 pytest 运行用例，支持 allure 生成报告

## 后续计划
- 编写 conftest 设备连接 fixture，自动建立/释放连接
- 编写基础用例：版本信息、接口状态、VLAN 配置测试
- 增加命令回显解析、结果断言封装
- 完善 allure 报告展示
- 增加用例执行前后配置备份、回滚逻辑
- 补充 MockDevice，用于无设备时框架开发调试

你直接复制替换原来的 README 就可以，之后提交 git。