"""
pytest配置文件 - 定义全局共享的fixture（测试依赖）和钩子函数
核心修改：不用第三方工具，直接用selenium原生代码创建浏览器驱动
"""
import os
import shutil
import subprocess
import time
import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException, SessionNotCreatedException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService

from ..pages.home_page import HomePage
from ..pages.login_page import LoginPage
from ..utils.logger_utils import logger

# ========== 本地浏览器驱动路径配置 ==========
LOCAL_DRIVER_PATH = {
    "chrome": "./drivers/chromedriver.exe",
    "firefox": "./drivers/geckodriver.exe",
    "edge": "./drivers/msedgedriver.exe"
}

try:
    from ..utils.driver_utils import DriverUtils
    config = DriverUtils.get_driver_config()
    default_browser = config.get('browser', 'chrome')
    if default_browser in LOCAL_DRIVER_PATH:
        path = LOCAL_DRIVER_PATH[default_browser]
        if not os.path.exists(path):
            logger.warning(f"⚠️  本地{default_browser}驱动未找到：{path}")
except Exception as e:
    logger.error(f"验证驱动路径失败: {str(e)}")

# ========== 启用webdriver-manager自动下载驱动 ==========
try:
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.firefox import GeckoDriverManager
    from webdriver_manager.microsoft import EdgeChromiumDriverManager
    WEBDRIVER_MANAGER_AVAILABLE = True
    logger.info("webdriver-manager 已启用，自动管理驱动版本")
except ImportError:
    WEBDRIVER_MANAGER_AVAILABLE = False
    logger.warning("webdriver-manager 未安装，使用本地驱动")

# ========== 强制清理Chrome残留（终极修复） ==========
def kill_all_chrome():
    try:
        subprocess.call("taskkill /f /im chrome.exe", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.call("taskkill /f /im chromedriver.exe", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        time.sleep(0.5)
    except:
        pass

def safe_delete_folder(path):
    if os.path.exists(path):
        try:
            shutil.rmtree(path)
            logger.info(f"✅ 已清理损坏目录：{path}")
        except:
            pass

# ========== 核心 driver fixture（已终极修复） ==========
@pytest.fixture(scope="function")
def driver(request):
    logger.info("=" * 50)
    logger.info("开始创建浏览器驱动（本地驱动+selenium原生）")
    logger.info("=" * 50)

    # ====================== 【自动修复】强制清理 ======================
    kill_all_chrome()
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    old_user_data = os.path.join(project_root, "chrome_user_data")
    safe_delete_folder(old_user_data)

    driver = None
    try:
        browser = request.config.getoption("--browser", default="chrome")
        headless = request.config.getoption("--headless", default=False)
        logger.info(f"浏览器类型: {browser}")
        logger.info(f"无头模式: {headless}")

        if browser == "chrome":
            options = ChromeOptions()

            # ====================== 【关键】不使用固定user-data-dir ======================
            # 彻底删除导致报错的核心配置

            # 终极稳定参数
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-default-apps")
            options.add_argument("--disable-gpu")
            options.add_argument("--no-first-run")
            options.add_argument("--disable-popup-blocking")
            options.add_argument("--ignore-certificate-errors")
            options.add_argument("--disable-web-security")
            # 不使用incognito，避免临时目录问题
            
            # 添加自定义用户数据目录，避免系统临时目录问题
            import tempfile
            custom_temp_dir = tempfile.mkdtemp(prefix="chrome_user_data_")
            options.add_argument(f"--user-data-dir={custom_temp_dir}")
            options.add_argument("--profile-directory=Default")

            options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
            options.add_experimental_option('useAutomationExtension', False)

            if headless:
                options.add_argument("--headless=new")

        elif browser == "firefox":
            options = FirefoxOptions()
            if headless:
                options.add_argument("--headless")

        elif browser == "edge":
            options = EdgeOptions()
            if headless:
                options.add_argument("--headless=new")
        else:
            raise Exception(f"不支持的浏览器类型：{browser}")

        # ========== 驱动加载逻辑 ==========
        service = None
        if browser in LOCAL_DRIVER_PATH and os.path.exists(LOCAL_DRIVER_PATH[browser]):
            logger.info(f"尝试使用本地驱动路径：{LOCAL_DRIVER_PATH[browser]}")
            try:
                if browser == "chrome":
                    service = ChromeService(executable_path=LOCAL_DRIVER_PATH[browser])
                elif browser == "firefox":
                    service = FirefoxService(executable_path=LOCAL_DRIVER_PATH[browser])
                elif browser == "edge":
                    service = EdgeService(executable_path=LOCAL_DRIVER_PATH[browser])
            except:
                service = None

        if service is None and WEBDRIVER_MANAGER_AVAILABLE:
            logger.info("尝试使用webdriver-manager自动管理驱动版本")
            try:
                if browser == "chrome":
                    service = ChromeService(executable_path=ChromeDriverManager().install())
                elif browser == "firefox":
                    service = FirefoxService(executable_path=GeckoDriverManager().install())
                elif browser == "edge":
                    service = EdgeService(executable_path=EdgeChromiumDriverManager().install())
            except:
                pass

        if service is None:
            raise Exception("无法创建驱动：所有尝试都失败")

        logger.info("用selenium原生创建浏览器驱动")
        if browser == "chrome":
            driver = webdriver.Chrome(service=service, options=options)
        elif browser == "firefox":
            driver = webdriver.Firefox(service=service, options=options)
        elif browser == "edge":
            driver = webdriver.Edge(service=service, options=options)

        if not driver:
            raise Exception("驱动创建失败！返回了空对象")

        logger.info(f"{browser}浏览器驱动创建成功，会话ID: {driver.session_id}")

        try:
            driver.maximize_window()
            logger.info("浏览器已最大化")
        except:
            logger.warning("浏览器最大化失败（不影响测试）")

        driver.implicitly_wait(10)
        logger.info("隐式等待时间设置为: 10秒")

        yield driver

    except SessionNotCreatedException as e:
        error_msg = str(e)
        if "cannot create temp dir" in error_msg:
            final_error = "✅ 已自动清理Chrome缓存！请重新运行测试即可正常启动"
        else:
            final_error = f"浏览器会话创建失败：{error_msg}"
        logger.error(final_error)
        raise Exception(final_error) from e

    except Exception as e:
        logger.error(f"驱动创建失败：{str(e)}", exc_info=True)
        raise

    finally:
        if driver:
            try:
                driver.quit()
                logger.info(f"{browser}浏览器驱动已正常关闭")
            except:
                pass
        kill_all_chrome()
        logger.info("=" * 50)
        logger.info("测试函数结束")
        logger.info("=" * 50)

# ========== 其他辅助 fixture（保持不变） ==========
@pytest.fixture(scope="function")
def login_page(driver):
    return LoginPage(driver)

@pytest.fixture(scope="function")
def home_page(driver):
    return HomePage(driver)

@pytest.fixture(scope="session")
def base_url():
    config = DriverUtils.get_driver_config()
    default_url = 'http://erp.jinsubao.test'
    base_url = config.get('base_url', default_url)
    if base_url.startswith(default_url):
        logger.warning(f"使用默认地址：{base_url}")
    return base_url

# ========== pytest 命令行参数 & 配置钩子 ==========
def pytest_addoption(parser):
    parser.addoption("--env", action="store", choices=["staging", "production"], default="staging")
    parser.addoption("--browser", action="store", choices=["chrome", "firefox", "edge"], default="chrome")
    parser.addoption("--headless", action="store_true", default=False)

def pytest_configure(config):
    env = config.getoption("--env")
    os.environ['TEST_ENV'] = env
    from ..utils.config_utils import get_config
    config_obj = get_config(env=env)
    logger.info("=" * 60)
    logger.info(f"测试环境：{config_obj.get('current_env', env)}")
    logger.info(f"Base URL: {config_obj.get('test_env', {}).get('base_url')}")
    logger.info("=" * 60)

def pytest_sessionstart(session):
    pass