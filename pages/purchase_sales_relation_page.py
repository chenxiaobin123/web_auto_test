"""
采销关联页面封装类（Page Object Model）
功能：封装采销关联页面的所有元素定位、导航操作、筛选操作、结果校验
"""
# 导入日志模块，用于记录程序运行信息
import logging
# 导入时间模块，用于控制等待时间
import time
# 导入类型提示模块，用于定义函数参数和返回值的类型
from typing import List, Dict, Union

# 导入Selenium的异常处理模块
from selenium.common import TimeoutException, NoSuchElementException
# 导入Selenium的By模块，用于定位页面元素
from selenium.webdriver.common.by import By
# 导入Selenium的Keys模块，用于模拟键盘按键
from selenium.webdriver.common.keys import Keys
# 导入WebDriver类型，用于类型提示
from selenium.webdriver.remote.webdriver import WebDriver
# 导入Selenium的等待条件模块，用于智能等待元素
from selenium.webdriver.support import expected_conditions as EC

# 导入基础页面对象（封装通用操作：如截图、显式等待、元素输入等）
from .base_page import BasePage
# 导入驱动配置工具（读取base_url等配置）
from ..utils.driver_utils import DriverUtils
# 导入日志工具（统一日志输出格式）
from ..utils.logger_utils import logger


class PurchaseSalesRelationPage(BasePage):
    """采销关联页面封装类（含左侧菜单导航、筛选操作、结果校验）"""
    # ====================== 元素定位 ======================
    # 1. 左侧导航栏元素
    # 左侧"采销关联"菜单按钮 - 使用XPath通过文本定位
    PURCHASE_SALES_RELATION_BUTTON = (By.XPATH, "//span[text()='采销关联']")

    # 2. 筛选区元素
    # 订单编号输入框 - 使用placeholder属性定位
    ORDER_NO_INPUT = (By.XPATH, "//input[@placeholder='请输入订单编号']")
    # 客户名称输入框（使用contains匹配，提高定位容错性）
    CUSTOMER_NAME_INPUT = (By.XPATH, "//input[contains(@class, 'ant-select-selection-search-input') and ancestor::div[contains(@class, 'ant-select')]]")

    # 付款方式下拉框 - 使用component和label属性定位
    PAYMENT_METHOD_SELECT = (By.XPATH, "//div[@component='a-select' and @label='付款方式']//div[@class='ant-select-selector']")
    # 商品名称输入框 - 使用placeholder属性定位
    PRODUCT_NAME_INPUT = (By.XPATH, "//input[@placeholder='请输入商品名称']")
    # 最晚物流时效日期范围 - 使用ant-picker定位
    # 最晚物流时效开始日期输入框
    LOGISTICS_START_DATE = (By.XPATH,
                            "//div[contains(@class,'ant-form-item') and .//label[contains(text(),'最晚物流时效')]]//input[@placeholder='请选择开始日期']")
    # 最晚物流时效结束日期输入框
    LOGISTICS_END_DATE = (By.XPATH,
                          "//div[contains(@class,'ant-form-item') and .//label[contains(text(),'最晚物流时效')]]//input[@placeholder='请选择结束日期']")

    # 在PurchaseSalesRelationPage类中添加
    # 下单时间日期范围
    # 下单时间开始日期输入框
    ORDER_START_DATE = (By.XPATH,
                        "//div[contains(@class,'ant-form-item') and .//label[contains(text(),'下单时间')]]//input[@placeholder='请选择开始日期']")
    # 下单时间结束日期输入框
    ORDER_END_DATE = (By.XPATH,
                      "//div[contains(@class,'ant-form-item') and .//label[contains(text(),'下单时间')]]//input[@placeholder='请选择结束日期']")
    # 支付状态下拉框 - 使用component和label属性精确定位
    PAYMENT_STATUS_SELECT = (By.XPATH, "//div[@component='a-select' and @label='支付状态']//div[@class='ant-select-selector']")
    # 展开按钮 - 直接定位包含"展开"文本的链接
    PAYMENT_STATUS_EXPAND_BTN = (By.XPATH, "//a[contains(., '展开')]")
    # 物流状态下拉框
    LOGISTICS_STATUS_SELECT = (By.XPATH,
                               "//div[@label='物流状态' and @component='a-select']//div[contains(@class, 'ant-select-selector')]")
    # 物流状态选项容器
    LOGISTICS_DROPDOWN = (By.XPATH,
                          "//div[contains(@class,'ant-select-dropdown') and contains(@class,'ant-select-dropdown-placement-bottomLeft')]")

    # 物流状态选项
    LOGISTICS_OPTION = (By.XPATH,
                        "//div[contains(@class,'ant-select-dropdown')]//div[contains(@class,'ant-select-item-option')]")
    # 查询按钮 - 使用ant-btn类和span的精确text定位
    SEARCH_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn')]//span[contains(text(), '查') and contains(text(), '询')]/..")
    # 重置按钮
    RESET_BUTTON = (By.XPATH, "//button[contains(.//span/text(), '重') and contains(.//span/text(), '置')]")
    # 3. 列表区元素
    # 表格主体
    TABLE_BODY = (By.XPATH, "//tbody[contains(@class, 'ant-table-tbody')]")
    # 表格行
    TABLE_ROWS = (By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")
    # 订单编号列
    ORDER_NO_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='订单编号']")
    # 客户名称列
    CUSTOMER_NAME_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='客户名称']")
    # 付款方式列
    PAYMENT_METHOD_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='付款方式']")
    # 商品名称列
    PRODUCT_NAME_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='商品名称']")
    # 支付状态列
    PAYMENT_STATUS_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='支付状态']")
    # 物流状态列
    LOGISTICS_STATUS_COLUMN = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='物流状态']")


    # 4. 字段名到单元格定位符的映射
    # 创建字段名和定位符的映射字典，方便根据字段名获取对应的定位符
    FIELD_LOCATOR_MAP = {
        "订单编号": ORDER_NO_COLUMN,
        "客户名称": CUSTOMER_NAME_COLUMN,
        "付款方式": PAYMENT_METHOD_COLUMN,
        "商品名称": PRODUCT_NAME_COLUMN,
        "支付状态": PAYMENT_STATUS_COLUMN,
        "物流状态": LOGISTICS_STATUS_COLUMN
    }

    # ====================== 初始化方法 ======================
    def __init__(self, driver: WebDriver):
        """
        初始化采销关联页面
        :param driver: Selenium WebDriver对象（来自测试用例的fixture）
        """
        # 调用父类BasePage的初始化方法，传入driver对象
        super().__init__(driver)
        # 设置页面专用的日志记录器
        self.logger: logging.Logger = logger
        # 读取驱动配置（增加判空，避免None导致后续报错）
        self.config = DriverUtils.get_driver_config() or {}
        # 基础网址：优先使用配置中的值，无则使用默认地址（并给出警告）
        self.base_url = self.config.get('base_url', 'http://erp.jinsubao.test')
        # 如果使用的是默认地址，记录警告日志
        if self.base_url == "http://erp.jinsubao.test":
            self.logger.warning(f"未在配置文件中设置base_url，使用默认地址：{self.base_url}")
            self.logger.warning("请在config.yaml文件中修改base_url为你的实际系统地址")
        # 显式等待时间设置为5秒
        self.wait_time = 5
        # 重新设置显式等待对象（覆盖base_page的默认等待，统一管理超时时间）
        self.wait = self._get_wait(self.wait_time)

    # ====================== 私有工具方法 ======================
    def _get_wait(self, timeout: int = None) -> 'WebDriverWait':
        """
        私有方法：获取显式等待对象（封装，便于统一管理等待时间和轮询频率）
        :param timeout: 超时时间（秒），默认使用self.wait_time
        :return: WebDriverWait对象
        """
        # 导入WebDriverWait模块
        from selenium.webdriver.support.wait import WebDriverWait
        # 创建并返回WebDriverWait对象
        return WebDriverWait(
            self.driver,  # 传入driver对象
            timeout or self.wait_time,  # 使用传入的超时时间或默认的超时时间
            poll_frequency=0.5  # 轮询频率：每0.5秒检查一次元素状态
        )

    # ====================== 核心导航方法 ======================
    def navigate_to_purchase_sales_relation(self):
        """导航至采销关联页面"""
        try:
            # 等待并点击左侧采销关联按钮（确保按钮可点击）
            relation_elem = self.wait.until(EC.element_to_be_clickable(self.PURCHASE_SALES_RELATION_BUTTON))
            relation_elem.click()
            self.logger.info("🔹 点击左侧「采销关联」按钮")

            # 等待订单编号输入框加载（验证页面主体加载完成）
            self.wait.until(EC.visibility_of_element_located(self.ORDER_NO_INPUT))
            self.logger.info("✅ 订单编号输入框已加载")

            self.logger.info("✅ 成功进入采销关联页面，页面加载完成")

        except Exception as e:
            # 记录错误日志：导航至采销关联页面失败
            self.logger.error(f"❌ 导航至采销关联页面失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("navigate_purchase_sales_relation_fail")
            # 抛出异常，终止用例执行
            raise

    # ====================== 筛选操作方法 ======================
    def input_order_no(self, order_no: str):
        """
        输入订单编号
        :param order_no: 订单编号字符串
        """
        try:
            # 等待订单编号输入框可点击
            input_elem = self.wait.until(EC.element_to_be_clickable(self.ORDER_NO_INPUT))
            # 清空输入框
            input_elem.clear()
            # 输入订单编号
            input_elem.send_keys(order_no)
            # 记录日志：成功输入订单编号
            self.logger.info(f"🔹 输入订单编号：{order_no}")
        except Exception as e:
            # 记录错误日志：输入订单编号失败
            self.logger.error(f"❌ 输入订单编号失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("input_order_no_fail")
            # 抛出异常
            raise

    def press_enter_on_order_no(self):
        """订单编号输入框回车查询"""
        try:
            # 等待订单编号输入框可点击
            input_elem = self.wait.until(EC.element_to_be_clickable(self.ORDER_NO_INPUT))
            # 点击输入框，确保获得焦点
            input_elem.click()
            # 发送回车键
            input_elem.send_keys(Keys.ENTER)
            # 记录日志：执行回车查询
            self.logger.info("🔹 订单编号输入框执行回车查询")

            # 等待表格加载
            self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 额外等待1秒，处理表格数据渲染延迟
            time.sleep(1)

        except TimeoutException as e:
            # 记录警告日志：回车查询超时
            self.logger.warning(f"回车查询超时，尝试点击查询按钮兜底：{str(e)}")
            # 兜底方案：直接点击查询按钮
            self.click_search()
        except Exception as e:
            # 记录错误日志：回车查询失败
            self.logger.error(f"❌ 回车查询失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("press_enter_order_no_fail")
            # 抛出异常
            raise

    def input_customer_name(self, customer_name: str):
        """
        输入客户名称
        :param customer_name: 客户名称字符串
        """
        try:
            # 增加调试日志
            self.logger.info(f"🔍 尝试定位客户名称输入框，定位器：{self.CUSTOMER_NAME_INPUT}")

            # 先尝试获取所有input元素，查看页面上的实际元素
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            self.logger.info(f"🔍 页面上共有{len(all_inputs)}个input元素")

            # 打印前10个input元素的placeholder属性
            for i, input_elem in enumerate(all_inputs[:10]):
                placeholder = input_elem.get_attribute("placeholder")
                self.logger.info(f"   第{i+1}个input的placeholder：{placeholder}")

            # 增加等待时间
            self.wait = self._get_wait(10)  # 临时将等待时间延长到10秒

            # 尝试定位元素
            input_elem = self.wait.until(EC.presence_of_element_located(self.CUSTOMER_NAME_INPUT))
            self.logger.info("✅ 客户名称输入框元素已找到")

            # 滚动到元素可见位置
            self.driver.execute_script("arguments[0].scrollIntoView(true);", input_elem)
            self.logger.info("🔹 已滚动到客户名称输入框可见位置")

            # 清除并输入文本
            input_elem.clear()
            self.logger.info("🔹 已清空客户名称输入框")
            input_elem.send_keys(customer_name)
            self.logger.info(f"🔹 输入客户名称：{customer_name}")
        except Exception as e:
            # 记录错误日志：输入客户名称失败
            self.logger.error(f"❌ 输入客户名称失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("input_customer_name_fail")
            # 抛出异常
            raise

    def press_enter_on_customer_name(self):
        """客户名称输入框回车查询"""
        try:
            # 等待客户名称输入框可点击
            input_elem = self.wait.until(EC.element_to_be_clickable(self.CUSTOMER_NAME_INPUT))
            # 点击输入框，确保获得焦点
            input_elem.click()
            # 发送回车键
            input_elem.send_keys(Keys.ENTER)
            # 记录日志：执行回车查询
            self.logger.info("🔹 客户名称输入框执行回车查询")

            # 等待表格加载
            self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 额外等待1秒，处理表格数据渲染延迟
            time.sleep(1)

        except TimeoutException as e:
            # 记录警告日志：回车查询超时
            self.logger.warning(f"回车查询超时，尝试点击查询按钮兜底：{str(e)}")
            # 兜底方案：直接点击查询按钮
            self.click_search()
        except Exception as e:
            # 记录错误日志：回车查询失败
            self.logger.error(f"❌ 回车查询失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("press_enter_customer_name_fail")
            # 抛出异常
            raise




    def open_payment_method_select(self):
        """打开付款方式下拉框"""
        try:
            # 等待付款方式下拉框可点击
            select_elem = self.wait.until(EC.element_to_be_clickable(self.PAYMENT_METHOD_SELECT))
            # 点击下拉框
            select_elem.click()
            # 记录日志：打开付款方式下拉框
            self.logger.info("🔹 打开付款方式下拉框")
            # 等待0.5秒，等待下拉框展开
            time.sleep(0.5)
        except Exception as e:
            # 记录错误日志：打开付款方式下拉框失败
            self.logger.error(f"❌ 打开付款方式下拉框失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("open_payment_method_select_fail")
            # 抛出异常
            raise

    def select_payment_method(self, payment_method: str):
        """
        选择付款方式
        :param payment_method: 付款方式
        """
        try:
            # 定位下拉框容器
            select_elem = self.wait.until(EC.presence_of_element_located(self.PAYMENT_METHOD_SELECT))

            # 使用JavaScript点击打开下拉框
            self.driver.execute_script("arguments[0].click();", select_elem)
            self.logger.info("🔹 使用JavaScript点击付款方式下拉框")

            # 等待下拉框显示（检查style变化）
            dropdown_locator = (By.XPATH, "//div[contains(@class, 'ant-select-dropdown') and not(contains(@style, 'display: none'))]")
            self.wait.until(EC.presence_of_element_located(dropdown_locator))
            self.logger.info("🔹 付款方式下拉框已打开")
            # 等待0.5秒，确保下拉框完全展开
            time.sleep(0.5)

            # 定位付款方式选项 - 在rc-virtual-list内通过name属性定位
            option_locator = (By.XPATH, f"//div[@class='rc-virtual-list-holder-inner']//div[@name='{payment_method}' and contains(@class, 'ant-select-item-option')]")
            option_elem = self.wait.until(EC.element_to_be_clickable(option_locator))

            # 使用JavaScript点击选项
            self.driver.execute_script("arguments[0].click();", option_elem)
            self.logger.info(f"🔹 选择付款方式：{payment_method}")
            # 等待0.5秒，确保选择完成
            time.sleep(0.5)
        except Exception as e:
            # 记录错误日志：选择付款方式失败
            self.logger.error(f"❌ 选择付款方式失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot(f"select_payment_method_{payment_method}_fail")
            # 抛出异常
            raise

    def input_product_name(self, product_name: str):
        """
        输入商品名称
        :param product_name: 商品名称字符串
        """
        try:
            # 等待商品名称输入框可点击
            input_elem = self.wait.until(EC.element_to_be_clickable(self.PRODUCT_NAME_INPUT))
            # 清空输入框
            input_elem.clear()
            # 输入商品名称
            input_elem.send_keys(product_name)
            # 记录日志：成功输入商品名称
            self.logger.info(f"🔹 输入商品名称：{product_name}")
        except Exception as e:
            # 记录错误日志：输入商品名称失败
            self.logger.error(f"❌ 输入商品名称失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("input_product_name_fail")
            # 抛出异常
            raise

    def press_enter_on_product_name(self):
        """商品名称输入框回车查询"""
        try:
            # 等待商品名称输入框可点击
            input_elem = self.wait.until(EC.element_to_be_clickable(self.PRODUCT_NAME_INPUT))
            # 点击输入框，确保获得焦点
            input_elem.click()
            # 发送回车键
            input_elem.send_keys(Keys.ENTER)
            # 记录日志：执行回车查询
            self.logger.info("🔹 商品名称输入框执行回车查询")

            # 等待表格加载
            self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 额外等待1秒，处理表格数据渲染延迟
            time.sleep(1)

        except TimeoutException as e:
            # 记录警告日志：回车查询超时
            self.logger.warning(f"回车查询超时，尝试点击查询按钮兜底：{str(e)}")
            # 兜底方案：直接点击查询按钮
            self.click_search()
        except Exception as e:
            # 记录错误日志：回车查询失败
            self.logger.error(f"❌ 回车查询失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("press_enter_product_name_fail")
            # 抛出异常
            raise

    def select_date_range(self, start_date: str, end_date: str):
        """
        选择日期范围（改进版本）
        :param start_date: 开始日期，格式如 2025-01-01
        :param end_date: 结束日期，格式如 2025-01-31
        """
        try:
            # 方法1：使用JavaScript设置值并触发事件
            # 设置开始日期
            self._set_date_with_js(self.LOGISTICS_START_DATE, start_date)
            self.logger.info(f"🔹 设置开始日期：{start_date}")
            # 等待0.5秒，确保设置完成
            time.sleep(0.5)

            # 设置结束日期
            self._set_date_with_js(self.LOGISTICS_END_DATE, end_date)
            self.logger.info(f"🔹 设置结束日期：{end_date}")
            # 等待0.5秒，确保设置完成
            time.sleep(0.5)

            # 记录日志：日期范围选择完成
            self.logger.info("🔹 日期范围选择完成")

            # 验证设置是否成功
            # 获取开始日期的值
            start_value = self.get_element_attribute(self.LOGISTICS_START_DATE, "value")
            # 获取结束日期的值
            end_value = self.get_element_attribute(self.LOGISTICS_END_DATE, "value")

            # 如果开始日期设置失败，尝试备用方法
            if not start_value:
                self.logger.warning("⚠️ 开始日期设置失败，尝试备用方法")
                # 备用方法：通过输入框直接输入
                self._set_date_by_input(self.LOGISTICS_START_DATE, start_date)

            # 如果结束日期设置失败，尝试备用方法
            if not end_value:
                self.logger.warning("⚠️ 结束日期设置失败，尝试备用方法")
                # 备用方法：通过输入框直接输入
                self._set_date_by_input(self.LOGISTICS_END_DATE, end_date)

        except Exception as e:
            # 记录错误日志：选择日期范围失败
            self.logger.error(f"❌ 选择日期范围失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("select_date_range_fail")
            # 抛出异常
            raise

    def _set_date_with_js(self, locator, date_str):
            """使用JavaScript设置日期"""
            try:
                # 等待元素存在
                elem = self.wait.until(EC.presence_of_element_located(locator))
                # 设置value属性
                self.driver.execute_script(f"arguments[0].value = '{date_str}';", elem)
                # 触发input和change事件
                self.driver.execute_script("""
                    arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
                    arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
                    arguments[0].dispatchEvent(new Event('blur', { bubbles: true }));
                """, elem)
                # 等待0.3秒，确保事件处理完成
                time.sleep(0.3)
            except Exception as e:
                # 记录错误日志：JavaScript设置日期失败
                self.logger.error(f"❌ JavaScript设置日期失败：{str(e)}")
                # 抛出异常
                raise

    def _set_date_by_input(self, locator, date_str):
        """通过输入框直接输入日期（修复版本）"""
        try:
            # 等待元素可点击
            elem = self.wait.until(EC.element_to_be_clickable(locator))

            # 方法1：先检查元素是否可编辑
            # 获取只读属性
            is_readonly = elem.get_attribute("readonly")
            # 检查元素是否启用
            is_disabled = not elem.is_enabled()

            # 如果元素为只读或禁用状态
            if is_readonly or is_disabled:
                self.logger.warning(f"⚠️ 日期输入框为只读或禁用状态，尝试通过点击和键盘输入")

                # 使用JavaScript移除只读属性
                self.driver.execute_script("""
                    arguments[0].removeAttribute('readonly');
                    arguments[0].removeAttribute('disabled');
                    arguments[0].style.display = 'block';
                    arguments[0].style.visibility = 'visible';
                """, elem)
                # 等待0.3秒，确保属性移除完成
                time.sleep(0.3)

            # 方法2：使用ActionChains模拟更自然的输入
            # 导入ActionChains模块
            from selenium.webdriver.common.action_chains import ActionChains

            # 点击元素
            elem.click()
            # 等待0.5秒，确保点击完成
            time.sleep(0.5)

            # 使用ActionChains模拟键盘操作
            actions = ActionChains(self.driver)

            # 如果输入框有内容，先清空（使用键盘快捷键Ctrl+A然后Delete）
            current_value = elem.get_attribute("value")
            if current_value:
                # 按下Ctrl键，按A键，释放Ctrl键（全选）
                actions.key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
                # 等待0.2秒，确保全选完成
                time.sleep(0.2)
                # 按Delete键删除
                actions.send_keys(Keys.DELETE).perform()
                # 等待0.2秒，确保删除完成
                time.sleep(0.2)

            # 输入日期
            elem.send_keys(date_str)
            # 等待0.3秒，确保输入完成
            time.sleep(0.3)

            # 触发blur事件（按Tab键）
            elem.send_keys(Keys.TAB)
            # 等待0.3秒，确保失焦完成
            time.sleep(0.3)

            # 触发change事件
            self.driver.execute_script("""
                arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
            """, elem)

            # 记录日志：成功输入日期
            self.logger.info(f"✅ 成功输入日期：{date_str}")

        except Exception as e:
            # 记录错误日志：直接输入日期失败
            self.logger.error(f"❌ 直接输入日期失败：{str(e)}")
            # 尝试备用方法
            self._set_date_by_input_alternative(locator, date_str)

    def _set_date_by_input_alternative(self, locator, date_str):
        """备用方法：通过JavaScript设置日期"""
        try:
            # 记录日志：尝试备用方法
            self.logger.info("🔄 尝试备用方法：通过JavaScript设置日期")

            # 等待元素存在
            elem = self.wait.until(EC.presence_of_element_located(locator))

            # 移除所有可能阻止输入的属性
            self.driver.execute_script("""
                arguments[0].removeAttribute('readonly');
                arguments[0].removeAttribute('disabled');
                arguments[0].removeAttribute('class');
                arguments[0].style = '';
                arguments[0].setAttribute('type', 'text');
            """, elem)

            # 设置值
            self.driver.execute_script(f"arguments[0].value = '{date_str}';", elem)

            # 触发所有可能的事件
            self.driver.execute_script("""
                arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
                arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
                arguments[0].dispatchEvent(new Event('blur', { bubbles: true }));
                arguments[0].dispatchEvent(new Event('keyup', { bubbles: true }));
                arguments[0].dispatchEvent(new Event('keydown', { bubbles: true }));
            """, elem)

            # 记录日志：通过备用方法设置日期成功
            self.logger.info(f"✅ 通过备用方法设置日期：{date_str}")
            # 等待0.5秒，确保事件处理完成
            time.sleep(0.5)

        except Exception as e:
            # 记录错误日志：备用方法也失败
            self.logger.error(f"❌ 备用方法也失败：{str(e)}")
            # 抛出异常
            raise

    def open_payment_status_select(self):
        """打开支付状态下拉框"""
        try:
            # 导入ActionChains用于模拟真实点击
            from selenium.webdriver.common.action_chains import ActionChains

            # 先点击展开按钮显示筛选区域
            try:
                # 查找展开按钮
                expand_btn = self.driver.find_element(*self.PAYMENT_STATUS_EXPAND_BTN)
                # 检查按钮是否显示且可用
                if expand_btn.is_displayed() and expand_btn.is_enabled():
                    # 使用ActionChains点击
                    ActionChains(self.driver).move_to_element(expand_btn).click().perform()
                    self.logger.info("🔹 点击支付状态展开按钮")
                    # 等待0.5秒，确保点击完成
                    time.sleep(0.5)
                else:
                    self.logger.info("🔹 展开按钮不可见或不可用")
            except Exception as e:
                self.logger.info(f"🔹 展开按钮不存在或已展开：{str(e)}")

            # 再点击支付状态下拉框
            # 先查找元素，确保它存在
            select_elem = self.wait.until(EC.presence_of_element_located(self.PAYMENT_STATUS_SELECT))
            self.logger.info(f"🔍 找到支付状态选择器：{select_elem.tag_name}, class={select_elem.get_attribute('class')}")

            # 滚动到元素可见位置
            self.driver.execute_script("arguments[0].scrollIntoView(true);", select_elem)
            # 等待0.3秒，确保滚动完成
            time.sleep(0.3)

            # 点击前先检查元素状态
            is_displayed = select_elem.is_displayed()
            is_enabled = select_elem.is_enabled()
            self.logger.info(f"🔍 支付状态选择器状态：displayed={is_displayed}, enabled={is_enabled}")

            # 尝试多种点击方式
            click_methods = [
                "ActionChains点击",
                "直接点击",
                "JavaScript点击"
            ]

            dropdown_opened = False
            # 遍历所有点击方法
            for method in click_methods:
                try:
                    if method == "ActionChains点击":
                        # 使用ActionChains模拟真实的鼠标移动和点击
                        ActionChains(self.driver).move_to_element(select_elem).click().perform()
                        self.logger.info("🔹 使用ActionChains点击支付状态选择器")
                    elif method == "直接点击":
                        # 直接点击
                        select_elem.click()
                        self.logger.info("🔹 直接点击支付状态选择器")
                    elif method == "JavaScript点击":
                        # 使用JavaScript点击
                        self.driver.execute_script("arguments[0].click();", select_elem)
                        self.logger.info("🔹 使用JavaScript点击支付状态选择器")

                    # 等待下拉框完全展开
                    time.sleep(2)

                    # 检查下拉框是否真的打开了，使用更通用的定位器
                    try:
                        # 尝试多种方式查找下拉框
                        dropdown_locators = [
                            "//div[contains(@class, 'ant-select-dropdown')]",
                            "//div[contains(@class, 'rc-select-dropdown')]",
                            "//div[contains(@class, 'select-dropdown')]"
                        ]

                        for locator in dropdown_locators:
                            # 查找所有匹配的下拉框元素
                            dropdowns = self.driver.find_elements(By.XPATH, locator)
                            if dropdowns:
                                self.logger.info(f"🔍 使用定位器{locator}找到{len(dropdowns)}个下拉框元素")
                                for d_idx, dropdown in enumerate(dropdowns):
                                    style = dropdown.get_attribute('style')
                                    is_hidden = 'display: none' in style or 'visibility: hidden' in style
                                    self.logger.info(f"  下拉框{d_idx+1}: hidden={is_hidden}, style={style}")
                                dropdown_opened = True
                                break

                        if dropdown_opened:
                            break
                    except Exception as e:
                        self.logger.warning(f"🔍 检查下拉框失败：{str(e)}")
                except Exception as e:
                    self.logger.warning(f"🔹 {method}失败：{str(e)}")
                    continue

            if dropdown_opened:
                self.logger.info("✅ 支付状态下拉框已打开")
            else:
                self.logger.warning("⚠️  支付状态下拉框可能未打开")

        except Exception as e:
            # 记录错误日志：打开支付状态下拉框失败
            self.logger.error(f"❌ 打开支付状态下拉框失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("open_payment_status_select_fail")
            # 抛出异常
            raise

    def select_payment_status(self, status: str):
        """
        选择支付状态（支持多选，每次调用选择一个状态）
        :param status: 支付状态
        """
        try:
            # 1. 调用open_payment_status_select打开下拉框
            self.open_payment_status_select()

            # 2. 查找并选择支付状态选项
            option_locator = (By.XPATH, f"//div[contains(text(), '{status}')]")
            option_elem = self.wait.until(EC.visibility_of_element_located(option_locator))

            # 使用JavaScript点击选项
            self.driver.execute_script("arguments[0].click();", option_elem)
            self.logger.info(f"🔹 选择支付状态：{status}")
            # 等待0.5秒，确保选择完成
            time.sleep(0.5)

        except Exception as e:
            # 记录错误日志：选择支付状态失败
            self.logger.error(f"❌ 选择支付状态失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot(f"select_payment_status_{status}_fail")
            # 抛出异常
            raise

    def open_logistics_status_select(self):
        """打开物流状态下拉框（基于实际HTML结构）"""
        try:
            # 导入ActionChains用于模拟真实点击
            from selenium.webdriver.common.action_chains import ActionChains

            # 先检查是否有展开按钮需要点击
            try:
                # 查找所有展开按钮
                expand_btns = self.driver.find_elements(*self.PAYMENT_STATUS_EXPAND_BTN)
                if expand_btns:
                    # 遍历所有展开按钮
                    for btn in expand_btns:
                        # 如果按钮显示
                        if btn.is_displayed():
                            # 使用ActionChains点击
                            ActionChains(self.driver).move_to_element(btn).click().perform()
                            self.logger.info("🔹 点击展开按钮")
                            # 等待0.5秒，确保点击完成
                            time.sleep(0.5)
                            break
            except Exception as e:
                self.logger.info(f"🔹 展开按钮不存在或已展开：{str(e)}")

            # 定位物流状态选择器
            select_elem = self.wait.until(EC.element_to_be_clickable(self.LOGISTICS_STATUS_SELECT))
            self.logger.info(f"🔍 找到物流状态选择器：{select_elem.tag_name}, class={select_elem.get_attribute('class')}")

            # 滚动到元素可见位置
            self.driver.execute_script("arguments[0].scrollIntoView(true);", select_elem)
            # 等待0.3秒，确保滚动完成
            time.sleep(0.3)

            # 检查元素是否已经选中了"全部"
            selected_items = select_elem.find_elements(By.XPATH,
                                                       ".//span[contains(@class, 'ant-select-selection-item')]")
            if selected_items:
                # 遍历所有已选中的项
                for item in selected_items:
                    # 获取项的标题
                    title = item.get_attribute("title")
                    self.logger.info(f"🔍 已选中的物流状态：{title}")

            # 点击选择器打开下拉框
            self.logger.info("🔹 点击物流状态选择器")
            select_elem.click()
            # 等待1秒，确保下拉框展开
            time.sleep(1)

            # 等待下拉框显示
            try:
                # 等待下拉框元素可见
                dropdown = self.wait.until(
                    EC.visibility_of_element_located(self.LOGISTICS_DROPDOWN)
                )
                # 获取下拉框的样式
                style = dropdown.get_attribute('style')
                # 检查是否隐藏
                is_hidden = 'display: none' in style
                self.logger.info(f"🔍 下拉框状态：hidden={is_hidden}, style={style}")

                if not is_hidden:
                    self.logger.info("✅ 物流状态下拉框已打开")
                    return True
                else:
                    self.logger.warning("⚠️ 下拉框可能被隐藏")
                    return False
            except Exception as e:
                self.logger.warning(f"🔍 检查下拉框失败：{str(e)}")
                return False

        except Exception as e:
            # 记录错误日志：打开物流状态下拉框失败
            self.logger.error(f"❌ 打开物流状态下拉框失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("open_logistics_status_select_fail")
            # 抛出异常
            raise

    def select_logistics_status(self, status: str):
        """
        选择物流状态
        :param status: 物流状态，如"待发货"
        """
        try:
            self.logger.info(f"📋 准备选择物流状态：{status}")

            # 1. 打开物流状态下拉框
            dropdown_opened = self.open_logistics_status_select()

            if not dropdown_opened:
                self.logger.warning("⚠️ 下拉框未打开，尝试其他方法")
                # 尝试直接点击选择器
                select_elem = self.wait.until(EC.element_to_be_clickable(self.LOGISTICS_STATUS_SELECT))
                select_elem.click()
                # 等待1秒，确保下拉框展开
                time.sleep(1)

            # 2. 查找并选择物流状态选项
            # 根据HTML结构，选项有title属性，例如title="待发货"
            option_locator = (By.XPATH,
                              f"//div[contains(@class,'ant-select-dropdown')]//div[@title='{status}' and contains(@class,'ant-select-item-option')]")

            try:
                # 等待选项可点击
                option_elem = self.wait.until(EC.element_to_be_clickable(option_locator))
                self.logger.info(f"🔍 找到物流状态选项：{status}")

                # 点击选项
                option_elem.click()
                self.logger.info(f"✅ 选择物流状态：{status}")
                # 等待0.5秒，确保选择完成
                time.sleep(0.5)

                # 关闭下拉框（点击页面其他位置）
                self.driver.find_element(By.TAG_NAME, "body").click()
                # 等待0.3秒，确保下拉框关闭
                time.sleep(0.3)

            except Exception as e:
                self.logger.warning(f"⚠️ 使用title定位失败：{str(e)}，尝试使用文本内容定位")

                # 备用定位方式：通过选项文本内容
                option_text_locator = (By.XPATH,
                                       f"//div[contains(@class,'ant-select-dropdown')]//div[contains(@class,'ant-select-item-option') and .//div[contains(text(), '{status}')]]")

                try:
                    # 等待选项可点击
                    option_elem = self.wait.until(EC.element_to_be_clickable(option_text_locator))
                    self.logger.info(f"🔍 使用文本定位找到物流状态选项：{status}")

                    # 点击选项
                    option_elem.click()
                    self.logger.info(f"✅ 选择物流状态：{status}")
                    # 等待0.5秒，确保选择完成
                    time.sleep(0.5)

                    # 关闭下拉框
                    self.driver.find_element(By.TAG_NAME, "body").click()
                    # 等待0.3秒，确保下拉框关闭
                    time.sleep(0.3)

                except Exception as e2:
                    self.logger.error(f"❌ 两种定位方式都失败：{str(e2)}")

                    # 打印所有可用选项用于调试
                    all_options = self.driver.find_elements(By.XPATH,
                                                            "//div[contains(@class,'ant-select-dropdown')]//div[contains(@class,'ant-select-item-option')]")
                    self.logger.info(f"🔍 所有可用物流状态选项：")
                    for i, option in enumerate(all_options, 1):
                        title = option.get_attribute("title")
                        text = option.text.strip()
                        self.logger.info(f"  选项{i}: title='{title}', text='{text}'")

                    # 抛出异常：无法选择物流状态
                    raise Exception(f"无法选择物流状态：{status}")

            # 3. 验证选择是否成功
            try:
                # 等待物流状态选择器元素存在
                select_elem = self.wait.until(EC.presence_of_element_located(self.LOGISTICS_STATUS_SELECT))
                # 查找所有已选中的项
                selected_items = select_elem.find_elements(By.XPATH,
                                                           ".//span[contains(@class, 'ant-select-selection-item')]")

                if selected_items:
                    # 遍历所有已选中的项
                    for item in selected_items:
                        title = item.get_attribute("title")
                        # 如果状态在标题或文本中
                        if status in title or status in item.text:
                            self.logger.info(f"✅ 确认已选择物流状态：{status}")
                            break
            except Exception as e:
                self.logger.warning(f"⚠️ 验证选择结果失败：{str(e)}")

        except Exception as e:
            # 记录错误日志：选择物流状态失败
            self.logger.error(f"❌ 选择物流状态失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot(f"select_logistics_status_{status}_fail")
            # 抛出异常
            raise

    def clear_logistics_status_selection(self):
        """清除物流状态的选择（非关键清理操作，容错不抛异常）"""
        try:
            # 先尝试查找物流状态选择器，找不到也没关系
            try:
                select_elem = self.wait.until(EC.presence_of_element_located(self.LOGISTICS_STATUS_SELECT), timeout=3)
            except:
                self.logger.info("🔹 未找到物流状态选择器，可能无需清除")
                return

            # 查找已选择的项并移除
            try:
                selected_items = select_elem.find_elements(By.XPATH,
                                                           ".//span[contains(@class, 'ant-select-selection-item-remove')]")

                if selected_items:
                    self.logger.info(f"🔹 找到{len(selected_items)}个已选择的物流状态，准备清除")
                    # 遍历所有已选择的项
                    for item in selected_items:
                        try:
                            # 使用JavaScript点击移除按钮，更稳定
                            self.driver.execute_script("arguments[0].click();", item)
                            # 等待0.2秒，确保移除完成
                            time.sleep(0.2)
                        except Exception as e:
                            self.logger.debug(f"⚠️ 移除单个选项失败（非关键）：{str(e)}")
                            continue

                    self.logger.info("✅ 清除物流状态选择完成")
                else:
                    self.logger.info("🔹 没有已选择的物流状态，无需清除")

                # 等待0.5秒，确保清除完成
                time.sleep(0.5)

            except Exception as e:
                self.logger.debug(f"⚠️ 查找或移除已选择项失败（非关键）：{str(e)}")

        except Exception as e:
            # 清理操作失败只记录debug日志，不影响测试流程
            self.logger.debug(f"⚠️ 清除物流状态选择操作出现问题：{str(e)}")

    def click_search(self):
        """点击查询按钮"""
        try:
            # 先按ESC关闭可能打开的下拉框
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            # 等待0.3秒，确保ESC键生效
            time.sleep(0.3)

            # 使用JavaScript点击查询按钮
            search_elem = self.wait.until(EC.element_to_be_clickable(self.SEARCH_BUTTON))
            self.driver.execute_script("arguments[0].click();", search_elem)
            self.logger.info("🔹 点击「查询」按钮，执行筛选")

            # 等待表格加载，确保数据刷新
            self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 额外等待2秒，处理数据渲染
            time.sleep(2)
        except Exception as e:
            # 记录错误日志：点击查询按钮失败
            self.logger.error(f"❌ 点击查询按钮失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("click_search_fail")
            # 抛出异常
            raise

    def click_reset(self):
        """点击重置按钮"""
        try:
            # 等待重置按钮可点击
            reset_elem = self.wait.until(EC.element_to_be_clickable(self.RESET_BUTTON))
            # 点击重置按钮
            reset_elem.click()
            self.logger.info("🔹 点击「重置」按钮，清空所有筛选条件")
            # 等待1秒，等待重置完成
            time.sleep(1)
        except Exception as e:
            # 记录错误日志：点击重置按钮失败
            self.logger.error(f"❌ 点击重置按钮失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("click_reset_fail")
            # 抛出异常
            raise

    # ====================== 结果校验/辅助方法 ======================
    def get_element_attribute(self, locator: tuple, attr_name: str) -> str:
        """
        获取元素属性值
        :param locator: 元素定位符二元组（By.XXX, 表达式）
        :param attr_name: 属性名（如：value、class、placeholder）
        :return: 元素属性值（字符串，默认空字符串）
        """
        try:
            # 等待元素可见
            elem = self.wait.until(EC.visibility_of_element_located(locator))
            # 获取属性值，如果没有则返回空字符串
            attr_value = elem.get_attribute(attr_name) or ""
            # 记录日志：获取元素属性值成功
            self.logger.info(f"🔹 获取元素{locator}的{attr_name}属性值：{attr_value.strip()}")
            # 返回属性值（去除空白字符）
            return attr_value.strip()
        except (TimeoutException, NoSuchElementException):
            # 记录警告日志：获取元素属性失败（超时或元素不存在）
            self.logger.warning(f"⚠️ 获取元素属性失败（元素不存在）：{locator}")
            # 返回空字符串
            return ""
        except Exception as e:
            # 记录警告日志：获取元素属性失败（其他异常）
            self.logger.warning(f"⚠️ 获取元素属性失败：{str(e)}")
            # 返回空字符串
            return ""



    def get_table_data(self, field_or_locator: Union[str, tuple] = None) -> List[str]:
        """
        提取表格中的指定单元格数据列表
        :param field_or_locator: 可选，字段名字符串（如"订单编号"）或定位符二元组，默认提取订单编号
        :return: 提取的数据列表（字符串列表）
        """

        try:
            # 1. 确定要提取的字段名
            target_field = None
            if field_or_locator is None:
                # 默认提取订单编号
                target_field = "订单编号"
            elif isinstance(field_or_locator, str):
                # 如果是字符串，直接使用
                target_field = field_or_locator

            # 2. 定位表格主体，获取所有数据行
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 先尝试通过class定位行，失败则直接定位tr
            rows = tbody_elem.find_elements(By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")
            if not rows:
                rows = tbody_elem.find_elements(By.XPATH, ".//tr")
            self.logger.info(f"✅ 找到{len(rows)}条数据行")

            # 3. 遍历行，提取指定字段的数据
            # 创建空列表用于存储数据
            data_list = []
            # 遍历所有行
            for row in rows:
                try:
                    # 使用get_table_rows方法的方式提取数据
                    cells = row.find_elements(By.TAG_NAME, "td")
                    # 遍历每个单元格
                    for cell_idx, cell in enumerate(cells):
                        # 获取字段名（data-label属性或列索引）
                        field_name = cell.get_attribute("data-label") or f"列{cell_idx+1}"
                        # 获取单元格文本
                        cell_text = cell.text.strip()

                        # 打印详细信息用于调试
                        self.logger.info(f"单元格信息：data-label='{field_name}', 文本='{cell_text}'")

                        # 如果是特定字段，直接获取对应列的数据
                        # 商品名称在第5列（索引4）
                        if target_field == "商品名称" and cell_idx == 4 and cell_text:
                            data_list.append(cell_text)
                            self.logger.info(f"📋 从第5列添加商品名称：{cell_text}")
                            break
                        # 订单编号在第2列（索引1）
                        if target_field == "订单编号" and cell_idx == 1 and cell_text:
                            data_list.append(cell_text)
                            self.logger.info(f"📋 从第2列添加订单编号：{cell_text}")
                            break
                        # 支付状态在第15列（索引14）
                        if target_field == "支付状态" and cell_idx == 14 and cell_text:
                            data_list.append(cell_text)
                            self.logger.info(f"📋 从第15列添加支付状态：{cell_text}")
                            break

                        # 正常字段匹配逻辑
                        if target_field and field_name:
                            # 如果目标字段在字段名中
                            if target_field in field_name:
                                if cell_text:
                                    # 将单元格文本添加到列表
                                    data_list.append(cell_text)
                                    self.logger.info(f"📋 添加数据：{cell_text}")
                                break

                        # 特殊处理：付款方式 - 只提取包含付款方式关键词的文本
                        if target_field == "付款方式" and cell_text:
                            # 付款方式关键词列表
                            payment_keywords = ["货到付款", "款到发货", "定金", "全款", "账期"]
                            # 检查单元格文本是否包含任何付款方式关键词
                            if any(keyword in cell_text for keyword in payment_keywords):
                                data_list.append(cell_text)
                                self.logger.info(f"📋 添加付款方式数据：{cell_text}")
                                break
                    # 如果是直接使用定位符的情况
                    if isinstance(field_or_locator, tuple) and len(field_or_locator) == 2:
                        # 使用定位符查找单元格
                        cell_elem = row.find_element(*field_or_locator)
                        # 获取单元格文本
                        cell_text = cell_elem.text.strip()
                        if cell_text:
                            # 将单元格文本添加到列表
                            data_list.append(cell_text)
                except NoSuchElementException:
                    self.logger.warning(f"当前行未找到目标单元格，跳过")
                    continue
                except Exception as e:
                    self.logger.warning(f"当前行提取数据失败：{str(e)}，跳过")
                    continue

            # 记录成功的日志
            self.logger.info(f"✅ 成功提取{target_field}数据列表：{data_list}")
            # 返回数据列表
            return data_list
        except Exception as e:
            # 记录错误日志：提取表格数据失败
            self.logger.error(f"❌ 提取表格数据失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("get_table_data_fail")
            # 返回空列表
            return []

    def get_table_rows(self) -> List[Dict]:
        """
        获取表格所有行数据
        :return: 行数据列表（每个元素是字典，key为表头，value为单元格文本）
        """
        # 创建空列表用于存储行数据
        rows_data = []
        try:
            # 定位表格主体
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 获取所有数据行
            rows = tbody_elem.find_elements(By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")
            if not rows:
                rows = tbody_elem.find_elements(By.XPATH, ".//tr")

            # 遍历行，构建字典
            for row in rows:
                # 获取行中的所有单元格
                cells = row.find_elements(By.TAG_NAME, "td")
                # 创建字典用于存储当前行的数据
                row_dict = {}
                # 遍历每个单元格
                for cell in cells:
                    # 获取data-label属性作为字段名
                    field_name = cell.get_attribute("data-label") or f"列{cells.index(cell)+1}"
                    # 将单元格文本存储到字典中
                    row_dict[field_name] = cell.text.strip()
                # 将行字典添加到列表中
                rows_data.append(row_dict)

            # 记录成功的日志
            self.logger.info(f"✅ 提取表格数据完成，共{len(rows_data)}行")
            # 返回行数据列表
            return rows_data
        except Exception as e:
            # 记录错误日志：提取表格数据失败
            self.logger.error(f"❌ 提取表格数据失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("get_table_rows_fail")
            # 返回空列表
            return []

    def is_list_empty(self) -> bool:
        """
        判断列表是否为空
        :return: True（空）/False（非空）
        """
        try:
            # 尝试查找无数据提示
            empty_text_locator = (By.XPATH, "//div[contains(@class,'el-empty__text') and contains(text(),'暂无数据')]")
            # 等待无数据提示元素可见
            self.wait.until(EC.visibility_of_element_located(empty_text_locator))
            self.logger.info("✅ 列表显示「暂无数据」")
            # 返回True（列表为空）
            return True
        except TimeoutException:
            # 超时=无暂无数据提示=列表有数据
            # 返回False（列表非空）
            return False
        except Exception as e:
            # 记录错误日志：判断列表是否为空失败
            self.logger.error(f"❌ 判断列表是否为空失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("is_list_empty_fail")
            # 返回False（默认列表非空）
            return False

    def check_filter_result(self, filter_cond: Dict, expect_empty: bool = False) -> bool:
        """
        校验筛选结果是否符合预期
        :param filter_cond: 筛选条件字典（key为字段名，value为预期值）
        :param expect_empty: 是否预期结果为空（默认False）
        :return: True（符合预期）/False（不符合）
        """
        try:
            # 如果预期为空
            if expect_empty:
                # 检查列表是否为空
                if self.is_list_empty():
                    # 记录成功的日志：筛选结果符合预期（无数据）
                    self.logger.info("✅ 筛选结果符合预期：无数据")
                    # 返回True
                    return True
                else:
                    # 记录错误日志：筛选结果不符合预期（预期无数据，但实际有数据）
                    self.logger.error("❌ 筛选结果不符合预期：预期无数据，但实际有数据")
                    # 返回False
                    return False

            # 预期非空：提取行数据并匹配筛选条件
            # 获取所有行数据
            rows = self.get_table_rows()
            # 如果没有数据
            if not rows:
                # 记录错误日志：筛选结果不符合预期（预期有数据，但实际无数据）
                self.logger.error("❌ 筛选结果不符合预期：预期有数据，但实际无数据")
                # 返回False
                return False

            # 统计匹配的行数
            match_count = 0
            # 遍历所有行
            for row in rows:
                # 默认匹配
                match = True
                # 遍历筛选条件
                for key, value in filter_cond.items():
                    # 如果行中不包含该字段或字段值不包含预期值
                    if key not in row or value not in row[key]:
                        # 不匹配
                        match = False
                        # 跳出循环
                        break
                # 如果匹配
                if match:
                    # 增加匹配计数
                    match_count += 1

            # 如果有匹配的行
            if match_count > 0:
                # 记录成功的日志：筛选结果符合预期
                self.logger.info(f"✅ 筛选结果符合预期：共匹配{match_count}行数据")
                # 返回True
                return True
            else:
                # 记录错误日志：筛选结果不符合预期（无匹配条件的行）
                self.logger.error("❌ 筛选结果不符合预期：无匹配条件的行")
                # 返回False
                return False
        except Exception as e:
            # 记录错误日志：校验筛选结果失败
            self.logger.error(f"❌ 校验筛选结果失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("check_filter_result_fail")
            # 返回False
            return False



    def get_payment_method_options(self) -> List[str]:
        """
        获取付款方式下拉框所有选项
        :return: 付款方式列表
        """
        try:
            # 打开付款方式下拉框
            self.open_payment_method_select()

            # 查找所有选项
            options = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-select-dropdown')]//div[contains(@class,'ant-select-item')]")
            # 提取选项文本
            option_names = [opt.text.strip() for opt in options if opt.text.strip()]
            # 记录成功的日志
            self.logger.info(f"✅ 获取付款方式选项：{option_names}")
            # 返回选项列表
            return option_names
        except Exception as e:
            # 记录警告日志：获取付款方式选项失败
            self.logger.warning(f"⚠️ 获取付款方式选项失败：{str(e)}")
            # 返回空列表
            return []

    def input_order_start_date(self, date_str: str):
        """
        设置下单时间开始日期
        :param date_str: 日期字符串，格式如 2026-01-09
        """
        try:
            # 使用JavaScript设置日期
            # 等待下单时间开始日期输入框可点击
            start_input = self.wait.until(EC.element_to_be_clickable(self.ORDER_START_DATE))
            # 执行JavaScript设置日期值
            self.driver.execute_script(f"arguments[0].value = '{date_str}';", start_input)
            self.logger.info(f"🔹 设置下单时间开始日期：{date_str}")
            # 等待0.3秒，确保设置完成
            time.sleep(0.3)

            # 触发change事件
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", start_input)
        except Exception as e:
            # 记录错误日志：设置下单时间开始日期失败
            self.logger.error(f"❌ 设置下单时间开始日期失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("input_order_start_date_fail")
            # 抛出异常
            raise


    def input_logistics_start_date(self, date_str: str):
        """
        设置最晚物流时效开始日期
        :param date_str: 日期字符串，格式如 2026-01-09
        """
        try:
            # 使用JavaScript设置日期
            # 等待最晚物流时效开始日期输入框可点击
            start_input = self.wait.until(EC.element_to_be_clickable(self.LOGISTICS_START_DATE))
            # 执行JavaScript设置日期值
            self.driver.execute_script(f"arguments[0].value = '{date_str}';", start_input)
            self.logger.info(f"🔹 设置最晚物流时效开始日期：{date_str}")
            # 等待0.3秒，确保设置完成
            time.sleep(0.3)

            # 触发change事件
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", start_input)
        except Exception as e:
            # 记录错误日志：设置最晚物流时效开始日期失败
            self.logger.error(f"❌ 设置最晚物流时效开始日期失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("input_logistics_start_date_fail")
            # 抛出异常
            raise

    def close_date_picker(self):
        """关闭日期选择面板"""
        try:
            # 按ESC键关闭日期面板
            body = self.driver.find_element(By.TAG_NAME, "body")
            body.send_keys(Keys.ESCAPE)
            # 等待0.5秒，确保ESC键生效
            time.sleep(0.5)
            self.logger.info("🔹 关闭日期选择面板")
        except Exception as e:
            # 记录警告日志：关闭日期面板时出现小问题
            self.logger.warning(f"关闭日期面板时出现小问题：{str(e)}")

    def open_order_start_date(self):
        """打开下单时间开始日期选择面板"""
        try:
            # 等待下单时间开始日期输入框可点击
            start_input = self.wait.until(EC.element_to_be_clickable(self.ORDER_START_DATE))
            # 点击输入框，打开日期选择面板
            start_input.click()
            self.logger.info("🔹 打开下单时间开始日期选择面板")
            # 等待1秒，等待日期面板完全展开
            time.sleep(1)
        except Exception as e:
            # 记录错误日志：打开下单时间开始日期面板失败
            self.logger.error(f"❌ 打开下单时间开始日期面板失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("open_order_start_date_fail")
            # 抛出异常
            raise

    def open_logistics_start_date(self):
        """打开最晚物流时效开始日期选择面板"""
        try:
            # 等待最晚物流时效开始日期输入框可点击
            start_input = self.wait.until(EC.element_to_be_clickable(self.LOGISTICS_START_DATE))
            # 点击输入框，打开日期选择面板
            start_input.click()
            self.logger.info("🔹 打开最晚物流时效开始日期选择面板")
            # 等待1秒，等待日期面板完全展开
            time.sleep(1)
        except Exception as e:
            # 记录错误日志：打开最晚物流时效开始日期面板失败
            self.logger.error(f"❌ 打开最晚物流时效开始日期面板失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("open_logistics_start_date_fail")
            # 抛出异常
            raise

    def is_future_date_disabled_in_order_picker(self, year, month, day):
        """
        检查下单时间日期选择器中，指定的未来日期是否被禁用
        :param year: 年
        :param month: 月
        :param day: 日
        :return: True如果被禁用，False如果可用
        """
        try:
            # 首先导航到正确的年月
            self._navigate_to_month_in_picker(year, month, is_order_picker=True)

            # 查找指定日期的单元格
            day_locator = (By.XPATH,
                           f"//div[contains(@class,'ant-picker-dropdown') and contains(@class,'ant-picker-dropdown-placement-bottomLeft')]//td[@title='{year}-{month:02d}-{day:02d}']")

            # 等待日期单元格存在
            day_element = self.wait.until(EC.presence_of_element_located(day_locator))

            # 检查元素是否被禁用
            disabled = "disabled" in day_element.get_attribute("class") or \
                       "ant-picker-cell-disabled" in day_element.get_attribute("class")

            self.logger.info(f"🔍 下单时间日期选择器中，{year}-{month:02d}-{day:02d} 禁用状态：{disabled}")
            # 返回禁用状态
            return disabled
        except Exception as e:
            # 记录警告日志：检查下单时间未来日期禁用状态失败
            self.logger.warning(f"⚠️ 检查下单时间未来日期禁用状态失败：{str(e)}")
            # 返回False（默认不禁用）
            return False

    def is_future_date_disabled_in_logistics_picker(self, year, month, day):
        """
        检查最晚物流时效日期选择器中，指定的未来日期是否被禁用
        :param year: 年
        :param month: 月
        :param day: 日
        :return: True如果被禁用，False如果可用
        """
        try:
            # 首先导航到正确的年月
            self._navigate_to_month_in_picker(year, month, is_order_picker=False)

            # 查找指定日期的单元格
            day_locator = (By.XPATH,
                           f"//div[contains(@class,'ant-picker-dropdown') and contains(@class,'ant-picker-dropdown-placement-bottomLeft')]//td[@title='{year}-{month:02d}-{day:02d}']")

            # 等待日期单元格存在
            day_element = self.wait.until(EC.presence_of_element_located(day_locator))

            # 检查元素是否被禁用
            disabled = "disabled" in day_element.get_attribute("class") or \
                       "ant-picker-cell-disabled" in day_element.get_attribute("class")

            self.logger.info(f"🔍 最晚物流时效日期选择器中，{year}-{month:02d}-{day:02d} 禁用状态：{disabled}")
            # 返回禁用状态
            return disabled
        except Exception as e:
            # 记录警告日志：检查最晚物流时效未来日期禁用状态失败
            self.logger.warning(f"⚠️ 检查最晚物流时效未来日期禁用状态失败：{str(e)}")
            # 返回False（默认不禁用）
            return False

    def _navigate_to_month_in_picker(self, year, month, is_order_picker=True):
        """
        导航到指定的年月
        :param year: 年
        :param month: 月
        :param is_order_picker: 是否是下单时间选择器
        """
        try:
            # 等待日期面板出现
            picker_dropdown_locator = (By.CLASS_NAME, "ant-picker-dropdown")
            self.wait.until(EC.visibility_of_element_located(picker_dropdown_locator))

            # 点击年月选择器
            year_month_locator = (By.CLASS_NAME, "ant-picker-header-super-prev-btn")
            try:
                # 先尝试点击超级上一年按钮，快速回到当前年份附近
                super_prev_btn = self.driver.find_element(*year_month_locator)
                super_prev_btn.click()
                # 等待0.5秒，确保点击完成
                time.sleep(0.5)
            except:
                # 如果点击超级上一年按钮失败，继续执行
                pass

            # 点击年月显示区域，打开年月选择面板
            header_view_locator = (By.CLASS_NAME, "ant-picker-header-view")
            header_view = self.wait.until(EC.element_to_be_clickable(header_view_locator))
            header_view.click()
            # 等待0.5秒，确保点击完成
            time.sleep(0.5)

            # 选择年份
            year_locator = (By.XPATH, f"//div[contains(@class,'ant-picker-year-panel')]//td[contains(@title,'{year}')]")
            year_element = self.wait.until(EC.element_to_be_clickable(year_locator))
            year_element.click()
            # 等待0.5秒，确保点击完成
            time.sleep(0.5)

            # 选择月份
            month_locator = (By.XPATH,
                             f"//div[contains(@class,'ant-picker-month-panel')]//td[contains(@title,'{year}-{month:02d}')]")
            month_element = self.wait.until(EC.element_to_be_clickable(month_locator))
            month_element.click()
            # 等待0.5秒，确保点击完成
            time.sleep(0.5)

            self.logger.info(f"🔍 已导航到 {year}年{month}月")

        except Exception as e:
            # 记录错误日志：导航到指定年月失败
            self.logger.error(f"❌ 导航到指定年月失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("navigate_to_month_fail")
            # 抛出异常
            raise




    def _select_date_in_picker(self, year, month, day, picker_type):
        """
        在日期选择器中选择指定日期
        :param year: 年
        :param month: 月
        :param day: 日
        :param picker_type: 选择器类型，'order'或'logistics'
        """
        try:
            # 导航到正确的年月
            is_order_picker = (picker_type == "order")
            self._navigate_to_month_in_picker(year, month, is_order_picker)

            # 选择日期
            day_locator = (By.XPATH,
                           f"//div[contains(@class,'ant-picker-dropdown')]//td[@title='{year}-{month:02d}-{day:02d}']")

            # 等待日期单元格可点击
            day_element = self.wait.until(EC.element_to_be_clickable(day_locator))
            # 点击日期单元格
            day_element.click()

            self.logger.info(f"🔹 在{picker_type}日期选择器中选择了 {year}-{month:02d}-{day:02d}")
            # 等待0.5秒，确保点击完成
            time.sleep(0.5)

        except Exception as e:
            # 记录错误日志：在日期选择器中选择日期失败
            self.logger.error(f"❌ 在{picker_type}日期选择器中选择日期失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot(f"select_date_in_{picker_type}_picker_fail")
            # 抛出异常
            raise


    def check_date_disabled_status(self, date_str, is_order_picker=True):
        """
            检查指定日期在日期选择器中是否被禁用
            :param date_str: 日期字符串，如"2026-01-09"
            :param is_order_picker: 是否是下单时间选择器
            :return: True如果被禁用，False如果可用
            """
        try:
            # 打开对应的日期选择器
            if is_order_picker:
                # 打开下单时间日期选择器
                self.open_order_start_date()
                self.logger.info(f"🔍 检查下单时间日期选择器中 {date_str} 的禁用状态")
            else:
                # 打开最晚物流时效日期选择器
                self.open_logistics_start_date()
                self.logger.info(f"🔍 检查最晚物流时效日期选择器中 {date_str} 的禁用状态")

            # 等待日期面板出现
            time.sleep(1)

            # 查找指定日期的单元格
            day_cell_locator = (By.XPATH,
                                f"//td[contains(@class,'ant-picker-cell') and @title='{date_str}']")

            # 等待日期单元格存在
            day_cell = self.wait.until(EC.presence_of_element_located(day_cell_locator))

            # 检查是否被禁用
            class_attr = day_cell.get_attribute("class")
            is_disabled = "ant-picker-cell-disabled" in class_attr

            self.logger.info(f"🔍 日期 {date_str} 的class属性：{class_attr}")
            self.logger.info(f"🔍 是否被禁用：{is_disabled}")

            # 关闭日期面板
            self.close_date_picker()

            # 返回禁用状态
            return is_disabled

        except Exception as e:
            # 记录警告日志：检查日期禁用状态失败
            self.logger.warning(f"⚠️ 检查日期禁用状态失败：{str(e)}")
            # 尝试关闭日期面板
            try:
                self.close_date_picker()
            except:
                pass
            # 返回False（默认不禁用）
            return False

    def get_logistics_status_data(self) -> List[str]:
        """
        专门提取物流状态数据
        :return: 物流状态字符串列表
        """
        try:
            # 定位表格主体
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.TABLE_BODY))
            # 获取所有数据行
            rows = tbody_elem.find_elements(By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")
            if not rows:
                rows = tbody_elem.find_elements(By.XPATH, ".//tr")

            self.logger.info(f"✅ 找到{len(rows)}条数据行")

            # 创建空列表用于存储物流状态数据
            logistics_status_list = []

            # 遍历所有行
            for row_idx, row in enumerate(rows, 1):
                try:
                    # 获取所有单元格
                    cells = row.find_elements(By.TAG_NAME, "td")

                    # 根据日志，物流状态在第16列（索引15）
                    if len(cells) >= 16:
                        # 获取物流状态单元格（第16列，索引15）
                        logistics_cell = cells[15]
                        # 获取单元格文本
                        cell_text = logistics_cell.text.strip()

                        # 获取data-label属性用于调试
                        data_label = logistics_cell.get_attribute("data-label") or f"列{len(cells)}"

                        self.logger.info(f"  行{row_idx} - data-label='{data_label}', 物流状态文本='{cell_text}'")

                        # 如果单元格文本不为空
                        if cell_text:
                            # 将物流状态文本添加到列表
                            logistics_status_list.append(cell_text)
                    else:
                        self.logger.warning(f"⚠️ 第{row_idx}行单元格数量不足：{len(cells)}")

                except Exception as e:
                    self.logger.warning(f"第{row_idx}行提取物流状态失败：{str(e)}")
                    continue

            # 记录成功的日志
            self.logger.info(f"✅ 成功提取物流状态数据列表：{logistics_status_list}")
            # 返回物流状态数据列表
            return logistics_status_list

        except Exception as e:
            # 记录警告日志：提取物流状态数据失败
            self.logger.warning(f"⚠️ 提取物流状态数据失败：{str(e)}")
            # 返回空列表
            return []