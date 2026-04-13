#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Allure 测试报告启动器
使用说明：
1. 确保已安装Python
2. 双击运行此脚本，或在命令行执行：python start_allure.py
3. 浏览器会自动打开报告页面
"""

import os
import sys
import webbrowser
import http.server
import socketserver
from threading import Timer

# 配置
PORT = 8000
REPORT_DIR = os.path.dirname(os.path.abspath(__file__))

def open_browser():
    """在浏览器中打开报告"""
    url = f"http://localhost:{PORT}"
    print(f"[信息] 正在打开浏览器: {url}")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"[警告] 无法自动打开浏览器: {e}")
        print(f"请手动在浏览器中访问: {url}")

def main():
    """主函数"""
    print("=" * 50)
    print("     Allure 测试报告查看器")
    print("=" * 50)
    print()
    print(f"报告目录: {REPORT_DIR}")
    print()
    
    # 检查index.html是否存在
    index_path = os.path.join(REPORT_DIR, "index.html")
    if not os.path.exists(index_path):
        print("[错误] 未找到 index.html 文件！")
        print("请确保此脚本在Allure报告目录中运行")
        input("\n按回车键退出...")
        return 1
    
    # 启动服务器
    os.chdir(REPORT_DIR)
    
    # 延迟打开浏览器
    Timer(1.5, open_browser).start()
    
    print(f"[信息] 启动HTTP服务器，端口: {PORT}")
    print(f"[信息] 访问地址: http://localhost:{PORT}")
    print("[信息] 按 Ctrl+C 停止服务器")
    print()
    print("=" * 50)
    print()
    
    try:
        Handler = http.server.SimpleHTTPRequestHandler
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[信息] 服务器已停止")
    except OSError as e:
        if e.errno == 10048:  # Windows端口占用
            print(f"[错误] 端口 {PORT} 已被占用！")
            print("请关闭其他使用该端口的程序，或修改脚本中的PORT值")
        else:
            print(f"[错误] 启动服务器失败: {e}")
        input("\n按回车键退出...")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
