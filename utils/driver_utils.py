"""
驱动工具类 - 管理浏览器驱动的创建和配置
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
import yaml
import os
from ..utils.logger_utils import logger


class DriverUtils:
    """驱动工具类"""

    @staticmethod
    def get_driver_config():
        """获取驱动配置"""
        config_path = os.path.join(os.path.dirname(__file__), '../config/config.yaml')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config['test_env']
        except Exception as e:
            logger.error(f"读取配置文件失败: {str(e)}")
            # 返回默认配置
            return {
                'browser': 'chrome',
                'headless': False,
                'implicit_wait': 10
            }

    @staticmethod
    def create_driver(browser=None, headless=None):
        """
        创建浏览器驱动
        :param browser: 浏览器类型
        :param headless: 是否无头模式
        :return: WebDriver实例
        """
        logger.info("开始创建浏览器驱动")

        # 获取配置
        config = DriverUtils.get_driver_config()

        # 使用传入的参数或配置中的默认值
        browser = browser or config.get('browser', 'chrome').lower()
        headless = headless if headless is not None else config.get('headless', False)
        implicit_wait = config.get('implicit_wait', 10)

        driver = None

        try:
            if browser == 'chrome':
                # Chrome浏览器配置
                chrome_options = ChromeOptions()
                if headless:
                    chrome_options.add_argument('--headless=new')
                    # 无头模式下设置固定窗口大小，避免布局问题
                    chrome_options.add_argument('--window-size=1920,1080')
                else:
                    chrome_options.add_argument('--start-maximized')
                chrome_options.add_argument('--disable-infobars')
                chrome_options.add_argument('--disable-extensions')

                # 简化版本，直接使用Selenium的方式
                driver = webdriver.Chrome(options=chrome_options)
                logger.info("Chrome浏览器驱动创建成功")
                
                # 无头模式下设置窗口大小
                if headless:
                    driver.set_window_size(1920, 1080)
                    logger.info("无头模式下设置窗口大小为1920x1080")

            elif browser == 'firefox':
                # Firefox浏览器配置
                firefox_options = FirefoxOptions()
                if headless:
                    firefox_options.add_argument('--headless')
                firefox_options.add_argument('--start-maximized')

                driver = webdriver.Firefox(options=firefox_options)
                logger.info("Firefox浏览器驱动创建成功")

            elif browser == 'edge':
                # Edge浏览器配置
                edge_options = EdgeOptions()
                if headless:
                    edge_options.add_argument('--headless=new')
                edge_options.add_argument('--start-maximized')

                driver = webdriver.Edge(options=edge_options)
                logger.info("Edge浏览器驱动创建成功")

            else:
                raise ValueError(f"不支持的浏览器类型: {browser}")

            # 设置隐式等待
            driver.implicitly_wait(implicit_wait)
            logger.info(f"隐式等待时间设置为: {implicit_wait}秒")

            return driver

        except Exception as e:
            logger.error(f"浏览器驱动创建失败: {str(e)}")
            # 输出更详细的错误信息
            import traceback
            logger.error(f"错误堆栈: {traceback.format_exc()}")

            # 如果Chrome失败，尝试其他浏览器作为备选
            if browser == 'chrome':
                logger.info("尝试使用Firefox作为备选浏览器")
                try:
                    firefox_options = FirefoxOptions()
                    firefox_options.add_argument('--start-maximized')
                    driver = webdriver.Firefox(options=firefox_options)
                    driver.implicitly_wait(implicit_wait)
                    logger.info("Firefox浏览器驱动创建成功（备选）")
                    return driver
                except Exception as e2:
                    logger.error(f"Firefox备选也失败: {str(e2)}")

            raise  # 重新抛出异常

    @staticmethod
    def close_driver(driver):
        """关闭浏览器驱动"""
        if driver:
            try:
                driver.quit()
                logger.info("浏览器驱动已关闭")
            except Exception as e:
                logger.error(f"关闭浏览器驱动失败: {str(e)}")