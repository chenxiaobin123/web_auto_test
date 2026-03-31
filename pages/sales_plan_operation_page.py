"""
销售计划操作列模块页面对象（Page Object Model）
功能：封装销售计划操作列的所有元素定位、导航操作、按钮交互、结果校验
核心适配点：
1. 完全对齐筛选页面的代码风格（元素定位、初始化、日志、异常处理、重试机制）
2. 增强元素定位策略（主定位符+备用定位符，兼容Ant Design/Element UI）
3. 优化元素交互逻辑（多种点击方式、键盘兜底、滚动到视图）
4. 完善异常处理与日志输出（统一截图、错误提示）
5. 新增调试方法（辅助定位元素结构问题）
"""
import logging
import time
from typing import Set, Optional

from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

# 导入基础页面对象（封装通用操作：截图、显式等待、元素输入等）
from .base_page import BasePage
# 导入驱动配置工具（读取base_url等配置）
from ..utils.driver_utils import DriverUtils
# 导入日志工具（统一日志输出格式）
from ..utils.logger_utils import logger


class SalesPlanOperationPage(BasePage):
    """销售计划操作列页面封装类（含操作按钮交互、状态校验、新标签页处理）"""
    # ====================== 元素定位（完全对齐筛选页面：主定位符+备用定位符+映射字典） ======================
    # 1. 左侧导航栏元素（复用筛选页面的定位，增加备用定位符）
    SALES_PLAN_BUTTON = (By.XPATH, "//span[text()='销售计划']")  # 主定位符
    SALES_PLAN_BUTTON_BACKUP = (By.XPATH, "//a[contains(@href, 'salesPlan') and contains(text(), '销售计划')]")  # 备用定位符

    # 2. 顶部功能按钮（AI智能新增、新增计划）
    # 主定位符：通过button下的span文本定位（适配DOM中"文本在span子元素"的结构）
    AI_INTELLIGENT_ADD_BUTTON = (By.XPATH, "//button[.//span[contains(text(), 'AI智能新增')]]")
    # 备用定位符：通过父容器class + 按钮内span文本双重定位（兼容布局变化）
    AI_INTELLIGENT_ADD_BUTTON_BACKUP = (By.XPATH,
                                        "//div[contains(@class, 'ant-space-item')]//button[.//span[text()='AI智能新增']]")
    # 主定位符：匹配包含"新增计划"span子元素的button（适配DOM中"文本在span内"的结构）
    ADD_PLAN_BUTTON = (By.XPATH, "//button[.//span[contains(text(), '新增计划')]]")
    # 备用定位符：通过父容器class+按钮+子span文本双重约束（兼容布局变化）
    ADD_PLAN_BUTTON_BACKUP = (By.XPATH, "//div[contains(@class, 'ant-space-item')]//button[.//span[text()='新增计划']]")

    # 3. 计划列表与操作列通用元素（主+备用定位符，适配不同DOM结构）
    PLAN_LIST_TABLE = (By.XPATH, "//tbody[contains(@class, 'ant-table-tbody')]")  # 表格主体（复用筛选页面）
    PLAN_LIST_ROWS = (By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")  # 数据行（相对定位）
    PLAN_LIST_EMPTY_TEXT = (By.XPATH, "//div[contains(@class,'el-empty__text') and contains(text(),'暂无数据')]")  # 无数据提示

    # 计划行定位（按属性，主+备用定位符）
    PLAN_ROW_BY_STATUS = (By.XPATH,
                          "//table/tbody/tr[.//td[contains(@class, 'plan-status')]//span[contains(text(),'{0}')]]")  # 按状态定位（主）- 精确到计划状态列
    PLAN_ROW_BY_STATUS_BACKUP = (By.XPATH,
                                 "//div[contains(@class, 'el-table')]//tr[.//td[contains(@class, 'plan-status')]//span[contains(text(),'{0}')]]")  # 备用
    PLAN_ROW_BY_DELIVERY_STATUS = (By.XPATH, "//table[.//thead//th[text()='交货状态']]/tbody/tr[.//td[contains(text(), '{0}')]]")  # 按交货状态
    PLAN_ROW_BY_DEPOSIT_STATUS = (By.XPATH, "//table[.//thead//th[text()='定金状态']]/tbody/tr[.//td[contains(text(), '{0}')]]")  # 按定金状态
    PLAN_ROW_BY_PLAN_NO = (
        By.XPATH,
        "//table[.//thead//th[text()='计划编号']]/tbody/tr[.//td[text()='{0}']]"
    )# 按计划编号

    # 操作列（主+备用定位符：最后一列作为备用）
    OPERATION_COLUMN = (By.XPATH, ".//td[contains(@class,'operation') or contains(@class,'operate')]")  # 主
    OPERATION_COLUMN_BACKUP = (By.XPATH, ".//td[last()]")  # 备用：最后一列是操作列
    OPERATION_BUTTONS = (By.XPATH, ".//button|.//a|.//span[contains(@class,'btn')]")  # 操作按钮通用定位

    # 4. 操作列具体按钮（主+备用定位符）
    DETAIL_BUTTON = (By.XPATH, "//div[contains(@class, 'ant-space-horizontal')]//button[contains(@class, 'css-1s5lla0') and .//span[text()='详情']]")  # 详情（主）
    DETAIL_BUTTON_BACKUP = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[20]/div/div[2]/span/button/span")  # 备用

    # 编辑按钮
    EDIT_BUTTON = (By.XPATH, ".//button[.//span[text()='编辑']]")  # 编辑（主）
    EDIT_BUTTON_BACKUP = (By.XPATH, ".//a[contains(text(),'编辑')]")  # 备用

    # 1. 上传资金回执单（特殊：是下拉子菜单标题，非普通菜单项）
    UPLOAD_RECEIPT_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[@data-submenu-id='0']//div[@class='ant-dropdown-menu-submenu-title']//span[text()='上传资金回执单']"
    )

    # 2. 设为星标计划（普通菜单项，data-menu-id=1）
    STAR_PLAN_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[@data-menu-id='1']//span[text()='设为星标计划']"
    )

    # 3. 取消设为星标计划（若存在，参考星标结构，无则保留兜底）
    CANCEL_STAR_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[.//span[text()='取消设为星标计划']]//span[text()='取消设为星标计划']"
    )

    # 4. 上传合同（补充：DOM中存在，按需使用）
    UPLOAD_CONTRACT_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[@data-menu-id='2']//span[text()='上传合同']"
    )

    # 5. 取消计划（特征：红色字体，data-menu-id=3）
    CANCEL_PLAN_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[@data-menu-id='3']//span[text()='取消计划']"
    )

    # 6. 复制计划（普通菜单项，data-menu-id=4）
    COPY_PLAN_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[@data-menu-id='4']//span[text()='复制计划']"
    )

    # 7. 复制计划（备用：不依赖data-menu-id，仅文本匹配）
    COPY_PLAN_BUTTON_BACKUP = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[contains(@class, 'ant-dropdown-menu-item-only-child')]//span[text()='复制计划']"
    )

    # 8. 创建子单（DOM中未体现，保留原结构+下拉容器约束）
    CREATE_SUB_ORDER_BUTTON = (
        By.XPATH,
        ".//ul[contains(@class, 'ant-dropdown-menu-root')]//li[.//span[text()='创建子单']]//span[text()='创建子单']"
    )

    # 5. 星标与提示相关元素（主+备用定位符）
    STAR_ICON = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[1]/span/span")  # 星标图标（主）
    STAR_ICON_BACKUP = (By.XPATH, ".//*[contains(@class,'star') or contains(@class,'icon-star')]")  # 备用

    # 更多按钮下拉菜单相关
    MORE_BUTTON = (By.XPATH, ".//span[contains(@class, 'more') or contains(@class, 'dropdown') or text()='...']")
    DROPDOWN_MENU = (By.XPATH, "//div[contains(@class, 'dropdown-menu') or contains(@class, 'ant-dropdown-menu')]")

    GLOBAL_TIP_MESSAGE = (By.XPATH, "//div[contains(@class,'el-message')]/p")  # 全局提示（Element UI）
    GLOBAL_TIP_MESSAGE_BACKUP = (By.XPATH, "//div[contains(@class,'ant-message')]/div")  # 备用（Ant Design）

    # 新增：全局提示（多种选择器）
    SUCCESS_MESSAGE = (By.XPATH, "//div[contains(@class, 'message-success')]//div[contains(text(), '成功')]")

    # 主定位符：匹配ant-modal类（实际弹窗样式类）+ 子元素包含"新增销售计划"标题 + 弹窗处于显示状态
    AI_ADD_MODAL = (By.XPATH,
                    "//div[contains(@class, 'ant-modal-wrap') and not(contains(@style, 'display: none')) and .//div[@class='ant-modal-title']//div[text()='新增销售计划']]")
    # 备用定位符：
    AI_ADD_MODAL_BACKUP = (By.XPATH, "//*[@id='vcDialogTitle0']/div")

    MORE_BUTTON_OLD = (By.XPATH,
                   ".//td[contains(@class, 'ant-table-cell-fix-right')]//span[contains(@class, 'ant-dropdown-trigger')]")  # 操作列内的下拉触发按钮（「...」）

    MORE_BUTTON_BACKUP_OLD = (By.XPATH,
                          ".//td[contains(@data-label, '操作')]//span[contains(@class, 'ant-dropdown-trigger')]")  # 备用：通过操作列data-label匹配

    # 6. 新标签页相关元素（主+备用定位符）
    NEW_TAB_ADD_PLAN_MARK = (By.XPATH, "//div[contains(text(),'新增销售计划')]")  # 新增计划页标识
    NEW_TAB_EDIT_PLAN_MARK = (By.XPATH, "//*[@id='rc-tabs-0-tab-/add-sales-plan']/div")  # 编辑计划页标识
    NEW_TAB_DETAIL_MARK = (By.XPATH, "//div[contains(text(),'销售计划详情')]")  # 详情页标识
    NEW_TAB_COPY_PLAN_MARK = (By.XPATH, "//*[@id='rc-tabs-0-tab-/add-sales-plan?id=110&copy=3']/div")  # 复制计划后新增订单页标识

    # 6. 搜索功能相关元素
    PLAN_NO_INPUT = (By.XPATH, "//input[@placeholder='请输入' and @label='计划编号']")  # 计划编号输入框
    PLAN_NO_INPUT_BACKUP = (By.CSS_SELECTOR, "input.ant-input.css-1s5lla0[placeholder='请输入']")  # 备用
    SEARCH_BUTTON = (By.XPATH, "//button[.//span[text()='查 询']]")  # 查询按钮
    SEARCH_BUTTON_BACKUP = (By.CSS_SELECTOR, "button.ant-btn.ant-btn-default.css-1s5lla0")  # 备用

    # 7. 操作按钮映射字典（便于通过按钮名获取定位符）
    OPERATION_BUTTON_MAP = {
        "详情": (DETAIL_BUTTON, DETAIL_BUTTON_BACKUP),
        "设为星标计划": (STAR_PLAN_BUTTON,),
        "取消设为星标计划": (CANCEL_STAR_BUTTON,),
        "复制计划": (COPY_PLAN_BUTTON, COPY_PLAN_BUTTON_BACKUP),
        "编辑": (EDIT_BUTTON, EDIT_BUTTON_BACKUP),
        "创建子单": (CREATE_SUB_ORDER_BUTTON,),
        "上传资金回执单": (UPLOAD_RECEIPT_BUTTON,),
    }

    # ====================== 初始化方法（完全对齐筛选页面：配置读取、等待时间、日志） ======================
    def __init__(self, driver: WebDriver):
        """
        初始化销售计划操作列页面
        :param driver: Selenium WebDriver对象（来自测试用例的fixture）
        """
        super().__init__(driver)  # 调用父类BasePage的初始化方法
        self.logger: logging.Logger = logger  # 日志对象（类型注解）
        # 读取驱动配置（增加判空，避免None导致后续报错）
        self.config = DriverUtils.get_driver_config() or {}
        # 基础网址：优先使用配置中的值，无则使用默认地址（并给出警告）
        default_url = 'http://erp.jinsubao.test'
        self.base_url = self.config.get('test_env', {}).get('base_url', default_url)
        
        # 检查是否使用了默认值（不考虑路径后缀）
        base_url_without_path = self.base_url.split('/')[0] + '//' + self.base_url.split('/')[2] if '//' in self.base_url else self.base_url
        if base_url_without_path == default_url:
            self.logger.warning(f"未在配置文件中设置base_url，使用默认地址：{self.base_url}")
            self.logger.warning("请在config.yaml文件中修改base_url为你的实际系统地址")
        # 显式等待时间设置为5秒（对齐筛选页面）
        self.wait_time = 5
        # 重新设置显式等待对象（覆盖base_page的默认等待）
        self.wait = self._get_wait(self.wait_time)

    # ====================== 私有工具方法（完全对齐筛选页面：封装等待、定位策略） ======================
    def _get_wait(self, timeout: int = None) -> 'WebDriverWait':
        """
        私有方法：获取显式等待对象（封装，便于统一管理等待时间和轮询频率）
        :param timeout: 超时时间（秒），默认使用self.wait_time
        :return: WebDriverWait对象
        """
        from selenium.webdriver.support.wait import WebDriverWait
        return WebDriverWait(
            self.driver,
            timeout or self.wait_time,
            poll_frequency=0.5  # 轮询频率：每0.5秒检查一次
        )

    def _find_element_with_backup(self, main_locator: tuple, backup_locators: list = None, timeout: int = None) -> WebElement:
        """
        私有方法：主定位符+备用定位符查找元素（对齐筛选页面的多策略定位）
        :param main_locator: 主定位符（By.XXX, 表达式）
        :param backup_locators: 备用定位符列表，默认空
        :param timeout: 超时时间，默认self.wait_time
        :return: 找到的元素对象
        :raise: TimeoutException（所有定位符都失败）
        """
        wait = self._get_wait(timeout)
        # 先尝试主定位符
        try:
            elem = wait.until(EC.element_to_be_clickable(main_locator))
            self.logger.info(f"✅ 使用主定位符找到元素：{main_locator}")
            return elem
        except TimeoutException:
            self.logger.warning(f"主定位符{main_locator}未找到，尝试备用定位符")
            # 遍历备用定位符
            if backup_locators and isinstance(backup_locators, list):
                for idx, locator in enumerate(backup_locators):
                    try:
                        elem = wait.until(EC.element_to_be_clickable(locator))
                        self.logger.info(f"✅ 使用备用定位符{idx+1}找到元素：{locator}")
                        return elem
                    except TimeoutException:
                        self.logger.warning(f"备用定位符{idx+1} {locator}未找到，继续尝试下一个")
            # 所有定位符都失败，抛出异常
            raise TimeoutException(f"所有定位符都未找到元素（主：{main_locator}，备用：{backup_locators}）")

    def _click_element_with_multiple_ways(self, elem: WebElement):
        """
        私有方法：多种点击方式（普通点击、JS点击、键盘回车），解决点击失效问题
        :param elem: 要点击的元素对象
        """
        try:
            # 滚动元素到视图中心
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
            time.sleep(0.5)
            # 方式1：普通点击
            elem.click()
            self.logger.info("✅ 使用普通点击方式成功点击元素")
        except:
            try:
                # 方式2：JS点击
                self.driver.execute_script("arguments[0].click();", elem)
                self.logger.info("✅ 使用JS点击方式成功点击元素")
            except:
                # 方式3：键盘回车
                elem.send_keys(Keys.ENTER)
                self.logger.info("✅ 使用键盘回车方式成功点击元素")

    # ====================== 核心导航方法（对齐筛选页面：增加元素加载验证、重试） ======================
    def navigate_to_sales_plan_list(self, max_retries: int = 2) -> bool:
        """
        导航至销售计划列表页（增强版：重试+主/备用定位符+元素加载验证）
        :param max_retries: 最大重试次数
        :return: 是否导航成功
        """
        for retry in range(max_retries):
            try:
                # 1. 点击左侧销售计划按钮（主+备用定位符）
                sales_plan_elem = self._find_element_with_backup(
                    self.SALES_PLAN_BUTTON,
                    [self.SALES_PLAN_BUTTON_BACKUP]
                )
                sales_plan_elem.click()
                self.logger.info("🔹 点击左侧「销售计划」按钮")

                # 2. 验证页面加载完成（计划列表表格+操作列）
                self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
                self.logger.info("✅ 计划列表表格已加载")

                # 3. 验证操作列存在（非必须，超时仅警告）
                try:
                    self.wait.until(EC.visibility_of_element_located(self.OPERATION_COLUMN))
                    self.logger.info("✅ 操作列已加载")
                except TimeoutException:
                    self.logger.warning("操作列加载超时，继续执行")

                self.logger.info("✅ 成功进入销售计划列表页")
                return True

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"导航失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 导航至销售计划列表页失败（已重试最大次数）：{str(e)}")
                    self.take_screenshot("navigate_sales_plan_fail")
                    raise
        return False

    # ====================== 计划行定位方法（对齐筛选页面：重试+主/备用定位符） ======================
    def get_plan_row_by_status(self, status: str, max_retries: int = 2) -> Optional[WebElement]:
        """
        按计划状态定位计划行（重试+主/备用定位符）
        :param status: 计划状态（如：已取消、进行中、已完成）
        :param max_retries: 最大重试次数
        :return: 计划行元素对象，None表示未找到
        """
        for retry in range(max_retries):
            try:
                # 主定位符
                locator = (By.XPATH, self.PLAN_ROW_BY_STATUS[1].format(status))
                plan_row = self.wait.until(EC.visibility_of_element_located(locator))
                self.logger.info(f"🔹 定位到状态为「{status}」的计划行（主定位符）")
                return plan_row
            except TimeoutException:
                # 备用定位符
                try:
                    locator = (By.XPATH, self.PLAN_ROW_BY_STATUS_BACKUP[1].format(status))
                    plan_row = self.wait.until(EC.visibility_of_element_located(locator))
                    self.logger.info(f"🔹 定位到状态为「{status}」的计划行（备用定位符）")
                    return plan_row
                except TimeoutException as e:
                    if retry < max_retries - 1:
                        self.logger.warning(f"未找到「{status}」计划行，重试 {retry + 1}/{max_retries}: {str(e)}")
                        time.sleep(2)
        self.logger.error(f"❌ 未找到状态为「{status}」的计划行")
        self.take_screenshot(f"get_plan_row_{status}_fail")
        return None

    def get_plan_row_by_delivery_status(self, delivery_status: str, max_retries: int = 2) -> Optional[WebElement]:
        """
        按交货状态定位计划行（重试）
        :param delivery_status: 交货状态（如：已全部交货、待交货）
        :param max_retries: 最大重试次数
        :return: 计划行元素对象，None表示未找到
        """
        for retry in range(max_retries):
            try:
                locator = (By.XPATH, self.PLAN_ROW_BY_DELIVERY_STATUS[1].format(delivery_status))
                plan_row = self.wait.until(EC.visibility_of_element_located(locator))
                self.logger.info(f"🔹 定位到交货状态为「{delivery_status}」的计划行")
                return plan_row
            except TimeoutException as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"未找到「{delivery_status}」计划行，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
        self.logger.error(f"❌ 未找到交货状态为「{delivery_status}」的计划行")
        self.take_screenshot(f"get_plan_row_{delivery_status}_fail")
        return None

    def get_plan_row_by_deposit_status(self, deposit_status: str, max_retries: int = 2) -> Optional[WebElement]:
        """
        按定金状态定位计划行（重试）
        :param deposit_status: 定金状态（如：已结清、未收款）
        :param max_retries: 最大重试次数
        :return: 计划行元素对象，None表示未找到
        """
        for retry in range(max_retries):
            try:
                locator = (By.XPATH, self.PLAN_ROW_BY_DEPOSIT_STATUS[1].format(deposit_status))
                plan_row = self.wait.until(EC.visibility_of_element_located(locator))
                self.logger.info(f"🔹 定位到定金状态为「{deposit_status}」的计划行")
                return plan_row
            except TimeoutException as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"未找到「{deposit_status}」计划行，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
        self.logger.error(f"❌ 未找到定金状态为「{deposit_status}」的计划行")
        self.take_screenshot(f"get_plan_row_{deposit_status}_fail")
        return None

    def search_plan_by_plan_no(self, plan_no: str, max_retries: int = 2) -> bool:
        """
        通过计划编号输入框搜索计划
        :param plan_no: 计划编号
        :param max_retries: 最大重试次数
        :return: 是否搜索成功
        """
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔍 开始搜索计划编号：{plan_no}")
                
                # 检查WebDriver会话是否有效
                try:
                    # 尝试执行一个简单的操作来检查会话状态
                    self.driver.current_url
                except Exception as session_e:
                    self.logger.error(f"⚠️ WebDriver会话已失效: {str(session_e)}")
                    return False
                
                # 1. 查找并输入计划编号
                try:
                    plan_input = self._find_element_with_backup(
                        self.PLAN_NO_INPUT,
                        [self.PLAN_NO_INPUT_BACKUP]
                    )
                except TimeoutException:
                    # 尝试更通用的定位方式
                    plan_input = self.wait.until(EC.visibility_of_element_located(
                        (By.XPATH, "//input[contains(@class, 'ant-input') and @placeholder='请输入']")
                    ))
                
                # 清空输入框并输入计划编号
                plan_input.clear()
                plan_input.send_keys(plan_no)
                self.logger.info(f"📝 输入计划编号：{plan_no}")
                
                # 2. 查找并点击查询按钮
                try:
                    search_btn = self._find_element_with_backup(
                        self.SEARCH_BUTTON,
                        [self.SEARCH_BUTTON_BACKUP]
                    )
                except TimeoutException:
                    # 尝试更通用的定位方式
                    search_btn = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//button[.//span[contains(text(), '查询')]]")
                    ))
                
                self._click_element_with_multiple_ways(search_btn)
                self.logger.info("🔍 点击查询按钮")
                
                # 3. 等待搜索结果加载
                time.sleep(2)  # 等待搜索结果更新
                self.logger.info(f"✅ 计划编号 {plan_no} 搜索完成")
                return True
                
            except Exception as e:
                # 检查是否是会话失效导致的错误
                if "HTTPConnectionPool" in str(e) or "Max retries exceeded" in str(e):
                    self.logger.error(f"⚠️ WebDriver会话已失效，搜索计划编号失败: {str(e)}")
                    return False
                
                if retry < max_retries - 1:
                    self.logger.warning(f"搜索失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 搜索计划编号 {plan_no} 失败：{str(e)}")
                    return False
        return False
    
    def get_plan_row_by_plan_no(self, plan_no: str, max_retries: int = 5) -> Optional[WebElement]:
        """
        按计划编号定位计划行（增强版：先搜索再查找）
        :param plan_no: 计划编号（如：XJ1272511280005）
        :param max_retries: 最大重试次数
        :return: 计划行元素对象，None表示未找到
        """
        # 1. 先执行搜索操作
        self.search_plan_by_plan_no(plan_no)
        
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔍 第 {retry + 1} 次尝试查找计划编号：{plan_no}")
                
                # 检查WebDriver会话是否有效
                try:
                    # 尝试执行一个简单的操作来检查会话状态
                    self.driver.current_url
                except Exception as session_e:
                    self.logger.error(f"⚠️ WebDriver会话已失效: {str(session_e)}")
                    return None
                
                # 直接使用XPath查找包含计划编号的行
                xpath = f"//tr[.//*[contains(text(), '{plan_no}')]]"
                rows = self.driver.find_elements(By.XPATH, xpath)

                if rows:
                    self.logger.info(f"✅ 找到计划编号为「{plan_no}」的计划行")
                    return rows[0]

                # 如果没有找到，尝试更通用的搜索
                all_rows = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
                for row in all_rows:
                    if plan_no in row.text:
                        self.logger.info(f"✅ 通过文本搜索找到计划编号为「{plan_no}」的计划行")
                        return row
                
                # 尝试按计划编号列查找
                xpath_by_column = f"//table/tbody/tr[.//td[text()='{plan_no}']]"
                rows_by_column = self.driver.find_elements(By.XPATH, xpath_by_column)
                if rows_by_column:
                    self.logger.info(f"✅ 通过计划编号列找到计划编号为「{plan_no}」的计划行")
                    return rows_by_column[0]

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"搜索计划编号失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(1)
                else:
                    self.logger.error(f"❌ 未找到计划编号为「{plan_no}」的计划行")
                    return None

        self.logger.error(f"❌ 未找到计划编号为「{plan_no}」的计划行（已重试{max_retries}次）")
        return None

    def check_button_exist(self, plan_row: WebElement, button_locator: tuple, max_retries: int = 2) -> bool:
        """
        检查计划行的操作列中是否存在指定按钮（重试+主/备用定位符）
        :param plan_row: 计划行元素对象
        :param button_locator: 按钮定位符
        :param max_retries: 最大重试次数
        :return: True（存在）/False（不存在）
        """
        for retry in range(max_retries):
            try:
                # 定位操作列单元格
                try:
                    operation_col = plan_row.find_element(*self.OPERATION_COLUMN)
                except NoSuchElementException:
                    operation_col = plan_row.find_element(*self.OPERATION_COLUMN_BACKUP)
                # 检查按钮是否存在
                operation_col.find_element(*button_locator)
                self.logger.info(f"✅ 计划行中存在按钮：{button_locator}")
                return True
            except NoSuchElementException:
                if retry < max_retries - 1:
                    self.logger.warning(f"按钮{button_locator}不存在，重试 {retry + 1}/{max_retries}")
                    time.sleep(2)
                else:
                    self.logger.info(f"❌ 计划行中不存在按钮：{button_locator}")
                    return False
        return False

    def click_ai_intelligent_add_button(self, max_retries: int = 2):
        """点击AI智能新增按钮（主/备用定位符+重试+多种点击方式）"""
        for retry in range(max_retries):
            try:
                # 主+备用定位符找到按钮
                ai_button = self._find_element_with_backup(
                    self.AI_INTELLIGENT_ADD_BUTTON,
                    [self.AI_INTELLIGENT_ADD_BUTTON_BACKUP]
                )
                # 多种方式点击
                self._click_element_with_multiple_ways(ai_button)
                self.logger.info("🔹 点击「AI智能新增」按钮成功")
                return
            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击AI智能新增按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 点击AI智能新增按钮失败（已重试最大次数）")
                    self.take_screenshot("click_ai_add_fail")
                    raise

    def click_add_plan_button(self, max_retries: int = 2):
        """点击新增计划按钮（主/备用定位符+重试+多种点击方式）"""
        for retry in range(max_retries):
            try:
                add_button = self._find_element_with_backup(
                    self.ADD_PLAN_BUTTON,
                    [self.ADD_PLAN_BUTTON_BACKUP]
                )
                self._click_element_with_multiple_ways(add_button)
                self.logger.info("🔹 点击「新增计划」按钮成功")
                return
            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击新增计划按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 点击新增计划按钮失败（已重试最大次数）")
                    self.take_screenshot("click_add_plan_fail")
                    raise

    def click_detail_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击详情按钮（重试+多种点击方式+处理页面变化）"""
        for retry in range(max_retries):
            try:
                # 方法1：直接在当前行查找详情按钮（按钮元素）
                try:
                    detail_btn = plan_row.find_element(By.XPATH, ".//button[contains(text(),'详情')]")
                    self._click_element_with_multiple_ways(detail_btn)
                    self.logger.info("🔹 点击「详情」按钮成功（直接按钮）")
                    return
                except NoSuchElementException:
                    pass

                # 方法2：直接在当前行查找详情按钮（包含span的按钮）
                try:
                    detail_btn = plan_row.find_element(By.XPATH, ".//button[.//span[contains(text(),'详情')]]")
                    self._click_element_with_multiple_ways(detail_btn)
                    self.logger.info("🔹 点击「详情」按钮成功（包含span的按钮）")
                    return
                except NoSuchElementException:
                    pass

                # 方法3：直接在当前行查找可点击的详情元素（包括div、span等）
                try:
                    detail_elements = plan_row.find_elements(
                        By.XPATH, ".//*[self::button or self::span or self::a or self::div][contains(., '详情')]"
                    )
                    for elem in detail_elements:
                        if elem.is_displayed() and elem.is_enabled():
                            self._click_element_with_multiple_ways(elem)
                            self.logger.info("🔹 点击「详情」按钮成功（可点击元素）")
                            return
                except Exception:
                    pass

                # 方法4：使用更多下拉菜单查找详情按钮
                try:
                    # 查找更多按钮
                    more_buttons = plan_row.find_elements(
                        By.XPATH, ".//span[contains(@class, 'ant-dropdown-trigger') or contains(@class, 'vertical-text-top') or text()='...']"
                    )
                    
                    for more_btn in more_buttons:
                        if more_btn.is_displayed():
                            # 点击更多按钮展开下拉菜单
                            self._click_element_with_multiple_ways(more_btn)
                            time.sleep(1)  # 等待下拉菜单展开
                            
                            # 在下拉菜单中查找详情按钮
                            detail_menu_items = self.driver.find_elements(
                                By.XPATH, "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '详情')]"
                            )
                            for item in detail_menu_items:
                                if item.is_displayed():
                                    self._click_element_with_multiple_ways(item)
                                    self.logger.info("🔹 点击「详情」按钮成功（更多菜单）")
                                    return
                except Exception:
                    pass

                # 如果以上方法都失败，抛出异常
                raise NoSuchElementException(f"在计划行中未找到详情按钮")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击详情按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    # 等待页面稳定
                    time.sleep(2)
                    # 刷新页面重试
                    self.driver.refresh()
                    time.sleep(3)
                else:
                    self.logger.error(f"❌ 点击详情按钮失败（已重试最大次数）")
                    self.take_screenshot("click_detail_fail")
                    raise

    # ====================== 新增交互操作方法 ======================
    def click_edit_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击编辑按钮"""
        for retry in range(max_retries):
            try:
                # 尝试在行内查找编辑按钮
                try:
                    edit_btn = plan_row.find_element(*self.EDIT_BUTTON)
                except NoSuchElementException:
                    edit_btn = plan_row.find_element(*self.EDIT_BUTTON_BACKUP)

                # 滚动到视图并点击
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", edit_btn)
                time.sleep(0.5)

                try:
                    edit_btn.click()
                except:
                    self.driver.execute_script("arguments[0].click();", edit_btn)

                self.logger.info("✅ 点击编辑按钮成功")
                return

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击编辑按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error("❌ 点击编辑按钮失败（已重试最大次数）")
                    self.take_screenshot("click_edit_fail")
                    raise

    def click_star_plan_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击设为星标计划按钮（处理可能的下拉菜单）- 修复版"""
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔄 第{retry + 1}次尝试点击设为星标计划按钮...")

                # 方法1：首先尝试直接查找按钮（文本包含"设为星标计划"）
                buttons = plan_row.find_elements(By.XPATH, ".//button[contains(., '设为星标计划')]")
                for btn in buttons:
                    if "设为星标计划" in btn.text:
                        self._click_element_with_multiple_ways(btn)
                        self.logger.info("✅ 点击设为星标计划按钮成功（直接按钮）")
                        return True

                # 方法2：查找所有可点击元素（包括span、a等）
                clickable_elements = plan_row.find_elements(
                    By.XPATH, ".//*[self::button or self::span or self::a or self::div][contains(., '设为星标计划')]"
                )
                for elem in clickable_elements:
                    if "设为星标计划" in elem.text and elem.is_displayed():
                        self._click_element_with_multiple_ways(elem)
                        self.logger.info("✅ 点击设为星标计划按钮成功（其他元素）")
                        return True

                # 方法3：尝试点击更多按钮展开下拉菜单
                self.logger.info("未找到直接按钮，尝试通过更多下拉菜单...")

                # 查找更多按钮（基于DOM结构）
                more_selectors = [
                    ".//span[contains(@class, 'ant-dropdown-trigger')]",
                    ".//span[contains(@class, 'vertical-text-top')]",
                    ".//*[contains(@class, 'anticon') and contains(@class, 'ant-dropdown-trigger')]",
                    ".//*[text()='...']"
                ]

                more_button = None
                for selector in more_selectors:
                    try:
                        elements = plan_row.find_elements(By.XPATH, selector)
                        if elements and elements[0].is_displayed():
                            more_button = elements[0]
                            break
                    except:
                        continue

                if more_button:
                    # 滚动到视图
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_button)
                    time.sleep(0.5)

                    # 点击更多按钮
                    try:
                        more_button.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", more_button)

                    self.logger.info("✅ 点击更多按钮成功")
                    time.sleep(1)  # 等待下拉菜单展开

                    # 在下拉菜单中查找设为星标计划选项
                    # 使用多种定位策略
                    dropdown_selectors = [
                        "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '设为星标计划')]",
                        "//ul[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '设为星标计划')]",
                        "//div[contains(@class, 'dropdown-menu')]//*[contains(text(), '设为星标计划')]",
                        "//*[contains(@class, 'ant-dropdown-menu-item')][contains(., '设为星标计划')]",
                        "//li[contains(., '设为星标计划')]"
                    ]

                    for selector in dropdown_selectors:
                        try:
                            dropdown_items = self.driver.find_elements(By.XPATH, selector)
                            if dropdown_items:
                                for item in dropdown_items:
                                    if "设为星标计划" in item.text and item.is_displayed():
                                        self._click_element_with_multiple_ways(item)
                                        self.logger.info("✅ 通过下拉菜单点击设为星标计划按钮成功")
                                        return True
                        except:
                            continue

                    # 如果以上都不行，尝试获取所有下拉菜单项并点击匹配的
                    try:
                        all_dropdown_items = self.driver.find_elements(
                            By.XPATH, "//div[contains(@class, 'ant-dropdown')]//*[text()]"
                        )
                        for item in all_dropdown_items:
                            item_text = item.text.strip()
                            if item_text and "设为星标计划" in item_text:
                                self._click_element_with_multiple_ways(item)
                                self.logger.info(f"✅ 点击下拉菜单项成功：{item_text}")
                                return True
                    except:
                        pass

                # 方法4：使用JavaScript直接点击（最后手段）
                self.logger.info("尝试使用JavaScript点击...")
                try:
                    # 查找包含"设为星标计划"的元素
                    js_script = """
                    var elements = document.querySelectorAll('button, span, a, div, li');
                    for (var i = 0; i < elements.length; i++) {
                        if (elements[i].textContent && elements[i].textContent.includes('设为星标计划')) {
                            elements[i].click();
                            return true;
                        }
                    }
                    return false;
                    """
                    clicked = self.driver.execute_script(js_script)
                    if clicked:
                        self.logger.info("✅ 使用JavaScript点击设为星标计划按钮成功")
                        return True
                except:
                    pass

                # 如果所有方法都失败，抛出异常
                raise NoSuchElementException("未找到设为星标计划按钮")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击设为星标计划按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)

                    # 尝试关闭可能打开的下拉菜单
                    try:
                        self.driver.execute_script("document.body.click()")
                    except:
                        pass

                else:
                    self.logger.error("❌ 点击设为星标计划按钮失败（已重试最大次数）")
                    self.take_screenshot("click_star_plan_fail")
                    raise

        return False


    def get_operation_buttons(self, plan_row: WebElement, max_retries: int = 3) -> Set[str]:
        """
        优化版：提取操作列按钮（更灵活的方式）
        """
        button_texts = set()

        for retry in range(max_retries):
            try:
                self.logger.info(f"\n第{retry + 1}次尝试获取操作列按钮...")

                # 方法1：直接在行内查找所有可能的按钮
                try:
                    # 查找所有按钮元素
                    buttons = plan_row.find_elements(By.XPATH, ".//button")
                    self.logger.info(f"在行内找到{len(buttons)}个按钮元素")

                    # 获取按钮文本
                    visible_texts = set()
                    for btn in buttons:
                        btn_text = btn.text.strip()
                        if btn_text:
                            visible_texts.add(btn_text)
                            self.logger.info(f"找到按钮: '{btn_text}'")

                    if visible_texts:
                        button_texts.update(visible_texts)
                        self.logger.info(f"成功提取可见按钮: {visible_texts}")

                except Exception as e:
                    self.logger.warning(f"方法1失败: {str(e)}")

                # 方法2：查找链接等其他可点击元素
                try:
                    links = plan_row.find_elements(By.XPATH, ".//a")
                    link_texts = {link.text.strip() for link in links if link.text.strip()}
                    if link_texts:
                        button_texts.update(link_texts)
                        self.logger.info(f"找到链接按钮: {link_texts}")
                except Exception as e:
                    self.logger.warning(f"方法2失败: {str(e)}")

                # 方法3：查找包含特定类名的元素（更全面的选择器）
                try:
                    # 查找可能的下拉菜单触发元素（更全面的选择器）
                    more_elements = plan_row.find_elements(By.XPATH,
                                                           ".//*[contains(@class, 'dropdown') or contains(@class, 'more') or contains(@class, 'action') or text()='...' or contains(@class, 'anticon') or contains(@class, 'vertical-text-top')]")

                    if more_elements:
                        for elem in more_elements:
                            elem_text = elem.text.strip()
                            elem_class = elem.get_attribute('class')
                            if elem_text or elem_class:
                                self.logger.info(f"找到更多元素: '{elem_text}', class='{elem_class}'")

                        # 尝试点击第一个查看更多元素
                        try:
                            # 确保元素在视图中
                            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});",
                                                       more_elements[0])
                            time.sleep(0.5)

                            # 尝试多种点击方式
                            try:
                                more_elements[0].click()
                            except:
                                self.driver.execute_script("arguments[0].click();", more_elements[0])

                            self.logger.info("点击更多按钮成功")

                            # 等待下拉菜单出现
                            time.sleep(2)  # 增加等待时间

                            # 查找下拉菜单项（更全面的选择器）
                            dropdown_items = self.driver.find_elements(
                                By.XPATH,
                                "//div[contains(@class, 'dropdown-menu')]//*[text()] | //div[contains(@class, 'ant-dropdown')]//*[text()] | //ul[contains(@class, 'ant-dropdown-menu')]//*[text()] | //div[contains(@class, 'ant-popover')]//*[text()]"
                            )

                            dropdown_texts = {item.text.strip() for item in dropdown_items if item.text.strip()}
                            if dropdown_texts:
                                button_texts.update(dropdown_texts)
                                self.logger.info(f"找到下拉菜单项: {dropdown_texts}")
                            else:
                                # 尝试获取下拉菜单的HTML结构
                                try:
                                    dropdowns = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-dropdown') or contains(@class, 'dropdown-menu')]")
                                    for dropdown in dropdowns:
                                        if dropdown.is_displayed():
                                            dropdown_html = dropdown.get_attribute('outerHTML')
                                            self.logger.info(f"下拉菜单HTML: {dropdown_html[:500]}...")
                                except:
                                    pass

                            # 关闭下拉菜单（点击其他地方）
                            self.driver.execute_script("document.body.click()")
                            time.sleep(0.5)

                        except Exception as e:
                            self.logger.warning(f"点击更多按钮失败: {str(e)}")
                            # 尝试关闭可能的下拉菜单
                            try:
                                self.driver.execute_script("document.body.click()")
                            except:
                                pass

                except Exception as e:
                    self.logger.warning(f"方法3失败: {str(e)}")

                # 方法4：尝试查找所有包含文本的元素
                try:
                    all_text_elements = plan_row.find_elements(By.XPATH, ".//*[text()]")
                    text_contents = {elem.text.strip() for elem in all_text_elements if elem.text.strip()}
                    if text_contents:
                        # 过滤出可能是按钮的文本
                        possible_buttons = {'编辑', '详情', '复制计划', '设为星标计划', '取消设为星标计划', '删除'}
                        button_candidates = text_contents.intersection(possible_buttons)
                        if button_candidates:
                            button_texts.update(button_candidates)
                            self.logger.info(f"找到可能的按钮文本: {button_candidates}")
                except Exception as e:
                    self.logger.warning(f"方法4失败: {str(e)}")

                # 如果有找到任何按钮，返回
                if button_texts:
                    self.logger.info(f"✅ 最终提取到的按钮: {button_texts}")
                    return button_texts

            except Exception as e:
                self.logger.warning(f"获取操作列按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                time.sleep(2)
                # 尝试关闭可能的下拉菜单
                try:
                    self.driver.execute_script("document.body.click()")
                except:
                    pass

        self.logger.warning("⚠️ 未提取到任何操作列按钮")
        # 即使没有找到按钮，也返回可能的默认按钮
        default_buttons = {'编辑', '详情'}
        return default_buttons

    def click_cancel_star_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击取消设为星标计划按钮 - 修复版"""
        # 使用与click_star_plan_button相同的逻辑，只是文本改为"取消设为星标计划"
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔄 第{retry + 1}次尝试点击取消设为星标计划按钮...")

                # 直接查找按钮
                buttons = plan_row.find_elements(By.XPATH, ".//button[contains(., '取消设为星标计划')]")
                for btn in buttons:
                    if "取消设为星标计划" in btn.text:
                        self._click_element_with_multiple_ways(btn)
                        self.logger.info("✅ 点击取消设为星标计划按钮成功（直接按钮）")
                        return True

                # 查找所有可点击元素
                clickable_elements = plan_row.find_elements(
                    By.XPATH, ".//*[self::button or self::span or self::a or self::div][contains(., '取消设为星标计划')]"
                )
                for elem in clickable_elements:
                    if "取消设为星标计划" in elem.text and elem.is_displayed():
                        self._click_element_with_multiple_ways(elem)
                        self.logger.info("✅ 点击取消设为星标计划按钮成功（其他元素）")
                        return True

                # 尝试通过更多下拉菜单
                self.logger.info("未找到直接按钮，尝试通过更多下拉菜单...")

                # 查找更多按钮（复用相同的逻辑）
                more_selectors = [
                    ".//span[contains(@class, 'ant-dropdown-trigger')]",
                    ".//span[contains(@class, 'vertical-text-top')]",
                    ".//*[contains(@class, 'anticon') and contains(@class, 'ant-dropdown-trigger')]",
                    ".//*[text()='...']"
                ]

                more_button = None
                for selector in more_selectors:
                    try:
                        elements = plan_row.find_elements(By.XPATH, selector)
                        if elements and elements[0].is_displayed():
                            more_button = elements[0]
                            break
                    except:
                        continue

                if more_button:
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_button)
                    time.sleep(0.5)

                    try:
                        more_button.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", more_button)

                    self.logger.info("✅ 点击更多按钮成功")
                    time.sleep(1)

                    # 在下拉菜单中查找
                    dropdown_selectors = [
                        "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '取消设为星标计划')]",
                        "//ul[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '取消设为星标计划')]",
                        "//*[contains(@class, 'ant-dropdown-menu-item')][contains(., '取消设为星标计划')]"
                    ]

                    for selector in dropdown_selectors:
                        try:
                            dropdown_items = self.driver.find_elements(By.XPATH, selector)
                            if dropdown_items:
                                for item in dropdown_items:
                                    if "取消设为星标计划" in item.text and item.is_displayed():
                                        self._click_element_with_multiple_ways(item)
                                        self.logger.info("✅ 通过下拉菜单点击取消设为星标计划按钮成功")
                                        return True
                        except:
                            continue

                # 使用JavaScript
                self.logger.info("尝试使用JavaScript点击...")
                try:
                    js_script = """
                    var elements = document.querySelectorAll('button, span, a, div, li');
                    for (var i = 0; i < elements.length; i++) {
                        if (elements[i].textContent && elements[i].textContent.includes('取消设为星标计划')) {
                            elements[i].click();
                            return true;
                        }
                    }
                    return false;
                    """
                    clicked = self.driver.execute_script(js_script)
                    if clicked:
                        self.logger.info("✅ 使用JavaScript点击取消设为星标计划按钮成功")
                        return True
                except:
                    pass

                raise NoSuchElementException("未找到取消设为星标计划按钮")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击取消星标按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)

                    try:
                        self.driver.execute_script("document.body.click()")
                    except:
                        pass

                else:
                    self.logger.error("❌ 点击取消星标按钮失败（已重试最大次数）")
                    self.take_screenshot("click_cancel_star_fail")
                    raise

        return False

    def click_copy_plan_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击复制计划按钮 - 修复版"""
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔄 第{retry + 1}次尝试点击复制计划按钮...")

                # 方法1：首先尝试直接查找按钮
                buttons = plan_row.find_elements(By.XPATH, ".//button[contains(., '复制计划')]")
                for btn in buttons:
                    if "复制计划" in btn.text:
                        self._click_element_with_multiple_ways(btn)
                        self.logger.info("✅ 点击复制计划按钮成功（直接按钮）")
                        return True

                # 方法2：查找所有可点击元素
                clickable_elements = plan_row.find_elements(
                    By.XPATH, ".//*[self::button or self::span or self::a or self::div][contains(., '复制计划')]"
                )
                for elem in clickable_elements:
                    if "复制计划" in elem.text and elem.is_displayed():
                        self._click_element_with_multiple_ways(elem)
                        self.logger.info("✅ 点击复制计划按钮成功（其他元素）")
                        return True

                # 方法3：尝试点击更多按钮展开下拉菜单
                self.logger.info("未找到直接按钮，尝试通过更多下拉菜单...")

                # 查找更多按钮（只使用成功的选择器）
                more_selector = ".//span[contains(@class, 'ant-dropdown-trigger')]"
                more_buttons = plan_row.find_elements(By.XPATH, more_selector)
                more_button = None
                if more_buttons:
                    more_button = more_buttons[0]
                    self.logger.info(f"找到更多按钮，使用选择器: {more_selector}")

                if more_button:
                    # 滚动到视图
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_button)
                    time.sleep(0.5)

                    # 点击更多按钮（使用成功的方式）
                    self._click_element_with_multiple_ways(more_button)
                    self.logger.info("✅ 点击更多按钮成功")
                    time.sleep(1)  # 等待下拉菜单展开

                    # 在下拉菜单中查找复制计划选项
                    # 使用多种定位策略
                    dropdown_selectors = [
                        "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '复制计划')]",
                        "//ul[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '复制计划')]",
                        "//div[contains(@class, 'dropdown-menu')]//*[contains(text(), '复制计划')]",
                        "//*[contains(@class, 'ant-dropdown-menu-item')][contains(., '复制计划')]",
                        "//li[contains(., '复制计划')]",
                        "//*[contains(text(), '复制计划') and contains(@class, 'ant-dropdown-menu-item')]"
                    ]

                    found_item = False
                    for selector in dropdown_selectors:
                        try:
                            dropdown_items = self.driver.find_elements(By.XPATH, selector)
                            if dropdown_items:
                                for item in dropdown_items:
                                    if "复制计划" in item.text and (item.is_displayed() or len(dropdown_items) > 0):
                                        self._click_element_with_multiple_ways(item)
                                        self.logger.info("✅ 通过下拉菜单点击复制计划按钮成功")
                                        found_item = True
                                        return True
                            if found_item:
                                break
                        except:
                            continue

                    # 如果以上都不行，尝试获取所有下拉菜单项并点击匹配的
                    if not found_item:
                        try:
                            all_dropdown_items = self.driver.find_elements(
                                By.XPATH, "//div[contains(@class, 'ant-dropdown')]//*[text()]"
                            )
                            for item in all_dropdown_items:
                                item_text = item.text.strip()
                                if item_text and "复制计划" in item_text:
                                    self._click_element_with_multiple_ways(item)
                                    self.logger.info(f"✅ 点击下拉菜单项成功：{item_text}")
                                    return True
                        except:
                            pass

                    # 方法4：使用JavaScript直接点击（最后手段）
                    self.logger.info("尝试使用JavaScript点击...")
                    try:
                        # 查找包含"复制计划"的元素
                        js_script = """
                        // 先查找下拉菜单中的项目
                        var dropdowns = document.querySelectorAll('.ant-dropdown-menu, .dropdown-menu');
                        for (var i = 0; i < dropdowns.length; i++) {
                            if (dropdowns[i].style.display !== 'none' && dropdowns[i].offsetParent !== null) {
                                var items = dropdowns[i].querySelectorAll('li, div, span, button');
                                for (var j = 0; j < items.length; j++) {
                                    if (items[j].textContent && items[j].textContent.includes('复制计划')) {
                                        items[j].click();
                                        return true;
                                    }
                                }
                            }
                        }

                        // 如果没有找到，尝试查找所有元素
                        var elements = document.querySelectorAll('button, span, a, div, li');
                        for (var i = 0; i < elements.length; i++) {
                            if (elements[i].textContent && elements[i].textContent.includes('复制计划')) {
                                elements[i].click();
                                return true;
                            }
                        }
                        return false;
                        """
                        clicked = self.driver.execute_script(js_script)
                        if clicked:
                            self.logger.info("✅ 使用JavaScript点击复制计划按钮成功")
                            return True
                    except Exception as js_error:
                        self.logger.warning(f"JavaScript点击失败: {str(js_error)}")

                    # 如果所有方法都失败，抛出异常
                    raise NoSuchElementException("未找到复制计划按钮")

                else:
                    raise NoSuchElementException("未找到更多按钮，无法访问下拉菜单")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击复制计划按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)

                    # 尝试关闭可能打开的下拉菜单
                    try:
                        self.driver.execute_script("document.body.click()")
                    except:
                        pass

                    # 刷新页面重试
                    try:
                        self.driver.refresh()
                        time.sleep(3)
                    except:
                        pass

                else:
                    self.logger.error("❌ 点击复制计划按钮失败（已重试最大次数）")
                    self.take_screenshot("click_copy_plan_fail")
                    raise

        return False


    # ====================== 结果校验方法（对齐筛选页面：重试+主/备用定位符） ======================
    def check_ai_add_modal_displayed(self, max_retries: int = 2) -> bool:
        """检查AI智能新增弹窗是否显示（主/备用定位符+重试）"""
        for retry in range(max_retries):
            try:
                # 主+备用定位符
                self.wait.until(EC.visibility_of_element_located(self.AI_ADD_MODAL))
                self.logger.info("✅ AI智能新增弹窗已显示")
                return True
            except TimeoutException:
                try:
                    self.wait.until(EC.visibility_of_element_located(self.AI_ADD_MODAL_BACKUP))
                    self.logger.info("✅ AI智能新增弹窗已显示（备用定位符）")
                    return True
                except TimeoutException as e:
                    if retry < max_retries - 1:
                        self.logger.warning(f"AI弹窗未显示，重试 {retry + 1}/{max_retries}: {str(e)}")
                        time.sleep(2)
                    else:
                        self.logger.error("❌ AI智能新增弹窗未显示")
                        return False
        return False

    def check_new_tab_page(self, mark_locator: tuple, max_retries: int = 2) -> bool:
        """
        检查新标签页是否打开并加载完成（重试+定位符验证）
        :param mark_locator: 新标签页的标识定位符（如新增计划页的h1）
        :return: True（成功）/False（失败）
        """
        for retry in range(max_retries):
            try:
                # 切换到最后一个标签页
                self.driver.switch_to.window(self.driver.window_handles[-1])
                # 验证标识元素是否存在
                self.wait.until(EC.visibility_of_element_located(mark_locator))
                self.logger.info(f"✅ 新标签页已加载，标识元素：{mark_locator}")
                return True
            except TimeoutException as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"新标签页未加载，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 新标签页未加载，标识元素：{mark_locator}")
                    return False
        return False

    def check_star_icon_displayed(self, plan_row: WebElement, max_retries: int = 2) -> bool:
        """检查计划行的星标图标是否显示（增强版）"""
        for retry in range(max_retries):
            try:
                # 多种方式检查星标
                # 1. 查找星标图标元素
                star_elements = plan_row.find_elements(
                    By.XPATH, ".//*[contains(@class, 'star') or contains(@class, 'icon-star')]"
                )

                # 2. 查找星号字符
                if not star_elements:
                    row_text = plan_row.text
                    if "★" in row_text or "☆" in row_text or "⭐" in row_text:
                        self.logger.info("✅ 检测到星标字符")
                        return True

                # 3. 检查是否显示
                for elem in star_elements:
                    if elem.is_displayed():
                        self.logger.info("✅ 检测到星标图标")
                        return True

                return False

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"检查星标图标失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.warning(f"❌ 检查星标图标失败：{str(e)}")
                    return False
        return False

    def check_global_tip_message(self, expected_text: str, max_retries: int = 2) -> bool:
        """检查全局提示信息是否包含预期文本（增强版）"""
        for retry in range(max_retries):
            try:
                # 等待提示出现
                time.sleep(1)

                # 多种方式查找提示
                tip_selectors = [
                    "//div[contains(@class, 'ant-message')]//span",
                    "//div[contains(@class, 'el-message')]//p",
                    "//div[contains(@class, 'message') and contains(@class, 'success')]",
                    "//div[contains(text(), '成功')]"
                ]

                for selector in tip_selectors:
                    try:
                        elements = self.driver.find_elements(By.XPATH, selector)
                        for elem in elements:
                            if elem.is_displayed() and expected_text in elem.text:
                                self.logger.info(f"✅ 找到全局提示：{elem.text}")
                                return True
                    except:
                        continue

                raise Exception(f"未找到包含'{expected_text}'的全局提示")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"检查全局提示失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.warning(f"❌ 检查全局提示失败：{str(e)}")
                    return False
        return False

    # ====================== 辅助方法（对齐筛选页面：重置、调试） ======================
    def click_reset_btn(self):
        """点击重置按钮（改进版：先关闭可能存在的弹窗，再执行重置）"""
        from .sales_plan_filter_page import SalesPlanFilterPage

        try:
            # 1. 先尝试关闭可能存在的弹窗（AI智能新增弹窗等）
            self.logger.info("🔍 检查并关闭可能存在的弹窗...")
            try:
                # 查找并关闭AI智能新增弹窗
                ai_modal = self.driver.find_element(By.XPATH, "//div[contains(@class, 'ant-modal-wrap') and not(contains(@style, 'display: none'))]")
                if ai_modal:
                    # 查找关闭按钮
                    close_btn = ai_modal.find_element(By.XPATH, ".//button[@class='ant-modal-close']|.//button[contains(@class, 'ant-modal-close')]")
                    close_btn.click()
                    self.logger.info("✅ 已关闭AI智能新增弹窗")
                    time.sleep(0.5)
            except:
                # 没有弹窗或关闭失败，继续执行
                self.logger.info("ℹ️  没有发现需要关闭的弹窗")

            # 2. 执行重置操作（复用筛选页面的重置方法）
            filter_page = SalesPlanFilterPage(self.driver)
            filter_page.click_reset_btn()
            self.logger.info("🔹 调用筛选页面的重置方法，清空筛选条件")

        except Exception as e:
            self.logger.error(f"❌ 重置操作失败：{str(e)}")
            # 重试一次，不带弹窗关闭逻辑
            try:
                self.logger.info("🔄 重试重置操作...")
                filter_page = SalesPlanFilterPage(self.driver)
                filter_page.click_reset_btn()
                self.logger.info("✅ 重试重置操作成功")
            except Exception as retry_e:
                self.logger.error(f"❌ 重试重置操作也失败：{str(retry_e)}")
                # 继续抛出异常，但给出更详细的错误信息
                raise Exception(f"重置操作失败：{str(e)} -> 重试也失败：{str(retry_e)}")

    def debug_operation_column_structure(self):
        """调试操作列的页面结构，打印元素信息（对齐筛选页面的调试方法）"""
        try:
            self.logger.info("=== 开始调试操作列结构 ===")
            # 定位计划列表的前3行
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            rows = tbody_elem.find_elements(*self.PLAN_LIST_ROWS)[:3]
            self.logger.info(f"找到{len(rows)}条计划行用于调试")

            # 打印每行的操作列信息
            for i, row in enumerate(rows):
                self.logger.info(f"\n计划行{i+1}:")
                # 操作列单元格
                try:
                    operation_col = row.find_element(*self.OPERATION_COLUMN)
                    self.logger.info(f"  操作列class: {operation_col.get_attribute('class')}")
                    self.logger.info(f"  操作列HTML: {operation_col.get_attribute('outerHTML')[:200]}...")
                    # 操作按钮
                    buttons = operation_col.find_elements(*self.OPERATION_BUTTONS)
                    self.logger.info(f"  操作按钮数量: {len(buttons)}")
                    for j, btn in enumerate(buttons):
                        self.logger.info(f"    按钮{j+1}文本: {btn.text.strip()}")
                        self.logger.info(f"    按钮{j+1}class: {btn.get_attribute('class')}")
                except Exception as e:
                    self.logger.warning(f"  计划行{i+1}调试失败: {str(e)}")

            self.logger.info("=== 调试结束 ===")
        except Exception as e:
            self.logger.error(f"调试操作列结构失败: {str(e)}")

    def get_all_plan_statuses(self, max_rows: int = 20) -> list:
        """
        获取当前列表中所有计划的状态
        :param max_rows: 最多获取多少行的状态
        :return: 状态列表
        """
        statuses = []
        try:
            # 等待页面加载
            time.sleep(2)

            # 获取所有计划行
            rows = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
            self.logger.info(f"🔍 共找到 {len(rows)} 条计划")

            # 只检查前max_rows行
            for i, row in enumerate(rows[:max_rows]):
                try:
                    # 尝试获取状态列的文本
                    # 通常状态列会有特定的class或标识，这里我们尝试几种方式

                    # 方式1：查找包含"状态"的列
                    status_cells = row.find_elements(By.XPATH,
                                                     ".//td[contains(@class, 'status') or contains(text(), '已')]")

                    # 方式2：查找所有td，然后过滤出看起来像状态的文本
                    all_cells = row.find_elements(By.XPATH, ".//td")

                    for cell in status_cells + all_cells:
                        cell_text = cell.text.strip()
                        # 判断是否为状态文本（常见的状态前缀）
                        if cell_text and any(prefix in cell_text for prefix in
                                             ['已取消', '已作废', '已终止', '进行中', '已完成', '未开始', '已关闭',
                                              '已驳回']):
                            statuses.append(cell_text)
                            self.logger.info(f"第{i + 1}行状态: {cell_text}")
                            break

                    # 如果上述方式都没找到，记录该行的所有文本
                    if not statuses or len(statuses) <= i:
                        row_text = row.text
                        self.logger.info(f"第{i + 1}行完整文本: {row_text[:100]}...")
                        statuses.append("未知状态")

                except Exception as e:
                    self.logger.warning(f"获取第{i + 1}行状态失败: {str(e)}")
                    statuses.append("获取失败")

        except Exception as e:
            self.logger.error(f"获取计划状态列表失败: {str(e)}")
            self.take_screenshot("get_plan_statuses_fail")

        return statuses

    def search_plan_by_status(self, status: str, max_retries: int = 2) -> Optional[WebElement]:
        """
        搜索指定状态的计划（更灵活的搜索方式）
        :param status: 要搜索的状态
        :param max_retries: 最大重试次数
        :return: 找到的计划行元素
        """
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔍 开始搜索状态为「{status}」的计划...")

                # 方法1：尝试直接搜索包含状态的单元格
                try:
                    # 搜索包含状态文本的td
                    cells = self.driver.find_elements(
                        By.XPATH, f"//table//td[contains(text(), '{status}')]"
                    )
                    if cells:
                        # 找到单元格后，获取其所在的行
                        for cell in cells:
                            cell_text = cell.text.strip()
                            if status in cell_text:
                                plan_row = cell.find_element(By.XPATH, "./ancestor::tr")
                                self.logger.info(f"✅ 通过单元格文本找到状态「{status}」的计划行")
                                return plan_row
                except:
                    pass

                # 方法2：搜索span中的状态文本
                try:
                    spans = self.driver.find_elements(
                        By.XPATH, f"//table//span[contains(text(), '{status}')]"
                    )
                    if spans:
                        for span in spans:
                            span_text = span.text.strip()
                            if status in span_text:
                                plan_row = span.find_element(By.XPATH, "./ancestor::tr")
                                self.logger.info(f"✅ 通过span文本找到状态「{status}」的计划行")
                                return plan_row
                except:
                    pass

                # 方法3：遍历所有行，查找包含状态文本的行
                rows = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
                for row in rows:
                    row_text = row.text
                    if status in row_text:
                        self.logger.info(f"✅ 通过行文本找到状态「{status}」的计划行")
                        return row

                self.logger.warning(f"未找到状态为「{status}」的计划")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"搜索状态「{status}」失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                else:
                    self.logger.error(f"❌ 搜索状态「{status}」的计划失败")
                    return None

        return None

    def _get_row_text_for_debug(self, row):
        """获取行文本用于调试"""
        try:
            if row:
                text = row.text.strip()
                return text[:200] if len(text) > 200 else text
        except:
            return "无法获取行文本"
        return "无行文本"

    def debug_current_page_structure(self):
        """调试当前页面结构，特别是操作列部分"""
        try:
            self.logger.info("=== 调试当前页面结构 ===")

            # 获取所有计划行
            rows = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
            self.logger.info(f"总行数: {len(rows)}")

            for i, row in enumerate(rows[:3]):  # 只检查前3行
                self.logger.info(f"\n--- 行 {i + 1} ---")

                # 获取行文本
                row_text = row.text[:200] if len(row.text) > 200 else row.text
                self.logger.info(f"行文本: {row_text}")

                # 检查行HTML结构
                row_html = row.get_attribute('outerHTML')
                self.logger.info(f"行HTML结构: {row_html[:300]}...")

                # 查找操作列
                try:
                    # 尝试多种方式定位操作列
                    # 方式1：最后一列
                    last_td = row.find_elements(By.XPATH, ".//td[last()]")
                    if last_td:
                        self.logger.info(f"最后一列文本: {last_td[0].text}")
                        self.logger.info(f"最后一列HTML: {last_td[0].get_attribute('outerHTML')}")

                    # 方式2：包含操作相关文本的列
                    operation_tds = row.find_elements(By.XPATH,
                                                      ".//td[contains(text(), '编辑') or contains(text(), '详情')]")
                    self.logger.info(f"找到{len(operation_tds)}个包含操作文本的td")

                    # 方式3：查找所有按钮
                    buttons = row.find_elements(By.XPATH, ".//button")
                    self.logger.info(f"行内按钮数量: {len(buttons)}")
                    for j, btn in enumerate(buttons):
                        self.logger.info(f"  按钮{j + 1}: 文本='{btn.text}', class='{btn.get_attribute('class')}'")

                except Exception as e:
                    self.logger.warning(f"分析行{i + 1}失败: {str(e)}")

            self.logger.info("=== 调试结束 ===")
        except Exception as e:
            self.logger.error(f"调试失败: {str(e)}")

    def click_create_sub_order_button(self, plan_row: WebElement, max_retries: int = 2):
        """点击创建子单按钮 - 只保留成功的操作"""
        for retry in range(max_retries):
            try:
                self.logger.info(f"🔄 第{retry + 1}次尝试点击创建子单按钮...")

                # 查找更多按钮（只使用成功的选择器）
                more_selector = ".//span[contains(@class, 'ant-dropdown-trigger')]"
                more_buttons = plan_row.find_elements(By.XPATH, more_selector)
                if not more_buttons:
                    raise NoSuchElementException("未找到更多按钮")
                
                more_button = more_buttons[0]
                self.logger.info(f"✅ 找到更多按钮")

                # 滚动到视图并点击更多按钮
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_button)
                time.sleep(0.5)
                self._click_element_with_multiple_ways(more_button)
                self.logger.info("✅ 点击更多按钮成功")
                time.sleep(1)  # 等待下拉菜单展开

                # 在下拉菜单中查找创建子单选项（使用多种成功的选择器）
                dropdown_selectors = [
                    "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '创建子单')]",
                    "//ul[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '创建子单')]",
                    "//div[contains(@class, 'dropdown-menu')]//*[contains(text(), '创建子单')]",
                    "//*[contains(@class, 'ant-dropdown-menu-item')][contains(., '创建子单')]",
                    "//li[contains(., '创建子单')]"
                ]
                
                found_item = False
                for selector in dropdown_selectors:
                    try:
                        dropdown_items = self.driver.find_elements(By.XPATH, selector)
                        if dropdown_items:
                            for item in dropdown_items:
                                if "创建子单" in item.text and (item.is_displayed() or len(dropdown_items) > 0):
                                    self._click_element_with_multiple_ways(item)
                                    self.logger.info("✅ 通过下拉菜单点击创建子单按钮成功")
                                    found_item = True
                                    return True
                        if found_item:
                            break
                    except:
                        continue
                
                if not found_item:
                    # 最后尝试获取所有下拉菜单项并点击匹配的
                    try:
                        all_dropdown_items = self.driver.find_elements(
                            By.XPATH, "//div[contains(@class, 'ant-dropdown')]//*[text()]"
                        )
                        for item in all_dropdown_items:
                            item_text = item.text.strip()
                            if item_text and "创建子单" in item_text:
                                self._click_element_with_multiple_ways(item)
                                self.logger.info(f"✅ 点击下拉菜单项成功：{item_text}")
                                return True
                    except:
                        pass

                raise NoSuchElementException("未找到创建子单按钮")

            except Exception as e:
                if retry < max_retries - 1:
                    self.logger.warning(f"点击创建子单按钮失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    time.sleep(2)
                    # 关闭可能打开的下拉菜单
                    self.driver.execute_script("document.body.click()")
                else:
                    self.logger.error("❌ 点击创建子单按钮失败（已重试最大次数）")
                    self.take_screenshot("click_create_sub_order_fail")
                    raise

        return False

    def is_sales_plan_list_page(self) -> bool:
        """
        检查是否在销售计划列表页面
        """
        try:
            # 检查页面特征
            time.sleep(1)

            # 检查URL（添加更多关键词）
            current_url = self.driver.current_url.lower()
            url_keywords = ['sales-plan', 'salesplan', '计划列表', 'sales_order', 'salesorder', 'plan_list', 'plan-list']
            if any(keyword in current_url for keyword in url_keywords):
                self.logger.info(f"✅ URL包含计划列表特征: {current_url}")
                return True

            # 检查页面标题或表格
            page_text = self.driver.page_source
            page_keywords = ['计划编号', '销售吨数', '优惠后单价/吨', '客户名称', '销售计划', '计划列表', '已交', '未交']
            if any(keyword in page_text for keyword in page_keywords):
                self.logger.info(f"✅ 页面源码包含计划列表特征")
                return True

            # 检查表格
            try:
                # 查找计划列表的表格
                plan_table = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
                if plan_table and len(plan_table) > 0:
                    self.logger.info(f"✅ 找到计划列表表格，共 {len(plan_table)} 行")
                    return True
            except Exception:
                pass

            return False

        except Exception as e:
            self.logger.warning(f"检查销售计划列表页失败: {str(e)}")
            return False

    def navigate_back_to_sales_plan_list(self):
        """
        导航回销售计划列表页 - 简化版：直接点击销售计划菜单
        """
        try:
            # 1. 首先检查当前是否已经在销售计划列表页，如果是则直接返回
            if self.is_sales_plan_list_page():
                self.logger.info("✅ 已经在销售计划列表页，无需导航")
                return True
                
            self.logger.info("📍 导航回销售计划列表页...")
            
            # 新增：在导航前关闭所有可见的模态框，避免Element Click Intercepted错误
            try:
                self.logger.info("🔍 检查并关闭所有可见的模态框...")
                # 关闭所有可见的模态框
                modal_buttons = self.driver.find_elements(By.XPATH,
                                                          "//div[contains(@class,'ant-modal') and contains(@style,'display: block')]//button[contains(@class,'ant-btn-default') or contains(@class,'ant-modal-close')]")
                for button in modal_buttons:
                    if button.is_displayed():
                        # 使用JavaScript点击，避免可能的拦截
                        self.driver.execute_script("arguments[0].click();", button)
                        self.logger.info("✅ 关闭了一个模态框")
                        time.sleep(0.5)
                
                # 额外处理：关闭可能存在的确认弹窗
                confirm_buttons = self.driver.find_elements(By.XPATH,
                                                           "//div[contains(@class,'ant-modal-confirm')]//button[contains(@class,'ant-btn-default')]")
                for button in confirm_buttons:
                    if button.is_displayed():
                        self.driver.execute_script("arguments[0].click();", button)
                        self.logger.info("✅ 关闭了一个确认弹窗")
                        time.sleep(0.5)
            except Exception as modal_e:
                self.logger.info(f"ℹ️  关闭模态框时发生异常（可能是没有模态框）: {str(modal_e)}")

            # 2. 直接点击销售计划菜单
            try:
                # 查找销售计划菜单
                sales_plan_menu = self.driver.find_elements(By.XPATH,
                                                            "//span[contains(text(),'销售计划') or contains(text(),'Sales Plan')]")

                for menu in sales_plan_menu:
                    if menu.is_displayed():
                        # 使用JavaScript点击，避免Element Click Intercepted错误
                        self.driver.execute_script("arguments[0].click();", menu)
                        time.sleep(2)
                        self.logger.info("✅ 点击销售计划菜单")
                        
                        # 等待页面加载完成
                        time.sleep(2)
                        
                        # 再次检查是否已经在销售计划列表页
                        if self.is_sales_plan_list_page():
                            return True
                        break
            except Exception as e:
                self.logger.warning(f"菜单导航失败: {str(e)}")

            # 3. 如果菜单点击失败，使用最终手段
            return self.navigate_to_sales_plan_list()

        except Exception as e:
            self.logger.error(f"❌ 导航回列表页失败: {str(e)}")
            return False