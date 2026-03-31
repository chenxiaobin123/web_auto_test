"""
发货委托书页面对象文件
核心作用：
1. 把发货委托书页面的所有元素定位、操作逻辑封装成类和方法
2. 测试用例直接调用这些方法，不用重复写元素定位和操作代码
3. 新手友好：每一行代码都有详细注释，解释"做什么"和"为什么这么做"
适用场景：自动化测试中操作「发货委托书」相关页面（配送管理→详情页→生成委托书→签章等流程）
"""

# ===================== 第一步：导入必要的工具库 =====================
# 导入selenium的By类：用于指定元素定位方式（比如XPATH、CSS_SELECTOR、ID等）
from selenium.webdriver.common.by import By
# 导入selenium的等待条件：用于设置"元素可见/可点击"等等待规则（避免操作未加载的元素）
from selenium.webdriver.support import expected_conditions as EC
# 导入selenium的超时异常类：专门捕获"等待元素超时"的错误
from selenium.common.exceptions import TimeoutException
# 导入selenium的显式等待类：用于设置等待时间和等待条件（核心：解决页面加载延迟问题）
from selenium.webdriver.support.wait import WebDriverWait

# 导入自定义的基础页面类：所有页面对象都继承这个类，包含通用操作（比如点击、输入、截图等）
from .base_page import BasePage
# 导入自定义的日志工具：用于打印操作日志（方便调试、查看执行过程、定位问题）
from ..utils.logger_utils import logger
# 导入自定义的配置工具：用于读取配置文件（比如测试环境的网址、账号等）
from ..utils.config_utils import get_config
# 导入时间模块：用于设置短暂等待（适配页面渲染、弹窗加载等场景）
import time

# ===================== 第二步：定义页面对象类 =====================
class ShipAuthorizationPage(BasePage):
    """
    发货委托书页面对象类（继承BasePage基础页面类）
    覆盖流程：
    1. 左侧导航栏进入配送管理
    2. 订单号搜索
    3. 进入配送详情页
    4. 生成发货委托书弹窗操作（选商品、选地址）
    5. 提交表单、电子签章
    6. 删除发货记录（还原订单状态）
    新手提示：类里的变量是"元素定位器"，方法是"操作逻辑"
    """

    # ===================== 左侧导航栏元素定位器 =====================
    # 配送管理菜单按钮（左侧导航栏，物流中心下的选项）
    # 定位方式：XPATH → 匹配class为menu-title且文本是"配送管理"的span标签（精准定位）
    DELIVERY_MANAGE_MENU = (By.XPATH,"//span[@class='menu-title' and text()='配送管理']")
    # 配送管理页面标题（验证是否进入正确页面）
    # 定位方式：XPATH → 匹配role为tab且包含"配送管理"文本的div标签
    DELIVERY_MANAGE_PAGE_TITLE = (By.XPATH, "//div[@role='tab' and .//div[text()='配送管理']]")

    # ===================== 订单号搜索相关元素定位器 =====================
    # 订单号搜索输入框
    # 定位方式：XPATH → 匹配placeholder包含"请输入订单编号"的input标签（兼容不同占位符写法）
    ORDER_NO_SEARCH_INPUT = (By.XPATH, "//input[contains(@placeholder, '请输入订单编号')]")
    # 搜索确认按钮（输入订单号后点击）
    # 定位方式：XPATH → 匹配包含"查 询"文本的按钮（兼容按钮样式变化）
    SEARCH_CONFIRM_BTN = (By.XPATH, "//button[.//span/text()='查 询']")
    # 搜索结果标识（验证是否找到目标订单）
    # 定位方式：XPATH → 占位符{order_no}，使用时替换成实际订单号（动态定位）
    SEARCH_RESULT_ORDER_NO = (By.XPATH, "//tr[contains(@class, 'ant-table-row')]//td//div[contains(., '{order_no}')]")
    # 无搜索结果提示（搜索不到订单时显示）
    # 定位方式：XPATH → 匹配class为empty-table-custom_text且文本是"暂无数据"的div
    NO_SEARCH_RESULT_TIP = (By.XPATH, "//div[contains(text(), '暂无数据')]")

    # ===================== 配送详情页入口元素定位器 =====================
    # 配送管理详情页标题（验证是否进入详情页）
    # 定位方式：XPATH → 匹配class包含tab-text active且文本含"配送管理详情"的div
    DELIVERY_DETAIL_TITLE = (By.XPATH, "//div[contains(@class, 'tab-text active ant-dropdown-trigger') and contains(text(), '配送管理详情')]")
    # 生成发货委托书按钮（详情页核心按钮）
    # 定位方式：XPATH → 匹配包含"生成发货委托书"文本的按钮（用contains兼容按钮样式变化）
    GENERATE_SHIP_BTN = (By.XPATH, "//button[contains(.//span/text(), '生成发货委托书')]")

    # ===================== 发货委托书弹窗核心元素定位器 =====================
    # 发货委托书弹窗容器（所有弹窗内元素都基于这个容器定位，避免全局干扰）
    # 定位方式：XPATH → 匹配class含ant-modal-content且包含"发货委托书信息确认"的div
    SHIP_POPUP_CONTAINER = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//div[text()='发货委托书信息确认']]")
    # 发货委托书弹窗标题（验证弹窗是否弹出）
    # 定位方式：XPATH → 基于弹窗容器定位标题（避免和其他弹窗混淆）
    SHIP_POPUP_TITLE = (By.XPATH, f"{SHIP_POPUP_CONTAINER[1]}//div[contains(text(), '发货委托书信息确认')]")
    # 无电子签署权限的错误提示（无权限时显示）
    # 定位方式：XPATH → 匹配Ant Design错误消息组件且文本含"您暂无【电子签署】权限"
    NO_AUTH_ERROR = (By.XPATH, "//div[contains(@class, 'ant-message-error')]//span[contains(text(), '您暂无【电子签署】权限')]")

    # ===================== 商品选择相关定位器（兼容嵌套结构） =====================
    # 发货商品标签（定位父容器的锚点）
    # 定位方式：XPATH → 基于弹窗容器找包含"发货商品"的label标签
    SHIP_GOODS_LABEL = (By.XPATH, f"{SHIP_POPUP_CONTAINER[1]}//label[contains(text(), '发货商品')]")

    # 发货商品输入框备选1（直接定位input）
    SHIP_GOODS_INPUT_1 = (By.XPATH, f"{SHIP_POPUP_CONTAINER[1]}//div[contains(text(), '发货商品')]/following::input[1]")
    # 发货商品输入框备选2（下拉框内的input）
    SHIP_GOODS_INPUT_2 = (By.XPATH, f"{SHIP_POPUP_CONTAINER[1]}//div[contains(@class, 'ant-select-selector')]//input")

    # 核心优化：基于标签的父容器找下拉框（避免嵌套层级变化导致定位失败）
    # 逻辑：先找"发货商品"标签的父容器（ant-form-item），再在容器内找下拉框
    SHIP_GOODS_DROPDOWN = (By.XPATH,
                           f"{SHIP_POPUP_CONTAINER[1]}//label[contains(text(), '发货商品')]/ancestor::div[contains(@class, 'ant-form-item')]//div[contains(@class, 'ant-select-selector')]")

    # 选中商品文本（验证是否选对商品）
    # 逻辑：在"发货商品"标签的父容器内找选中项文本
    SHIP_GOODS_SELECTED_ITEM = (By.XPATH,
                                f"{SHIP_POPUP_CONTAINER[1]}//label[contains(text(), '发货商品')]/ancestor::div[contains(@class, 'ant-form-item')]//span[contains(@class, 'ant-select-selection-item')]")

    # 下拉选项（所有可选/不可选商品）
    # 定位方式：XPATH → 匹配可见的下拉框容器内的选项（Ant Design下拉框默认挂载在body下）
    SHIP_GOODS_OPTION = (By.XPATH,
                         "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'visible')]//div[contains(@class, 'ant-select-item')]")

    # 置灰商品（不可选的商品）
    # 定位方式：XPATH → 匹配下拉框内带disabled类的选项
    SHIP_GOODS_DISABLED = (By.XPATH,
                           "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'visible')]//div[contains(@class, 'ant-select-item-disabled')]")

    # ===================== 地址选择相关元素定位器 =====================
    # 快速选择按钮（选地址的核心按钮）
    # 定位方式：XPATH → 匹配指定样式（边框/文字颜色）且文本是"快速选择"的按钮（精准定位）
    QUICK_SELECT_ADDRESS_BTN = (By.XPATH,
                                f"{SHIP_POPUP_CONTAINER[1]}//button["
                                "contains(@style, 'border-color: rgb(16, 99, 255)') and "
                                "contains(@style, 'color: rgb(16, 99, 255)') and "
                                ".//span[text()='快速选择']"
                                "]"
                                )

    # 地址选择弹窗（客户地址管理弹窗）
    # 定位方式：XPATH → 匹配class含ant-modal-content且包含"客户地址管理"的div
    ADDRESS_SELECT_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and contains(., '客户地址管理')]")

    # 地址弹窗的"确认"按钮
    # 定位方式：XPATH → 基于地址弹窗容器找"确 认"按钮（避免全局干扰）
    ADDRESS_POPUP_CONFIRM_BTN = (By.XPATH, f"{ADDRESS_SELECT_POPUP[1]}//button[.//span[text()='确 认']]")

    # 配送地址显示元素（验证地址是否选成功）
    # 定位方式：XPATH → 匹配选中项文本且不是"请选择"的span
    DELIVERY_ADDRESS_DISPLAY = (By.XPATH,
                                f"{SHIP_POPUP_CONTAINER[1]}//span[contains(@class, 'ant-select-selection-item') and not(contains(text(), '请选择'))]"
                                )

    # ===================== 提交相关元素定位器 =====================
    # 生成并预览按钮（弹窗提交按钮）
    # 定位方式：XPATH → 基于弹窗容器找"生成并预览"按钮（避免全局干扰）
    SUBMIT_BTN = (By.XPATH, f"{SHIP_POPUP_CONTAINER[1]}//button[.//span[text()='生成并预览']]")
    # 表单必填项错误提示（未填必填项时显示）
    # 定位方式：CSS_SELECTOR → 匹配Ant Design的错误提示类（更简洁）
    REQUIRED_TIPS = (By.CSS_SELECTOR,".ant-form-item-explain-error")

    # ===================== 签章弹窗定位器 =====================
    # 签章弹窗的iframe（电子签章页面嵌套在iframe里，必须先切换才能操作）
    SIGN_IFRAME =(By.CSS_SELECTOR, "iframe.iframe-modal-iframe")
    # 签章弹窗容器（通过标题"发货委托书签章"精准定位）
    SIGN_POPUP_CONTAINER = (By.XPATH, "//div[contains(text(), '发货委托书签章')]")

    # iframe内部的元素定位器（切换iframe后才能用）
    IFRAME_CONFIRM_SIGN_BTN = (By.XPATH, "//a[@id='confirmSubmit']")  # 确认签署按钮
    IFRAME_GET_VERIFY_CODE_BTN = (By.XPATH, "//span[@data-type='1' and text()='获取验证码' and not(ancestor::div[@id='smsWay'])]")  # 获取验证码按钮
    IFRAME_VERIFY_CODE_INPUT = (By.XPATH, "//div[@id='smspanel']//input[@id='smsval']")  # 验证码输入框
    IFRAME_VERIFY_CODE_CONFIRM_BTN = (By.XPATH,
                                      "//a[text()='确认' and contains(@class, 'en_sms_confirm') and not(ancestor::div[@id='smsWay'])]")  # 验证码确认按钮
    IFRAME_CLOSE_BTN = (By.XPATH, "/html/body/div[7]/div/div[2]/div/div[2]/button/span")  # iframe关闭按钮

    # ===================== 删除发货相关定位器 =====================
    # 删除确认弹窗（点击删除后弹出）
    DELETE_CONFIRM_POPUP = (By.XPATH, "//span[@class='ant-modal-confirm-title' and text()='确定删除该批次发货？']")
    # 删除确认按钮（弹窗内）
    DELETE_CONFIRM_BTN = (By.XPATH, "//button[.//span[text()='确认删除']]")
    # 删除成功提示（验证删除是否成功）
    DELETE_SUCCESS_TIP = (By.XPATH, "//div[contains(@class, 'ant-message-success')]//span[text()='删除成功']")

    # ===================== 类初始化方法（创建对象时自动执行） =====================
    def __init__(self, driver):
        """
        初始化方法：给页面对象绑定浏览器驱动、日志、配置
        :param driver: selenium的浏览器驱动对象（比如ChromeDriver）
        新手提示：__init__是类的构造方法，创建对象时第一个执行
        """
        # 调用父类（BasePage）的初始化方法（继承通用操作）
        super().__init__(driver)
        # 给当前类绑定日志对象（用于打印日志）
        self.logger = logger
        # 读取配置文件（比如测试环境网址）
        self.config = get_config()
        # 从配置中获取测试环境的基础网址（备用）
        self.base_url = self.config.get('test_env', {}).get('base_url', '')

    # ===================== 左侧导航栏操作：进入配送管理 =====================
    def click_delivery_manage(self):
        """
        点击左侧导航栏的"配送管理"，进入配送管理页面
        新手提示：所有操作都加了异常处理+日志+截图，方便定位问题
        """
        try:
            # 调用BasePage的通用方法：点击"配送管理"按钮，等待5秒（超时则抛异常）
            self.click_element(self.DELIVERY_MANAGE_MENU, timeout=5)
            # 显式等待：直到"配送管理页面标题"可见（验证是否进入正确页面）
            self.wait.until(EC.visibility_of_element_located(self.DELIVERY_MANAGE_PAGE_TITLE))
            # 打印成功日志（✅ 标识成功，方便看日志）
            self.logger.info("✅ 成功进入配送管理页面")
        except TimeoutException:
            # 捕获超时异常：打印错误日志
            self.logger.error("❌ 点击配送管理按钮失败/页面未加载")
            # 调用BasePage的截图方法：保存失败截图，文件名是"click_delivery_manage_failed"
            self.take_screenshot("click_delivery_manage_failed")
            # 抛出异常：让测试用例感知到失败
            raise

    # ===================== 订单号搜索方法 =====================
    def search_order_by_order_no(self, order_no):
        """
        在配送管理页面，通过订单号搜索目标订单
        :param order_no: 要搜索的订单号（字符串）
        :return: True=找到订单，False=未找到订单
        新手提示：参数order_no是外部传入的订单号，方法内部动态替换定位器的占位符
        """
        try:
            # 先验证是否在配送管理页面：如果页面标题不可见，重新点击进入
            if not self.is_element_visible(self.DELIVERY_MANAGE_PAGE_TITLE):
                self.click_delivery_manage()

            # 调用BasePage的通用方法：清空搜索框并输入订单号
            self.clear_and_input(self.ORDER_NO_SEARCH_INPUT, order_no)
            # 打印日志：记录输入的订单号
            self.logger.info(f"📝 在配送管理页面输入订单号搜索：{order_no}")

            # 点击搜索确认按钮
            self.click_element(self.SEARCH_CONFIRM_BTN)
            self.logger.info("🔍 点击搜索按钮")

            # 增加搜索后的等待时间
            time.sleep(3)

            # 调试：打印当前页面URL和标题
            self.logger.info(f"🔍 当前页面URL: {self.driver.current_url}")
            self.logger.info(f"🔍 当前页面标题: {self.driver.title}")

            # 尝试多种定位方式查找订单
            try:
                # 动态替换定位器占位符：把{order_no}换成实际订单号
                target_order = (By.XPATH, self.SEARCH_RESULT_ORDER_NO[1].format(order_no=order_no))
                # 显式等待：直到搜索结果中的订单号可见（验证找到订单）
                self.wait.until(EC.visibility_of_element_located(target_order))
                self.logger.info(f"✅ 搜索成功，找到订单：{order_no}")
                return True  # 返回True表示找到订单
            except TimeoutException:
                # 尝试第二种定位方式：直接查找包含订单号的表格行
                try:
                    second_target = (By.XPATH, f"//tr//td[contains(text(), '{order_no}')] | //tr//td//div[contains(text(), '{order_no}')]")
                    self.wait.until(EC.visibility_of_element_located(second_target))
                    self.logger.info(f"✅ 搜索成功，通过备用定位器找到订单：{order_no}")
                    return True
                except TimeoutException:
                    # 捕获超时异常：检查是否显示"暂无数据"
                    try:
                        # 尝试多种方式查找暂无数据提示
                        no_data_locators = [
                            self.NO_SEARCH_RESULT_TIP,
                            (By.XPATH, "//span[contains(text(), '暂无数据')]"),
                            (By.XPATH, "//div[contains(@class, 'ant-empty')]//span[contains(text(), '暂无数据')]")
                        ]
                        no_data_found = False
                        for locator in no_data_locators:
                            if self.is_element_visible(locator):
                                no_data_found = True
                                break
                        if no_data_found:
                            self.logger.warning(f"⚠️  搜索失败，未找到订单：{order_no}")
                            return False  # 返回False表示未找到
                        else:
                            # 调试：打印页面上所有可见的文本，帮助定位问题
                            self.logger.info("🔍 页面上的主要可见文本：")
                            main_texts = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-layout-content')]//*[not(script) and not(style) and string-length(text()) > 5]")
                            for i, elem in enumerate(main_texts[:10]):
                                try:
                                    text = elem.text.strip()
                                    if text:
                                        self.logger.info(f"   {i+1}. {text[:100]}...")
                                except:
                                    continue
                            self.logger.error(f"⚠️  搜索结果异常，既未找到订单也无暂无数据提示")
                            return False
                    except Exception as e:
                        self.logger.error(f"⚠️  检查暂无数据提示时出错：{str(e)}")
                        return False
        except Exception as e:
            # 捕获所有异常：打印错误日志（exc_info=True会显示异常堆栈，方便调试）
            self.logger.error(f"❌ 订单号搜索失败：{str(e)}", exc_info=True)
            # 截图：文件名包含订单号，方便定位
            self.take_screenshot(f"search_order_failed_{order_no}")
            raise

    # ===================== 提取delivery_id（配送单ID） =====================
    def get_delivery_id_by_order_no(self, order_no):
        """
        根据订单号提取配送单的delivery_id（页面行的data-row-key属性）
        :param order_no: 订单号
        :return: delivery_id（字符串）
        新手提示：delivery_id是页面内部标识，用于精准定位配送单行
        """
        try:
            # 定位包含订单号的表格行元素（等待5秒）
            order_row = (By.XPATH, f"//tr[contains(@class, 'ant-table-row')]//td[contains(., '{order_no}')]/ancestor::tr")
            row_elem = self.wait.until(
                EC.visibility_of_element_located(order_row),
                message=f"未找到订单号{order_no}对应的行元素"  # 自定义超时提示
            )
            self.logger.info(f"✅ 找到订单{order_no}对应的行元素<tr>")

            # 获取tr行的data-row-key属性（这就是delivery_id）
            delivery_id = row_elem.get_attribute("data-row-key")
            # 校验：如果没获取到delivery_id，打印所有属性名，提示修改代码
            if not delivery_id:
                attrs = row_elem.get_property("attributes")  # 获取tr的所有属性
                attr_names = [attr["name"] for attr in attrs]  # 提取属性名列表
                self.logger.warning(f"⚠️  订单行<tr>的所有属性：{attr_names}")
                raise AssertionError(f"订单行<tr>未找到data-row-key属性，请根据上面的属性名修改代码")

            self.logger.info(f"✅ 成功提取真实delivery_id：{delivery_id}")
            return delivery_id
        except Exception as e:
            self.logger.error(f"❌ 提取delivery_id失败：{str(e)}", exc_info=True)
            self.take_screenshot(f"get_delivery_id_failed_{order_no}")
            raise

    # ===================== 上传发货委托书相关定位器和方法 =====================
    # 上传发货委托书按钮
    UPLOAD_SHIP_AUTH_BTN = (By.XPATH, "//button[contains(.//span/text(), '上传发货委托书')]")
    # 单据正常上传选项
    NORMAL_DOC_UPLOAD_OPTION = (By.XPATH, "//div[contains(@class, 'hover:text-#ff8500') and contains(text(), '单据正常')]")
    # 文件上传输入框
    FILE_UPLOAD_INPUT = (By.XPATH, "//input[@type='file']")

    # ===================== 批次汇总相关定位器 =====================
    # 批次汇总列表
    BATCH_SUMMARY_LIST = (By.XPATH, "//div[contains(@class, 'mb-20px') and contains(@class, 'bg-#FFF') and contains(@class, 'rounded-10px') and contains(@class, 'p-20px')]")
    # 批次记录行
    BATCH_RECORD_ROW = (By.XPATH, "//div[contains(@class, 'mb-20px') and contains(@class, 'bg-#FFF') and contains(@class, 'rounded-10px') and contains(@class, 'p-20px')]//tbody[@class='ant-table-tbody']//tr[not(@class='ant-table-measure-row')]")
    # 上传发货凭证按钮
    UPLOAD_SHIP_VOUCHER_BTN = (By.XPATH, "//button[contains(.//span/text(), '上传发货凭证')]")
    # 上传收货凭证按钮
    UPLOAD_RECEIVE_VOUCHER_BTN = (By.XPATH, "//button[contains(.//span/text(), '上传收货凭证')]")

    # ===================== 货物明细相关定位器 =====================
    # 货物明细表格
    GOODS_DETAIL_TABLE = (By.XPATH, "//tbody[@class='ant-table-tbody']")
    # 委托吨数列
    COMMITTED_TONS_COLUMN = (By.XPATH, "//td[contains(., '委托吨数')]/following-sibling::td[1]")
    # 实发吨数列
    ACTUAL_SHIP_TONS_COLUMN = (By.XPATH, "//td[contains(., '实发吨数')]/following-sibling::td[1]")
    # 实收吨数列
    ACTUAL_RECEIVE_TONS_COLUMN = (By.XPATH, "//td[contains(., '实收吨数')]/following-sibling::td[1]")
    # 商品名称列
    SHIP_GOODS_NAME_COLUMN = (By.XPATH, "//td[contains(., '商品名称')]/following-sibling::td[1]")

    # ===================== 上传成功提示
    UPLOAD_SUCCESS_TIP = (By.XPATH, "//div[contains(@class, 'ant-message-success')]//span")
    # 货物信息列（约定发货）
    GOODS_INFO_COLUMN = (By.XPATH, "//td[contains(., '约定发货')]")
    # 发货时间列
    SHIP_TIME_COLUMN = (By.XPATH, "//td[contains(., '发货时间')]/following-sibling::td[1]")
    # 司机信息列
    DRIVER_INFO_COLUMN = (By.XPATH, "//td[contains(., '司机')]/following-sibling::td[1]")
    # 收货时间列
    RECEIVE_TIME_COLUMN = (By.XPATH, "//td[contains(., '收货时间')]/following-sibling::td[1]")
    # 发货文件相关定位器
    # 发货委托书标签（支持包含括号的文本，如"发货委托书(1)"）
    SHIP_AUTH_TAB = (By.XPATH, "//div[contains(@class, 'ant-tabs-tab') and contains(., '发货委托书')]")
    # 发货凭证标签（支持包含括号的文本，如"发货凭证(1)"）
    SHIP_VOUCHER_TAB = (By.XPATH, "//div[contains(@class, 'ant-tabs-tab') and contains(., '发货凭证')]")
    # 收货凭证标签（支持包含括号的文本，如"收货凭证(1)"）
    RECEIVE_VOUCHER_TAB = (By.XPATH, "//div[contains(@class, 'ant-tabs-tab') and contains(., '收货凭证')]")
    # 更多操作按钮
    FILE_MORE_BTN = (By.XPATH, "//*[@id='rc-tabs-7-panel-0']/div/div[2]/div[2]/div[2]/div/div/div/div[2]/div[1]/span[2]/span")
    # 文件删除按钮
    FILE_DELETE_BTN = (By.XPATH, "//div[@class='ant-popover-inner-content']//div[contains(@class, 'hover:text-#ff8500') and contains(text(), '删除')]")
    # 最后一个文件删除提示
    LAST_FILE_DELETE_WARNING = (By.XPATH, "//div[contains(@class, 'ant-message')]//span[contains(text(), '最后一个文件不支持删除')]")
    # 文件数量统计
    FILE_COUNT_STAT = (By.XPATH, "//span[contains(@class, 'ant-badge-count')]")

    # ===================== 鼠标移入上传发货委托书按钮 =====================
    def hover_upload_ship_auth_btn(self):
        """鼠标移入上传发货委托书按钮"""
        try:
            upload_btn = self.wait.until(
                EC.element_to_be_clickable(self.UPLOAD_SHIP_AUTH_BTN),
                message="未找到上传发货委托书按钮"
            )
            
            self.logger.info(f"找到上传发货委托书按钮：文本='{upload_btn.text}', class='{upload_btn.get_attribute('class')}'")
            
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
            time.sleep(1)
            
            from selenium.webdriver.common.action_chains import ActionChains
            action = ActionChains(self.driver)
            action.move_to_element(upload_btn).pause(1).perform()
            
            time.sleep(3)
            
            try:
                target_popover = self.wait.until(
                    EC.visibility_of_element_located((By.XPATH, "//div[@class='ant-popover-inner-content']")),
                    message="未找到上传选项浮窗"
                )
                if target_popover.is_displayed():
                    self.logger.info("✅ 上传选项浮窗已显示")
            except Exception as e:
                self.logger.warning(f"检查上传选项浮窗失败：{str(e)}")
            
            self.logger.info("✅ 鼠标移入上传发货委托书按钮，等待浮窗显示")
            return True
        except Exception as e:
            self.logger.error(f"❌ 鼠标移入上传发货委托书按钮失败：{str(e)}")
            self.take_screenshot("hover_upload_ship_auth_btn_failure")
            return False

    # ===================== 点击浮窗中的单据正常上传方式 =====================
    def click_normal_doc_upload_option(self):
        """点击浮窗中的单据正常上传方式"""
        try:
            time.sleep(2)
            
            locator = (By.XPATH, "//div[@class='ant-popover-inner-content']//div[contains(@class, 'hover:text-#ff8500') and contains(text(), '单据正常')]")
            
            normal_option = self.wait.until(
                EC.element_to_be_clickable(locator),
                message="未找到单据正常上传选项"
            )
            
            normal_option.click()
            self.logger.info("✅ 点击浮窗中的单据正常上传方式")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击单据正常上传方式失败：{str(e)}")
            self.take_screenshot("click_normal_doc_upload_option_failure")
            return False

    # ===================== 获取测试文件路径 =====================
    def _get_test_file_path(self, file_name):
        """获取测试文件的绝对路径"""
        import os
        base_dir = os.path.dirname(os.path.abspath(__file__))
        test_files_dir = os.path.join(base_dir, "..", "test_files")
        file_path = os.path.join(test_files_dir, file_name)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试文件不存在：{file_path}")
        
        return os.path.abspath(file_path)

    # ===================== 上传文件 =====================
    def upload_file(self, file_path):
        """选择并上传文件"""
        try:
            import os
            if not os.path.isabs(file_path):
                file_path = self._get_test_file_path(file_path)
            
            file_input = self.wait.until(
                EC.presence_of_element_located(self.FILE_UPLOAD_INPUT),
                message="未找到文件上传输入框"
            )
            self.logger.info("✅ 上传输入框已找到")
            
            file_input.send_keys(file_path)
            self.logger.info(f"✅ 文件上传成功：{file_path}")
            
            time.sleep(1)
            confirm_btn_locators = [
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]"),
                (By.XPATH, "//button[.//span/text()='确 定']]"),
                (By.XPATH, "//button[contains(text(), '确 定')]")
            ]
            
            confirm_btn = None
            for i, locator in enumerate(confirm_btn_locators):
                try:
                    self.logger.info(f"尝试定位确定按钮（方法{i+1}）：{locator[1]}")
                    confirm_btn = self.wait.until(
                        EC.element_to_be_clickable(locator),
                        message=f"未找到确定按钮（方法{i+1}）"
                    )
                    self.logger.info(f"✅ 找到确定按钮（方法{i+1}）")
                    self.logger.info(f"确定按钮信息：文本='{confirm_btn.text}', class='{confirm_btn.get_attribute('class')}'")
                    break
                except Exception as e:
                    self.logger.warning(f"定位确定按钮失败（方法{i+1}）：{str(e)}")
                    continue
            
            if confirm_btn:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
                time.sleep(0.5)
                confirm_btn.click()
                self.logger.info("✅ 点击确定按钮")
            else:
                self.logger.warning("⚠️  未找到确定按钮，继续执行后续操作")
            
            return True
        except Exception as e:
            self.logger.error(f"❌ 上传文件失败：{str(e)}")
            self.take_screenshot("upload_file_failed")
            return False

    # ===================== 在信息核对页点击提交 =====================
    def click_check_page_submit(self):
        """在信息核对页点击提交"""
        try:
            time.sleep(2)
            
            submit_btn_locators = [
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and contains(@class, 'ant-btn-primary') and .//span[text()='提 交']]"),
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and .//span[text()='提 交']]"),
                (By.XPATH, "//button[.//span/text()='提 交']]"),
                (By.XPATH, "//button[contains(text(), '提 交')]")
            ]
            
            submit_btn = None
            for i, locator in enumerate(submit_btn_locators):
                try:
                    self.logger.info(f"尝试定位提交按钮（方法{i+1}）：{locator[1]}")
                    submit_btn = self.wait.until(
                        EC.element_to_be_clickable(locator),
                        message=f"未找到提交按钮（方法{i+1}）"
                    )
                    self.logger.info(f"✅ 找到提交按钮（方法{i+1}）")
                    self.logger.info(f"提交按钮信息：文本='{submit_btn.text}', class='{submit_btn.get_attribute('class')}'")
                    break
                except Exception as e:
                    self.logger.warning(f"定位提交按钮失败（方法{i+1}）：{str(e)}")
                    continue
            
            if not submit_btn:
                try:
                    buttons = self.driver.find_elements(By.XPATH, "//button")
                    self.logger.info(f"页面上找到{len(buttons)}个按钮")
                    for i, btn in enumerate(buttons[:10]):
                        try:
                            btn_text = btn.text.strip()
                            btn_class = btn.get_attribute('class')
                            self.logger.info(f"按钮{i+1}：文本='{btn_text}', class='{btn_class}'")
                        except Exception as e:
                            continue
                except Exception as e:
                    self.logger.warning(f"查找页面按钮失败：{str(e)}")
                raise Exception("所有定位方法都失败，未找到提交按钮")
            
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
            time.sleep(1)
            
            submit_btn.click()
            self.logger.info("✅ 点击提交按钮")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击提交按钮失败：{str(e)}")
            self.take_screenshot("click_check_page_submit_failure")
            return False

    # ===================== 上传发货委托书 =====================
    def upload_ship_authorization(self, file_path, committed_tons=None):
        """上传发货委托书"""
        try:
            self.logger.info("📤 开始上传发货委托书")

            self.hover_upload_ship_auth_btn()
            self.click_normal_doc_upload_option()
            self.upload_file(file_path)

            if committed_tons:
                self.logger.info(f"📝 设置委托吨数为：{committed_tons}吨")
                import time
                time.sleep(3)
                
                try:
                    tons_input_locators = [
                        (By.XPATH, "//input[@class='ant-input-number-input']"),
                    ]
                    
                    tons_input = None
                    for locator in tons_input_locators:
                        try:
                            self.logger.info(f"尝试定位吨数输入框（方法）：{locator[1]}")
                            tons_input = self.wait.until(
                                EC.presence_of_element_located(locator),
                                message=f"未找到吨数输入框（方法）：{locator[1]}"
                            )
                            self.logger.info("✅ 找到吨数输入框")
                            break
                        except Exception as e:
                            self.logger.warning(f"定位吨数输入框失败（方法）：{str(e)}")
                            continue
                    
                    if tons_input:
                        from selenium.webdriver.common.keys import Keys
                        tons_input.clear()
                        tons_input.send_keys(Keys.CONTROL + "a")
                        tons_input.send_keys(Keys.DELETE)
                        time.sleep(0.5)
                        tons_input.send_keys(committed_tons)
                        time.sleep(0.5)
                        self.logger.info(f"✅ 已设置委托吨数为：{committed_tons}吨")
                    else:
                        self.logger.warning("⚠️  未找到吨数输入框，跳过设置委托吨数")
                    
                    self.logger.info("📝 设置发货时间为今天")
                    try:
                        date_picker = self.wait.until(
                            EC.element_to_be_clickable((By.ID, "form_item_date")),
                            message="未找到日期输入框"
                        )
                        date_picker.click()
                        self.logger.info("✅ 点击日期输入框成功")
                        
                        today_btn = self.wait.until(
                            EC.element_to_be_clickable((By.XPATH, "//a[@class='ant-picker-today-btn']")),
                            message="未找到今天按钮"
                        )
                        today_btn.click()
                        self.logger.info("✅ 已设置发货时间为今天")
                    except Exception as e:
                        self.logger.warning(f"设置发货时间失败：{str(e)}")
                
                except Exception as e:
                    self.logger.warning(f"设置委托吨数和发货时间失败：{str(e)}")
            
            self.click_check_page_submit()
            time.sleep(2)
            self.logger.info("✅ 上传发货委托书成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 上传发货委托书失败：{str(e)}")
            self.take_screenshot("upload_ship_auth_failure")
            return False

    # ===================== 获取批次汇总记录 =====================
    def get_batch_summary_records(self):
        """获取批次汇总列表记录"""
        try:
            self.logger.info("📋 获取批次汇总列表记录")

            self.wait.until(
                EC.visibility_of_element_located(self.BATCH_SUMMARY_LIST),
                message="批次汇总列表未加载"
            )

            records = self.driver.find_elements(*self.BATCH_RECORD_ROW)
            self.logger.info(f"✅ 找到{len(records)}条批次记录")

            return records

        except Exception as e:
            self.logger.error(f"❌ 获取批次汇总记录失败：{str(e)}", exc_info=True)
            return []

    # ===================== 从批次记录中获取货物信息 =====================
    def get_goods_info_from_batch(self, record):
        """从批次记录中获取货物信息"""
        try:
            try:
                goods_info = record.find_element(By.XPATH, ".//td[3]//div[contains(text(), '约定发货')]")
                text = goods_info.text.strip()
                self.logger.info(f"✅ 成功找到包含'约定发货'的div：{text}")
                return text
            except Exception as e1:
                self.logger.warning(f"⚠️ 直接查找约定发货div失败，尝试其他方式：{e1}")
            
            goods_info = record.find_element(By.XPATH, ".//td[3]")
            text = goods_info.text.strip()
            self.logger.info(f"✅ 获取到货物信息（原始文本）：{text}")
            
            if "约定发货" not in text:
                try:
                    div_elements = goods_info.find_elements(By.XPATH, ".//div")
                    all_texts = [div.text.strip() for div in div_elements if div.text.strip()]
                    self.logger.info(f"✅ 从div中获取的文本列表：{all_texts}")
                    text = " ".join(all_texts)
                except Exception as e:
                    self.logger.warning(f"⚠️ 尝试获取div文本失败：{e}")
            
            self.logger.info(f"✅ 最终货物信息：{text}")
            return text
        except Exception as e:
            try:
                goods_info = record.find_element(By.XPATH, ".//td[contains(@class, 'ant-table-cell')][3]")
                text = goods_info.text.strip()
                self.logger.info(f"✅ 备用方案获取到货物信息：{text}")
                return text
            except Exception as e3:
                self.logger.error(f"❌ 获取货物信息失败：{str(e3)}")
                return ""

    # ===================== 获取委托吨数 =====================
    def get_committed_tons(self):
        """获取委托吨数"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            
            tons_elements = self.driver.find_elements(*self.COMMITTED_TONS_COLUMN)
            if tons_elements:
                committed_tons = tons_elements[0].text.strip()
                self.logger.info(f"✅ 委托吨数：{committed_tons}")
                return committed_tons
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取委托吨数失败：{str(e)}")
            return ""

    # ===================== 获取实发吨数 =====================
    def get_actual_ship_tons(self):
        """获取实发吨数"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            
            tons_elements = self.driver.find_elements(*self.ACTUAL_SHIP_TONS_COLUMN)
            if tons_elements:
                actual_tons = tons_elements[0].text.strip()
                self.logger.info(f"✅ 实发吨数：{actual_tons}")
                return actual_tons
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取实发吨数失败：{str(e)}")
            return ""

    # ===================== 获取实收吨数 =====================
    def get_actual_receive_tons(self):
        """获取实收吨数"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            
            tons_elements = self.driver.find_elements(*self.ACTUAL_RECEIVE_TONS_COLUMN)
            if tons_elements:
                actual_tons = tons_elements[0].text.strip()
                self.logger.info(f"✅ 实收吨数：{actual_tons}")
                return actual_tons
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取实收吨数失败：{str(e)}")
            return ""

    # ===================== 检查上传发货委托书按钮是否显示 =====================
    def check_upload_auth_button_display(self):
        """检查上传发货委托书按钮是否显示"""
        try:
            upload_btn = self.wait.until(
                EC.visibility_of_element_located(self.UPLOAD_SHIP_AUTH_BTN),
                message="未找到上传发货委托书按钮"
            )
            return upload_btn.is_displayed()
        except Exception as e:
            self.logger.error(f"❌ 检查上传发货委托书按钮失败：{str(e)}")
            return False

    # ===================== 检查上传发货凭证按钮是否显示 =====================
    def check_upload_ship_voucher_button_display(self):
        """检查上传发货凭证按钮是否显示"""
        try:
            self.logger.info("🔍 检查上传发货凭证按钮是否显示...")
            elements = self.driver.find_elements(*self.UPLOAD_SHIP_VOUCHER_BTN)
            if len(elements) > 0:
                element = elements[0]
                self.logger.info(f"✅ 找到上传发货凭证按钮，数量：{len(elements)}")
                
                tag_name = element.tag_name
                class_name = element.get_attribute("class")
                style = element.get_attribute("style")
                display = element.value_of_css_property("display")
                visibility = element.value_of_css_property("visibility")
                opacity = element.value_of_css_property("opacity")
                size = element.size
                location = element.location
                
                self.logger.info(f"📋 按钮详情：tag={tag_name}, class={class_name}")
                self.logger.info(f"📋 按钮样式：style={style}, display={display}, visibility={visibility}, opacity={opacity}")
                self.logger.info(f"📋 按钮尺寸和位置：size={size}, location={location}")
                
                is_displayed = element.is_displayed()
                self.logger.info(f"✅ is_displayed()返回：{is_displayed}")
                
                if not is_displayed:
                    self.logger.info("⚠️ 尝试滚动到按钮位置...")
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(1)
                    is_displayed_after_scroll = element.is_displayed()
                    self.logger.info(f"✅ 滚动后is_displayed()返回：{is_displayed_after_scroll}")
                    return is_displayed_after_scroll
                
                return is_displayed
            else:
                self.logger.info("❌ 未找到上传发货凭证按钮")
                return False
        except Exception as e:
            self.logger.error(f"❌ 检查上传发货凭证按钮失败：{str(e)}", exc_info=True)
            return False

    # ===================== 检查上传收货凭证按钮是否显示 =====================
    def check_upload_receive_voucher_button_display(self):
        """检查上传收货凭证按钮是否显示"""
        try:
            self.logger.info("🔍 检查上传收货凭证按钮是否显示...")
            elements = self.driver.find_elements(*self.UPLOAD_RECEIVE_VOUCHER_BTN)
            if len(elements) > 0:
                element = elements[0]
                self.logger.info(f"✅ 找到上传收货凭证按钮，数量：{len(elements)}")
                
                tag_name = element.tag_name
                class_name = element.get_attribute("class")
                style = element.get_attribute("style")
                display = element.value_of_css_property("display")
                visibility = element.value_of_css_property("visibility")
                opacity = element.value_of_css_property("opacity")
                size = element.size
                location = element.location
                
                self.logger.info(f"📋 按钮详情：tag={tag_name}, class={class_name}")
                self.logger.info(f"📋 按钮样式：style={style}, display={display}, visibility={visibility}, opacity={opacity}")
                self.logger.info(f"📋 按钮尺寸和位置：size={size}, location={location}")
                
                is_displayed = element.is_displayed()
                self.logger.info(f"✅ is_displayed()返回：{is_displayed}")
                
                if not is_displayed:
                    self.logger.info("⚠️ 尝试滚动到按钮位置...")
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(1)
                    is_displayed_after_scroll = element.is_displayed()
                    self.logger.info(f"✅ 滚动后is_displayed()返回：{is_displayed_after_scroll}")
                    return is_displayed_after_scroll
                
                return is_displayed
            else:
                self.logger.info("❌ 未找到上传收货凭证按钮")
                return False
        except Exception as e:
            self.logger.error(f"❌ 检查上传收货凭证按钮失败：{str(e)}", exc_info=True)
            return False

    # ===================== 切换到发货委托书标签 =====================
    def switch_to_ship_auth_tab(self):
        """切换到发货委托书标签"""
        try:
            self.click_element(self.SHIP_AUTH_TAB)
            self.logger.info("✅ 切换到发货委托书标签")
            return True
        except Exception as e:
            self.logger.error(f"❌ 切换到发货委托书标签失败：{str(e)}")
            return False

    # ===================== 切换到发货凭证标签 =====================
    def switch_to_ship_voucher_tab(self):
        """切换到发货凭证标签"""
        try:
            self.click_element(self.SHIP_VOUCHER_TAB)
            self.logger.info("✅ 切换到发货凭证标签")
            return True
        except Exception as e:
            self.logger.error(f"❌ 切换到发货凭证标签失败：{str(e)}")
            return False

    # ===================== 切换到收货凭证标签 =====================
    def switch_to_receive_voucher_tab(self):
        """切换到收货凭证标签"""
        try:
            self.click_element(self.RECEIVE_VOUCHER_TAB)
            self.logger.info("✅ 切换到收货凭证标签")
            return True
        except Exception as e:
            self.logger.error(f"❌ 切换到收货凭证标签失败：{str(e)}")
            return False

    # ===================== 点击更多按钮 =====================
    def hover_more_button(self):
        """点击更多按钮"""
        try:
            self.logger.info("🔍 开始查找更多按钮...")
            
            # 先找到文件列表区域（包含文件名和anticon的区域）
            file_area = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'flex') and contains(@class, 'justify-between')]//span[contains(@class, 'anticon')]")
            if file_area:
                more_btn = file_area[0]
                self.logger.info("✅ 在文件列表区域找到更多按钮")
            else:
                # 如果没找到，尝试其他方式
                self.logger.warning("⚠️ 在文件列表区域未找到，尝试查找所有anticon")
                all_anticon_spans = self.driver.find_elements(By.XPATH, "//span[contains(@class, 'anticon')]")
                self.logger.info(f"✅ 找到 {len(all_anticon_spans)} 个anticon span")
                
                more_btn = None
                
                for i, span in enumerate(all_anticon_spans):
                    try:
                        # 检查这个span的父元素是否是标签页关闭按钮
                        is_tab_remove = False
                        try:
                            parent_btn = span.find_element(By.XPATH, "./ancestor::button")
                            parent_cls = parent_btn.get_attribute("class")
                            if "ant-tabs-tab-remove" in (parent_cls or ""):
                                is_tab_remove = True
                                self.logger.info(f"  跳过第 {i+1} 个元素（标签页关闭按钮）")
                        except:
                            pass
                        
                        if not is_tab_remove:
                            more_btn = span
                            self.logger.info(f"✅ 选择第 {i+1} 个anticon span作为更多按钮")
                            break
                    except Exception as e:
                        self.logger.warning(f"⚠️ 检查第 {i+1} 个元素失败：{str(e)}")
                
                if not more_btn:
                    self.logger.error("❌ 未找到合适的更多按钮")
                    raise Exception("未找到更多按钮")
            
            self.logger.info(f"✅ 找到更多按钮")
            
            more_btn.click()
            self.logger.info("✅ 点击更多按钮")
            
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击更多按钮失败：{str(e)}")
            self.take_screenshot("hover_more_button_failure")
            return False
    
    # ===================== 点击删除按钮 =====================
    def click_delete_button(self):
        """点击浮窗中的删除按钮"""
        try:
            delete_btn = self.wait.until(
                EC.element_to_be_clickable(self.FILE_DELETE_BTN),
                message="未找到删除按钮"
            )
            delete_btn.click()
            self.logger.info("✅ 点击删除按钮")
            
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击删除按钮失败：{str(e)}")
            self.take_screenshot("click_delete_button_failure")
            return False

    # ===================== 检查最后一个文件删除警告 =====================
    def check_last_file_delete_warning(self):
        """检查最后一个文件删除警告"""
        try:
            warning_elem = self.wait.until(
                EC.visibility_of_element_located(self.LAST_FILE_DELETE_WARNING),
                message="未找到最后一个文件删除警告"
            )
            return warning_elem.is_displayed()
        except Exception as e:
            self.logger.error(f"❌ 检查最后一个文件删除警告失败：{str(e)}")
            return False

    # ===================== 进入配送单详情页 =====================
    def navigate_to_delivery_detail(self, delivery_id):
        """
        根据delivery_id进入配送单详情页
        :param delivery_id: 配送单ID（get_delivery_id_by_order_no方法返回）
        """
        try:
            # 动态定位：匹配data-row-key包含delivery_id的行里的"详情"按钮
            delivery_detail_entry = (By.XPATH,
                                     f"//tr[contains(@data-row-key, '{delivery_id}')]//button[.//span/text()='详情']")
            # 点击详情按钮（等待5秒）
            self.click_element(delivery_detail_entry, timeout=5)

            # 显式等待：直到详情页标题可见（验证进入详情页）
            self.wait.until(
                EC.visibility_of_element_located(self.DELIVERY_DETAIL_TITLE),
                message=f"进入配送单详情页超时（delivery_id: {delivery_id}）"
            )
            self.logger.info(f"✅ 成功进入配送单详情页（delivery_id: {delivery_id}）")
        except TimeoutException:
            self.logger.error(f"❌ 未找到delivery_id={delivery_id}对应的详情按钮或详情页加载超时")
            self.take_screenshot(f"navigate_detail_failed_{delivery_id}")
            raise

    # ===================== 删除发货记录（还原订单状态） =====================
    def delete_shipment_in_current_page(self):
        """
        在详情页删除发货记录（签章后还原订单状态）
        :return: True=删除成功，False=删除失败
        新手提示：删除后会验证"生成发货委托书"按钮重新出现，确保状态还原
        """
        try:
            self.logger.info("🗑️  开始删除当前页面的发货记录")

            # 等待签章弹窗完全关闭（确保页面状态稳定，避免操作冲突）
            time.sleep(2)

            # 步骤1：定位"删除本次发货"按钮（兼容两种文本写法）
            delete_btn_locator = (By.XPATH,
                                  "//button[contains(.//span/text(), '删除本次发货') or contains(text(), '删除本次发货')]")
            # 等待按钮可点击
            self.wait.until(EC.element_to_be_clickable(delete_btn_locator))

            # 找到删除按钮元素
            delete_btn = self.driver.find_element(*delete_btn_locator)
            # JS滚动：把按钮滚动到页面中间（避免被遮挡）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", delete_btn)
            time.sleep(0.5)  # 等待滚动完成
            delete_btn.click()  # 点击删除按钮
            self.logger.info("📌 点击删除本次发货按钮")

            # 步骤2：确认删除
            # 等待删除确认弹窗可见
            self.wait.until(EC.visibility_of_element_located(self.DELETE_CONFIRM_POPUP))
            # 点击确认删除按钮
            self.click_element(self.DELETE_CONFIRM_BTN)
            self.logger.info("📌 确认删除发货记录")

            # 步骤3：等待操作完成（给页面3秒时间处理）
            time.sleep(3)

            # 核心验证：检查"生成发货委托书"按钮是否重新出现（说明状态还原）
            generate_btn_locator = (By.XPATH, "//button[contains(.//span/text(), '生成发货委托书')]")

            try:
                # 等待生成按钮可点击（最长15秒）
                generate_btn = WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable(generate_btn_locator),
                    message="删除发货后，生成发货委托书按钮未重新出现"
                )

                # 可选验证：检查删除按钮是否消失
                try:
                    delete_btn_present = self.driver.find_elements(*delete_btn_locator)
                    if delete_btn_present and delete_btn_present[0].is_displayed():
                        self.logger.warning("⚠️ 删除按钮仍然显示，可能删除未完全成功")
                    else:
                        self.logger.info("✅ 删除按钮已消失")
                except:
                    pass  # 忽略这个验证的异常

                self.logger.info("✅ 发货记录删除成功，订单状态已还原")
                return True

            except TimeoutException:
                # 如果生成按钮没出现，检查页面错误提示
                error_elements = self.driver.find_elements(By.XPATH,
                                                           "//div[contains(@class, 'ant-message-error')] | "
                                                           "//div[contains(@class, 'ant-notification-notice-error')]"
                                                           )

                # 遍历错误提示元素，打印错误信息
                for elem in error_elements:
                    try:
                        if elem.is_displayed():  # 只看可见的错误提示
                            error_text = elem.text.strip()
                            if error_text:
                                self.logger.error(f"❌ 删除失败，发现错误提示: {error_text[:200]}")
                                raise Exception(f"删除失败: {error_text}")
                    except:
                        pass

                self.logger.error("❌ 删除后页面状态未正确还原")
                self.take_screenshot("delete_state_not_restored")
                return False

        except TimeoutException as e:
            self.logger.error(f"❌ 删除发货超时：{str(e)}", exc_info=True)
            self.take_screenshot("delete_shipment_timeout_current")
            raise

        except Exception as e:
            self.logger.error(f"❌ 删除发货失败：{str(e)}", exc_info=True)
            self.take_screenshot("delete_shipment_failed_current")
            raise

    # ===================== 辅助方法：打印页面调试信息 =====================
    def _print_page_debug_info(self):
        """
        辅助调试方法：打印页面URL、标题、按钮信息（定位问题时用）
        新手提示：_开头的方法是内部辅助方法，外部一般不调用
        """
        try:
            self.logger.info("🔍 开始打印页面调试信息...")

            # 1. 打印当前页面URL
            current_url = self.driver.current_url
            self.logger.info(f"🌐 当前页面URL: {current_url}")

            # 2. 打印页面标题
            page_title = self.driver.title
            self.logger.info(f"📄 页面标题: {page_title}")

            # 3. 打印页面所有按钮（前15个）
            buttons = self.driver.find_elements(By.XPATH, "//button")
            self.logger.info(f"🔘 页面共有{len(buttons)}个按钮")

            for i, btn in enumerate(buttons[:15]):  # 只打印前15个，避免日志过长
                try:
                    btn_text = btn.text.strip()
                    if btn_text:  # 只打印有文本的按钮
                        btn_class = btn.get_attribute("class")[:50]  # 截取前50字符
                        is_displayed = btn.is_displayed()  # 是否可见
                        is_enabled = btn.is_enabled()  # 是否可用
                        self.logger.info(
                            f"  按钮{i + 1}: text='{btn_text}', class='{btn_class[:20]}...', 可见={is_displayed}, 可用={is_enabled}")
                except Exception as e:
                    continue  # 忽略单个按钮的异常

            # 4. 查找删除相关按钮
            delete_keywords = ["删除", "del", "remove"]
            for keyword in delete_keywords:
                delete_btns = self.driver.find_elements(By.XPATH, f"//button[contains(text(), '{keyword}')]")
                self.logger.info(f"🔍 包含'{keyword}'的按钮: {len(delete_btns)}个")
                for i, btn in enumerate(delete_btns):
                    try:
                        btn_text = btn.text.strip()
                        btn_class = btn.get_attribute("class")[:30]
                        self.logger.info(f"  - 删除按钮{i + 1}: text='{btn_text}', class='{btn_class}'")
                    except:
                        pass

            # 5. 检查页面关键元素是否存在
            page_indicators = [
                ("配送管理详情", "//div[contains(@class, 'tab-text active') and contains(text(), '配送管理详情')]"),
                ("发货委托书", "//div[contains(text(), '发货委托书')]"),
                ("订单号", "//div[contains(text(), '订单号')]"),
            ]

            for indicator_name, xpath in page_indicators:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    self.logger.info(f"✅ 页面包含'{indicator_name}'元素: {elem.text[:50]}...")
                except:
                    self.logger.info(f"❌ 页面不包含'{indicator_name}'元素")

        except Exception as e:
            self.logger.error(f"❌ 打印页面调试信息失败: {str(e)}")

    # ===================== 点击生成发货委托书按钮 =====================
    def click_generate_ship_btn(self, expect_popup=True):
        """
        点击"生成发货委托书"按钮
        :param expect_popup: 是否期望弹出弹窗（有权限=True，无权限=False）
        :return: 自身对象（支持链式调用，比如obj.click_generate_ship_btn().select_ship_good()）
        """
        try:
            # 点击生成按钮（等待5秒）
            self.click_element(self.GENERATE_SHIP_BTN, timeout=5)
            self.logger.info("📌 点击生成发货委托书按钮")

            if expect_popup:
                # 有权限：等待弹窗容器可见（验证弹窗弹出）
                self.wait.until(EC.visibility_of_element_located(self.SHIP_POPUP_CONTAINER))
                self.logger.info("✅ 发货委托书信息确认弹窗已弹出")
            else:
                # 无权限：不需要等弹窗，直接记录日志
                self.logger.info("🔍 无权限用户点击，不等待弹窗")

        except TimeoutException as e:
            if expect_popup:
                # 期望弹窗但没弹出，记录错误+截图
                self.logger.error("❌ 发货委托书弹窗未弹出", exc_info=True)
                self.take_screenshot("click_generate_ship_btn_timeout")
            raise
        return self  # 返回自身，支持链式调用

    # ===================== 获取无电子签署权限的错误提示 =====================
    def get_no_auth_error(self):
        """
        获取"无电子签署权限"的错误提示文本
        :return: 错误提示文本（字符串）
        """
        try:
            # 等待错误提示出现（最长10秒，错误提示可能延迟）
            error_elements = WebDriverWait(self.driver, 10).until(
                EC.presence_of_all_elements_located(self.NO_AUTH_ERROR),
                message="未找到无电子签署权限的错误提示"
            )

            # 遍历错误元素，找到第一个可见的
            for elem in error_elements:
                if elem.is_displayed():
                    error_text = elem.text.strip()
                    if error_text:
                        self.logger.info(f"✅ 捕获到权限错误提示：{error_text}")
                        return error_text

            # 如果没找到，尝试备用定位器（兼容不同的错误提示样式）
            self.logger.warning("⚠️  未找到可见的错误提示，尝试其他定位方式")
            error_xpaths = [
                "//div[contains(@class, 'ant-message')]//span",
                "//div[contains(@class, 'ant-notification')]//div[@class='ant-notification-notice-message']",
                "//div[contains(@class, 'ant-notification')]//div[@class='ant-notification-notice-description']",
                "//div[contains(@class, 'ant-alert')]",
                "//div[contains(@class, 'ant-modal')]//div[contains(@class, 'ant-modal-content')]//div",
                "//span[contains(text(), '权限')]",
                "//span[contains(text(), '电子签署')]",
                "//span[contains(text(), '暂无权限')]",
                "//div[contains(text(), '权限')]",
                "//div[contains(text(), '电子签署')]",
                "//div[contains(text(), '暂无权限')]"
            ]

            # 遍历备用定位器
            for xpath in error_xpaths:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        error_text = elem.text.strip()
                        self.logger.info(f"✅ 通过备用定位器捕获错误提示：{error_text}")
                        return error_text
                except:
                    continue

            # 都没找到，抛异常
            raise Exception("未找到权限错误提示")

        except TimeoutException:
            self.logger.error("❌ 未捕获到无电子签署权限的错误提示", exc_info=True)
            self.take_screenshot("no_auth_error_not_found")

            # 调试：打印页面所有可见提示
            try:
                messages = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-message')]//span")
                notifications = self.driver.find_elements(By.XPATH,
                                                          "//div[contains(@class, 'ant-notification')]//div[@class='ant-notification-notice-message']")

                self.logger.info("🔍 页面所有可见提示信息：")
                for i, msg in enumerate(messages):
                    if msg.is_displayed():
                        self.logger.info(f"  消息{i + 1}: {msg.text}")
                for i, notif in enumerate(notifications):
                    if notif.is_displayed():
                        self.logger.info(f"  通知{i + 1}: {notif.text}")
            except:
                pass

            raise

    # ===================== 判断发货委托书弹窗是否显示 =====================
    def is_ship_popup_show(self):
        """
        判断"发货委托书信息确认"弹窗是否显示
        :return: True=显示，False=不显示
        """
        try:
            # 等待弹窗容器可见（超时则返回False）
            self.wait.until(EC.visibility_of_element_located(self.SHIP_POPUP_CONTAINER))
            return True
        except TimeoutException:
            return False

    # ===================== 内部辅助方法：获取发货商品输入框 =====================
    def _get_ship_goods_input(self):
        """
        内部方法：获取发货商品输入框（兼容不同定位方式）
        :return: 输入框元素对象
        新手提示：先试备选1，失败试备选2，都失败则打印调试信息
        """
        input_elem = None
        # 备选1：直接定位"发货商品"后的第一个input
        try:
            self.logger.info("🔍 尝试定位商品输入框（备选定位器1：直接匹配input）")
            input_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_GOODS_INPUT_1),
                message="备选定位器1未找到商品输入框"
            )
            self.logger.info("✅ 通过备选定位器1找到商品输入框")
            return input_elem
        except TimeoutException:
            self.logger.warning("⚠️  备选定位器1定位失败，尝试备选定位器2")

        # 备选2：通过下拉框容器找内部input
        try:
            self.logger.info("🔍 尝试定位商品输入框（备选定位器2：优化后的下拉框容器内input）")
            # 先等下拉框容器可见
            dropdown_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_GOODS_DROPDOWN),
                message="未找到商品下拉框容器（ant-select-selector）"
            )
            # 在下拉框容器内找input
            input_elem = dropdown_elem.find_element(By.XPATH, ".//input")
            self.logger.info("✅ 通过备选定位器2找到商品输入框")
            return input_elem
        except TimeoutException as e:
            self.logger.warning(f"⚠️  备选定位器2定位失败：{str(e)}")
            # 打印标签父级结构（辅助调试嵌套层级）
            self._print_label_parent_structure()
            return None
        except Exception as e:
            self.logger.error(f"❌ 所有定位器都未找到商品输入框：{str(e)}")
            self._print_popup_labels()
            self._print_label_parent_structure()
            raise

    # ===================== 内部辅助方法：打印标签父级结构 =====================
    def _print_label_parent_structure(self):
        """
        内部方法：打印「发货商品」标签的父级结构（辅助定位嵌套问题）
        新手提示：通过这个方法能看到标签的嵌套层级，调整定位器
        """
        try:
            # 先找到"发货商品"标签
            label_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_GOODS_LABEL),
                message="未找到发货商品标签，无法打印父级结构"
            )
            self.logger.info("📋 「发货商品」标签的完整父级结构（从标签到弹窗容器）：")
            # 向上遍历父节点，直到弹窗容器
            parent = label_elem
            level = 0
            while parent and parent.get_attribute("class") and "ant-modal-content" not in parent.get_attribute("class"):
                level += 1
                tag = parent.tag_name  # 标签名（div/td/span等）
                class_name = parent.get_attribute("class")[:50]  # 截取前50字符
                self.logger.info(f"🔍 父级{level}：tag={tag}, class={class_name}")
                # 检查当前父级是否有下拉框容器
                select_elems = parent.find_elements(By.XPATH, ".//div[contains(@class, 'ant-select-selector')]")
                if select_elems:
                    self.logger.info(f"✅ 在父级{level}中找到ant-select-selector元素：{len(select_elems)}个")
                    for i, elem in enumerate(select_elems):
                        self.logger.info(
                            f"   - 下拉框{i + 1}：class={elem.get_attribute('class')}, text={elem.text.strip()[:30]}")
                # 继续向上找父节点
                parent = parent.find_element(By.XPATH, "./parent::*")
        except Exception as e:
            self.logger.error(f"❌ 打印标签父级结构失败：{str(e)}")

    # ===================== 内部辅助方法：打印弹窗内所有标签 =====================
    def _print_popup_labels(self):
        """
        内部方法：打印弹窗内所有标签文本（辅助调试定位路径）
        """
        try:
            # 找到弹窗容器
            popup_elem = self.driver.find_element(*self.SHIP_POPUP_CONTAINER)
            # 找所有label标签
            labels = popup_elem.find_elements(By.XPATH, ".//label")
            # 提取非空的标签文本
            label_texts = [label.text.strip() for label in labels if label.text.strip()]
            self.logger.info(f"📋 弹窗内所有标签文本：{label_texts}")

            # 打印前3个标签的兄弟节点
            for i, label in enumerate(labels[:3]):
                label_text = label.text.strip() or f"未命名标签{i+1}"
                # 找标签的第一个兄弟节点
                siblings = label.find_elements(By.XPATH, "./following-sibling::*[1]")
                for sibling in siblings:
                    self.logger.info(f"🔍 标签「{label_text}」的第一个兄弟节点：tag={sibling.tag_name}, class={sibling.get_attribute('class')}")
        except Exception as e:
            self.logger.error(f"❌ 打印弹窗标签信息失败：{str(e)}")

    # ===================== 获取发货商品下拉框信息 =====================
    def get_ship_goods_info(self):
        """
        获取发货商品下拉框的所有信息
        :return: (有效商品列表, 置灰商品列表, 默认选中商品)
        新手提示：去重+不主动关闭下拉框，避免后续选择商品时重新展开
        """
        try:
            self.logger.info("📋 开始获取发货商品信息")

            # 步骤1：确认弹窗已打开
            popup_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_POPUP_CONTAINER),
                message="发货委托书弹窗未显示"
            )
            self.logger.info("✅ 弹窗已确认显示")

            # 步骤2：等待标签加载（适配弹窗渲染延迟）
            time.sleep(1)
            self.wait.until(
                EC.visibility_of_element_located(self.SHIP_GOODS_LABEL),
                message="未找到发货商品相关标签"
            )
            self.logger.info("✅ 发货商品标签已找到")

            # 步骤3：获取输入框和默认选中商品
            input_elem = self._get_ship_goods_input()
            selected_good = ""

            # 优先从选中项文本获取（更可靠，input可能隐藏）
            try:
                selected_elem = self.wait.until(
                    EC.visibility_of_element_located(self.SHIP_GOODS_SELECTED_ITEM),
                    message="未找到默认选中的商品文本"
                )
                selected_good = selected_elem.text.strip()
                self.logger.info(f"✅ 从选中项获取默认商品：{selected_good}")
            except TimeoutException:
                self.logger.info("🔍 未找到选中项文本，尝试从输入框获取默认商品")
                if input_elem and input_elem.get_attribute("value").strip():
                    selected_good = input_elem.get_attribute("value").strip()
                    self.logger.info(f"✅ 从输入框获取默认商品：{selected_good}")
                else:
                    self.logger.warning("⚠️  未找到默认选中的商品")

            # 步骤4：展开下拉框（仅点击1次）
            self.logger.info("📌 尝试展开商品下拉框（仅点击1次，直接验证可见性）")
            dropdown_elem = self.wait.until(
                EC.element_to_be_clickable(self.SHIP_GOODS_DROPDOWN),
                message="商品下拉框容器不可点击"
            )
            # 滚动到下拉框（避免被遮挡）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown_elem)
            time.sleep(0.3)
            dropdown_elem.click()  # 点击展开
            self.logger.info("🔍 已点击下拉框容器，开始验证是否展开")

            # 验证下拉框展开（可见+有选项）
            SHIP_DROPDOWN_CONTAINER = (By.XPATH,
                                       "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'placement-bottomLeft')]")
            ship_dropdown = WebDriverWait(self.driver, 5).until(
                EC.visibility_of_element_located(SHIP_DROPDOWN_CONTAINER),
                message="下拉框未显示（点击未生效）"
            )
            # 验证下拉框有选项
            WebDriverWait(self.driver, 5).until(
                lambda driver: len(ship_dropdown.find_elements(By.XPATH,
                                                               ".//div[contains(@class, 'ant-select-item-option') and not(contains(@class, 'ant-select-item-option-content'))]")) > 0,
                message="下拉框已显示，但无选项"
            )
            self.logger.info("✅ 下拉框已成功展开（验证可见+有选项）")
            time.sleep(0.5)  # 等待选项渲染

            # 步骤5：获取所有选项（去重）
            options = ship_dropdown.find_elements(By.XPATH,
                                                  ".//div[contains(@class, 'ant-select-item-option') and not(contains(@class, 'ant-select-item-option-content'))]"
                                                  )
            self.logger.info(f"✅ 原始匹配到{len(options)}个选项节点（未去重）")

            # 去重：存储(商品名, 是否禁用)元组
            unique_options = []
            for option in options:
                goods_name = option.text.strip()
                if not goods_name:
                    continue
                # 判断是否禁用
                is_disabled = "disabled" in option.get_attribute("class") or option.get_attribute("disabled") == "true"
                # 只保留第一次出现的商品
                if goods_name not in [item[0] for item in unique_options]:
                    unique_options.append((goods_name, is_disabled))

            # 区分有效/置灰商品
            valid_goods = []
            disabled_goods = []
            for goods_name, is_disabled in unique_options:
                if is_disabled:
                    disabled_goods.append(goods_name)
                    self.logger.info(f"🔸 置灰不可选商品：{goods_name}")
                else:
                    valid_goods.append(goods_name)
                    self.logger.info(f"✅ 有效可选商品：{goods_name}")

            # 验证默认商品是否在选项中
            if selected_good and selected_good not in valid_goods + disabled_goods:
                self.logger.warning(f"⚠️  默认选中商品「{selected_good}」不在下拉选项中，可能是文本匹配差异")
                selected_good = valid_goods[0] if valid_goods else ""

            # 关键：不主动关闭下拉框（后续选择商品需要保持展开）
            self.logger.info(
                f"📊 商品信息获取成功 - "
                f"有效商品：{len(valid_goods)}个，"
                f"置灰商品：{len(disabled_goods)}个，"
                f"默认选中：{selected_good}"
            )
            return valid_goods, disabled_goods, selected_good
        except TimeoutException as e:
            self.logger.error(f"❌ 获取发货商品信息超时：{str(e)}", exc_info=True)
            # 调试：打印所有下拉框信息
            self.logger.info("📋 超时调试：当前页面所有ant-select-dropdown元素信息：")
            all_dropdowns = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select-dropdown')]")
            for i, dropdown in enumerate(all_dropdowns):
                class_name = dropdown.get_attribute("class")
                style = dropdown.get_attribute("style")
                is_displayed = dropdown.is_displayed()
                inner_options = dropdown.find_elements(By.XPATH,
                                                       ".//div[contains(@class, 'ant-select-item-option') and not(contains(@class, 'ant-select-item-option-content'))]")
                self.logger.info(
                    f"  - 下拉框{i + 1}：class={class_name}, style={style[:100]}, 可见={is_displayed}, 选项数={len(inner_options)}")
                for j, opt in enumerate(inner_options[:3]):
                    self.logger.info(
                        f"      - 选项{j + 1}：text={opt.text.strip()[:30]}, class={opt.get_attribute('class')}")
            self.take_screenshot("get_ship_goods_info_timeout")
            raise
        except Exception as e:
            self.logger.error(f"❌ 获取发货商品信息异常：{str(e)}", exc_info=True)
            self.take_screenshot("get_ship_goods_info_exception")
            raise

    # ===================== 选择指定发货商品 =====================
    def select_ship_good(self, goods_name):
        """
        选择指定的发货商品（核心优化：重试+JS点击+不丢失焦点）
        :param goods_name: 要选择的商品名称（字符串）
        :return: True=选择成功，False=选择失败
        """
        max_retry = 2  # 最多重试2次
        retry_count = 0

        while retry_count < max_retry:
            try:
                self.logger.info(f"🔍 尝试选择商品：{goods_name}（第{retry_count + 1}次）")

                # 步骤1：强制展开下拉框（连续点击2次，对抗自动关闭）
                dropdown_container = self.wait.until(
                    EC.element_to_be_clickable(self.SHIP_GOODS_DROPDOWN),
                    message="商品下拉框容器不可点击"
                )
                # 滚动到下拉框
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown_container)
                time.sleep(0.2)
                # 连续点击2次（确保展开）
                dropdown_container.click()
                time.sleep(0.1)
                dropdown_container.click()
                self.logger.info("✅ 已连续点击2次下拉框，强制展开")

                # 步骤2：锁定body下的下拉框（Ant Design默认挂载位置）
                SHIP_DROPDOWN_BODY = (By.XPATH,
                                      "//body//div[contains(@class, 'ant-select-dropdown') and not(contains(@style, 'display: none')) and not(contains(@style, 'visibility: hidden'))]")
                dropdown_menu = self.wait.until(
                    EC.visibility_of_element_located(SHIP_DROPDOWN_BODY),
                    message="下拉框未展开或不可见"
                )
                self.logger.info("✅ 已锁定body下的下拉框")

                # 步骤3：定位目标选项（文本包含商品名，排除置灰）
                target_option_xpath = (
                    f".//div[contains(@class, 'ant-select-item-option') and "
                    f"not(contains(@class, 'ant-select-item-option-disabled')) and "
                    f"contains(text(), '{goods_name}')]"
                )
                target_option = WebDriverWait(dropdown_menu, 3).until(
                    EC.element_to_be_clickable((By.XPATH, target_option_xpath)),
                    message=f"下拉框内未找到可点击的商品：{goods_name}"
                )

                # 步骤4：JS点击选项（避免被遮挡）
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_option)
                time.sleep(0.1)
                self.driver.execute_script("arguments[0].click();", target_option)
                self.logger.info(f"✅ 已通过JS点击商品选项：{goods_name}")

                # 步骤5：验证选择结果
                selected_elem = WebDriverWait(self.driver, 2).until(
                    EC.visibility_of_element_located(self.SHIP_GOODS_SELECTED_ITEM),
                    message="未找到选中文本显示元素"
                )
                selected_text = selected_elem.text.strip()
                if goods_name in selected_text:
                    self.logger.info(f"✅ 商品选择成功：当前选中「{selected_text}」")
                    return True
                else:
                    self.logger.warning(f"⚠️  选中文本不匹配，预期「{goods_name}」，实际「{selected_text}」")
                    retry_count += 1
                    if retry_count >= max_retry:
                        self.take_screenshot(f"select_ship_good_mismatch_{goods_name}")
                        return False
                    continue

            except TimeoutException as e:
                self.logger.error(f"❌ 第{retry_count + 1}次选择商品超时：{str(e)}")
                retry_count += 1
                if retry_count >= max_retry:
                    self.take_screenshot(f"select_ship_good_timeout_{goods_name}")
                    raise
            except Exception as e:
                self.logger.error(f"❌ 第{retry_count + 1}次选择商品异常：{str(e)}", exc_info=True)
                retry_count += 1
                if retry_count >= max_retry:
                    self.take_screenshot(f"select_ship_good_exception_{goods_name}")
                    raise

        # 重试用尽
        self.logger.error(f"❌ 经过{max_retry}次重试，仍未选择到商品：{goods_name}")
        self.take_screenshot(f"select_ship_good_max_retry_{goods_name}")
        return False

    # ===================== 快速选择配送地址 =====================
    def quick_select_address(self):
        """
        快速选择第一个配送地址（仅校验地址非空）
        :return: True=选择成功，False=选择失败
        """
        try:
            self.logger.info("📌 开始执行地址快速选择操作（选择第一个地址）")

            # 步骤1：点击"快速选择"按钮
            quick_btn = self.wait.until(
                EC.element_to_be_clickable(self.QUICK_SELECT_ADDRESS_BTN),
                message="发货委托书弹窗内未找到「快速选择」按钮"
            )
            quick_btn.click()
            self.logger.info("✅ 已点击「快速选择」按钮")

            # 步骤2：等待地址选择弹窗出现
            self.wait.until(
                EC.visibility_of_element_located(self.ADDRESS_SELECT_POPUP),
                message="地址选择弹窗未弹出"
            )
            self.logger.info("✅ 地址选择弹窗已显示")

            # 步骤3：选择第一个地址
            first_address_locator = (By.XPATH,
                                     f"{self.ADDRESS_SELECT_POPUP[1]}//tr[contains(@class, 'ant-table-row')][1]//div[contains(@class, 'custom-checkbox')]"
                                     )
            first_address_checkbox = self.wait.until(
                EC.element_to_be_clickable(first_address_locator),
                message="地址弹窗内未找到第一个地址的选择框"
            )
            first_address_checkbox.click()
            self.logger.info("✅ 已选择第一个地址")

            # 步骤4：点击地址弹窗的确认按钮
            confirm_btn = self.wait.until(
                EC.element_to_be_clickable(self.ADDRESS_POPUP_CONFIRM_BTN),
                message="地址弹窗内未找到「确 认」按钮"
            )
            confirm_btn.click()
            self.logger.info("✅ 已点击地址弹窗的「确 认」按钮")

            # 等待地址加载
            time.sleep(0.5)

            # 步骤5：校验地址非空
            delivery_addr_span = self.wait.until(
                EC.visibility_of_element_located(self.DELIVERY_ADDRESS_DISPLAY),
                message="配送地址显示元素未找到"
            )
            # 获取地址文本（优先text，title备选）
            filled_addr = delivery_addr_span.text.strip() or delivery_addr_span.get_attribute("title").strip()
            assert filled_addr, "选择地址后，配送地址为空"  # 断言：地址不能为空
            self.logger.info(f"✅ 配送地址已正确显示（非空）：{filled_addr}")
            return True

        except Exception as e:
            self.logger.error(f"❌ 快速选择第一个地址失败：{str(e)}", exc_info=True)
            self.take_screenshot("quick_select_address_failure")
            return False

    # ===================== 判断是否跳转到电子签章页面 =====================
    def is_jump_to_sign_page(self):
        """
        判断是否跳转到法大大电子签章页面
        :return: True=跳转成功，False=跳转失败
        """
        try:
            # 切换到新标签页（签章页可能是新窗口）
            all_windows = self.driver.window_handles
            if len(all_windows) > 1:
                self.driver.switch_to.window(all_windows[-1])
            # 等待页面标题包含"法大大"或"电子签章"（最长10秒）
            WebDriverWait(self.driver, 10).until(
                lambda driver: "法大大" in driver.title or "电子签章" in driver.title,
                message="未跳转至电子签章页面"
            )
            self.logger.info("✅ 成功跳转至电子签章页面")
            # 切回原窗口
            self.driver.switch_to.window(all_windows[0])
            return True
        except TimeoutException:
            self.logger.error("❌ 未跳转至电子签章页面", exc_info=True)
            self.take_screenshot("jump_to_sign_page_failed")
            raise

    # ===================== 等待签章弹窗出现 =====================
    def wait_for_sign_popup(self):
        """
        等待"发货委托书签章"弹窗出现
        :return: True=弹窗出现，False=未出现
        """
        try:
            self.logger.info("📌 等待发货委托书签章弹窗加载")
            self.wait.until(
                EC.visibility_of_element_located(self.SIGN_POPUP_CONTAINER),
                message="发货委托书签章弹窗未出现"
            )
            self.logger.info("✅ 发货委托书签章弹窗已显示")
            return True
        except TimeoutException:
            self.logger.error("❌ 签章弹窗超时未加载", exc_info=True)
            self.take_screenshot("sign_popup_load_timeout")
            raise

    # ===================== 提交发货委托书表单 =====================
    def submit_ship_order(self):
        """
        点击"生成并预览"按钮，提交发货委托书表单
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info("📌 点击生成并预览按钮")

            # 滚动到弹窗底部（确保按钮可见）
            popup_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_POPUP_CONTAINER),
                message="发货委托书弹窗未显示"
            )
            self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight;", popup_elem)
            time.sleep(0.3)

            # 点击提交按钮
            submit_btn = self.wait.until(
                EC.element_to_be_clickable(self.SUBMIT_BTN),
                message="生成并预览按钮未找到/不可点击"
            )
            submit_btn.click()
            self.logger.info("✅ 已点击生成并预览按钮，等待权限校验错误提示")

            # 不需要等待签章弹窗，因为无权限用户不会弹出签章弹窗
            # 直接返回，让调用方立即获取错误提示
            time.sleep(1)  # 短暂等待错误提示显示

            return self
        except Exception as e:
            self.logger.error(f"❌ 点击生成并预览按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("submit_ship_order_failure")
            raise

    # ===================== 获取表单必填项错误提示 =====================
    def get_required_tips(self):
        """
        获取所有必填项错误提示
        :return: 错误提示列表（字符串）
        """
        try:
            self.logger.info("🔍 开始获取必填项错误提示")

            # 等待错误提示出现
            self.wait.until(
                EC.visibility_of_element_located(self.REQUIRED_TIPS),
                message="未找到必填项错误提示"
            )

            # 获取所有错误提示元素
            tip_elements = self.driver.find_elements(*self.REQUIRED_TIPS)
            tips = []
            for elem in tip_elements:
                tip_text = elem.text.strip()
                if tip_text and tip_text not in tips:
                    tips.append(tip_text)

            self.logger.info(f"✅ 已获取必填提示：{tips}")
            return tips

        except TimeoutException:
            self.logger.warning("⚠️ 未找到必填错误提示，可能表单已正确填写")
            return []
        except Exception as e:
            self.logger.error(f"❌ 获取必填提示失败：{str(e)}", exc_info=True)
            self.take_screenshot("get_required_tips_failure")
            raise

    # ===================== 切换到签章弹窗的iframe =====================
    def switch_to_sign_iframe(self):
        """
        切换到签章弹窗的iframe（iframe内的元素必须切换后才能操作）
        :return: 自身对象（链式调用）
        新手提示：iframe是页面嵌套的子页面，必须先切换上下文
        """
        try:
            self.logger.info("🔄 开始切换到签章弹窗iframe")

            # 等待iframe出现
            iframe = self.wait.until(
                EC.presence_of_element_located(self.SIGN_IFRAME),
                message="未找到签章弹窗iframe"
            )

            # 切换到iframe上下文
            self.driver.switch_to.frame(iframe)
            self.logger.info("✅ 成功切换到签章弹窗iframe")

            # 等待iframe内容加载
            time.sleep(2)
            self.logger.info("✅ 签章弹窗iframe内容已加载")

            return self
        except Exception as e:
            self.logger.error(f"❌ 切换到签章弹窗iframe失败：{str(e)}", exc_info=True)
            self.take_screenshot("switch_to_sign_iframe_failure")
            raise

    # ===================== 从iframe切回主文档 =====================
    def switch_back_from_iframe(self):
        """
        从iframe切换回主页面（操作完iframe必须切回）
        :return: 自身对象（链式调用）
        """
        try:
            self.driver.switch_to.default_content()
            self.logger.info("✅ 已从iframe切换回主文档")
            return self
        except Exception as e:
            self.logger.error(f"❌ 切换回主文档失败：{str(e)}")
            raise

    # ===================== 在iframe中点击确认签署按钮 =====================
    def click_confirm_sign_in_iframe(self):
        """
        在iframe中点击"确认签署"按钮
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info("📌 在iframe中点击确认签署按钮")

            # 等待iframe内容加载
            time.sleep(2)

            # 查找确认签署按钮（最长10秒）
            confirm_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.IFRAME_CONFIRM_SIGN_BTN),
                message="iframe中未找到确认签署按钮"
            )

            # 滚动到按钮位置
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
            time.sleep(1)

            # 点击按钮
            confirm_btn.click()
            self.logger.info("✅ 已点击确认签署按钮")

            # 等待验证码输入框出现
            time.sleep(2)

            return self
        except Exception as e:
            self.logger.error(f"❌ 点击确认签署按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_click_confirm_sign_failure")
            raise

    # ===================== 在iframe中点击获取验证码按钮 =====================
    def click_get_verify_code_in_iframe(self):
        """
        在iframe中点击"获取验证码"按钮（检查是否可点击）
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info("📱 点击获取验证码按钮")

            # 查找获取验证码按钮
            get_code_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.IFRAME_GET_VERIFY_CODE_BTN),
                message="iframe中未找到获取验证码按钮"
            )

            # 检查按钮是否可点击（没有倒计时）
            if get_code_btn.is_enabled():
                # 滚动到按钮位置
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", get_code_btn)
                time.sleep(0.5)

                # 点击按钮
                get_code_btn.click()
                self.logger.info("✅ 已点击获取验证码按钮")

                # 等待验证码发送
                time.sleep(3)
            else:
                self.logger.warning("⚠️ 获取验证码按钮被禁用（可能有倒计时）")
        except Exception as e:
            self.logger.error(f"❌ 点击获取验证码按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("click_get_verify_code_failure")
            raise

    # ===================== 获取发货时间 =====================
    def get_ship_time(self):
        """获取发货时间"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            time_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_TIME_COLUMN),
                message="未找到发货时间列"
            )
            ship_time = time_elem.text.strip()
            self.logger.info(f"✅ 发货时间：{ship_time}")
            return ship_time
        except Exception as e:
            self.logger.error(f"❌ 获取发货时间失败：{str(e)}")
            return ""

    # ===================== 获取司机信息 =====================
    def get_driver_info(self):
        """获取司机信息"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            driver_elem = self.wait.until(
                EC.visibility_of_element_located(self.DRIVER_INFO_COLUMN),
                message="未找到司机信息列"
            )
            driver_info = driver_elem.text.strip()
            self.logger.info(f"✅ 司机信息：{driver_info}")
            return driver_info
        except Exception as e:
            self.logger.error(f"❌ 获取司机信息失败：{str(e)}")
            return ""

    # ===================== 获取收货时间 =====================
    def get_receive_time(self):
        """获取收货时间"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.GOODS_DETAIL_TABLE),
                message="货物明细表格未加载"
            )
            time_elem = self.wait.until(
                EC.visibility_of_element_located(self.RECEIVE_TIME_COLUMN),
                message="未找到收货时间列"
            )
            receive_time = time_elem.text.strip()
            self.logger.info(f"✅ 收货时间：{receive_time}")
            return receive_time
        except Exception as e:
            self.logger.error(f"❌ 获取收货时间失败：{str(e)}")
            return ""

    # ===================== 检查上传发货凭证按钮是否显示 =====================
    def check_upload_ship_voucher_button_display(self):
        """检查上传发货凭证按钮是否显示"""
        try:
            self.logger.info("🔍 检查上传发货凭证按钮是否显示...")
            elements = self.driver.find_elements(*self.UPLOAD_SHIP_VOUCHER_BTN)
            if len(elements) > 0:
                element = elements[0]
                self.logger.info(f"✅ 找到上传发货凭证按钮，数量：{len(elements)}")
                
                tag_name = element.tag_name
                class_name = element.get_attribute("class")
                style = element.get_attribute("style")
                display = element.value_of_css_property("display")
                visibility = element.value_of_css_property("visibility")
                opacity = element.value_of_css_property("opacity")
                size = element.size
                location = element.location
                
                self.logger.info(f"📋 按钮详情：tag={tag_name}, class={class_name}")
                self.logger.info(f"📋 按钮样式：style={style}, display={display}, visibility={visibility}, opacity={opacity}")
                self.logger.info(f"📋 按钮尺寸和位置：size={size}, location={location}")
                
                is_displayed = element.is_displayed()
                self.logger.info(f"✅ is_displayed()返回：{is_displayed}")
                
                if not is_displayed:
                    self.logger.info("⚠️ 尝试滚动到按钮位置...")
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(1)
                    is_displayed_after_scroll = element.is_displayed()
                    self.logger.info(f"✅ 滚动后is_displayed()返回：{is_displayed_after_scroll}")
                    return is_displayed_after_scroll
                
                return is_displayed
            else:
                self.logger.info("❌ 未找到上传发货凭证按钮")
                return False
        except Exception as e:
            self.logger.error(f"❌ 检查上传发货凭证按钮失败：{str(e)}", exc_info=True)
            return False

    # ===================== 检查上传收货凭证按钮是否显示 =====================
    def check_upload_receive_voucher_button_display(self):
        """检查上传收货凭证按钮是否显示"""
        try:
            self.logger.info("🔍 检查上传收货凭证按钮是否显示...")
            elements = self.driver.find_elements(*self.UPLOAD_RECEIVE_VOUCHER_BTN)
            if len(elements) > 0:
                element = elements[0]
                self.logger.info(f"✅ 找到上传收货凭证按钮，数量：{len(elements)}")
                
                tag_name = element.tag_name
                class_name = element.get_attribute("class")
                style = element.get_attribute("style")
                display = element.value_of_css_property("display")
                visibility = element.value_of_css_property("visibility")
                opacity = element.value_of_css_property("opacity")
                size = element.size
                location = element.location
                
                self.logger.info(f"📋 按钮详情：tag={tag_name}, class={class_name}")
                self.logger.info(f"📋 按钮样式：style={style}, display={display}, visibility={visibility}, opacity={opacity}")
                self.logger.info(f"📋 按钮尺寸和位置：size={size}, location={location}")
                
                is_displayed = element.is_displayed()
                self.logger.info(f"✅ is_displayed()返回：{is_displayed}")
                
                if not is_displayed:
                    self.logger.info("⚠️ 尝试滚动到按钮位置...")
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(1)
                    is_displayed_after_scroll = element.is_displayed()
                    self.logger.info(f"✅ 滚动后is_displayed()返回：{is_displayed_after_scroll}")
                    return is_displayed_after_scroll
                
                return is_displayed
            else:
                self.logger.info("❌ 未找到上传收货凭证按钮")
                return False
        except Exception as e:
            self.logger.error(f"❌ 检查上传收货凭证按钮失败：{str(e)}", exc_info=True)
            return False

    # ===================== 获取文件数量统计 =====================
    def get_file_count(self):
        """获取文件数量统计"""
        try:
            count_elem = self.wait.until(
                EC.visibility_of_element_located(self.FILE_COUNT_STAT),
                message="未找到文件数量统计"
            )
            count = count_elem.text.strip()
            self.logger.info(f"✅ 文件数量：{count}")
            return count
        except Exception as e:
            self.logger.error(f"❌ 获取文件数量失败：{str(e)}")
            return ""

    # ===================== 获取商品名称 =====================
    def get_ship_goods_name(self):
        """获取商品名称"""
        try:
            goods_elem = self.wait.until(
                EC.visibility_of_element_located(self.SHIP_GOODS_NAME_COLUMN),
                message="未找到商品名称列"
            )
            return goods_elem.text.strip()
        except Exception as e:
            self.logger.error(f"❌ 获取商品名称失败：{str(e)}")
            return ""

    # ===================== 检查实发吨数是否标红 =====================
    def check_actual_ship_tons_red(self):
        """检查实发吨数是否标红显示"""
        try:
            tons_elem = self.wait.until(
                EC.visibility_of_element_located(self.ACTUAL_SHIP_TONS_COLUMN),
                message="未找到实发吨数列"
            )
            class_attr = tons_elem.get_attribute("class") or ""
            is_red = "red" in class_attr.lower()
            self.logger.info(f"✅ 实发吨数标红状态：{is_red}")
            return is_red
        except Exception as e:
            self.logger.error(f"❌ 检查实发吨数标红失败：{str(e)}")
            return False

    # ===================== 检查实收吨数是否标红 =====================
    def check_actual_receive_tons_red(self):
        """检查实收吨数是否标红显示"""
        try:
            tons_elem = self.wait.until(
                EC.visibility_of_element_located(self.ACTUAL_RECEIVE_TONS_COLUMN),
                message="未找到实收吨数列"
            )
            class_attr = tons_elem.get_attribute("class") or ""
            is_red = "red" in class_attr.lower()
            self.logger.info(f"✅ 实收吨数标红状态：{is_red}")
            return is_red
        except Exception as e:
            self.logger.error(f"❌ 检查实收吨数标红失败：{str(e)}")
            return False

    # ===================== 在iframe中输入验证码 =====================
    def input_verify_code_in_iframe(self, code):
        """
        在iframe的验证码输入框中输入验证码
        :param code: 验证码（比如"999999"）
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info(f"📝 在iframe中输入验证码: {code}")

            # 查找验证码输入框
            code_input = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(self.IFRAME_VERIFY_CODE_INPUT),
                message="iframe中未找到验证码输入框"
            )

            # 清空并输入验证码
            code_input.clear()
            code_input.send_keys(code)
            self.logger.info("✅ 验证码输入完成")

            return self
        except Exception as e:
            self.logger.error(f"❌ 输入验证码失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_input_verify_code_failure")
            raise

    # ===================== 点击验证码确认按钮 =====================
    def click_verify_code_confirm_in_iframe(self):
        """
        在iframe中点击验证码"确认"按钮
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info("📌 点击验证码确认按钮")

            # 查找确认按钮
            confirm_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.IFRAME_VERIFY_CODE_CONFIRM_BTN),
                message="iframe中未找到验证码确认按钮"
            )

            # 滚动到按钮位置
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
            time.sleep(0.5)

            # 点击按钮
            confirm_btn.click()
            self.logger.info("✅ 已点击验证码确认按钮")

            # 等待操作完成
            time.sleep(3)

            return self
        except Exception as e:
            self.logger.error(f"❌ 点击验证码确认按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_click_verify_code_confirm_failure")
            raise

    # ===================== 关闭签章弹窗 =====================
    def close_sign_popup(self):
        """
        关闭签章弹窗（主文档中操作）
        :return: 自身对象（链式调用）
        """
        try:
            self.logger.info("📌 关闭签章弹窗")

            # 尝试找右上角的X按钮
            try:
                close_x_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Close' or contains(@class, 'ant-modal-close')]")),
                    message="未找到关闭按钮(X)"
                )
                close_x_btn.click()
                self.logger.info("✅ 已点击右上角关闭按钮(X)")
            except TimeoutException:
                # 尝试找文字"关闭"按钮
                try:
                    close_text_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '关闭')]")),
                        message="未找到关闭按钮(文字)"
                    )
                    close_text_btn.click()
                    self.logger.info("✅ 已点击关闭按钮(文字)")
                except TimeoutException:
                    # 点击弹窗外部关闭
                    self.logger.warning("⚠️ 未找到关闭按钮，尝试点击弹窗外部关闭")
                    modal_mask = self.driver.find_element(By.CLASS_NAME, "ant-modal-wrap")
                    modal_mask.click()

            # 等待弹窗关闭
            self.wait.until(EC.invisibility_of_element_located(self.SIGN_POPUP_CONTAINER))
            self.logger.info("✅ 签章弹窗已关闭")

            return self
        except Exception as e:
            self.logger.error(f"❌ 关闭签章弹窗失败：{str(e)}", exc_info=True)
            self.take_screenshot("close_sign_popup_failure")
            raise

    # ===================== 完整签章流程 =====================
    def complete_sign_process(self, verify_code="999999"):
            """
            完整的电子签章流程（一键执行）
            :param verify_code: 验证码（默认"999999"，可自定义）
            :return: 自身对象（链式调用）
            流程：切换iframe → 确认签署 → 获取验证码 → 输入验证码 → 确认 → 切回主文档 → 关闭弹窗
            新手提示：这是封装好的"一键签章"方法，测试用例直接调用即可
            """
            try:
                self.logger.info("🔄 开始执行完整签章流程")

                # 1. 切换到签章iframe（必须先切换才能操作内部元素）
                self.switch_to_sign_iframe()

                # 2. 点击确认签署按钮（触发验证码流程）
                self.click_confirm_sign_in_iframe()

                # 3. 点击获取验证码按钮（检查按钮是否可点击，避免倒计时冲突）
                self.click_get_verify_code_in_iframe()

                # 4. 在验证码输入框中输入指定验证码
                self.input_verify_code_in_iframe(verify_code)

                # 5. 点击验证码确认按钮（完成验证码验证）
                self.click_verify_code_confirm_in_iframe()

                # 6. 从iframe切回主文档（操作完iframe必须切回，否则后续元素定位失败）
                self.switch_back_from_iframe()

                # 7. 关闭签章弹窗（完成签章后清理弹窗）
                self.close_sign_popup()

                self.logger.info("✅ 完整签章流程执行完毕")
                return self  # 返回自身，支持链式调用

            except Exception as e:
                self.logger.error(f"❌ 完整签章流程执行失败：{str(e)}", exc_info=True)
                # 异常兜底：强制切回主文档，避免后续操作卡住在iframe中
                try:
                    self.switch_back_from_iframe()
                except:
                    pass
                self.take_screenshot("complete_sign_process_failure")
                raise

    # ===================== 上传发货凭证 =====================
    def upload_ship_voucher(self, file_path):
        """上传发货凭证"""
        try:
            import os
            self.logger.info("📤 开始上传发货凭证")
            
            # 鼠标悬停在上传发货凭证按钮上
            self.logger.info("🔍 找到上传发货凭证按钮...")
            upload_btn = self.wait.until(
                EC.element_to_be_clickable(self.UPLOAD_SHIP_VOUCHER_BTN),
                message="未找到上传发货凭证按钮"
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
            time.sleep(1)
            
            self.logger.info("🔍 鼠标悬停在上传发货凭证按钮上...")
            from selenium.webdriver.common.action_chains import ActionChains
            action = ActionChains(self.driver)
            action.move_to_element(upload_btn).pause(2).perform()
            
            self.logger.info("✅ 鼠标悬停完成，等待2秒...")
            time.sleep(2)
            
            # 截图查看鼠标悬停后的状态
            self.take_screenshot("after_hover_upload_ship_voucher")
            
            # 查找所有可见的div元素
            self.logger.info("🔍 查找所有可见的div元素...")
            all_divs = self.driver.find_elements(By.XPATH, "//div")
            visible_divs = []
            for div in all_divs:
                try:
                    text = div.text.strip()
                    if text and len(text) < 50:
                        visible_divs.append(text)
                except:
                    pass
            
            self.logger.info(f"✅ 找到 {len(visible_divs)} 个有文本的div：{visible_divs}")
            
            # 查找包含"单据正常"的元素
            self.logger.info("🔍 查找包含'单据正常'的元素...")
            normal_doc_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), '单据正常')]")
            self.logger.info(f"✅ 找到 {len(normal_doc_elements)} 个包含'单据正常'的元素")
            
            for i, elem in enumerate(normal_doc_elements):
                try:
                    self.logger.info(f"📋 元素{i}：tag={elem.tag_name}, class={elem.get_attribute('class')}, text={elem.text}")
                except:
                    pass
            
            if len(normal_doc_elements) > 0:
                self.logger.info("🔍 使用JavaScript点击包含'单据正常'的元素...")
                self.driver.execute_script("arguments[0].click();", normal_doc_elements[0])
                self.logger.info("✅ 点击单据正常按钮")
                
                time.sleep(2)
                
                # 查找文件输入框
                self.logger.info("🔍 查找文件上传输入框...")
                file_inputs = self.driver.find_elements(By.XPATH, "//input[@type='file']")
                self.logger.info(f"✅ 找到 {len(file_inputs)} 个文件上传输入框")
                
                if len(file_inputs) > 0:
                    if not os.path.isabs(file_path):
                        file_path = self._get_test_file_path(file_path)
                    
                    self.logger.info(f"📤 开始上传文件：{file_path}")
                    file_inputs[0].send_keys(file_path)
                    self.logger.info("✅ 文件上传成功")
                    
                    time.sleep(2)
                    
                    # 点击确定按钮
                    self.logger.info("🔍 查找并点击确定按钮...")
                    confirm_btn_locators = [
                        (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]"),
                        (By.XPATH, "//button[.//span/text()='确 定']")
                    ]
                    
                    confirm_btn = None
                    for locator in confirm_btn_locators:
                        try:
                            confirm_btn = self.wait.until(
                                EC.element_to_be_clickable(locator),
                                message="未找到确定按钮"
                            )
                            break
                        except:
                            continue
                    
                    if confirm_btn:
                        confirm_btn.click()
                        self.logger.info("✅ 点击确定按钮")
                        
                        time.sleep(2)
                        
                        # 点击提交按钮
                        self.logger.info("🔍 查找并点击提交按钮...")
                        submit_btn_locators = [
                            (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='提 交']]"),
                            (By.XPATH, "//button[.//span/text()='提 交']")
                        ]
                        
                        submit_btn = None
                        for locator in submit_btn_locators:
                            try:
                                submit_btn = self.wait.until(
                                    EC.element_to_be_clickable(locator),
                                    message="未找到提交按钮"
                                )
                                break
                            except:
                                continue
                        
                        if submit_btn:
                            submit_btn.click()
                            self.logger.info("✅ 点击提交按钮")
                            time.sleep(3)
                            return True
            
            self.logger.error("❌ 上传发货凭证失败")
            return False
        except Exception as e:
            self.logger.error(f"❌ 上传发货凭证失败：{str(e)}", exc_info=True)
            self.take_screenshot("upload_ship_voucher_failed")
            return False

    # ===================== 上传收货凭证 =====================
    def upload_receive_voucher(self, file_path):
        """上传收货凭证"""
        try:
            import os
            self.logger.info("📤 开始上传收货凭证")
            
            # 鼠标悬停在上传收货凭证按钮上
            self.logger.info("🔍 找到上传收货凭证按钮...")
            upload_btn = self.wait.until(
                EC.element_to_be_clickable(self.UPLOAD_RECEIVE_VOUCHER_BTN),
                message="未找到上传收货凭证按钮"
            )
            
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
            time.sleep(1)
            
            self.logger.info("🔍 鼠标悬停在上传收货凭证按钮上...")
            from selenium.webdriver.common.action_chains import ActionChains
            action = ActionChains(self.driver)
            action.move_to_element(upload_btn).pause(2).perform()
            
            self.logger.info("✅ 鼠标悬停完成，等待2秒...")
            time.sleep(2)
            
            # 截图查看鼠标悬停后的状态
            self.take_screenshot("after_hover_upload_receive_voucher")
            
            # 查找所有可见的div元素
            self.logger.info("🔍 查找所有可见的div元素...")
            all_divs = self.driver.find_elements(By.XPATH, "//div")
            visible_divs = []
            for div in all_divs:
                try:
                    text = div.text.strip()
                    if text and len(text) < 50:
                        visible_divs.append(text)
                except:
                    pass
            
            self.logger.info(f"✅ 找到 {len(visible_divs)} 个有文本的div：{visible_divs}")
            
            # 查找包含"单据正常"的元素
            self.logger.info("🔍 查找包含'单据正常'的元素...")
            normal_doc_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), '单据正常')]")
            self.logger.info(f"✅ 找到 {len(normal_doc_elements)} 个包含'单据正常'的元素")
            
            for i, elem in enumerate(normal_doc_elements):
                try:
                    self.logger.info(f"📋 元素{i}：tag={elem.tag_name}, class={elem.get_attribute('class')}, text={elem.text}")
                except:
                    pass
            
            if len(normal_doc_elements) > 0:
                self.logger.info("🔍 使用JavaScript点击包含'单据正常'的元素...")
                self.driver.execute_script("arguments[0].click();", normal_doc_elements[0])
                self.logger.info("✅ 点击单据正常按钮")
                
                time.sleep(2)
                
                # 查找文件输入框
                self.logger.info("🔍 查找文件上传输入框...")
                file_inputs = self.driver.find_elements(By.XPATH, "//input[@type='file']")
                self.logger.info(f"✅ 找到 {len(file_inputs)} 个文件上传输入框")
                
                if len(file_inputs) > 0:
                    if not os.path.isabs(file_path):
                        file_path = self._get_test_file_path(file_path)
                    
                    self.logger.info(f"📤 开始上传文件：{file_path}")
                    file_inputs[0].send_keys(file_path)
                    self.logger.info("✅ 文件上传成功")
                    
                    time.sleep(2)
                    
                    # 点击确定按钮
                    self.logger.info("🔍 查找并点击确定按钮...")
                    confirm_btn_locators = [
                        (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]"),
                        (By.XPATH, "//button[.//span/text()='确 定']")
                    ]
                    
                    confirm_btn = None
                    for locator in confirm_btn_locators:
                        try:
                            confirm_btn = self.wait.until(
                                EC.element_to_be_clickable(locator),
                                message="未找到确定按钮"
                            )
                            break
                        except:
                            continue
                    
                    if confirm_btn:
                        confirm_btn.click()
                        self.logger.info("✅ 点击确定按钮")
                        
                        time.sleep(2)
                        
                        # 点击提交按钮
                        self.logger.info("🔍 查找并点击提交按钮...")
                        submit_btn_locators = [
                            (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='提 交']]"),
                            (By.XPATH, "//button[.//span/text()='提 交']")
                        ]
                        
                        submit_btn = None
                        for locator in submit_btn_locators:
                            try:
                                submit_btn = self.wait.until(
                                    EC.element_to_be_clickable(locator),
                                    message="未找到提交按钮"
                                )
                                break
                            except:
                                continue
                        
                        if submit_btn:
                            submit_btn.click()
                            self.logger.info("✅ 点击提交按钮")
                            time.sleep(3)
                            return True
            
            self.logger.error("❌ 上传收货凭证失败")
            return False
        except Exception as e:
            self.logger.error(f"❌ 上传收货凭证失败：{str(e)}", exc_info=True)
            self.take_screenshot("upload_receive_voucher_failed")
            return False
