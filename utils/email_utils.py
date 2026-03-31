"""
邮件工具类 - 发送测试报告邮件
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import yaml
import os


class EmailUtils:
    """邮件工具类"""

    @staticmethod
    def get_email_config():
        """获取邮件配置"""
        config_path = os.path.join(os.path.dirname(__file__), '../config/email_config.yaml')
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config

    @staticmethod
    def send_email_with_attachment(report_file):
        """发送带附件的邮件"""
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