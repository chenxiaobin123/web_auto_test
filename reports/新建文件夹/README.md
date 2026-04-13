# Allure 测试报告查看说明

## 📋 快速开始

### 方法1：使用 Python 启动器（推荐）

1. 确保已安装 Python 3.6+
2. 双击运行 `start_allure.py`
3. 浏览器会自动打开报告页面

### 方法2：使用 Windows 批处理脚本

1. 双击运行 `start_allure.bat`
2. 浏览器会自动打开报告页面

### 方法3：手动启动

如果以上方法都不行，可以手动启动：

```bash
# 进入报告目录
cd allure-report

# 启动Python HTTP服务器
python -m http.server 8000

# 然后在浏览器中访问
http://localhost:8000
```

## ⚠️ 重要提示

**不要直接打开 index.html 文件！**

Allure 报告是一个单页面应用（SPA），需要通过 HTTP 服务器访问才能正常显示所有功能。直接双击打开 `index.html` 会因为浏览器的 CORS（跨域资源共享）安全策略而无法正常加载资源。

## 🔧 常见问题

### Q: 提示"未检测到Python"
A: 请先安装 Python，下载地址：https://www.python.org/downloads/

### Q: 提示"端口8000已被占用"
A: 
1. 关闭其他使用该端口的程序
2. 或者修改 `start_allure.py` 中的 `PORT` 值为其他端口（如8080）

### Q: 浏览器没有自动打开
A: 手动在浏览器中访问：http://localhost:8000

### Q: 报告显示不完整或功能异常
A: 确保是通过 HTTP 服务器访问，而不是直接打开文件

## 📞 获取帮助

如果遇到问题，请检查：
1. Python 是否正确安装
2. 是否通过 HTTP 服务器访问报告
3. 浏览器控制台是否有错误信息（按 F12 打开）
