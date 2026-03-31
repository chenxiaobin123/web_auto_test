"""
优化后的pytest配置文件 - 优化测试执行时间
"""
# 导入os模块，用于判断文件是否存在（验证驱动路径）
import os

# 导入pytest框架，用于定义fixture和命令行参数
import pytest
# 导入sys模块，用于系统相关操作（这里备用）
# 导入selenium原生的webdriver，核心：用来直接创建浏览器驱动
from selenium import webdriver
# 导入selenium的常见异常：驱动创建失败、会话创建失败等
from selenium.common.exceptions import WebDriverException, SessionNotCreatedException
# 导入各浏览器的选项类：用于配置浏览器启动参数（如无头模式、禁用扩展等）
from selenium.webdriver.chrome.options import Options as ChromeOptions
# 导入各浏览器的Service类：用于配置本地驱动路径
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService

from ..pages.home_page import HomePage
# 导入自定义页面类：用于提供登录页、首页的实例（给测试用例用）
from ..pages.login_page import LoginPage
# 导入自定义工具（备用，核心逻辑已不用）
from ..utils.driver_utils import DriverUtils
# 导入自定义日志工具：用于输出测试过程中的信息（比如驱动创建状态）
from ..utils.logger_utils import logger

# ========== 本地浏览器驱动路径配置（小白重点修改这里！） ==========
# 字典格式：key是浏览器名称，value是驱动文件在你电脑上的路径
LOCAL_DRIVER_PATH = {
    "chrome": "drivers/chromedriver.exe",  # Chrome浏览器驱动路径（必须确保文件存在）
    "firefox": "drivers/geckodriver.exe",  # Firefox浏览器驱动路径
    "edge": "drivers/msedgedriver.exe"     # Edge浏览器驱动路径
}

# 自动验证本地驱动是否存在（只提示，不中断程序）
# 只检查配置中指定的浏览器驱动，避免不必要的警告
try:
    from ..utils.driver_utils import DriverUtils
    config = DriverUtils.get_driver_config()
    default_browser = config.get('browser', 'chrome')
    
    # 只检查默认浏览器的驱动
    if default_browser in LOCAL_DRIVER_PATH:
        path = LOCAL_DRIVER_PATH[default_browser]
        if not os.path.exists(path):
            logger.warning(f"⚠️  本地{default_browser}驱动未找到：{path}")
            logger.warning(f"⚠️  请将{default_browser}驱动放入对应路径，或修改LOCAL_DRIVER_PATH配置")
    else:
        logger.warning(f"⚠️  未找到{default_browser}的驱动路径配置")
except Exception as e:
    logger.error(f"验证驱动路径失败: {str(e)}")

# ========== 禁用webdriver-manager自动下载驱动 ==========
try:
    # 尝试导入自动下载驱动的工具（webdriver-manager）
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.firefox import GeckoDriverManager
    from webdriver_manager.microsoft import EdgeChromiumDriverManager
    WEBDRIVER_MANAGER_AVAILABLE = False  # 强制禁用自动下载
    logger.info("webdriver-manager 已禁用，使用本地驱动（selenium原生创建）")
except ImportError:
    # 若没安装webdriver-manager，也禁用，用本地驱动
    WEBDRIVER_MANAGER_AVAILABLE = False
    logger.warning("webdriver-manager 未安装，使用本地驱动（selenium原生创建）")


@pytest.fixture(scope="class")
def driver(request):
    """
    优化：将driver的scope从function改为class，一个测试类只创建一个浏览器实例
    核心fixture：创建浏览器驱动
    小白用法：运行测试时加--browser指定浏览器（默认chrome），加--headless开启无头模式
    """
    logger.info("=" * 50)
    logger.info("开始创建浏览器驱动（本地驱动+selenium原生）")
    logger.info("=" * 50)

    driver = None  # 初始化驱动为None，后续创建成功后赋值
    try:
        # 1. 获取命令行传入的参数（比如--browser chrome，--headless）
        # request.config.getoption：获取pytest命令行参数的值
        browser: object = request.config.getoption("--browser", default="chrome")  # 浏览器类型，默认chrome
        headless = request.config.getoption("--headless", default=True)   # 优化：默认开启无头模式
        logger.info(f"浏览器类型: {browser}")
        logger.info(f"无头模式: {headless}")  # 无头模式=后台运行浏览器，不显示窗口

        # 2. 配置浏览器启动选项（根据不同浏览器设置不同参数）
        if browser == "chrome":
            # 创建Chrome浏览器的配置对象
            options = ChromeOptions()

            # ========== 新增：SSL相关配置 ==========
            options.add_argument("--ignore-certificate-errors")  # 忽略证书错误
            options.add_argument("--ignore-ssl-errors")  # 忽略SSL错误
            options.add_argument("--allow-insecure-localhost")  # 允许不安全的localhost
            options.add_argument("--disable-web-security")  # 禁用网络安全（仅测试环境）
            options.add_argument("--test-type")  # 设置测试类型
            options.add_argument("--no-proxy-server")  # 禁用代理服务器
            options.add_argument("--proxy-server='direct://'")  # 设置代理服务器为直连
            options.add_argument("--proxy-bypass-list=*")  # 代理绕过列表

            # 禁用可能导致SSL错误的特性
            options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
            options.add_experimental_option('useAutomationExtension', False)
            
            # 优化：添加更多性能优化参数
            options.add_argument("--disable-dev-shm-usage")  # 禁用/dev/shm使用（解决内存问题）
            options.add_argument("--disable-crash-reporter")  # 禁用崩溃报告
            options.add_argument("--disable-extensions")  # 禁用扩展
            options.add_argument("--disable-gpu")  # 禁用GPU加速
            options.add_argument("--no-sandbox")  # 禁用沙箱
            options.add_argument("--start-maximized")  # 启动时最大化（避免后续再调用maximize_window）
            
            # ========== SSL配置结束 ==========

            # 如果命令行加了--headless，就开启无头模式
            if headless:
                options.add_argument("--headless=new")  # Chrome新版无头模式参数
        elif browser == "firefox":
            # 创建Firefox浏览器的配置对象
            options = FirefoxOptions()
            # ========== 可选：Firefox的SSL配置 ==========
            if headless:
                options.add_argument("--headless")  # Firefox无头模式参数
        elif browser == "edge":
            # 创建Edge浏览器的配置对象
            options = EdgeOptions()
            # ========== 可选：Edge的SSL配置 ==========
            # Edge基于Chromium，可以添加类似的参数
            if headless:
                options.add_argument("--headless=new")  # Edge新版无头模式参数
        else:
            # 如果传入的浏览器类型不在支持列表，抛出错误
            raise Exception(f"不支持的浏览器类型：{browser}（仅支持chrome、firefox、edge）")

        # 3. 配置本地驱动的Service（告诉selenium驱动文件在哪里）
        logger.info(f"使用本地驱动路径：{LOCAL_DRIVER_PATH[browser]}")
        if browser == "chrome":
            # 创建Chrome驱动的Service对象，指定驱动路径
            service = ChromeService(executable_path=LOCAL_DRIVER_PATH[browser])
        elif browser == "firefox":
            # 创建Firefox驱动的Service对象
            service = FirefoxService(executable_path=LOCAL_DRIVER_PATH[browser])
        elif browser == "edge":
            # 创建Edge驱动的Service对象
            service = EdgeService(executable_path=LOCAL_DRIVER_PATH[browser])
        else:
            raise Exception(f"不支持的浏览器类型：{browser}")

        # 4. 核心步骤：用selenium原生代码创建浏览器驱动
        logger.info("用selenium原生创建浏览器驱动")
        if browser == "chrome":
            driver = webdriver.Chrome(service=service, options=options)  # 创建Chrome驱动
        elif browser == "firefox":
            driver = webdriver.Firefox(service=service, options=options)  # 创建Firefox驱动
        elif browser == "edge":
            driver = webdriver.Edge(service=service, options=options)  # 创建Edge驱动

        # 验证驱动是否创建成功
        if not driver:
            raise Exception("驱动创建失败！返回了空对象，原因未知")
        logger.info(f"{browser}浏览器驱动创建成功（原生模式），会话ID: {driver.session_id}")

        # 5. 优化：移除不必要的maximize_window，在启动选项中已设置

        # 6. 设置隐式等待（页面加载时，等待元素出现的最长时间）
        driver.implicitly_wait(3)  # 优化：将等待时间从5秒缩短到3秒
        logger.info("隐式等待时间设置为: 3秒（元素没找到时，最多等3秒）")

        # 提供驱动给测试用例：测试用例中的driver参数就是这里的driver
        yield driver

    # 7. 异常处理：遇到错误时给出明确提示，方便小白排查
    except SessionNotCreatedException as e:
        # 异常原因：驱动版本和浏览器版本不匹配（最常见错误）
        error_msg = f"驱动版本不匹配！{str(e)}\n" \
                    f"解决方案：1. 确认本地{browser}驱动版本和浏览器版本一致（比如Chrome 120对应驱动120版本）\n" \
                    f"          2. 检查本地{browser}驱动路径是否正确：{LOCAL_DRIVER_PATH[browser]}\n" \
                    "          3. 下载对应版本驱动：ChromeDriver镜像(https://npm.taobao.org/mirrors/chromedriver/)"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg) from e  # 抛出错误，标记测试失败

    except FileNotFoundError as e:
        # 异常原因：驱动文件没找到（路径配置错误）
        error_msg = f"本地驱动文件未找到！{str(e)}\n" \
                    f"解决方案：1. 检查{browser}驱动是否放在这个路径：{LOCAL_DRIVER_PATH[browser]}\n" \
                    "          2. 确认驱动文件名正确（比如Chrome驱动叫chromedriver.exe，不能改名字）"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg) from e

    except WebDriverException as e:
        # 异常原因：浏览器驱动相关错误（比如浏览器没关闭、驱动进程残留）
        error_msg = f"浏览器驱动错误！{str(e)}\n" \
                    "解决方案：1. 打开任务管理器，结束所有浏览器进程（比如chrome.exe、firefox.exe）\n" \
                    "          2. 手动打开浏览器，确认浏览器能正常运行\n" \
                    f"          3. 检查本地{browser}驱动路径是否正确：{LOCAL_DRIVER_PATH[browser]}"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg) from e

    except Exception as e:
        # 其他未知错误
        error_msg = f"驱动创建失败！未知错误：{str(e)}"
        logger.error(error_msg, exc_info=True)
        raise Exception(error_msg) from e

    finally:
        # 8. 测试结束后，关闭浏览器驱动（避免残留进程）
        if driver:
            try:
                driver.quit()  # 原生驱动关闭方式：关闭浏览器+终止驱动进程
                logger.info(f"{browser}浏览器驱动已正常关闭（原生模式），会话ID: {driver.session_id}")
            except Exception as close_e:
                # 关闭失败不影响测试结果，只输出警告
                logger.warning(f"关闭驱动时出现小警告：{str(close_e)}")
        else:
            logger.warning("驱动没初始化成功，不需要关闭")
        logger.info("=" * 50)
        logger.info("测试类结束")
        logger.info("=" * 50)


# ========== 以下是其他辅助fixture（保持原有逻辑，给测试用例提供便捷） ==========
@pytest.fixture(scope="class")
def login_page(driver):
    """登录页面fixture：给测试用例提供LoginPage实例，不用手动创建"""
    return LoginPage(driver)


@pytest.fixture(scope="class")
def home_page(driver):
    """首页fixture：给测试用例提供HomePage实例，不用手动创建"""
    return HomePage(driver)


@pytest.fixture(scope="class")
def base_url():
    """基础URL fixture：获取系统的基础访问地址（比如http://erp.jinsubao.test）"""
    config = DriverUtils.get_driver_config()  # 从配置文件读取URL
    # 如果配置文件没设置，就用默认值，同时提示用户修改
    default_url = 'http://erp.jinsubao.test'
    base_url = config.get('base_url', default_url)
    
    # 检查是否使用了默认值（不考虑路径后缀）
    base_url_without_path = base_url.split('/')[0] + '//' + base_url.split('/')[2] if '//' in base_url else base_url
    if base_url_without_path == default_url:
        logger.warning(f"未在配置文件中设置base_url，使用默认地址：{base_url}")
        logger.warning("请在config.yaml文件中修改base_url为你的实际系统地址")
    return base_url


def pytest_addoption(parser):
    """钩子函数：给pytest添加命令行参数（运行测试时可以手动指定）"""
    # 添加--browser参数：选择浏览器类型，只能选chrome、firefox、edge，默认chrome
    parser.addoption("--browser", action="store", choices=["chrome", "firefox", "edge"],
                     default="chrome", help="选择浏览器类型：chrome（默认）、firefox、edge")
    # 添加--headless参数：是否开启无头模式（后台运行），默认开启
    parser.addoption("--headless", action="store_true", default=True,
                     help="是否开启无头模式（浏览器后台运行，不显示窗口）")
