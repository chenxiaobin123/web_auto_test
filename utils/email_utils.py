"""
邮件工具类 - 发送测试报告邮件
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import yaml
import os
import http.server
import socketserver
import threading
import socket


class EmailUtils:
    """邮件工具类"""
    
    _server = None
    _server_thread = None
    
    @staticmethod
    def get_email_config():
        """获取邮件配置"""
        config_path = os.path.join(os.path.dirname(__file__), '../config/email_config.yaml')
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config

    @staticmethod
    def get_local_ip():
        """获取本机IP地址"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

    @staticmethod
    def start_report_server(report_dir, port=8080):
        """启动本地HTTP服务器来托管Allure报告"""
        import subprocess
        import sys
        
        # 先尝试停止之前的服务器进程
        try:
            if os.name == 'nt':
                # Windows系统，查找并终止占用端口的进程
                result = subprocess.run(
                    ['netstat', '-ano', '|', 'findstr', f':{port}'],
                    shell=True, capture_output=True, text=True
                )
                if result.stdout:
                    for line in result.stdout.strip().split('\n'):
                        if line:
                            parts = line.split()
                            if len(parts) >= 5:
                                pid = parts[-1]
                                try:
                                    subprocess.run(['taskkill', '/F', '/PID', pid], shell=True, capture_output=True)
                                except:
                                    pass
        except:
            pass
        
        # 创建一个独立的Python脚本来启动服务器
        server_script = os.path.join(report_dir, 'start_server.py')
        
        script_content = f'''
import http.server
import socketserver
import os
import sys

PORT = {port}
REPORT_DIR = r"{report_dir}"

os.chdir(REPORT_DIR)

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

try:
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        print(f"服务器启动成功，监听端口 {{PORT}}")
        print(f"报告目录: {{REPORT_DIR}}")
        httpd.serve_forever()
except Exception as e:
    print(f"服务器启动失败: {{e}}")
    import time
    time.sleep(5)
'''
        
        with open(server_script, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        # 使用subprocess启动独立进程
        try:
            if os.name == 'nt':
                # Windows系统，使用pythonw.exe在后台运行
                python_exe = sys.executable.replace('python.exe', 'pythonw.exe')
                if not os.path.exists(python_exe):
                    python_exe = sys.executable
                
                # 使用CREATE_NEW_PROCESS_GROUP标志创建独立进程
                CREATE_NEW_PROCESS_GROUP = 0x00000200
                DETACHED_PROCESS = 0x00000008
                
                subprocess.Popen(
                    [python_exe, server_script],
                    cwd=report_dir,
                    creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            else:
                # Linux/Mac系统
                subprocess.Popen(
                    [sys.executable, server_script],
                    cwd=report_dir,
                    start_new_session=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            
            import time
            time.sleep(2)  # 等待服务器启动
            
            ip = EmailUtils.get_local_ip()
            report_url = f"http://{ip}:{port}/index.html"
            
            print(f"报告服务器已启动: {report_url}")
            print(f"服务器脚本位置: {server_script}")
            return report_url
        except Exception as e:
            print(f"启动报告服务器失败: {str(e)}")
            import traceback
            print(f"错误详情: {traceback.format_exc()}")
            return None

    @staticmethod
    def send_email_with_report_link(report_url, test_passed=True):
        """发送带报告链接的邮件"""
        config = EmailUtils.get_email_config()
        smtp_config = config['smtp']
        email_config = config['email']

        # 创建邮件对象
        msg = MIMEMultipart()
        msg['From'] = email_config['from']
        msg['To'] = ', '.join(email_config['to'])
        msg['Subject'] = email_config['subject']

        # 邮件正文 - HTML格式
        status_color = "#4CAF50" if test_passed else "#F44336"
        status_text = "通过" if test_passed else "失败"
        
        body = f"""
        <html>
        <head>
            <meta charset="utf-8">
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <h2 style="color: #2196F3;">Web自动化测试报告</h2>
            <p>测试已完成，测试结果: <strong style="color: {status_color};">{status_text}</strong></p>
            
            <div style="background-color: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p style="margin: 0 0 10px 0;">📊 点击下面的链接查看详细测试报告:</p>
                <a href="{report_url}" style="display: inline-block; background-color: #2196F3; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px; font-size: 16px;">
                    查看测试报告
                </a>
                <p style="margin: 10px 0 0 0; font-size: 14px; color: #666;">
                    或者直接复制链接到浏览器: <br>
                    <code style="background-color: #eee; padding: 2px 6px; border-radius: 3px;">{report_url}</code>
                </p>
            </div>
            
            <p style="color: #666; font-size: 14px;">
                注意：请确保您的电脑和测试执行机器在同一网络中，以便访问报告。
            </p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html', 'utf-8'))

        try:
            # 连接SMTP服务器并发送邮件
            server = smtplib.SMTP_SSL(smtp_config['server'], smtp_config['port'])
            server.login(smtp_config['username'], smtp_config['password'])
            server.sendmail(email_config['from'], email_config['to'], msg.as_string())
            server.quit()
            print(f"邮件已发送到: {', '.join(email_config['to'])}")

        except Exception as e:
            print(f"发送邮件失败: {str(e)}")

    @staticmethod
    def send_email_with_attachment(report_file):
        """发送带附件的邮件（保留原有功能）"""
        config = EmailUtils.get_email_config()
        smtp_config = config['smtp']
        email_config = config['email']

        # 创建邮件对象
        msg = MIMEMultipart()
        msg['From'] = email_config['from']
        msg['To'] = ', '.join(email_config['to'])
        msg['Subject'] = email_config['subject']

        # 邮件正文
        body = "Web自动化测试已完成，请查看附件中的测试报告。"
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # 添加附件
        if os.path.exists(report_file):
            with open(report_file, 'rb') as f:
                # 根据文件扩展名确定MIME类型
                file_ext = os.path.splitext(report_file)[1].lower()
                if file_ext == '.zip':
                    attachment = MIMEApplication(f.read(), _subtype='zip')
                else:
                    attachment = MIMEApplication(f.read(), _subtype='html')
                attachment.add_header('Content-Disposition', 'attachment',
                                      filename=os.path.basename(report_file))
                msg.attach(attachment)

        try:
            # 连接SMTP服务器并发送邮件
            server = smtplib.SMTP_SSL(smtp_config['server'], smtp_config['port'])
            server.login(smtp_config['username'], smtp_config['password'])
            server.sendmail(email_config['from'], email_config['to'], msg.as_string())
            server.quit()
            print(f"邮件已发送到: {', '.join(email_config['to'])}")

        except Exception as e:
            print(f"发送邮件失败: {str(e)}")