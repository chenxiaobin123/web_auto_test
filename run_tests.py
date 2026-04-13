"""
测试执行入口
提供多种执行方式和报告生成
这是一个完整的自动化测试执行器，支持：
- 运行所有测试
- 运行冒烟测试
- 运行指定测试文件
- 生成HTML和Allure报告
- 发送测试报告邮件
- 支持多环境配置（预发环境/正式环境）
使用方法：
- 运行预发环境：python run_tests.py --mode=specific --test-file=tests/test_xxx.py
- 运行正式环境：python run_tests.py --mode=specific --test-file=tests/test_xxx.py --env=production
"""

# ==============================
# 导入必要的模块
# ==============================

# os模块：用于文件和目录操作
import os

# subprocess模块：用于执行外部命令（如pytest、allure）
import subprocess

# sys模块：用于系统相关操作（如退出程序）
import sys

# argparse模块：用于解析命令行参数
import argparse

# 导入自定义工具模块
from utils.email_utils import EmailUtils
from utils.logger_utils import logger


class TestRunner:
    """
    测试执行器类
    这个类封装了所有测试执行相关的功能
    """

    def __init__(self, env: object = "staging") -> None:
        """
        初始化测试执行器
        在创建TestRunner对象时自动调用
        :param env: 测试环境，默认staging（预发环境）
        """

        # 测试环境
        self.env = env
        logger.info(f"测试环境: {self.env}")

        # 获取当前文件的绝对路径
        current_file = os.path.abspath(__file__)

        # 获取项目根目录（当前文件所在的目录）
        self.base_dir = os.path.dirname(current_file)
        logger.info(f"项目根目录: {self.base_dir}")

        # 定义测试目录路径（存放测试用例的地方）
        self.test_dir = os.path.join(self.base_dir, "tests")
        logger.info(f"测试用例目录: {self.test_dir}")

        # 定义报告目录路径（存放测试报告的地方）
        self.report_dir = os.path.join(self.base_dir, "reports")
        logger.info(f"测试报告目录: {self.report_dir}")

        # Allure结果目录（存放测试结果数据）
        self.allure_results_dir = os.path.join(self.report_dir, "allure-results")
        logger.info(f"Allure结果目录: {self.allure_results_dir}")

        # Allure报告目录（存放最终生成的HTML报告）
        self.allure_report_dir = os.path.join(self.report_dir, "allure-report")
        logger.info(f"Allure报告目录: {self.allure_report_dir}")

        # 创建必要的目录（如果不存在）
        self.create_directories()

    def create_directories(self):
        """
        创建必要的目录
        确保测试报告和结果目录存在
        """

        # 创建报告目录
        os.makedirs(self.report_dir, exist_ok=True)
        # 创建Allure结果目录
        os.makedirs(self.allure_results_dir, exist_ok=True)
        # 创建Allure报告目录
        os.makedirs(self.allure_report_dir, exist_ok=True)

        # 记录日志
        logger.info("✅ 测试目录结构已创建完成")

    def clean_allure_results(self):
        """清理旧的Allure结果文件"""
        try:
            if os.path.exists(self.allure_results_dir):
                import shutil
                shutil.rmtree(self.allure_results_dir)
                logger.info("🧹 已清理旧的Allure结果文件")
            # 重新创建目录
            os.makedirs(self.allure_results_dir, exist_ok=True)
        except Exception as e:
            logger.warning(f"⚠️ 清理Allure结果文件失败: {str(e)}")

    def run_all_tests(self, browser="chrome", headless=False, send_email=True):
        """
        运行所有测试用例
        :param browser: 浏览器类型（默认chrome）
        :param headless: 是否使用无头模式（默认False）
        :param send_email: 是否发送测试报告邮件（默认True）
        :return: 测试执行的退出码（0表示成功，非0表示失败）
        """

        # 记录测试开始日志
        logger.info("=" * 60)
        logger.info("🚀 开始执行所有测试")
        logger.info(f"测试环境: {self.env}, 浏览器: {browser}, 无头模式: {headless}")
        logger.info("=" * 60)

        # 清理旧的Allure结果文件
        self.clean_allure_results()

        # 设置环境变量
        os.environ["TEST_ENV"] = self.env

        # 构建pytest命令
        # pytest是Python的测试框架，这里我们用它来执行测试
        pytest_cmd = [
            "pytest",                  # pytest命令
            self.test_dir,             # 测试目录
            f"--browser={browser}",    # 指定浏览器
            f"--env={self.env}",       # 指定测试环境
            f"--alluredir={self.allure_results_dir}",  # Allure结果目录
            "-v",                      # 详细输出模式
            "-s",                      # 显示print输出
            "--tb=short",              # 显示简洁的错误信息
            "--reruns", "3",          # 失败时重试3次
            "--reruns-delay", "2"      # 重试间隔2秒
        ]

        # 如果是无头模式，添加--headless参数
        if headless:
            pytest_cmd.append("--headless")

        try:
            # 执行pytest命令
            # check=False表示即使命令返回非0值也不抛出异常
            # text=True表示返回的结果是字符串类型
            logger.info(f"📝 执行命令: {' '.join(pytest_cmd)}")
            result = subprocess.run(pytest_cmd, check=False, text=True)

            # 记录测试执行结果
            test_result = "成功" if result.returncode == 0 else "失败"
            logger.info(f"🏁 测试执行完成，{test_result}，退出码: {result.returncode}")

            # 生成Allure报告
            # 检查Allure结果目录是否存在且不为空
            if os.path.exists(self.allure_results_dir) and os.listdir(self.allure_results_dir):
                self.generate_allure_report()
            else:
                logger.warning("⚠️ 没有生成Allure结果文件，跳过报告生成")

            # 发送邮件报告 - 修改：无论成功失败都发送邮件
            if send_email:
                # 传递测试结果状态给邮件发送函数
                self.send_test_report(test_passed=(result.returncode == 0))
            else:
                logger.info("📧 邮件发送已禁用")

            # 返回退出码
            return result.returncode

        except Exception as e:
            # 捕获所有异常并记录日志
            logger.error(f"❌ 测试执行过程中发生异常: {e}")
            # 发生异常时也发送邮件
            if send_email:
                self.send_test_report(test_passed=False, is_exception=True)
            return 1

    def run_smoke_tests(self, browser="chrome", headless=False, send_email=True):
        """
        运行冒烟测试（核心功能测试）
        :param browser: 浏览器类型
        :param headless: 是否无头模式
        :param send_email: 是否发送邮件
        :return: 退出码
        """

        logger.info("🚀 开始执行冒烟测试")
        logger.info(f"测试环境: {self.env}")

        # 清理旧的Allure结果文件
        self.clean_allure_results()

        # 设置环境变量
        os.environ["TEST_ENV"] = self.env

        # 构建冒烟测试命令
        # -m smoke: 只运行标记为smoke的测试用例
        pytest_cmd = [
            "pytest",
            self.test_dir,
            "-m", "smoke",             # 只运行冒烟测试
            f"--browser={browser}",
            f"--env={self.env}",       # 指定测试环境
            f"--alluredir={self.allure_results_dir}",
            "-v",
            "-s",
            "--reruns", "3",          # 失败时重试3次
            "--reruns-delay", "2"      # 重试间隔2秒
        ]

        if headless:
            pytest_cmd.append("--headless")

        try:
            # 执行冒烟测试
            result = subprocess.run(pytest_cmd, check=False)

            # 记录测试结果
            test_result = "成功" if result.returncode == 0 else "失败"
            logger.info(f"🏁 冒烟测试执行完成，{test_result}，退出码: {result.returncode}")

            # 生成报告
            self.generate_allure_report()

            # 发送邮件 - 修改：无论成功失败都发送
            if send_email:
                self.send_test_report(test_passed=(result.returncode == 0), is_smoke=True)

            return result.returncode

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ 冒烟测试失败: {e}")
            # 失败时也发送邮件
            if send_email:
                self.send_test_report(test_passed=False, is_smoke=True)
            return e.returncode

    def run_specific_test(self, test_file, browser="chrome", headless=False):
        """
        运行指定的测试文件
        :param test_file: 测试文件路径
        :param browser: 浏览器类型
        :param headless: 是否无头模式
        :return: 退出码
        """

        logger.info(f"🚀 开始执行指定测试: {test_file}")
        logger.info(f"测试环境: {self.env}")

        # 清理旧的Allure结果文件
        self.clean_allure_results()

        # 设置环境变量
        os.environ["TEST_ENV"] = self.env

        # 构建指定测试命令
        pytest_cmd = [
            "pytest",
            test_file,                 # 指定测试文件
            f"--browser={browser}",
            f"--env={self.env}",       # 指定测试环境
            f"--alluredir={self.allure_results_dir}",
            "-v",
            "-s",
            "--tb=short",              # 显示简洁的错误信息
            "--reruns", "3",          # 失败时重试3次
            "--reruns-delay", "2",     # 重试间隔2秒
            "-x"                       # 遇到失败就停止
        ]

        if headless:
            pytest_cmd.append("--headless")

        try:
            # 执行指定测试
            result = subprocess.run(pytest_cmd, check=False)

            # 记录测试结果
            test_result = "成功" if result.returncode == 0 else "失败"
            logger.info(f"🏁 指定测试执行完成，{test_result}，退出码: {result.returncode}")

            # 生成报告
            self.generate_allure_report()

            # 发送邮件 - 修改：无论成功失败都发送
            self.send_test_report(test_passed=(result.returncode == 0), specific_file=test_file)

            return result.returncode

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ 指定测试失败: {e}")
            # 失败时也发送邮件
            self.send_test_report(test_passed=False, specific_file=test_file)
            return e.returncode

    def generate_allure_report(self):
        """
        生成Allure测试报告
        Allure是一个美观的测试报告生成工具
        """
        try:
            # Allure的完整路径（根据您的实际安装位置）
            # 这里使用您之前解压到D盘的Allure
            allure_path = r"D:\allure\allure-2.33.0\bin\allure.bat"
            logger.info(f"📝 准备生成Allure报告，路径: {allure_path}")

            # 检查Allure是否存在
            if os.path.exists(allure_path):
                logger.info("✅ Allure可执行文件存在")

                # 生成Allure报告的命令
                # generate: 生成报告
                # -o: 指定输出目录
                # --clean: 清理之前的报告
                generate_cmd = [
                    allure_path,
                    'generate',
                    self.allure_results_dir,
                    '-o',
                    self.allure_report_dir,
                    '--clean'
                ]

                # 执行生成报告命令
                logger.info(f"📝 执行命令: {' '.join(generate_cmd)}")
                subprocess.run(generate_cmd, check=True, shell=True)
                logger.info("✅ Allure报告生成成功！")

                # 自动打开报告（可选）
                # open_cmd = [allure_path, 'open', self.allure_report_dir]
                # subprocess.Popen(open_cmd, shell=True)
                # logger.info("📊 Allure报告已打开")

            else:
                logger.error(f"❌ Allure可执行文件未找到: {allure_path}")
                logger.error("请检查Allure的安装路径是否正确")

        except Exception as e:
            # 捕获并记录异常
            logger.error(f"❌ 生成Allure报告失败: {str(e)}")
            # 输出详细的错误信息
            import traceback
            logger.error(f"错误详情: {traceback.format_exc()}")

    def send_test_report(self, test_passed=True, is_smoke=False, specific_file=None, is_exception=False):
        """
        发送测试报告邮件
        启动本地HTTP服务器并发送报告链接
        :param test_passed: 测试是否通过
        :param is_smoke: 是否是冒烟测试
        :param specific_file: 指定的测试文件（如果有）
        :param is_exception: 是否是异常情况
        """
        logger.info("📧 开始发送测试报告邮件")

        try:
            # 检查Allure报告是否存在
            if os.path.exists(self.allure_report_dir) and os.listdir(self.allure_report_dir):
                try:
                    # 启动本地HTTP服务器托管Allure报告
                    logger.info(f"🚀 启动报告服务器，报告目录: {self.allure_report_dir}")
                    report_url = EmailUtils.start_report_server(self.allure_report_dir, port=8080)
                    
                    if report_url:
                        logger.info(f"📤 发送测试报告链接: {report_url}")
                        # 调用EmailUtils发送带链接的邮件
                        EmailUtils.send_email_with_report_link(report_url, test_passed=test_passed)
                        logger.info("✅ 测试报告邮件发送成功！")
                    else:
                        logger.warning("⚠️ 报告服务器启动失败，尝试发送zip包")
                        # 如果服务器启动失败，回退到发送zip包
                        allure_zip = self.zip_allure_report()
                        if allure_zip:
                            EmailUtils.send_email_with_attachment(allure_zip)
                except Exception as e:
                    logger.error(f"❌ 发送邮件时发生错误: {e}")
                    import traceback
                    logger.error(f"错误详情: {traceback.format_exc()}")
            else:
                logger.warning("⚠️ 没有报告可以发送")

        except Exception as e:
            logger.error(f"❌ 发送测试报告邮件失败: {e}")
            import traceback
            logger.error(f"错误详情: {traceback.format_exc()}")

    def zip_allure_report(self):
        """
        打包Allure报告
        将Allure报告目录打包成ZIP文件，方便邮件发送
        """
        # 导入zipfile模块（用于创建ZIP文件）
        import zipfile

        # 定义ZIP文件路径
        zip_file = os.path.join(self.report_dir, "allure-report.zip")
        logger.info(f"📦 准备打包Allure报告到: {zip_file}")

        try:
            # 创建ZIP文件并添加所有报告文件
            with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # 1. 添加Allure报告目录下的所有文件
                for root, dirs, files in os.walk(self.allure_report_dir):
                    for file in files:
                        # 获取文件的完整路径
                        file_path = os.path.join(root, file)
                        # 计算在ZIP文件中的相对路径
                        arcname = os.path.relpath(file_path, self.allure_report_dir)
                        # 将文件添加到ZIP中
                        zipf.write(file_path, arcname)
                
                # 2. 添加启动脚本和说明文档到ZIP根目录
                # 启动脚本 - Python版本
                start_py = os.path.join(self.report_dir, "start_allure.py")
                if os.path.exists(start_py):
                    zipf.write(start_py, "start_allure.py")
                
                # 启动脚本 - Windows批处理版本
                start_bat = os.path.join(self.report_dir, "start_allure.bat")
                if os.path.exists(start_bat):
                    zipf.write(start_bat, "start_allure.bat")
                
                # 使用说明文档
                readme_md = os.path.join(self.report_dir, "README.md")
                if os.path.exists(readme_md):
                    zipf.write(readme_md, "README.md")

            logger.info(f"✅ Allure报告已打包: {zip_file}")
            return zip_file

        except Exception as e:
            logger.error(f"❌ 打包Allure报告失败: {e}")
            return None


if __name__ == "__main__":
    """
    主函数
    当直接运行这个文件时，会执行这里的代码
    负责解析命令行参数并调用相应的测试方法
    """

    logger.info("🎉 启动Web自动化测试执行器")

    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description="Web自动化测试执行器")

    # 定义命令行参数
    parser.add_argument(
        "--mode",
        choices=["all", "smoke", "specific"],
        default="all",
        help="测试模式: all(所有测试), smoke(冒烟测试), specific(指定测试)"
    )

    parser.add_argument(
        "--env",
        choices=["staging", "production"],
        default="staging",
        help="测试环境: staging(预发环境), production(正式环境)"
    )

    parser.add_argument(
        "--browser",
        choices=["chrome", "firefox", "edge"],
        default="chrome",
        help="浏览器类型"
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="使用无头模式（不显示浏览器窗口）"
    )

    parser.add_argument(
        "--test-file",
        help="指定测试文件路径（仅在specific模式下使用）"
    )

    parser.add_argument(
        "--no-email",
        action="store_true",
        help="不发送测试报告邮件"
    )

    # 解析命令行参数
    args = parser.parse_args()
    logger.info(f"📋 解析到的参数: {args}")

    try:
        # 创建TestRunner对象，传入环境参数
        runner = TestRunner(env=args.env)

        # 根据不同的模式执行相应的测试
        if args.mode == "all":
            logger.info("📢 选择模式: 运行所有测试")
            exit_code = runner.run_all_tests(
                browser=args.browser,
                headless=args.headless,
                send_email=not args.no_email
            )

        elif args.mode == "smoke":
            logger.info("📢 选择模式: 运行冒烟测试")
            exit_code = runner.run_smoke_tests(
                browser=args.browser,
                headless=args.headless,
                send_email=not args.no_email
            )

        elif args.mode == "specific":
            logger.info("📢 选择模式: 运行指定测试")

            # 检查是否指定了测试文件
            if not args.test_file:
                parser.error("❌ specific模式需要指定--test-file参数")

            exit_code = runner.run_specific_test(
                test_file=args.test_file,
                browser=args.browser,
                headless=args.headless
            )

        else:
            parser.error("❌ 无效的测试模式")

        # 退出程序并返回状态码
        logger.info(f"🎯 测试执行器完成，退出码: {exit_code}")
        sys.exit(exit_code)

    except KeyboardInterrupt:
        # 处理用户按Ctrl+C中断程序
        logger.info("⏹️ 测试执行被用户中断")
        # 中断时也发送邮件通知
        runner.send_test_report(test_passed=False, is_exception=True)
        sys.exit(1)

    except Exception as e:
        # 处理其他异常
        logger.error(f"💥 测试执行过程中发生严重错误: {e}")
        # 输出详细的错误信息
        import traceback
        logger.error(f"错误详情: {traceback.format_exc()}")
        # 异常时发送邮件通知
        runner.send_test_report(test_passed=False, is_exception=True)
        sys.exit(1)



# 运行全部测试（正式环境）
#python run_tests.py --mode=all --env=production --headless



# 运行指定模块（正式环境）
# python run_tests.py --mode=specific --test-file=tests/test_ship_authorization.py --env=production