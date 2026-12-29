# network_auto_test
数据中心交换机自动化测试框架
技术栈：python + pytest + scrapli + allure

## 环境准备
1. 进入项目目录
2. 激活虚拟环境：`venv\Scripts\activate.bat`
3. 安装依赖：`pip install -r requirements.txt`

## 目录说明
- config：设备配置、全局参数、各厂商命令模板
- common：日志、yaml 读取、解析、通用工具
- connection：设备连接封装
- mock：模拟 SSH 设备，前期调试框架
- testcases：pytest 测试用例与 fixture
- run.py：统一执行入口

## 执行方式
待后续补充
