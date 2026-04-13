
import http.server
import socketserver
import os
import sys

PORT = 8080
REPORT_DIR = r"C:\Users\Administrator\PycharmProjects\PythonProject\web_auto_test\reports\allure-report"

os.chdir(REPORT_DIR)

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

try:
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        print(f"服务器启动成功，监听端口 {PORT}")
        print(f"报告目录: {REPORT_DIR}")
        httpd.serve_forever()
except Exception as e:
    print(f"服务器启动失败: {e}")
    import time
    time.sleep(5)
