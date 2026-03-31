"""
页面基类 - 包含通用的页面操作方法
优化版本：修复参数传递问题，增强功能
"""
# 导入必要的Selenium模块和工具类
from selenium.webdriver.support.ui import WebDriverWait  # 导入显式等待类
from selenium.webdriver.support import expected_conditions as EC  # 导入预期条件模块
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException  # 导入Selenium异常类
from selenium.webdriver.common.keys import Keys  # 导入键盘按键模块
from selenium.webdriver.common.action_chains import ActionChains  # 导入鼠标动作链模块
from ..utils.logger_utils import logger  # 导入日志工具
import os  # 导入操作系统模块
import time  # 导入时间模块
from datetime import datetime  # 导入日期时间模块


class BasePage:
    """页面基类 - 封装所有页面通用操作"""

    def __init__(self, driver):
        """初始化页面基类

        Args:
            driver: Selenium WebDriver 实例
        """
        self.driver = driver  # 存储WebDriver实例
        self.logger = logger  # 设置日志记录器
        # 默认显式等待超时时间
        self.wait_timeout = 2  # 设置默认等待超时时间为2秒
        # 轮询频率
        self.poll_frequency = 0.5  # 设置轮询频率为0.5秒
        # 显式等待对象
        self.wait = WebDriverWait(driver, self.wait_timeout, self.poll_frequency)  # 创建显式等待对象

    # ===================== 核心元素查找方法 =====================
    def find_element(self, locator, timeout=None):
        """
        查找单个元素（显示等待元素出现）

        Args:
            locator: 定位器元组，如 (By.XPATH, "//div[@class='test']")
            timeout: 自定义超时时间（秒），默认使用类中的 wait_timeout

        Returns:
            WebElement: 找到的元素
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待元素出现
            element = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.presence_of_element_located(locator)  # 等待元素出现在DOM中（不一定可见）
            )
            self.logger.info(f"✅ 成功找到元素: {locator}")  # 记录成功日志
            return element  # 返回找到的元素
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 超时未找到元素: {locator}")  # 记录错误日志
            self.take_screenshot(f"element_not_found_{locator[0]}_{locator[1][:50]}")  # 截屏保存
            raise  # 重新抛出异常

    def find_elements(self, locator, timeout=None):
        """
        查找多个元素（显示等待至少一个元素出现）

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            list: 找到的元素列表
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待所有元素出现
            elements = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.presence_of_all_elements_located(locator)  # 等待所有匹配的元素出现在DOM中
            )
            self.logger.info(f"✅ 成功找到{len(elements)}个元素: {locator}")  # 记录成功日志，显示找到的元素数量
            return elements  # 返回找到的元素列表
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 超时未找到元素: {locator}")  # 记录错误日志
            self.take_screenshot(f"elements_not_found_{locator[0]}_{locator[1][:50]}")  # 截屏保存
            raise  # 重新抛出异常

    # ===================== 元素操作核心方法 =====================
    def click_element(self, locator, timeout=3):
        """
        点击元素（等待元素可点击）

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒），默认为3秒
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待元素可点击
            element = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.element_to_be_clickable(locator)  # 等待元素可点击
            )
            # 尝试普通点击
            try:
                element.click()  # 点击元素
                self.logger.info(f"✅ 点击元素: {locator}")  # 记录成功日志
            except Exception:
                # 如果普通点击失败，尝试使用JavaScript点击
                self.logger.warning(f"⚠️ 普通点击失败，尝试使用JavaScript点击元素: {locator}")
                self.driver.execute_script("arguments[0].click();", element)  # 使用JavaScript点击元素
                self.logger.info(f"✅ 使用JavaScript点击元素: {locator}")  # 记录成功日志
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 元素不可点击或未找到: {locator}")  # 记录错误日志
            self.take_screenshot(f"click_failed_{locator[0]}_{locator[1][:50]}")  # 截屏保存
            raise  # 重新抛出异常

    def input_text(self, locator, text, timeout=None, clear_first=True):
        """
        在输入框中输入文本

        Args:
            locator: 输入框定位器元组
            text: 要输入的文本
            timeout: 自定义超时时间（秒）
            clear_first: 是否先清空输入框
        """
        element = self.find_element(locator, timeout)  # 查找元素
        if clear_first:  # 如果clear_first为True
            element.clear()  # 清空输入框
        element.send_keys(text)  # 输入文本
        self.logger.info(f"✅ 在元素{locator}中输入文本: {text}")  # 记录成功日志

    def clear_and_input(self, locator, text, timeout=None):
        """
        清空输入框并输入文本（input_text的别名，保持向后兼容）

        Args:
            locator: 输入框定位器元组
            text: 要输入的文本
            timeout: 自定义超时时间（秒）
        """
        self.input_text(locator, text, timeout, clear_first=True)  # 调用input_text方法，设置clear_first=True

    def get_element_text(self, locator, timeout=None):
        """
        获取元素文本

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            str: 元素文本
        """
        element = self.find_element(locator, timeout)  # 查找元素
        text = element.text  # 获取元素的文本内容
        self.logger.info(f"✅ 获取元素{locator}文本: {text}")  # 记录成功日志
        return text  # 返回文本内容


    # ===================== 元素状态判断方法 =====================
    def is_element_displayed(self, locator, timeout=3):
        """
        判断元素是否显示

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            bool: True表示元素显示，False表示元素不显示
        """
        try:
            element = self.find_element(locator, timeout)  # 查找元素
            return element.is_displayed()  # 返回元素是否显示
        except TimeoutException:  # 如果等待超时
            return False  # 返回False

    def is_element_visible(self, locator, timeout=3):
        """
        判断元素是否可见（显示且非隐藏）

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            bool: True表示元素可见，False表示元素不可见
        """
        try:
            # 创建新的WebDriverWait对象并等待元素可见
            element = WebDriverWait(self.driver, timeout, self.poll_frequency).until(
                EC.visibility_of_element_located(locator)  # 等待元素可见（显示且非隐藏）
            )
            return element is not None  # 如果元素不为None，返回True
        except TimeoutException:  # 如果等待超时
            return False  # 返回False

    def is_element_clickable(self, locator, timeout=3):
        """
        判断元素是否可点击

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            bool: True表示元素可点击，False表示元素不可点击
        """
        try:
            # 创建新的WebDriverWait对象并等待元素可点击
            element = WebDriverWait(self.driver, timeout, self.poll_frequency).until(
                EC.element_to_be_clickable(locator)  # 等待元素可点击
            )
            return element is not None  # 如果元素不为None，返回True
        except TimeoutException:  # 如果等待超时
            return False  # 返回False

    def is_element_present(self, locator, timeout=3):
        """
        判断元素是否存在（不一定可见）

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            bool: True表示元素存在，False表示元素不存在
        """
        try:
            # 创建新的WebDriverWait对象并等待元素存在
            element = WebDriverWait(self.driver, timeout, self.poll_frequency).until(
                EC.presence_of_element_located(locator)  # 等待元素出现在DOM中
            )
            return element is not None  # 如果元素不为None，返回True
        except TimeoutException:  # 如果等待超时
            return False  # 返回False

    # ===================== 等待方法 =====================
    def wait_for_element_visible(self, locator, timeout=None):
        """
        等待元素可见

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            WebElement: 可见的元素
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待元素可见
            element = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.visibility_of_element_located(locator)  # 等待元素可见
            )
            self.logger.info(f"✅ 元素已可见: {locator}")  # 记录成功日志
            return element  # 返回找到的元素
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 等待元素可见超时: {locator}")  # 记录错误日志
            raise  # 重新抛出异常

    def wait_for_element_clickable(self, locator, timeout=None):
        """
        等待元素可点击

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            WebElement: 可点击的元素
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待元素可点击
            element = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.element_to_be_clickable(locator)  # 等待元素可点击
            )
            self.logger.info(f"✅ 元素可点击: {locator}")  # 记录成功日志
            return element  # 返回找到的元素
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 等待元素可点击超时: {locator}")  # 记录错误日志
            raise  # 重新抛出异常

    def wait_for_element_invisible(self, locator, timeout=None):
        """
        等待元素不可见（消失）

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）

        Returns:
            bool: True表示元素已消失
        """
        wait_time = timeout if timeout is not None else self.wait_timeout  # 如果提供了超时时间，使用提供的值，否则使用默认值
        try:
            # 创建新的WebDriverWait对象并等待元素不可见
            is_invisible = WebDriverWait(self.driver, wait_time, self.poll_frequency).until(
                EC.invisibility_of_element_located(locator)  # 等待元素不可见（消失）
            )
            self.logger.info(f"✅ 元素已消失: {locator}")  # 记录成功日志
            return is_invisible  # 返回True
        except TimeoutException:  # 如果等待超时
            self.logger.error(f"❌ 等待元素消失超时: {locator}")  # 记录错误日志
            raise  # 重新抛出异常

    def wait_for_page_load(self, timeout=10):
        """
        等待页面加载完成

        Args:
            timeout: 超时时间（秒）
        """
        try:
            # 创建WebDriverWait对象并等待页面加载完成
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"  # 检查document.readyState是否为"complete"
            )
            self.logger.info("✅ 页面加载完成")  # 记录成功日志
        except TimeoutException:  # 如果等待超时
            self.logger.warning("⚠️ 页面加载超时")  # 记录警告日志

    # ===================== 高级操作和工具方法 =====================
    def click_with_retry(self, locator, retries=3, delay=1, timeout=None):
        """
        带重试机制的点击元素

        Args:
            locator: 定位器元组
            retries: 重试次数
            delay: 重试间隔（秒）
            timeout: 每次查找的超时时间（秒）

        Returns:
            bool: True表示点击成功
        """
        for attempt in range(retries):  # 循环尝试retries次
            try:
                self.click_element(locator, timeout=timeout)  # 尝试点击元素
                self.logger.info(f"✅ 第{attempt+1}次尝试点击成功")  # 记录成功日志
                return True  # 点击成功，返回True
            except Exception as e:  # 如果捕获到异常
                if attempt == retries - 1:  # 如果是最后一次尝试
                    self.logger.error(f"❌ 点击元素失败，已重试{retries}次: {str(e)}")  # 记录错误日志
                    raise  # 重新抛出异常
                self.logger.warning(f"⚠️ 第{attempt+1}次点击失败，{delay}秒后重试: {str(e)}")  # 记录警告日志
                time.sleep(delay)  # 等待delay秒
        return False  # 如果所有尝试都失败，返回False

    def scroll_to_element(self, locator, timeout=None):
        """
        滚动到元素位置

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)  # 使用JavaScript滚动到元素
        self.logger.info(f"✅ 滚动到元素: {locator}")  # 记录成功日志

    def hover_element(self, locator, timeout=None):
        """
        鼠标悬停在元素上

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        action = ActionChains(self.driver)  # 创建动作链对象
        action.move_to_element(element).perform()  # 移动到元素上
        self.logger.info(f"✅ 鼠标悬停在元素上: {locator}")  # 记录成功日志

    def double_click_element(self, locator, timeout=None):
        """
        双击元素

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        action = ActionChains(self.driver)  # 创建动作链对象
        action.double_click(element).perform()  # 双击元素
        self.logger.info(f"✅ 双击元素: {locator}")  # 记录成功日志

    def right_click_element(self, locator, timeout=None):
        """
        右键点击元素

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        action = ActionChains(self.driver)  # 创建动作链对象
        action.context_click(element).perform()  # 右键点击元素
        self.logger.info(f"✅ 右键点击元素: {locator}")  # 记录成功日志

    def press_enter(self, locator, timeout=None):
        """
        在元素上按回车键

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        element.send_keys(Keys.RETURN)  # 发送回车键
        self.logger.info(f"✅ 在元素{locator}上按回车键")  # 记录成功日志

    def press_escape(self, locator, timeout=None):
        """
        在元素上按ESC键

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
        """
        element = self.find_element(locator, timeout)  # 查找元素
        element.send_keys(Keys.ESCAPE)  # 发送ESC键
        self.logger.info(f"✅ 在元素{locator}上按ESC键")  # 记录成功日志

    # ===================== 窗口和框架操作 =====================
    def switch_to_frame(self, locator=None, timeout=None):
        """
        切换到iframe

        Args:
            locator: iframe的定位器元组，如果为None则切换到默认iframe
            timeout: 自定义超时时间（秒）
        """
        if locator:  # 如果提供了定位器
            frame = self.find_element(locator, timeout)  # 查找iframe元素
            self.driver.switch_to.frame(frame)  # 切换到指定的iframe
            self.logger.info(f"✅ 切换到iframe: {locator}")  # 记录成功日志
        else:  # 如果没有提供定位器
            self.driver.switch_to.default_content()  # 切换到默认内容
            self.logger.info("✅ 切换到默认内容")  # 记录成功日志

    def switch_to_window(self, window_index=0):
        """
        切换到指定窗口

        Args:
            window_index: 窗口索引，0表示第一个窗口
        """
        windows = self.driver.window_handles  # 获取所有窗口句柄
        if window_index < len(windows):  # 如果窗口索引在范围内
            self.driver.switch_to.window(windows[window_index])  # 切换到指定窗口
            self.logger.info(f"✅ 切换到窗口{window_index}")  # 记录成功日志
        else:  # 如果窗口索引超出范围
            self.logger.error(f"❌ 窗口索引{window_index}超出范围，可用窗口数: {len(windows)}")  # 记录错误日志
            raise IndexError(f"窗口索引{window_index}超出范围")  # 抛出索引错误异常

    def close_window_and_switch_back(self, window_index=1):
        """
        关闭当前窗口并切换回主窗口

        Args:
            window_index: 要切换回的窗口索引，默认为0（主窗口）
        """
        self.driver.close()  # 关闭当前窗口
        self.switch_to_window(window_index)  # 切换到指定窗口
        self.logger.info(f"✅ 关闭当前窗口并切换回窗口{window_index}")  # 记录成功日志

    # ===================== JavaScript执行 =====================
    def execute_script(self, script, *args):
        """
        执行JavaScript脚本

        Args:
            script: JavaScript代码
            *args: 传递给脚本的参数

        Returns:
            脚本执行结果
        """
        result = self.driver.execute_script(script, *args)  # 执行JavaScript脚本
        # 截短日志，避免过长
        script_preview = script[:100] + "..." if len(script) > 100 else script  # 截取脚本前100个字符
        self.logger.info(f"✅ 执行脚本: {script_preview}")  # 记录成功日志
        return result  # 返回脚本执行结果

    def scroll_to_top(self):
        """滚动到页面顶部"""
        self.execute_script("window.scrollTo(0, 0);")  # 执行JavaScript滚动到页面顶部
        self.logger.info("✅ 滚动到页面顶部")  # 记录成功日志

    def scroll_to_bottom(self):
        """滚动到页面底部"""
        self.execute_script("window.scrollTo(0, document.body.scrollHeight);")  # 执行JavaScript滚动到页面底部
        self.logger.info("✅ 滚动到页面底部")  # 记录成功日志

    def get_page_scroll_position(self):
        """获取页面滚动位置"""
        scroll_x = self.execute_script("return window.pageXOffset || document.documentElement.scrollLeft;")  # 获取水平滚动位置
        scroll_y = self.execute_script("return window.pageYOffset || document.documentElement.scrollTop;")  # 获取垂直滚动位置
        self.logger.info(f"📏 页面滚动位置: x={scroll_x}, y={scroll_y}")  # 记录成功日志
        return scroll_x, scroll_y  # 返回滚动位置

    # ===================== 截图和日志方法 =====================
    def take_screenshot(self, screenshot_name):
        """
        截图保存

        Args:
            screenshot_name: 截图名称（不包含路径和后缀）

        Returns:
            str: 截图文件路径
        """
        screenshots_dir = os.path.join(os.path.dirname(__file__), '../screenshots')  # 拼接截图保存目录路径
        os.makedirs(screenshots_dir, exist_ok=True)  # 创建目录（如果不存在）

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # 获取当前时间戳
        screenshot_path = os.path.join(screenshots_dir, f"{screenshot_name}_{timestamp}.png")  # 拼接截图文件路径

        try:
            self.driver.save_screenshot(screenshot_path)  # 保存截图
            self.logger.info(f"📸 截图已保存: {screenshot_path}")  # 记录成功日志
            return screenshot_path  # 返回截图文件路径
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 截图保存失败: {str(e)}")  # 记录错误日志
            return None  # 返回None

    def save_page_source(self, filename=None):
        """
        保存页面源代码（用于调试）

        Args:
            filename: 文件名，如果为None则使用时间戳

        Returns:
            str: 文件路径
        """
        source_dir = os.path.join(os.path.dirname(__file__), '../page_sources')  # 拼接页面源码保存目录路径
        os.makedirs(source_dir, exist_ok=True)  # 创建目录（如果不存在）

        if filename is None:  # 如果没有提供文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # 获取当前时间戳
            filename = f"page_source_{timestamp}.html"  # 使用时间戳作为文件名

        filepath = os.path.join(source_dir, filename)  # 拼接文件路径
        page_source = self.driver.page_source  # 获取页面源代码

        try:
            with open(filepath, 'w', encoding='utf-8') as f:  # 打开文件（使用utf-8编码）
                f.write(page_source)  # 写入页面源代码
            self.logger.info(f"📝 页面源代码已保存: {filepath}")  # 记录成功日志
            return filepath  # 返回文件路径
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 保存页面源代码失败: {str(e)}")  # 记录错误日志
            return None  # 返回None

    # ===================== 浏览器信息方法 =====================
    def get_current_url(self):
        """
        获取当前URL

        Returns:
            str: 当前URL
        """
        url = self.driver.current_url  # 获取当前URL
        self.logger.info(f"🌐 当前URL: {url}")  # 记录成功日志
        return url  # 返回URL

    def get_page_title(self):
        """
        获取页面标题

        Returns:
            str: 页面标题
        """
        title = self.driver.title  # 获取页面标题
        self.logger.info(f"📄 页面标题: {title}")  # 记录成功日志
        return title  # 返回页面标题

    def refresh_page(self):
        """刷新当前页面"""
        self.driver.refresh()  # 刷新页面
        self.wait_for_page_load()  # 等待页面加载完成
        self.logger.info("🔄 页面已刷新")  # 记录成功日志

    def go_back(self):
        """浏览器后退"""
        self.driver.back()  # 浏览器后退
        self.wait_for_page_load()  # 等待页面加载完成
        self.logger.info("⬅️ 浏览器后退")  # 记录成功日志

    def go_forward(self):
        """浏览器前进"""
        self.driver.forward()  # 浏览器前进
        self.wait_for_page_load()  # 等待页面加载完成
        self.logger.info("➡️ 浏览器前进")  # 记录成功日志

    # ===================== 高级选择器方法 =====================
    def select_dropdown_by_text(self, dropdown_locator, option_text, timeout=None):
        """
        通过文本选择下拉框选项

        Args:
            dropdown_locator: 下拉框定位器
            option_text: 选项文本
            timeout: 自定义超时时间（秒）
        """
        # 点击下拉框展开选项
        self.click_element(dropdown_locator, timeout)  # 点击下拉框
        time.sleep(0.5)  # 等待0.5秒

        # 定位选项并点击
        option_locator = (dropdown_locator[0], f"{dropdown_locator[1]}/following::div[text()='{option_text}']")  # 构造选项定位器
        self.click_element(option_locator, timeout)  # 点击选项
        self.logger.info(f"✅ 在下拉框{dropdown_locator}中选择选项: {option_text}")  # 记录成功日志

    def select_dropdown_by_value(self, dropdown_locator, option_value, timeout=None):
        """
        通过value属性选择下拉框选项

        Args:
            dropdown_locator: 下拉框定位器
            option_value: 选项的value值
            timeout: 自定义超时时间（秒）
        """
        # 点击下拉框展开选项
        self.click_element(dropdown_locator, timeout)  # 点击下拉框
        time.sleep(0.5)  # 等待0.5秒

        # 定位选项并点击
        option_locator = (dropdown_locator[0], f"{dropdown_locator[1]}/following::option[@value='{option_value}']")  # 构造选项定位器
        self.click_element(option_locator, timeout)  # 点击选项
        self.logger.info(f"✅ 在下拉框{dropdown_locator}中选择值: {option_value}")  # 记录成功日志

    # ===================== 断言和验证方法 =====================
    def assert_element_present(self, locator, timeout=None, message=None):
        """
        断言元素存在

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
            message: 自定义错误信息
        """
        if not self.is_element_present(locator, timeout):  # 如果元素不存在
            error_msg = message or f"元素不存在: {locator}"  # 使用自定义错误信息或默认错误信息
            self.logger.error(f"❌ {error_msg}")  # 记录错误日志
            raise AssertionError(error_msg)  # 抛出断言错误
        self.logger.info(f"✅ 断言元素存在成功: {locator}")  # 记录成功日志

    def assert_element_visible(self, locator, timeout=None, message=None):
        """
        断言元素可见

        Args:
            locator: 定位器元组
            timeout: 自定义超时时间（秒）
            message: 自定义错误信息
        """
        if not self.is_element_visible(locator, timeout):  # 如果元素不可见
            error_msg = message or f"元素不可见: {locator}"  # 使用自定义错误信息或默认错误信息
            self.logger.error(f"❌ {error_msg}")  # 记录错误日志
            raise AssertionError(error_msg)  # 抛出断言错误
        self.logger.info(f"✅ 断言元素可见成功: {locator}")  # 记录成功日志

    def assert_text_in_element(self, locator, expected_text, timeout=None, message=None):
        """
        断言元素包含指定文本

        Args:
            locator: 定位器元组
            expected_text: 期望的文本
            timeout: 自定义超时时间（秒）
            message: 自定义错误信息
        """
        actual_text = self.get_element_text(locator, timeout)  # 获取元素文本
        if expected_text not in actual_text:  # 如果期望文本不在实际文本中
            error_msg = message or f"元素文本不包含'{expected_text}'，实际文本: '{actual_text}'"  # 使用自定义错误信息或默认错误信息
            self.logger.error(f"❌ {error_msg}")  # 记录错误日志
            raise AssertionError(error_msg)  # 抛出断言错误
        self.logger.info(f"✅ 断言元素文本包含成功: '{expected_text}'")  # 记录成功日志

    def assert_element_attribute(self, locator, attribute, expected_value, timeout=None, message=None):
        """
        断言元素属性值

        Args:
            locator: 定位器元组
            attribute: 属性名
            expected_value: 期望的属性值
            timeout: 自定义超时时间（秒）
            message: 自定义错误信息
        """
        actual_value = self.get_element_attribute(locator, attribute, timeout)  # 获取元素属性值
        if actual_value != expected_value:  # 如果实际值不等于期望值
            error_msg = message or f"元素属性'{attribute}'值不匹配，期望: '{expected_value}'，实际: '{actual_value}'"  # 使用自定义错误信息或默认错误信息
            self.logger.error(f"❌ {error_msg}")  # 记录错误日志
            raise AssertionError(error_msg)  # 抛出断言错误
        self.logger.info(f"✅ 断言元素属性成功: {attribute}='{expected_value}'")  # 记录成功日志

    # ===================== 清理和工具方法 =====================
    def wait_for_ajax_complete(self, timeout=10):
        """
        等待所有AJAX请求完成

        Args:
            timeout: 超时时间（秒）
        """
        try:
            # 创建WebDriverWait对象并等待jQuery活动数为0
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return jQuery.active == 0")  # 检查jQuery.active是否为0
            )
            self.logger.info("✅ AJAX请求已完成")  # 记录成功日志
        except TimeoutException:  # 如果等待超时
            self.logger.warning("⚠️ AJAX请求可能未完全完成")  # 记录警告日志
        except Exception as e:  # 如果捕获到其他异常
            # jQuery可能未定义，忽略此错误
            self.logger.debug(f"jQuery未定义或AJAX检查失败: {str(e)}")  # 记录调试日志

    def accept_alert(self, timeout=5):
        """
        接受弹窗/警告框

        Args:
            timeout: 等待弹窗出现的超时时间（秒）
        """
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())  # 等待弹窗出现
            alert = self.driver.switch_to.alert  # 切换到弹窗
            alert.accept()  # 接受弹窗
            self.logger.info("✅ 已接受弹窗")  # 记录成功日志
        except TimeoutException:  # 如果等待超时
            self.logger.warning("⚠️ 未找到弹窗")  # 记录警告日志
        except Exception as e:  # 如果捕获到其他异常
            self.logger.error(f"❌ 处理弹窗时出错: {str(e)}")  # 记录错误日志

    def dismiss_alert(self, timeout=5):
        """
        取消/关闭弹窗/警告框

        Args:
            timeout: 等待弹窗出现的超时时间（秒）
        """
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())  # 等待弹窗出现
            alert = self.driver.switch_to.alert  # 切换到弹窗
            alert.dismiss()  # 取消弹窗
            self.logger.info("✅ 已取消弹窗")  # 记录成功日志
        except TimeoutException:  # 如果等待超时
            self.logger.warning("⚠️ 未找到弹窗")  # 记录警告日志
        except Exception as e:  # 如果捕获到其他异常
            self.logger.error(f"❌ 处理弹窗时出错: {str(e)}")  # 记录错误日志

    def get_element_attribute(self, locator, attribute, timeout):
        pass  # 这是一个未实现的方法，需要子类实现或后续添加实现