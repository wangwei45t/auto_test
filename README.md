```
# 数据中心交换机自动化测试框架
基于 Python + Pytest + Netmiko，面向数通交换机 CLI 自动化测试。

## 技术栈
- Python 3
- pytest：测试用例管理、执行、断言
- netmiko：交换机 CLI 连接与命令下发
- yaml：设备配置、全局配置管理
- logging：统一日志

## 目录结构
```

├── config/
│   ├── global.yaml      # 全局配置（超时、重试等）
│   └── devices.yaml     # 设备清单、IP、账号、设备类型
├── common/
│   ├── logger.py        # 日志封装
│   └── yaml_reader.py   # yaml 读取工具
├── connection/
│   ├── base_device.py   # 设备抽象基类，统一接口
│   └── netmiko_conn.py  # netmiko 实现类
├── mock/
│   └── mock_ssh_server.py  # 简易 SSH 模拟（当前暂不可用，后续可替换）
├── testcases/           # 存放 pytest 测试用例
└── README.md

```

## 当前进度
- ✅ 日志模块封装
- ✅ yaml 配置读取工具
- ✅ 设备抽象接口 BaseDevice
- ✅ netmiko 连接封装（connect / send_cmd / send_config / close）
- ⚠️ 简易 ssh mock 算法协商失败，暂时放弃，后续使用 HCL/真实交换机调试
- ⏳ 待开发：pytest fixture、测试用例、结果报告、解析、清理回滚逻辑

## 运行说明
1. 创建虚拟环境，安装依赖
2. 修改 `config/devices.yaml` 为真实设备信息
3. 执行 pytest 运行用例

## 后续计划
- 编写 conftest 设备连接 fixture
- 编写 VLAN、基础功能测试用例
- 增加命令回显解析、结果断言
- 增加执行报告
- 增加用例执行前后配置回滚
```