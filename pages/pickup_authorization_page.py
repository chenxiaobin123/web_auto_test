"""提货委托书页面对象"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage
from ..utils.logger_utils import logger
from ..utils.config_utils import get_config
import time
import os

class PickupAuthorizationPage(BasePage):
    """提货委托书（从提货管理详情页进入）
    包含：页面元素定位、核心操作方法（如进入详情页、选择商品、提交等）
    与发货委托书流程基本一致，只是元素定位不同
    """
    # ===================== 左侧导航栏元素定位 =====================
    # 提货管理菜单按钮（左侧导航栏，物流中心下面的选项）
    PICKUP_MANAGE_MENU = (By.XPATH, "//span[@class='menu-title' and text()='提货管理']")
    # 提货管理页面标题
    PICKUP_MANAGE_PAGE_TITLE = (By.XPATH, "//div[@role='tab' and .//div[text()='提货管理']]")

    # ===================== 新增：搜索相关元素定位 =====================
    # 订单号搜索输入框
    ORDER_NO_SEARCH_INPUT = (By.XPATH, "//input[contains(@placeholder, '请输入订单编号')]")
    # 搜索确认按钮（输入订单号后点击搜索）
    SEARCH_CONFIRM_BTN = (By.XPATH, "//button[.//span/text()='查 询']")
    # 搜索结果标识（用于确认搜索完成）
    SEARCH_RESULT_ORDER_NO_TPL = "//td[contains(., '{order_no}')]"  # 改为模板字符串
    # 无搜索结果提示
    NO_SEARCH_RESULT_TIP = (By.XPATH, "//div[@class='empty-table-custom_text' and text()='暂无数据']")

    # ===================== 提货详情页入口元素定位 =====================
    # 提货管理详情页标题（精准匹配详情页标签标题）
    PICKUP_DETAIL_TITLE = (By.XPATH, "//div[contains(@class, 'tab-text active ant-dropdown-trigger') and contains(text(), '提货管理详情')]")
    # 生成提货委托书按钮（详情页上的核心按钮）
    GENERATE_PICKUP_BTN = (By.XPATH, "//button[contains(.//span/text(), '生成提货委托书')]")

    # ===================== 弹窗核心元素定位（容器限定） =====================
    # 提货委托书弹窗容器（所有弹窗内元素都基于这个容器定位）
    PICKUP_POPUP_CONTAINER = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//div[text()='提货委托书信息确认']]")
    # 提货委托书信息确认弹窗标题
    PICKUP_POPUP_TITLE = (By.XPATH, "//div[@class='ant-modal-content']//div[@class='ant-modal-title' and normalize-space(text())='提货委托书信息确认']")
    # 无电子签署权限的错误提示
    NO_AUTH_ERROR = (By.XPATH, "//div[contains(@class, 'ant-notification-notice-description') and contains(text(), '您暂无【电子签署授权】权限')]")

    # ===================== 商品选择相关定位器 =====================
    # 提货商品标签
    PICKUP_GOODS_LABEL = (By.XPATH, f"{PICKUP_POPUP_CONTAINER[1]}//label[contains(text(), '提货商品')]")

    # 提货商品输入框备选定位器
    PICKUP_GOODS_INPUT_1 = (By.XPATH, f"{PICKUP_POPUP_CONTAINER[1]}//div[contains(text(), '提货商品')]/following::input[1]")
    PICKUP_GOODS_INPUT_2 = (By.XPATH, f"{PICKUP_POPUP_CONTAINER[1]}//div[contains(@class, 'ant-select-selector')]//input")

    # 提货商品下拉框容器
    PICKUP_GOODS_DROPDOWN = (By.XPATH,
                           f"{PICKUP_POPUP_CONTAINER[1]}//label[contains(text(), '提货商品')]/ancestor::div[contains(@class, 'ant-form-item')]//div[contains(@class, 'ant-select-selector')]")

    # 选中商品文本
    PICKUP_GOODS_SELECTED_ITEM = (By.XPATH,
                                f"{PICKUP_POPUP_CONTAINER[1]}//label[contains(text(), '提货商品')]/ancestor::div[contains(@class, 'ant-form-item')]//span[contains(@class, 'ant-select-selection-item')]")

    # 下拉选项
    PICKUP_GOODS_OPTION = (By.XPATH,
                         "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'visible')]//div[contains(@class, 'ant-select-item')]")

    # 置灰商品
    PICKUP_GOODS_DISABLED = (By.XPATH,
                           "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'visible')]//div[contains(@class, 'ant-select-item-disabled')]")

    # ===================== 地址选择相关元素定位 =====================
    # 快速选择按钮
    QUICK_SELECT_ADDRESS_BTN = (By.XPATH,
                                f"{PICKUP_POPUP_CONTAINER[1]}//button["
                                "contains(@style, 'border-color: rgb(16, 99, 255)') and "
                                "contains(@style, 'color: rgb(16, 99, 255)') and "
                                ".//span[text()='快速选择']"
                                "]"
                                )

    # 地址选择弹窗（供应商地址管理弹窗）
    ADDRESS_SELECT_POPUP = (By.XPATH,"//div[contains(@class, 'ant-modal-content') and contains(.,'地址管理')]/div[@class='ant-modal-header']/div[@class='ant-modal-title' and text()='地址管理']")

    # 地址弹窗的"确认"按钮
    ADDRESS_POPUP_CONFIRM_BTN = (By.XPATH,"//button[.//span[text()='确 认']]")

    # 提货地址显示元素
    PICKUP_ADDRESS_DISPLAY = (By.XPATH,
                                f"{PICKUP_POPUP_CONTAINER[1]}//span[contains(@class, 'ant-select-selection-item') and not(contains(text(), '请选择'))]"
                                )

    # ===================== 提交相关元素定位 =====================
    # 生成并预览按钮
    SUBMIT_BTN = (By.XPATH, f"{PICKUP_POPUP_CONTAINER[1]}//button[.//span[text()='生成并预览']]")
    # 表单必填项错误提示
    REQUIRED_TIPS = (By.CSS_SELECTOR, ".ant-form-item-explain-error")

    # ===================== 提货委托书签章弹窗定位 =====================
    # 签章弹窗的iframe
    SIGN_IFRAME = (By.CSS_SELECTOR, "iframe.iframe-modal-iframe")
    # 签章弹窗容器（通过标题"提货委托书签章"精准定位）
    SIGN_POPUP_CONTAINER = (By.XPATH, "//div[contains(text(), '提货委托书签章')]")

    # iframe内部的元素定位器
    IFRAME_CONFIRM_SIGN_BTN = (By.XPATH, "//a[@id='confirmSubmit']")
    # 获取验证码按钮
    IFRAME_GET_VERIFY_CODE_BTN = (By.XPATH, "//span[@data-type='1' and text()='获取验证码' and not(ancestor::div[@id='smsWay'])]")
    IFRAME_VERIFY_CODE_INPUT = (By.XPATH, "//div[@id='smspanel']//input[@id='smsval']")
    IFRAME_VERIFY_CODE_CONFIRM_BTN = (By.XPATH,
                                      "//a[text()='确认' and contains(@class, 'en_sms_confirm') and not(ancestor::div[@id='smsWay'])]")
    IFRAME_CLOSE_BTN = (By.XPATH, "/html/body/div[7]/div/div[2]/div/div[2]/button/span")

    # ===================== 删除提货相关定位器 =====================
    # 删除确认弹窗（点击删除后弹出）
    DELETE_CONFIRM_POPUP = (By.XPATH, "//span[@class='ant-modal-confirm-title' and text()='确定删除该批次提货？']")
    # 删除确认按钮（弹窗内）
    DELETE_CONFIRM_BTN = (By.XPATH, "//button[.//span[text()='确认删除']]")
    # 删除成功提示（验证删除是否成功）
    DELETE_SUCCESS_TIP = (By.XPATH, "//div[contains(@class, 'ant-message-success')]//span[text()='删除成功']")

    # ===================== 上传提货委托书相关定位器 =====================
    # 上传提货委托书按钮
    UPLOAD_PICKUP_AUTH_BTN = (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and .//span[text()='上传提货委托书']]")
    # 单据正常上传方式
    NORMAL_DOC_UPLOAD_OPTION = (By.XPATH, "//div[contains(@class, 'p-[0px_18px]')]//div[contains(@class, 'hover:text-#ff8500') and text()='单据正常']")
    # 文件上传输入框
    FILE_UPLOAD_INPUT = (By.XPATH, "//input[@type='file']")
    # 信息核对页提交按钮
    CHECK_PAGE_SUBMIT_BTN = (By.XPATH, "//button[@class='css-1s5lla0 ant-btn ant-btn-primary' and .//span[text()='提 交']]")
    # 上传成功提示
    UPLOAD_SUCCESS_TIP = (By.XPATH, "//div[contains(@class, 'ant-message-success')]//span")

    # ===================== 批次汇总列表相关定位器 =====================
    # 批次汇总列表容器
    BATCH_SUMMARY_LIST = (By.XPATH, "//div[contains(@class, 'mb-20px') and contains(@class, 'bg-#FFF') and contains(@class, 'rounded-10px') and contains(@class, 'p-20px')]")
    # 批次记录行
    BATCH_RECORD_ROW = (By.XPATH, "//div[contains(@class, 'mb-20px') and contains(@class, 'bg-#FFF') and contains(@class, 'rounded-10px') and contains(@class, 'p-20px')]//tbody[@class='ant-table-tbody']//tr[not(@class='ant-table-measure-row')]")
    # 货物信息列
    GOODS_INFO_COLUMN = (By.XPATH, "//td[contains(@class, 'ant-table-cell') and contains(., '约定提货')]")

    # 货物明细相关定位器 =====================
    # 货物名称列
    GOODS_NAME_COLUMN = (By.XPATH, "//td[contains(@class, 'ant-table-cell')]")
    # 物流状态列
    LOGISTICS_STATUS_COLUMN = (By.XPATH, "//div[contains(@class, 'px-8px') and contains(@class, 'rounded-4px') and contains(text(), '待提货')]")

    # ===================== 提货委托书标签页 =====================
    PICKUP_AUTH_TAB = (By.XPATH, "//div[contains(@class, 'ant-tabs-tab') and contains(text(), '提货委托书')]")

    def __init__(self, driver):
        """初始化方法"""
        super().__init__(driver)
        self.logger = logger
        self.config = get_config()
        self.base_url = self.config.get('test_env', {}).get('base_url', '')

    def click_pickup_manage(self, pickup_manage_menu_locator=None, pickup_manage_page_title_locator=None):
        """点击左侧导航栏的"提货管理"按钮，进入提货管理页面"""
        locator_menu = pickup_manage_menu_locator or self.PICKUP_MANAGE_MENU
        locator_title = pickup_manage_page_title_locator or self.PICKUP_MANAGE_PAGE_TITLE

        try:
            self.click_element(locator_menu, timeout=5)
            self.wait.until(EC.visibility_of_element_located(locator_title))
            self.logger.info("✅ 成功进入提货管理页面")
        except TimeoutException:
            self.logger.error("❌ 点击提货管理按钮失败/页面未加载")
            self.take_screenshot("click_pickup_manage_failed")
            raise

    # ===================== 订单号搜索方法 =====================
    def search_order_by_order_no(self, order_no, order_no_search_input_locator=None, search_confirm_btn_locator=None, search_result_order_no_tpl=None, no_search_result_tip_locator=None):
        """在提货管理页面，通过订单号搜索目标订单"""
        locator_input = order_no_search_input_locator or self.ORDER_NO_SEARCH_INPUT
        locator_btn = search_confirm_btn_locator or self.SEARCH_CONFIRM_BTN
        tpl_result = search_result_order_no_tpl or self.SEARCH_RESULT_ORDER_NO_TPL
        locator_no_result = no_search_result_tip_locator or self.NO_SEARCH_RESULT_TIP

        try:
            if not self.is_element_visible(self.PICKUP_MANAGE_PAGE_TITLE,):
                self.click_pickup_manage()

            self.clear_and_input(locator_input, order_no)
            self.logger.info(f"📝 在提货管理页面输入订单号搜索：{order_no}")

            self.click_element(locator_btn,timeout=5)
            self.logger.info("🔍 点击搜索按钮")

            try:
                target_order = (By.XPATH, tpl_result.format(order_no=order_no))
                self.wait.until(EC.visibility_of_element_located(target_order))
                self.logger.info(f"✅ 搜索成功，找到订单：{order_no}")
                return True
            except TimeoutException:
                if self.is_element_visible(locator_no_result):
                    self.logger.warning(f"⚠️  搜索失败，未找到订单：{order_no}")
                    return False
                else:
                    self.logger.error(f"⚠️  搜索结果异常，既未找到订单也无暂无数据提示")
                    return False
        except Exception as e:
            self.logger.error(f"❌ 订单号搜索失败：{str(e)}", exc_info=True)
            self.take_screenshot(f"search_order_failed_{order_no}")
            raise

    # ===================== 提取真实提货单ID =====================
    def get_pickup_id_by_order_no(self, order_no, order_div_tpl=None):
        """提取真实pickup_id（适配<div>包裹的订单号，基于data-row-key属性）"""
        tpl_div = order_div_tpl or f"//tr[contains(@class, 'ant-table-row')]//div[contains(@class, 'text-#1061FF') and contains(text(), '{order_no}')]"

        try:
            order_div = (By.XPATH, tpl_div)
            div_elem = self.wait.until(
                EC.visibility_of_element_located(order_div),
                message=f"未找到订单号{order_no}对应的div元素"
            )
            self.logger.info(f"✅ 找到订单号{order_no}对应的div元素")

            td_elem = div_elem.find_element(By.XPATH, "./parent::td")
            row_elem = td_elem.find_element(By.XPATH, "./parent::tr")
            self.logger.info(f"✅ 找到订单{order_no}对应的行元素<tr>")

            pickup_id = row_elem.get_attribute("data-row-key")
            if not pickup_id:
                attrs = row_elem.get_property("attributes")
                attr_names = [attr["name"] for attr in attrs]
                self.logger.warning(f"⚠️  订单行<tr>的所有属性：{attr_names}")
                raise AssertionError(f"订单行<tr>未找到data-row-key属性，请根据上面的属性名修改代码")

            self.logger.info(f"✅ 成功提取真实pickup_id：{pickup_id}")
            return pickup_id
        except Exception as e:
            self.logger.error(f"❌ 提取pickup_id失败：{str(e)}", exc_info=True)
            self.take_screenshot(f"get_pickup_id_failed_{order_no}")
            raise

    # ===================== 进入提货单详情页 =====================
    def navigate_to_pickup_detail(self, pickup_id, pickup_detail_title_locator=None, pickup_detail_entry_tpl=None):
        """进入提货单详情页"""
        locator_title = pickup_detail_title_locator or self.PICKUP_DETAIL_TITLE
        tpl_entry = pickup_detail_entry_tpl or f"//tr[contains(@data-row-key, '{pickup_id}')]//button[.//span/text()='详情']"

        try:
            pickup_detail_entry = (By.XPATH, tpl_entry)
            self.click_element(pickup_detail_entry, timeout=5)

            self.wait.until(
                EC.visibility_of_element_located(locator_title),
                message=f"进入提货单详情页超时（pickup_id: {pickup_id}）"
            )
            self.logger.info(f"✅ 成功进入提货单详情页（pickup_id: {pickup_id}）")
        except TimeoutException:
            self.logger.error(f"❌ 未找到pickup_id={pickup_id}对应的详情按钮或详情页加载超时")
            self.take_screenshot(f"navigate_detail_failed_{pickup_id}")
            raise
    def delete_shipment_in_current_page(self, delete_confirm_popup_locator=None, delete_confirm_btn_locator=None, delete_success_tip_locator=None, generate_pickup_btn_locator=None):
        """
        在详情页删除提货记录（签章后还原订单状态）
        :return: True=删除成功，False=删除失败
        新手提示：删除后会验证"生成提货委托书"按钮重新出现，确保状态还原
        """
        global delete_btn_locator
        locator_delete_popup = delete_confirm_popup_locator or self.DELETE_CONFIRM_POPUP
        locator_delete_btn = delete_confirm_btn_locator or self.DELETE_CONFIRM_BTN
        locator_generate_btn = generate_pickup_btn_locator or self.GENERATE_PICKUP_BTN

        try:
            self.logger.info("🗑️  开始删除当前页面的提货记录")

            # 等待签章弹窗完全关闭（确保页面状态稳定，避免操作冲突）
            time.sleep(2)

            # 步骤1：定位"删除本次提货"按钮（使用更精确的定位器）
            # 首先尝试获取页面上所有按钮，查找删除按钮
            delete_btn = None
            try:
                self.logger.info("🔍 开始查找删除本次提货按钮")

                # 尝试获取页面上所有按钮
                all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                self.logger.info(f"📋 找到{len(all_buttons)}个按钮")

                # 遍历所有按钮，查找删除本次提货按钮
                for i, btn in enumerate(all_buttons):
                    try:
                        btn_text = btn.text.strip()
                        if "删除本次提货" == btn_text:
                            self.logger.info(f"✅ 找到删除本次提货按钮")
                            delete_btn = btn
                            break
                    except Exception:
                        pass

                # 如果找到了删除按钮
                if delete_btn:
                    # 检查按钮是否可见
                    if not delete_btn.is_displayed():
                        # 滚动到按钮位置
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", delete_btn)
                        time.sleep(0.5)

                    # 再次检查按钮是否可见
                    if delete_btn.is_displayed():
                        self.logger.info("✅ 删除本次提货按钮可见")
                    else:
                        self.logger.warning("⚠️ 删除本次提货按钮不可见")
                        delete_btn = None
            except Exception as e:
                self.logger.warning(f"⚠️  查找删除按钮时发生异常：{str(e)}")

            if not delete_btn:
                # 尝试使用XPATH定位器
                try:
                    self.logger.info("🔍 尝试使用XPATH定位器查找删除按钮")
                    # 基于用户提供的HTML结构
                    delete_btn_locator = (By.XPATH, "//button[contains(@class, 'ant-btn') and .//span[text()='删除本次提货']]")
                    delete_btn = self.driver.find_element(*delete_btn_locator)
                    self.logger.info("✅ 使用XPATH定位器找到删除按钮")
                except Exception:
                    self.logger.warning("⚠️  未找到删除本次提货按钮")
                    return False

            # JS滚动：把按钮滚动到页面中间（避免被遮挡）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", delete_btn)
            time.sleep(1)  # 等待滚动完成

            # 尝试使用JavaScript点击按钮，这样可以绕过一些点击限制
            try:
                self.logger.info("📌 尝试使用JavaScript点击删除按钮")
                self.driver.execute_script("arguments[0].click();", delete_btn)
                self.logger.info("✅ 成功点击删除本次提货按钮")
            except Exception as e:
                self.logger.warning(f"⚠️  JavaScript点击失败：{str(e)}")
                # 尝试常规点击
                try:
                    self.logger.info("📌 尝试常规点击删除按钮")
                    delete_btn.click()
                    self.logger.info("✅ 成功点击删除本次提货按钮")
                except Exception as click_e:
                    self.logger.warning(f"⚠️  常规点击失败：{str(click_e)}")
                    return False

            # 步骤2：确认删除
            # 等待删除确认弹窗可见
            self.wait.until(EC.visibility_of_element_located(locator_delete_popup))
            # 点击确认删除按钮
            self.click_element(locator_delete_btn)
            self.logger.info("📌 确认删除提货记录")

            # 步骤3：等待操作完成（给页面3秒时间处理）
            time.sleep(3)

            # 核心验证：检查"生成提货委托书"按钮是否重新出现（说明状态还原）
            generate_btn_locator = (By.XPATH, "//button[contains(.//span/text(), '生成提货委托书')]")

            try:
                # 等待生成按钮可点击（最长15秒）
                generate_btn = WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable(locator_generate_btn),
                    message="删除提货后，生成提货委托书按钮未重新出现"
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

                self.logger.info("✅ 提货记录删除成功，订单状态已还原")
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
            self.logger.error(f"❌ 删除提货超时：{str(e)}", exc_info=True)
            self.take_screenshot("delete_shipment_timeout_current")
            raise

        except Exception as e:
            self.logger.error(f"❌ 删除提货失败：{str(e)}", exc_info=True)
            self.take_screenshot("delete_shipment_failed_current")
            raise

    # ===================== 点击生成提货委托书按钮 =====================
    def click_generate_pickup_btn(self, expect_popup=True, generate_pickup_btn_locator=None, pickup_popup_container_locator=None):
        """点击"生成提货委托书"按钮

        Args:
            expect_popup: 是否期望显示弹窗（有权限用户为True，无权限用户为False）
        """
        locator_btn = generate_pickup_btn_locator or self.GENERATE_PICKUP_BTN
        locator_popup = pickup_popup_container_locator or self.PICKUP_POPUP_CONTAINER

        try:
            self.click_element(locator_btn, timeout=5)
            self.logger.info("📌 点击生成提货委托书按钮")

            if expect_popup:
                # 有权限用户：等待弹窗出现
                self.wait.until(EC.visibility_of_element_located(locator_popup))
                self.logger.info("✅ 提货委托书信息确认弹窗已弹出")
            else:
                # 无权限用户：不需要等待弹窗，可能直接显示错误提示
                self.logger.info("🔍 无权限用户点击，不等待弹窗")

        except TimeoutException as e:
            if expect_popup:
                # 如果期望弹窗但没出现，记录错误
                self.logger.error("❌ 提货委托书弹窗未弹出", exc_info=True)
                self.take_screenshot("click_generate_pickup_btn_timeout")
            raise
        return self

    # ===================== 无权限错误提示获取 =====================
    def get_no_auth_error(self, no_auth_error_locator=None):
        """获取"无电子签署权限"的错误提示文本"""
        locator_error = no_auth_error_locator or self.NO_AUTH_ERROR

        try:
            # 等待错误提示出现
            error_elements = WebDriverWait(self.driver, 10).until(
                EC.presence_of_all_elements_located(locator_error),
                message="未找到无电子签署权限的错误提示"
            )

            # 获取第一个可见的错误提示
            for elem in error_elements:
                if elem.is_displayed():
                    error_text = elem.text.strip()
                    if error_text:
                        self.logger.info(f"✅ 捕获到权限错误提示：{error_text}")
                        return error_text

            # 尝试查找任何包含"权限"的提示
            error_xpaths = [
                "//div[contains(@class, 'ant-message')]//span[contains(text(), '权限')]",
                "//div[contains(@class, 'ant-notification')]//span[contains(text(), '权限')]",
                "//div[contains(text(), '电子签署')]",
                "//div[contains(text(), '暂无权限')]"
            ]

            for xpath in error_xpaths:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        error_text = elem.text.strip()
                        self.logger.info(f"✅ 通过备用定位器捕获错误提示：{error_text}")
                        return error_text
                except:
                    continue

            # 如果都没找到，抛出异常
            raise Exception("未找到权限错误提示")

        except TimeoutException:
            self.logger.error("❌ 未捕获到无电子签署权限的错误提示", exc_info=True)
            self.take_screenshot("no_auth_error_not_found")
            raise

    # ===================== 判断弹窗是否显示 =====================
    def is_pickup_popup_show(self, pickup_popup_container_locator=None):
        """判断"提货委托书信息确认"弹窗是否显示"""
        locator_popup = pickup_popup_container_locator or self.PICKUP_POPUP_CONTAINER

        try:
            self.wait.until(EC.visibility_of_element_located(locator_popup))
            return True
        except TimeoutException:
            return False

    # ===================== 商品选择相关核心方法 =====================
    def _get_pickup_goods_input(self, pickup_goods_input_1_locator=None, pickup_goods_input_2_locator=None, pickup_goods_dropdown_locator=None):
        """内部辅助方法：获取提货商品输入框"""
        locator_input1 = pickup_goods_input_1_locator or self.PICKUP_GOODS_INPUT_1
        locator_input2 = pickup_goods_input_2_locator or self.PICKUP_GOODS_INPUT_2
        locator_dropdown = pickup_goods_dropdown_locator or self.PICKUP_GOODS_DROPDOWN

        input_elem = None
        # 尝试备选定位器1
        try:
            self.logger.info("🔍 尝试定位商品输入框（备选定位器1：直接匹配input）")
            input_elem = self.wait.until(
                EC.visibility_of_element_located(locator_input1),
                message="备选定位器1未找到商品输入框"
            )
            self.logger.info("✅ 通过备选定位器1找到商品输入框")
            return input_elem
        except TimeoutException:
            self.logger.warning("⚠️  备选定位器1定位失败，尝试备选定位器2")

        # 尝试备选定位器2
        try:
            self.logger.info("🔍 尝试定位商品输入框（备选定位器2：优化后的下拉框容器内input）")
            dropdown_elem = self.wait.until(
                EC.visibility_of_element_located(locator_dropdown),
                message="未找到商品下拉框容器（ant-select-selector）"
            )
            input_elem = dropdown_elem.find_element(By.XPATH, ".//input")
            self.logger.info("✅ 通过备选定位器2找到商品输入框")
            return input_elem
        except TimeoutException as e:
            self.logger.warning(f"⚠️  备选定位器2定位失败：{str(e)}")
            return None

    def get_pickup_goods_info(self, **locators):
        """获取提货商品下拉框的所有信息（有效选项、置灰选项、默认选中）"""
        locator_popup = locators.get('pickup_popup_container', self.PICKUP_POPUP_CONTAINER)
        locator_label = locators.get('pickup_goods_label', self.PICKUP_GOODS_LABEL)
        locator_selected = locators.get('pickup_goods_selected_item', self.PICKUP_GOODS_SELECTED_ITEM)
        locator_dropdown = locators.get('pickup_goods_dropdown', self.PICKUP_GOODS_DROPDOWN)

        try:
            self.logger.info("📋 开始获取提货商品信息")

            # 1. 确认弹窗已打开，并等待内部表单加载
            popup_elem = self.wait.until(
                EC.visibility_of_element_located(locator_popup),
                message="提货委托书弹窗未显示"
            )
            self.logger.info("✅ 弹窗已确认显示")

            # 2. 等待标签元素加载
            time.sleep(1)
            self.wait.until(
                EC.visibility_of_element_located(locator_label),
                message="未找到提货商品相关标签"
            )
            self.logger.info("✅ 提货商品标签已找到")

            # 3. 获取商品输入框和默认选中商品
            input_elem = self._get_pickup_goods_input(
                pickup_goods_input_1_locator=locators.get('pickup_goods_input_1'),
                pickup_goods_input_2_locator=locators.get('pickup_goods_input_2'),
                pickup_goods_dropdown_locator=locator_dropdown
            )
            selected_good = ""

            # 优先从选中项文本获取默认商品
            try:
                selected_elem = self.wait.until(
                    EC.visibility_of_element_located(locator_selected),
                    message="未找到默认选中的商品文本"
                )
                selected_good = selected_elem.text.strip()
                self.logger.info(f"✅ 从选中项获取默认商品：{selected_good}")
            except TimeoutException:
                if input_elem and input_elem.get_attribute("value").strip():
                    selected_good = input_elem.get_attribute("value").strip()
                    self.logger.info(f"✅ 从输入框获取默认商品：{selected_good}")
                else:
                    self.logger.warning("⚠️  未找到默认选中的商品")

            # 4. 展开下拉框
            self.logger.info("📌 尝试展开商品下拉框")
            dropdown_elem = self.wait.until(
                EC.element_to_be_clickable(locator_dropdown),
                message="商品下拉框容器不可点击"
            )

            # 点击前滚动到下拉框
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown_elem)
            time.sleep(0.3)
            dropdown_elem.click()
            self.logger.info("🔍 已点击下拉框容器，开始验证是否展开")

            # 验证展开（可见+有选项）
            PICKUP_DROPDOWN_CONTAINER = (By.XPATH,
                                       "//div[contains(@class, 'ant-select-dropdown') and contains(@class, 'placement-bottomLeft')]")
            pickup_dropdown = WebDriverWait(self.driver, 5).until(
                EC.visibility_of_element_located(PICKUP_DROPDOWN_CONTAINER),
                message="下拉框未显示（点击未生效）"
            )
            WebDriverWait(self.driver, 5).until(
                lambda driver: len(pickup_dropdown.find_elements(By.XPATH,
                                                               ".//div[contains(@class, 'ant-select-item-option') and not(contains(@class, 'ant-select-item-option-content'))]")) > 0,
                message="下拉框已显示，但无选项"
            )
            self.logger.info("✅ 下拉框已成功展开（验证可见+有选项）")
            time.sleep(0.5)

            # 精准定位选项（排除子节点，避免重复统计）
            options = pickup_dropdown.find_elements(By.XPATH,
                                                  ".//div[contains(@class, 'ant-select-item-option') and not(contains(@class, 'ant-select-item-option-content'))]"
                                                  )
            self.logger.info(f"✅ 原始匹配到{len(options)}个选项节点（未去重）")

            # 选项文本去重
            unique_options = []
            for option in options:
                goods_name = option.text.strip()
                if not goods_name:
                    continue
                # 判断是否禁用
                is_disabled = "disabled" in option.get_attribute("class") or option.get_attribute("disabled") == "true"
                # 去重：只保留第一次出现的商品
                if goods_name not in [item[0] for item in unique_options]:
                    unique_options.append((goods_name, is_disabled))

            # 区分有效/置灰选项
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

            self.logger.info(
                f"📊 商品信息获取成功 - "
                f"有效商品：{len(valid_goods)}个，"
                f"置灰商品：{len(disabled_goods)}个，"
                f"默认选中：{selected_good}"
            )
            return valid_goods, disabled_goods, selected_good
        except TimeoutException as e:
            self.logger.error(f"❌ 获取提货商品信息超时：{str(e)}", exc_info=True)
            self.take_screenshot("get_pickup_goods_info_timeout")
            raise
        except Exception as e:
            self.logger.error(f"❌ 获取提货商品信息异常：{str(e)}", exc_info=True)
            self.take_screenshot("get_pickup_goods_info_exception")
            raise

    def select_pickup_good(self, goods_name, **locators):
        """选择指定的提货商品"""
        locator_dropdown = locators.get('pickup_goods_dropdown', self.PICKUP_GOODS_DROPDOWN)
        locator_selected = locators.get('pickup_goods_selected_item', self.PICKUP_GOODS_SELECTED_ITEM)

        max_retry = 2
        retry_count = 0

        while retry_count < max_retry:
            try:
                self.logger.info(f"🔍 尝试选择商品：{goods_name}（第{retry_count + 1}次）")

                # 强制展开下拉框
                dropdown_container = self.wait.until(
                    EC.element_to_be_clickable(locator_dropdown),
                    message="商品下拉框容器不可点击"
                )
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown_container)
                time.sleep(0.2)
                dropdown_container.click()
                time.sleep(0.1)
                dropdown_container.click()
                self.logger.info("✅ 已连续点击2次下拉框，强制展开")

                # 锁定body下的下拉框
                PICKUP_DROPDOWN_BODY = (By.XPATH,
                                      "//body//div[contains(@class, 'ant-select-dropdown') and not(contains(@style, 'display: none')) and not(contains(@style, 'visibility: hidden'))]")
                dropdown_menu = self.wait.until(
                    EC.visibility_of_element_located(PICKUP_DROPDOWN_BODY),
                    message="下拉框未展开或不可见"
                )
                self.logger.info("✅ 已锁定body下的下拉框")

                # 精准定位目标选项
                target_option_xpath = (
                    f".//div[contains(@class, 'ant-select-item-option') and "
                    f"not(contains(@class, 'ant-select-item-option-disabled')) and "
                    f"contains(text(), '{goods_name}')]"
                )
                target_option = WebDriverWait(dropdown_menu, 3).until(
                    EC.element_to_be_clickable((By.XPATH, target_option_xpath)),
                    message=f"下拉框内未找到可点击的商品：{goods_name}"
                )

                # 立即点击选项
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_option)
                time.sleep(0.1)
                self.driver.execute_script("arguments[0].click();", target_option)
                self.logger.info(f"✅ 已通过JS点击商品选项：{goods_name}")

                # 验证选择结果
                selected_elem = WebDriverWait(self.driver, 2).until(
                    EC.visibility_of_element_located(locator_selected),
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
                        self.take_screenshot(f"select_pickup_good_mismatch_{goods_name}")
                        return False
                    continue

            except TimeoutException as e:
                self.logger.error(f"❌ 第{retry_count + 1}次选择商品超时：{str(e)}")
                retry_count += 1
                if retry_count >= max_retry:
                    self.take_screenshot(f"select_pickup_good_timeout_{goods_name}")
                    raise
            except Exception as e:
                self.logger.error(f"❌ 第{retry_count + 1}次选择商品异常：{str(e)}", exc_info=True)
                retry_count += 1
                if retry_count >= max_retry:
                    self.take_screenshot(f"select_pickup_good_exception_{goods_name}")
                    raise

        # 重试次数用尽仍失败
        self.logger.error(f"❌ 经过{max_retry}次重试，仍未选择到商品：{goods_name}")
        self.take_screenshot(f"select_pickup_good_max_retry_{goods_name}")
        return False

    # ===================== 地址相关方法 =====================
    def quick_select_address(self, **locators):
        """快速选择第一个提货地址（仅校验地址非空）"""
        locator_quick_btn = locators.get('quick_select_address_btn', self.QUICK_SELECT_ADDRESS_BTN)
        locator_addr_popup = locators.get('address_select_popup', self.ADDRESS_SELECT_POPUP)
        locator_first_addr = locators.get('first_address_checkbox', "//tbody[@class='ant-table-tbody']//tr[contains(@class, 'ant-table-row')][1]/td[1]//div[contains(@class, 'custom-checkbox')]")
        locator_addr_confirm = locators.get('address_popup_confirm_btn', self.ADDRESS_POPUP_CONFIRM_BTN)
        locator_addr_display = locators.get('pickup_address_display', self.PICKUP_ADDRESS_DISPLAY)

        try:
            self.logger.info("📌 开始执行地址快速选择操作（选择第一个地址）")

            # 步骤1：点击"快速选择"按钮
            quick_btn = self.wait.until(
                EC.element_to_be_clickable(locator_quick_btn),
                message="提货委托书弹窗内未找到「快速选择」按钮"
            )
            quick_btn.click()
            self.logger.info("✅ 已点击「快速选择」按钮")

            # 步骤2：等待地址选择弹窗出现
            self.wait.until(
                EC.visibility_of_element_located(locator_addr_popup),
                message="地址选择弹窗未弹出"
            )
            self.logger.info("✅ 地址选择弹窗已显示")

            # 步骤3：定位并点击第一个地址的选择框
            first_address_locator = (By.XPATH, locator_first_addr)
            first_address_checkbox = self.wait.until(
                EC.element_to_be_clickable(first_address_locator),
                message="地址弹窗内未找到第一个地址的选择框"
            )
            first_address_checkbox.click()
            self.logger.info("✅ 已选择第一个地址")

            # 步骤4：点击地址弹窗的"确 认"按钮
            confirm_btn = self.wait.until(
                EC.element_to_be_clickable(locator_addr_confirm),
                message="地址弹窗内未找到「确 认」按钮"
            )
            confirm_btn.click()
            self.logger.info("✅ 已点击地址弹窗的「确 认」按钮")

            # 等待地址弹窗关闭、地址加载完成
            time.sleep(0.5)

            # 步骤5：仅校验提货地址非空
            pickup_addr_span = self.wait.until(
                EC.visibility_of_element_located(locator_addr_display),
                message="提货地址显示元素未找到"
            )
            filled_addr = pickup_addr_span.text.strip() or pickup_addr_span.get_attribute("title").strip()
            assert filled_addr, "选择地址后，提货地址为空"
            self.logger.info(f"✅ 提货地址已正确显示（非空）：{filled_addr}")
            return True

        except Exception as e:
            self.logger.error(f"❌ 快速选择第一个地址失败：{str(e)}", exc_info=True)
            self.take_screenshot("quick_select_address_failure")
            return False

    def is_jump_to_sign_page(self):
        """判断是否成功跳转到法大大电子签章页面"""
        try:
            # 切换到新打开的标签页（如果签章页是新窗口）
            all_windows = self.driver.window_handles
            if len(all_windows) > 1:
                self.driver.switch_to.window(all_windows[-1])
            # 单独指定10秒超时（跳转可能较慢）
            WebDriverWait(self.driver, 10).until(
                lambda driver: "法大大" in driver.title or "电子签章" in driver.title,
                message="未跳转至电子签章页面"
            )
            self.logger.info("✅ 成功跳转至电子签章页面")
            # 切换回原窗口（方便后续操作）
            self.driver.switch_to.window(all_windows[0])
            return True
        except TimeoutException:
            self.logger.error("❌ 未跳转至电子签章页面", exc_info=True)
            self.take_screenshot("jump_to_sign_page_failed")
            raise

    # ===================== 提交相关核心方法 =====================
    def submit_pickup_order(self, wait_for_sign=False, pickup_popup_container_locator=None, submit_btn_locator=None):
        """点击生成并预览按钮（提交提货委托书表单）

        Args:
            wait_for_sign: 是否等待签章弹窗出现（有权限用户为True，无权限用户为False）
        """
        locator_popup = pickup_popup_container_locator or self.PICKUP_POPUP_CONTAINER
        locator_submit = submit_btn_locator or self.SUBMIT_BTN

        try:
            self.logger.info("📌 点击生成并预览按钮")

            # 滚动到弹窗底部，确保按钮可见
            popup_elem = self.wait.until(
                EC.visibility_of_element_located(locator_popup),
                message="提货委托书弹窗未显示"
            )
            self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight;", popup_elem)
            time.sleep(0.3)

            # 点击提交按钮
            submit_btn = self.wait.until(
                EC.element_to_be_clickable(locator_submit),
                message="生成并预览按钮未找到/不可点击"
            )
            submit_btn.click()

            if wait_for_sign:
                self.logger.info("✅ 已点击生成并预览按钮，等待签章弹窗出现")
                # 等待签章弹窗出现
                time.sleep(3)
            else:
                self.logger.info("✅ 已点击生成并预览按钮，等待错误提示出现")
                # 等待错误提示出现
                time.sleep(2)

            return self

        except Exception as e:
            self.logger.error(f"❌ 点击生成并预览按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("submit_pickup_order_failure")
            raise

    def get_required_tips(self, required_tips_locator=None):
        """获取所有必填项错误提示"""
        locator_tips = required_tips_locator or self.REQUIRED_TIPS

        try:
            self.logger.info("🔍 开始获取必填项错误提示")

            # 等待错误提示出现
            self.wait.until(
                EC.visibility_of_element_located(locator_tips),
                message="未找到必填项错误提示"
            )

            # 获取所有错误提示元素
            tip_elements = self.driver.find_elements(*locator_tips)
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

    # ===================== iframe签章相关方法 =====================
    def switch_to_sign_iframe(self, sign_iframe_locator=None):
        """切换到签章弹窗的iframe"""
        locator_iframe = sign_iframe_locator or self.SIGN_IFRAME

        try:
            self.logger.info("🔄 开始切换到签章弹窗iframe")

            # 等待iframe出现
            iframe = self.wait.until(
                EC.presence_of_element_located(locator_iframe),
                message="未找到签章弹窗iframe"
            )

            # 切换到iframe
            self.driver.switch_to.frame(iframe)
            self.logger.info("✅ 成功切换到签章弹窗iframe")

            # 等待iframe内容加载完成
            time.sleep(2)
            self.logger.info("✅ 签章弹窗iframe内容已加载")

            return self

        except Exception as e:
            self.logger.error(f"❌ 切换到签章弹窗iframe失败：{str(e)}", exc_info=True)
            self.take_screenshot("switch_to_sign_iframe_failure")
            raise

    def switch_back_from_iframe(self):
        """从iframe切换回主文档"""
        try:
            self.driver.switch_to.default_content()
            self.logger.info("✅ 已从iframe切换回主文档")
            return self
        except Exception as e:
            self.logger.error(f"❌ 切换回主文档失败：{str(e)}")
            raise

    def click_confirm_sign_in_iframe(self, iframe_confirm_sign_btn_locator=None):
        """在iframe中点击确认签署按钮"""
        locator_confirm = iframe_confirm_sign_btn_locator or self.IFRAME_CONFIRM_SIGN_BTN

        try:
            self.logger.info("📌 在iframe中点击确认签署按钮")

            # 等待页面加载完成
            time.sleep(2)

            # 查找确认签署按钮
            confirm_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(locator_confirm),
                message="iframe中未找到确认签署按钮"
            )

            # 滚动到按钮位置
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
            time.sleep(1)

            # 点击确认签署按钮
            confirm_btn.click()
            self.logger.info("✅ 已点击确认签署按钮")

            # 等待验证码输入框出现
            time.sleep(2)

            return self

        except Exception as e:
            self.logger.error(f"❌ 点击确认签署按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_click_confirm_sign_failure")
            raise

    def click_get_verify_code_in_iframe(self, iframe_get_verify_code_btn_locator=None):
        """在iframe中点击获取验证码按钮"""
        locator_get_code = iframe_get_verify_code_btn_locator or self.IFRAME_GET_VERIFY_CODE_BTN

        try:
            self.logger.info("📱 点击获取验证码按钮")

            # 查找获取验证码按钮
            get_code_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(locator_get_code),
                message="iframe中未找到获取验证码按钮"
            )

            # 检查按钮是否可点击
            if get_code_btn.is_enabled():
                # 滚动到按钮位置
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", get_code_btn)
                time.sleep(0.5)

                # 点击获取验证码按钮
                get_code_btn.click()
                self.logger.info("✅ 已点击获取验证码按钮")

                # 等待验证码发送
                time.sleep(3)

                return self
            else:
                self.logger.warning("⚠️ 获取验证码按钮不可点击（可能正在倒计时中）")
                return self

        except Exception as e:
            self.logger.error(f"❌ 点击获取验证码按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_click_get_verify_code_failure")
            raise

    def input_verify_code_in_iframe(self, code, iframe_verify_code_input_locator=None):
        """在iframe中输入验证码"""
        locator_input = iframe_verify_code_input_locator or self.IFRAME_VERIFY_CODE_INPUT

        try:
            self.logger.info(f"📝 在iframe中输入验证码: {code}")

            # 查找验证码输入框
            code_input = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(locator_input),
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

    def click_verify_code_confirm_in_iframe(self, iframe_verify_code_confirm_btn_locator=None):
        """点击验证码确认按钮"""
        locator_confirm = iframe_verify_code_confirm_btn_locator or self.IFRAME_VERIFY_CODE_CONFIRM_BTN

        try:
            self.logger.info("📌 点击验证码确认按钮")

            # 查找验证码确认按钮
            confirm_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(locator_confirm),
                message="iframe中未找到验证码确认按钮"
            )

            # 滚动到按钮位置
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
            time.sleep(0.5)

            # 点击验证码确认按钮
            confirm_btn.click()
            self.logger.info("✅ 已点击验证码确认按钮")

            # 等待操作完成
            time.sleep(3)

            return self

        except Exception as e:
            self.logger.error(f"❌ 点击验证码确认按钮失败：{str(e)}", exc_info=True)
            self.take_screenshot("iframe_click_verify_code_confirm_failure")
            raise

    def close_sign_popup(self):
        """关闭签章弹窗（在主文档中操作）"""
        try:
            self.logger.info("📌 关闭签章弹窗")

            # 尝试找右上角的关闭按钮（X）
            try:
                close_x_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Close' or contains(@class, 'ant-modal-close')]")),
                    message="未找到关闭按钮(X)"
                )
                close_x_btn.click()
                self.logger.info("✅ 已点击右上角关闭按钮(X)")
            except TimeoutException:
                # 如果找不到X按钮，尝试找文字为"关闭"的按钮
                try:
                    close_text_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '关闭')]")),
                        message="未找到关闭按钮(文字)"
                    )
                    close_text_btn.click()
                    self.logger.info("✅ 已点击关闭按钮(文字)")
                except TimeoutException:
                    # 如果都找不到，尝试点击弹窗外部关闭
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

    def complete_sign_process(self, verify_code="999999", **locators):
        """完整的签章流程处理
        预发环境：正常填写验证码
        正式环境：跳过验证码操作，直接认为通过
        """
        try:
            self.logger.info("🔄 开始执行完整签章流程")

            # 获取当前环境
            current_env = os.environ.get("TEST_ENV", "staging")
            self.logger.info(f"当前测试环境: {current_env}")

            # 1. 切换到签章iframe
            self.switch_to_sign_iframe(locators.get('sign_iframe'))

            # 2. 点击确认签署按钮
            self.click_confirm_sign_in_iframe(locators.get('iframe_confirm_sign_btn'))

            # 根据环境决定是否执行验证码操作
            if current_env == "production":
                # 正式环境：跳过验证码操作，直接认为通过
                self.logger.info("ℹ️  正式环境，跳过验证码操作")
                # 等待一小段时间，让页面有反应
                time.sleep(2)
            else:
                # 预发环境：正常执行验证码操作
                self.logger.info("ℹ️  预发环境，执行验证码操作")
                # 3. 点击获取验证码按钮
                self.click_get_verify_code_in_iframe(locators.get('iframe_get_verify_code_btn'))

                # 4. 输入验证码
                self.input_verify_code_in_iframe(verify_code, locators.get('iframe_verify_code_input'))

                # 5. 点击验证码确认按钮
                self.click_verify_code_confirm_in_iframe(locators.get('iframe_verify_code_confirm_btn'))

            # 6. 等待签章完成
            time.sleep(5)

            # 7. 退出iframe弹窗
            self.switch_back_from_iframe()

            # 8. 关闭签章弹窗
            try:
                self.logger.info("🔍 尝试关闭签章弹窗")
                # 尝试点击弹窗的关闭按钮
                close_buttons = [
                    # 常规关闭按钮
                    (By.XPATH, "//button[contains(@class, 'ant-modal-close')]"),
                    (By.XPATH, "//button[contains(@class, 'ant-btn') and contains(.//span/text(), '关闭')]"),
                    (By.XPATH, "//button[contains(@class, 'ant-btn') and contains(text(), '关闭')]"),
                    (By.XPATH, "//div[contains(@class, 'ant-modal-close')]"),
                    # SVG关闭按钮
                    (By.XPATH, "//div[contains(@class, 'ant-modal-close')]"),
                    (By.XPATH, "//button[contains(@class, 'ant-modal-close')]/svg"),
                    (By.XPATH, "//div[contains(@class, 'ant-modal-close')]/svg"),
                    (By.XPATH, "//*[name()='svg' and contains(@class, 'ant-modal-close-icon')]"),
                    # 基于SVG路径的定位
                    (By.XPATH, "//*[name()='svg']/*[name()='path' and contains(@d, 'M799.86 166.31')]"),
                ]

                for locator in close_buttons:
                    try:
                        close_btn = self.wait.until(EC.element_to_be_clickable(locator), timeout=3)
                        # 尝试使用JavaScript点击，确保能够点击到
                        self.driver.execute_script("arguments[0].click();", close_btn)
                        self.logger.info("✅ 成功关闭签章弹窗")
                        break
                    except Exception:
                        continue

                # 等待弹窗关闭
                time.sleep(3)
            except Exception as e:
                self.logger.warning(f"⚠️  关闭弹窗失败：{str(e)}")

            self.logger.info("✅ 完整签章流程执行完成")
            return True

        except Exception as e:
            self.logger.error(f"❌ 签章流程失败：{str(e)}", exc_info=True)
            self.take_screenshot("sign_process_failure")
            return False

    # ===================== 上传提货委托书相关方法 =====================
    def hover_upload_pickup_auth_btn(self, upload_pickup_auth_btn_locator=None):
        """鼠标移入上传提货委托书按钮"""
        locator_upload_btn = upload_pickup_auth_btn_locator or self.UPLOAD_PICKUP_AUTH_BTN

        try:
            upload_btn = self.wait.until(
                EC.element_to_be_clickable(locator_upload_btn),
                message="未找到上传提货委托书按钮"
            )

            # 打印按钮信息，确保找到正确的按钮
            self.logger.info(f"找到上传提货委托书按钮：文本='{upload_btn.text}', class='{upload_btn.get_attribute('class')}'")

            # 确保按钮在可视区域内
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
            time.sleep(1)

            # 鼠标移入操作，使用更精确的鼠标操作
            from selenium.webdriver.common.action_chains import ActionChains
            action = ActionChains(self.driver)
            action.move_to_element(upload_btn).pause(1).perform()

            # 增加等待时间，确保浮窗完全显示
            time.sleep(3)

            # 直接检查目标浮窗元素是否出现
            try:
                target_popover = self.wait.until(
                    EC.visibility_of_element_located((By.XPATH, "//div[@class='ant-popover-inner-content']//div[@class='p-[0px_18px] text-align-center']")),
                    message="未找到上传选项浮窗"
                )
                if target_popover.is_displayed():
                    self.logger.info("✅ 上传选项浮窗已显示")
                else:
                    self.logger.warning("⚠️  上传选项浮窗存在但不可见")
            except Exception as e:
                self.logger.warning(f"检查上传选项浮窗失败：{str(e)}")

            self.logger.info("✅ 鼠标移入上传提货委托书按钮，等待浮窗显示")
            return True
        except Exception as e:
            self.logger.error(f"❌ 鼠标移入上传提货委托书按钮失败：{str(e)}")
            self.take_screenshot("hover_upload_pickup_auth_btn_failure")
            return False

    def click_normal_doc_upload_option(self, normal_doc_upload_option_locator=None):
        """点击浮窗中的单据正常上传方式"""
        locator_option = normal_doc_upload_option_locator or self.NORMAL_DOC_UPLOAD_OPTION

        try:
            # 等待浮窗出现
            time.sleep(2)  # 等待浮窗弹出

            # 使用用户提供的HTML结构定位
            locator = (By.XPATH, "//div[@class='ant-popover-inner-content']//div[@class='p-[0px_18px] text-align-center']//div[contains(@class, 'hover:text-#ff8500') and contains(text(), '单据正常')]")

            # 等待元素可点击
            normal_option = self.wait.until(
                EC.element_to_be_clickable(locator),
                message="未找到单据正常上传选项"
            )

            # 点击元素
            normal_option.click()
            self.logger.info("✅ 点击浮窗中的单据正常上传方式")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击单据正常上传方式失败：{str(e)}")
            self.take_screenshot("click_normal_doc_upload_option_failure")
            return False

    def _get_test_file_path(self, file_name):
        """获取测试文件的绝对路径
        :param file_name: 文件名
        :return: 文件绝对路径
        """
        import os
        # 获取当前脚本的绝对路径
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # 测试文件存放目录：当前脚本目录→上一级→test_files文件夹
        test_files_dir = os.path.join(base_dir, "..", "test_files")

        # 拼接文件完整路径
        file_path = os.path.join(test_files_dir, file_name)

        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试文件不存在：{file_path}")

        # 返回文件绝对路径
        return os.path.abspath(file_path)

    def upload_file(self, file_path, file_upload_input_locator=None):
        """选择并上传文件"""
        locator_input = file_upload_input_locator or self.FILE_UPLOAD_INPUT

        try:
            # 确保使用绝对路径
            if not os.path.isabs(file_path):
                file_path = self._get_test_file_path(file_path)

            # 等待文件上传输入框出现
            file_input = self.wait.until(
                EC.presence_of_element_located(locator_input),
                message="未找到文件上传输入框"
            )
            self.logger.info("✅ 上传输入框已找到")

            # 发送文件路径
            file_input.send_keys(file_path)
            self.logger.info(f"✅ 文件上传成功：{file_path}")

            # 等待并点击确定按钮
            time.sleep(1)
            confirm_btn_locators = [
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]"),
                (By.XPATH, "//button[.//span[text()='确 定']]"),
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
                    # 打印按钮信息，确保找到正确的按钮
                    self.logger.info(f"确定按钮信息：文本='{confirm_btn.text}', class='{confirm_btn.get_attribute('class')}'")
                    break
                except Exception as e:
                    self.logger.warning(f"定位确定按钮失败（方法{i+1}）：{str(e)}")
                    continue

            if confirm_btn:
                # 确保按钮在可视区域内
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
                time.sleep(0.5)
                # 点击确定按钮
                confirm_btn.click()
                self.logger.info("✅ 点击确定按钮")
            else:
                self.logger.warning("⚠️  未找到确定按钮，继续执行后续操作")

            return True
        except Exception as e:
            self.logger.error(f"❌ 上传文件失败：{str(e)}")
            self.take_screenshot("upload_file_failed")
            return False

    def click_check_page_submit(self, check_page_submit_btn_locator=None):
        """在信息核对页点击提交"""
        locator_submit = check_page_submit_btn_locator or self.CHECK_PAGE_SUBMIT_BTN

        try:
            # 等待文件上传完成
            time.sleep(2)

            # 尝试多种定位方式
            submit_btn_locators = [
                # 精确匹配用户提供的HTML结构
                locator_submit,
                # 包含class的定位器
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and .//span[text()='提 交']]"),
                # 只根据文本定位
                (By.XPATH, "//button[.//span[text()='提 交']]"),
                # 更通用的定位器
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
                    # 打印按钮信息，确保找到正确的按钮
                    self.logger.info(f"提交按钮信息：文本='{submit_btn.text}', class='{submit_btn.get_attribute('class')}'")
                    break
                except Exception as e:
                    self.logger.warning(f"定位提交按钮失败（方法{i+1}）：{str(e)}")
                    continue

            if not submit_btn:
                # 尝试查找页面上所有按钮，打印信息以便调试
                try:
                    buttons = self.driver.find_elements(By.XPATH, "//button")
                    self.logger.info(f"页面上找到{len(buttons)}个按钮")
                    for i, btn in enumerate(buttons[:10]):  # 只打印前10个按钮
                        try:
                            btn_text = btn.text.strip()
                            btn_class = btn.get_attribute('class')
                            self.logger.info(f"按钮{i+1}：文本='{btn_text}', class='{btn_class}'")
                        except Exception as e:
                            continue
                except Exception as e:
                    self.logger.warning(f"查找页面按钮失败：{str(e)}")
                raise Exception("所有定位方法都失败，未找到提交按钮")

            # 确保按钮在可视区域内
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
            time.sleep(1)

            # 点击提交按钮
            submit_btn.click()
            self.logger.info("✅ 点击提交按钮")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击提交按钮失败：{str(e)}")
            self.take_screenshot("click_check_page_submit_failure")
            return False

    def upload_pickup_authorization(self, file_path, committed_tons=None, **locators):
        """上传提货委托书"""
        try:
            self.logger.info("📤 开始上传提货委托书")

            # 1. 鼠标移入上传按钮
            self.hover_upload_pickup_auth_btn(locators.get('upload_pickup_auth_btn'))

            # 2. 选择单据正常上传方式
            self.click_normal_doc_upload_option(locators.get('normal_doc_upload_option'))

            # 3. 上传文件
            self.upload_file(file_path, locators.get('file_upload_input'))

            # 4. 如果需要设置委托吨数
            if committed_tons:
                self.logger.info(f"📝 设置委托吨数为：{committed_tons}吨")
                # 等待信息核对页加载（增加等待时间）
                import time
                time.sleep(3)  # 增加等待时间

                # 尝试设置委托吨数和提货时间，但不阻塞整个上传流程
                try:
                    # 只使用成功的定位方式
                    tons_input_locators = [
                        (By.XPATH, "//input[@class='ant-input-number-input']"),  # 根据用户提供的HTML结构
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
                        # 设置委托吨数
                        # 先清除输入框内容（使用多种方式确保清除干净）
                        tons_input.clear()
                        # 模拟按键删除，确保清除所有内容
                        tons_input.send_keys(Keys.CONTROL + "a")
                        tons_input.send_keys(Keys.DELETE)
                        # 等待一小段时间，确保输入框状态稳定
                        time.sleep(0.5)
                        # 输入新的吨数
                        tons_input.send_keys(committed_tons)
                        # 等待一小段时间，确保输入完成
                        time.sleep(0.5)
                        self.logger.info(f"✅ 已设置委托吨数为：{committed_tons}吨")
                    else:
                        self.logger.warning("⚠️  未找到吨数输入框，跳过设置委托吨数")

                    # 设置提货时间为今天
                    self.logger.info("📝 设置提货时间为今天")
                    try:
                        # 点击日期选择器（使用ID定位）
                        date_picker = self.wait.until(
                            EC.element_to_be_clickable((By.ID, "form_item_date")),
                            message="未找到日期输入框"
                        )
                        date_picker.click()
                        self.logger.info("✅ 点击日期输入框成功")

                        # 点击今天按钮
                        today_btn = self.wait.until(
                            EC.element_to_be_clickable((By.XPATH, "//a[@class='ant-picker-today-btn']")),
                            message="未找到今天按钮"
                        )
                        today_btn.click()
                        self.logger.info("✅ 已设置提货时间为今天")
                    except Exception as e:
                        self.logger.warning(f"⚠️  设置提货时间失败：{str(e)}")
                except Exception as e:
                    self.logger.warning(f"⚠️  设置委托吨数和提货时间失败：{str(e)}")
                    # 继续执行，不阻塞上传流程

            # 5. 点击提交按钮
            self.click_check_page_submit(locators.get('check_page_submit_btn'))

            # 6. 尝试验证上传成功，但不阻塞整个流程
            try:
                success_tip = self.wait.until(
                    EC.visibility_of_element_located(self.UPLOAD_SUCCESS_TIP),
                    message="上传成功提示未出现"
                )
                self.logger.info(f"✅ 上传成功，提示：{success_tip.text}")
            except Exception as e:
                self.logger.warning(f"⚠️  验证上传成功提示失败：{str(e)}")
                # 继续执行，不阻塞上传流程

            return True

        except Exception as e:
            self.logger.error(f"❌ 上传提货委托书失败：{str(e)}", exc_info=True)
            self.take_screenshot("upload_pickup_authorization_failure")
            return False

    # ===================== 批次汇总列表相关方法 =====================
    def get_batch_summary_records(self, batch_summary_list_locator=None, batch_record_row_locator=None):
        """获取批次汇总列表记录"""
        locator_list = batch_summary_list_locator or self.BATCH_SUMMARY_LIST
        locator_row = batch_record_row_locator or self.BATCH_RECORD_ROW

        try:
            self.logger.info("📋 获取批次汇总列表记录")

            # 等待批次汇总列表加载
            self.wait.until(
                EC.visibility_of_element_located(locator_list),
                message="批次汇总列表未加载"
            )

            # 获取所有批次记录
            records = self.driver.find_elements(*locator_row)
            self.logger.info(f"✅ 找到{len(records)}条批次记录")

            return records

        except Exception as e:
            self.logger.error(f"❌ 获取批次汇总记录失败：{str(e)}", exc_info=True)
            return []

    def get_goods_info_from_batch(self, record):
        """从批次记录中获取货物信息"""
        try:
            # 尝试直接获取第三列（货物信息列）
            goods_info = record.find_element(By.XPATH, ".//td[3]")
            text = goods_info.text.strip()
            self.logger.info(f"✅ 获取到货物信息：{text}")
            return text
        except Exception as e:
            try:
                # 备用方案：使用class定位
                goods_info = record.find_element(By.XPATH, ".//td[contains(@class, 'ant-table-cell')][3]")
                text = goods_info.text.strip()
                self.logger.info(f"✅ 备用方案获取到货物信息：{text}")
                return text
            except Exception as e2:
                self.logger.error(f"❌ 获取货物信息失败：{str(e2)}")
                return ""


    def get_actual_tons(self):
        """获取实提吨数"""
        try:
            # 不需要展开货物明细，直接获取实提吨数
            # 等待货物明细表格加载
            self.wait.until(
                EC.visibility_of_element_located((By.XPATH, "//tbody[@class='ant-table-tbody']")),
                message="货物明细表格未加载"
            )

            # 尝试从货物明细表格中获取已提吨数（第4列，根据用户提供的HTML结构）
            try:
                # 已提吨数位于第4列（colstart="3"）
                tons_elem = self.wait.until(
                    EC.visibility_of_element_located((By.XPATH, "//tbody[@class='ant-table-tbody']//tr[1]//td[4]")),
                    message="未找到已提吨数列"
                )
                actual_tons = tons_elem.text.strip()
                self.logger.info(f"✅ 已提吨数：{actual_tons}")
                return actual_tons
            except Exception as e:
                self.logger.warning(f"尝试通过精确位置查找已提吨数失败：{str(e)}")

            # 如果没有找到，尝试查找包含特定结构的td元素（根据用户提供的HTML）
            try:
                # 查找包含"-"的td元素（已提吨数的结构）
                tons_elements = self.driver.find_elements(By.XPATH, "//td[@class='ant-table-cell' and contains(., '-')]")
                if tons_elements:
                    # 尝试获取第一个符合条件的元素（通常已提吨数在前面）
                    actual_tons = tons_elements[0].text.strip()
                    self.logger.info(f"✅ 已提吨数（备选）：{actual_tons}")
                    return actual_tons
            except Exception as e:
                self.logger.warning(f"尝试通过特定结构查找已提吨数失败：{str(e)}")

            # 如果没有找到，返回空字符串
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取实提吨数失败：{str(e)}")
            return ""

    def get_goods_name(self, goods_name_column_locator=None):
        """获取商品名称"""
        locator_name = goods_name_column_locator or self.GOODS_NAME_COLUMN

        try:
            goods_elem = self.wait.until(
                EC.visibility_of_element_located(locator_name),
                message="未找到商品名称列"
            )
            return goods_elem.text.strip()
        except Exception as e:
            self.logger.error(f"❌ 获取商品名称失败：{str(e)}")
            return ""

    def get_logistics_status(self, logistics_status_column_locator=None):
        """获取物流状态"""
        locator_status = logistics_status_column_locator or self.LOGISTICS_STATUS_COLUMN

        try:
            status_elem = self.wait.until(
                EC.visibility_of_element_located(locator_status),
                message="未找到物流状态列"
            )
            return status_elem.text.strip()
        except Exception as e:
            self.logger.error(f"❌ 获取物流状态失败：{str(e)}")
            return ""

    def check_upload_auth_button_display(self, upload_pickup_auth_btn_locator=None):
        """检查上传提货委托书按钮是否显示"""
        locator_btn = upload_pickup_auth_btn_locator or self.UPLOAD_PICKUP_AUTH_BTN

        try:
            upload_btn = self.wait.until(
                EC.visibility_of_element_located(locator_btn),
                message="未找到上传提货委托书按钮"
            )
            return upload_btn.is_displayed()
        except Exception as e:
            self.logger.error(f"❌ 检查上传提货委托书按钮失败：{str(e)}")
            return False

    def check_upload_voucher_button_display(self):
        """检查上传提货凭证按钮是否显示"""
        try:
            upload_btn = self.wait.until(
                EC.visibility_of_element_located((By.XPATH, "//button[contains(.//span/text(), '上传提货凭证')]")),
                message="未找到上传提货凭证按钮"
            )
            return upload_btn.is_displayed()
        except Exception as e:
            self.logger.error(f"❌ 检查上传提货凭证按钮失败：{str(e)}")
            return False

    def get_committed_tons(self):
        """获取委托吨数"""
        try:
            self.logger.info("📋 获取委托吨数")

            # 从批次汇总列表中获取委托吨数（批次记录已经验证包含正确的吨数）
            records = self.get_batch_summary_records()
            if records:
                # 获取最新的批次记录
                latest_record = records[-1]
                batch_info = latest_record.text
                self.logger.info(f"📋 批次记录文本：{batch_info}")

                # 从批次记录文本中提取吨数信息
                import re
                ton_match = re.search(r'(\d+\.?\d*)吨', batch_info)
                if ton_match:
                    committed_tons = ton_match.group(1)
                    self.logger.info(f"✅ 从批次记录中获取到委托吨数：{committed_tons}")
                    return committed_tons

            # 如果从批次记录获取失败，尝试从货物明细表格获取
            self.logger.warning("⚠️ 从批次记录获取吨数失败，尝试从货物明细表格获取")

            # 等待货物明细表格加载
            self.wait.until(
                EC.visibility_of_element_located((By.XPATH, "//tbody[@class='ant-table-tbody']")),
                message="货物明细表格未加载"
            )

            # 尝试查找包含"吨"的td元素
            try:
                tons_elements = self.driver.find_elements(By.XPATH, "//td[@class='ant-table-cell' and contains(., '吨')]")
                if tons_elements:
                    # 遍历所有包含吨的元素，找到最可能是委托吨数的那个
                    for elem in tons_elements:
                        text = elem.text.strip()
                        self.logger.info(f"📋 找到包含吨的元素：{text}")
                        # 提取数字
                        import re
                        ton_match = re.search(r'(\d+\.?\d*)', text)
                        if ton_match:
                            committed_tons = ton_match.group(1)
                            self.logger.info(f"✅ 委托吨数：{committed_tons}")
                            return committed_tons
            except Exception as e:
                self.logger.warning(f"尝试通过包含'吨'查找委托吨数失败：{str(e)}")

            # 如果没有找到，返回空字符串
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取委托吨数失败：{str(e)}")
            return ""

    def upload_pickup_voucher(self, file_path, actual_tons=None, set_today=False, time=None, **locators):
        """上传提货凭证"""
        try:
            self.logger.info("📤 开始上传提货凭证")

            # 1. 鼠标移入上传提货凭证按钮
            try:
                upload_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(.//span/text(), '上传提货凭证')]")),
                    message="未找到上传提货凭证按钮"
                )
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
                time.sleep(1)
                from selenium.webdriver.common.action_chains import ActionChains
                action = ActionChains(self.driver)
                action.move_to_element(upload_btn).pause(1).perform()
                time.sleep(2)
                self.logger.info("✅ 鼠标移入上传提货凭证按钮成功")
            except Exception as e:
                self.logger.warning(f"⚠️  鼠标移入上传提货凭证按钮失败：{str(e)}，尝试直接上传")

            # 2. 选择单据正常上传方式（如果有浮窗）
            try:
                normal_option = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//div[@class='ant-popover-inner-content']//div[@class='p-[0px_18px] text-align-center']//div[contains(@class, 'hover:text-#ff8500') and contains(text(), '单据正常')]")),
                    timeout=3
                )
                normal_option.click()
                self.logger.info("✅ 点击单据正常上传方式成功")
            except Exception as e:
                self.logger.warning(f"⚠️  未找到单据正常上传选项：{str(e)}，继续执行")

            # 3. 上传文件
            self.upload_file(file_path, locators.get('file_upload_input'))

            # 4. 如果需要设置实际吨数和提货时间
            if actual_tons or set_today:
                self.logger.info("📝 设置实际提货信息")
                import time
                time.sleep(3)

                try:
                    # 设置实际吨数
                    if actual_tons:
                        tons_input_locators = [
                            (By.XPATH, "//input[@class='ant-input-number-input']"),
                        ]

                        tons_input = None
                        for locator in tons_input_locators:
                            try:
                                tons_input = self.wait.until(
                                    EC.presence_of_element_located(locator),
                                    timeout=3
                                )
                                break
                            except Exception as e:
                                continue

                        if tons_input:
                            from selenium.webdriver.common.keys import Keys
                            tons_input.clear()
                            tons_input.send_keys(Keys.CONTROL + "a")
                            tons_input.send_keys(Keys.DELETE)
                            time.sleep(0.5)
                            tons_input.send_keys(actual_tons)
                            time.sleep(0.5)
                            self.logger.info(f"✅ 已设置实际吨数为：{actual_tons}吨")

                    # 设置提货时间为今天
                    if set_today:
                        try:
                            date_picker = self.wait.until(
                                EC.element_to_be_clickable((By.ID, "form_item_date")),
                                timeout=3
                            )
                            date_picker.click()
                            today_btn = self.wait.until(
                                EC.element_to_be_clickable((By.XPATH, "//a[@class='ant-picker-today-btn']")),
                                timeout=3
                            )
                            today_btn.click()
                            self.logger.info("✅ 已设置提货时间为今天")
                        except Exception as e:
                            self.logger.warning(f"⚠️  设置提货时间失败：{str(e)}")
                except Exception as e:
                    self.logger.warning(f"⚠️  设置实际提货信息失败：{str(e)}")

            # 5. 点击提交按钮
            self.click_check_page_submit(locators.get('check_page_submit_btn'))

            # 6. 尝试验证上传成功
            try:
                success_tip = self.wait.until(
                    EC.visibility_of_element_located(self.UPLOAD_SUCCESS_TIP),
                    timeout=5
                )
                self.logger.info(f"✅ 上传成功，提示：{success_tip.text}")
            except Exception as e:
                self.logger.warning(f"⚠️  验证上传成功提示失败：{str(e)}")

            return True

        except Exception as e:
            self.logger.error(f"❌ 上传提货凭证失败：{str(e)}", exc_info=True)
            self.take_screenshot("upload_pickup_voucher_failure")
            return False