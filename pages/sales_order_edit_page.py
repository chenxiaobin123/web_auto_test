"""
销售订单编辑页面对象文件
核心作用：
1. 把销售订单编辑页面的所有元素定位、操作逻辑封装成类和方法
2. 测试用例直接调用这些方法，不用重复写元素定位和操作代码
适用场景：自动化测试中操作「销售订单编辑」相关页面
"""

# ===================== 第一步：导入必要的工具库 =====================
# 导入Selenium的元素定位工具，用于通过不同方式找到网页元素
from selenium.webdriver.common.by import By
# 导入Selenium的预期条件工具，用于等待元素出现等操作
from selenium.webdriver.support import expected_conditions as EC
# 导入Selenium的超时异常类，用于处理等待超时的情况
from selenium.common.exceptions import TimeoutException
# 导入Selenium的显式等待工具
from selenium.webdriver.support.wait import WebDriverWait

# 从同一目录下导入基础页面类，这个类包含了通用的页面操作方法
from .base_page import BasePage
# 导入日志工具，用于记录测试过程中的信息
from ..utils.logger_utils import logger
# 导入时间模块，用于添加等待时间
import time


class SalesOrderEditPage(BasePage):
    """
    销售订单编辑页面对象类（继承BasePage基础页面类）
    覆盖流程：
    1. 进入销售订单管理页面
    2. 搜索订单
    3. 进入订单编辑页
    4. 验证不同节点的编辑权限
    5. 验证不同字段的可编辑性
    """

    # ===================== 左侧导航栏元素定位器 =====================
    # 定义销售订单菜单的定位方式：使用XPath查找
    SALES_ORDER_MANAGE_MENU = (By.XPATH, "//li[@data-menu-id='SalesOrderTable']")

    # ===================== 订单号搜索相关元素定位器 =====================
    # 订单号搜索输入框定位器：通过placeholder属性找到输入框
    ORDER_NO_SEARCH_INPUT = (By.XPATH, "//input[contains(@placeholder, '请输入订单编号')]")
    # 查询按钮定位器：找到文本为"查 询"的按钮
    SEARCH_CONFIRM_BTN = (By.XPATH, "//button[.//span/text()='查 询']")
    # 无搜索结果提示定位器：找到显示"暂无数据"的元素
    NO_SEARCH_RESULT_TIP = (By.XPATH, "//div[contains(text(), '暂无数据')]")
    # 搜索结果中的订单号元素定位器：用于判断搜索是否成功
    SEARCH_RESULT_ORDER_NO_ELEM = (By.XPATH, "//span[contains(@class, 'text-[#1063FF]') and contains(@class, 'cursor-pointer')]")

    # ===================== 订单操作相关元素定位器 =====================
    # 编辑按钮定位器：找到特定样式且文本为"编辑"的按钮
    EDIT_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and contains(@class, '!text-[#ff8500]') and .//span[text()='编辑']]")

    # ===================== 编辑页面相关元素定位器 =====================
    # 编辑页面标题定位器：用于判断是否成功进入编辑页面
    EDIT_PAGE_TITLE = (By.XPATH, "//div[contains(@class, 'tab-text active') and contains(text(), '编辑销售订单')]")

    # ===================== 基本信息模块字段定位器 =====================
    # 订单编号显示元素（只读）定位器
    ORDER_NO_DISPLAY = (By.XPATH, "//input[@readonly and contains(@placeholder, '订单创建后自动生成')]")
    # 业务员选择框定位器
    SALESPERSON_SELECT = (By.XPATH, "//span[@class='ant-select-selection-item' and @title] | //div[contains(text(), '业务员')]/following::div[contains(@class, 'ant-select')]")
    # 联系人输入框定位器
    CONTACT_PERSON_INPUT = (By.XPATH, "//input[@id='form_item_contact'] | //div[contains(text(), '联系人')]/following::input[1]")
    # 联系方式输入框定位器
    CONTACT_PHONE_INPUT = (By.XPATH, "//input[@id='form_item_phone'] | //div[contains(text(), '联系方式')]/following::input[1]")
    # 约定签署时间输入框定位器
    AGREED_SIGN_TIME_INPUT = (By.XPATH, "//input[@id='form_item_appointSignTime'] | //div[contains(text(), '约定签署时间')]/following::input[1]")
    # 订单备注输入框定位器
    ORDER_REMARK_INPUT = (By.XPATH, "//textarea[@placeholder='请输入订单备注'] | //div[contains(text(), '订单备注')]/following::textarea[1] | //div[contains(text(), '订单备注')]/following::input[1]")

    # ===================== 交易明细模块相关定位器 =====================
    # 交易明细模块标题定位器
    TRANSACTION_DETAIL_SECTION = (By.XPATH, "//div[contains(text(), '交易明细')]")
    # 交易明细新增按钮定位器
    TRANSACTION_DETAIL_ADD_BTN = (By.XPATH, "//div[contains(text(), '交易明细')]/following::button[contains(.//span/text(), '新增')]")
    # 交易明细编辑按钮定位器
    TRANSACTION_DETAIL_EDIT_BTN = (By.XPATH, "//div[contains(text(), '交易明细')]/following::button[contains(.//span/text(), '编辑')]")
    # 交易明细删除按钮定位器
    TRANSACTION_DETAIL_DELETE_BTN = (By.XPATH, "//div[contains(text(), '交易明细')]/following::button[contains(.//span/text(), '删除')]")

    # ===================== 保存/取消按钮定位器 =====================
    # 取消编辑按钮定位器
    CANCEL_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span/text()='取消编辑']")

    # ====================== 支付/开票状态相关定位器（订单列表页） ======================
    # 支付状态标签定位器
    PAYMENT_STATUS_LABEL = (By.XPATH, "//span[text()='支付状态：']/following-sibling::span[1]//span")
    # 开票状态标签定位器
    INVOICE_STATUS_LABEL = (By.XPATH, "//span[text()='开票状态：']/following-sibling::span[1]//span")
    
    # ====================== 快速选择相关定位器 ======================
    # 快速选择模块定位器
    QUICK_SELECT_MODULE = (By.XPATH, "//ul[contains(@class, 'pl-none list-none mt-3 flex items-center')] | //li[contains(text(), '快速选择：')]/parent::ul | //*[contains(text(), '快速选择：')]")
    # 快速选择商品项定位器
    QUICK_SELECT_ITEMS = (By.XPATH, "//ul[contains(@class, 'pl-none list-none mt-3 flex items-center')]//li[contains(@class, 'text-[#1063FF] cursor-pointer underline underline-offset-3')]")
    # 商品信息区域定位器
    PRODUCT_INFO_SECTION = (By.XPATH, "//div[contains(text(), '商品信息')] | //span[contains(text(), '商品信息')]")
    
    # ====================== 新增订单相关定位器 ======================
    # 新增订单按钮
    NEW_ORDER_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='新增订单']]")

    # ====================== 客户/供应商选择相关定位器 ======================
    # 客户选择下拉框定位器
    CUSTOMER_SELECT = (By.XPATH,
                       "//div[contains(@class, 'ant-select') and .//span[contains(text(), '请选择客户')]] | //input[@placeholder='请选择客户']")
    # 供应商选择框定位器
    SUPPLIER_SELECT = (By.XPATH,
                       "//input[@id='form_item_custName' and @placeholder='请选择供应商'] | //input[@placeholder='请选择供应商']")
    # 选择供应商弹窗
    SUPPLIER_MODAL = (By.XPATH,
                      "//div[@id='vcDialogTitle0' and text()='选择供应商']/ancestor::div[contains(@class, 'ant-modal')]")
    # 供应商单选按钮
    SUPPLIER_RADIO = (By.XPATH, "//label[contains(@class, 'ant-radio-wrapper')]")
    # 确认按钮
    CONFIRM_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 认']")
    # 详情按钮
    DETAIL_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span[text()='详情']]")
    # 关联明细按钮
    RELATION_DETAIL_BUTTON = (By.XPATH, "//div[contains(@class, 'text-#1063ff') and contains(@class, 'cursor-pointer') and contains(text(), '关联明细')]")

    # 补充：客户选择弹窗定位器
    CUSTOMER_MODAL = (By.XPATH, "//div[contains(@class, 'ant-modal') and .//div[contains(text(), '选择客户')]]")
    # 补充：客户单选按钮模板（基于实际HTML，div精确文本匹配）
    CUSTOMER_RADIO_BY_NAME_TPL = (By.XPATH, "//div[text()='{customer_name}']/ancestor::tr//input[@type='radio']")
    CUSTOMER_RADIO_BY_CONTAINS_TPL = (By.XPATH,
                                      "//td[contains(., '{customer_name}')]/ancestor::tr//input[@type='radio']")
    # 补充：客户选择弹窗中的确认按钮（可能与通用CONFIRM_BUTTON不同，但复用即可）
    # ====================== 联系人下拉选项相关定位器 ======================
    CONTACT_DROPDOWN_OPTION_BY_TITLE = (By.XPATH,
                                        "//div[contains(@class, 'ant-select-item') and @title='{contact_name}']")
    CONTACT_DROPDOWN_OPTION_BY_NAME = (By.XPATH,
                                       "//div[contains(@class, 'ant-select-item') and @name='{contact_name}']")
    CONTACT_DROPDOWN_OPTION_BY_TEXT = (By.XPATH,
                                       "//div[contains(@class, 'ant-select-item-option-content') and text()='{contact_name}']")
    
    # ====================== 关联状态和关联明细相关定位器 ======================
    # 关联状态元素
    RELATION_STATUS = (By.XPATH, "//*[contains(text(), '关联状态')]")
    # 关联明细入口元素
    RELATION_DETAIL_ENTRY = (By.XPATH, "//*[contains(text(), '关联明细')] | //button[contains(text(), '关联明细')]")

    def navigate_to_sales_order_page(self):
        """导航到销售订单管理页面"""
        try:
            # 记录日志：开始导航到销售订单页面
            self.logger.info("📌 导航到销售订单管理页面")
            
            # 尝试多种定位方式找到销售订单菜单，提高成功率
            sales_order_locators = [
                # 第一种定位方式：通过data-menu-id属性
                (By.XPATH, "//li[@data-menu-id='SalesOrderTable']"),
                # 第二种定位方式：通过menu-title类和文本
                (By.XPATH, "//span[contains(@class, 'menu-title') and text()='销售订单']"),
                # 第三种定位方式：直接通过文本
                (By.XPATH, "//span[text()='销售订单']"),
                # 第四种定位方式：包含文本即可
                (By.XPATH, "//span[contains(., '销售订单')]")
            ]
            
            # 标记是否找到销售订单菜单
            sales_order_found = False
            # 循环尝试每一种定位方式
            for locator in sales_order_locators:
                try:
                    # 点击找到的元素
                    self.click_element(locator, timeout=3)
                    # 记录日志：成功点击
                    self.logger.info(f"✅ 点击销售订单菜单（定位器：{locator}）")
                    # 标记为已找到
                    sales_order_found = True
                    # 找到后跳出循环，不再尝试其他定位方式
                    break
                except:
                    # 如果这种定位方式失败，继续尝试下一种
                    continue
            
            # 如果所有定位方式都失败，抛出异常
            if not sales_order_found:
                raise Exception("未找到销售订单菜单")
            
            # 等待3秒，让页面加载完成
            time.sleep(3)
            # 等待页面加载完成（继承自BasePage的方法）
            self.wait_for_page_load()
            
            # 记录日志：成功进入销售订单管理页面
            self.logger.info("✅ 成功进入销售订单管理页面")
            # 返回True表示成功
            return True
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 导航到销售订单管理页面失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("navigate_sales_order_failure")
            # 重新抛出异常，让测试用例知道失败了
            raise

    def search_order_by_order_no(self, order_no):
        """
        根据订单号搜索订单
        
        Args:
            order_no: 要搜索的订单号
        Returns:
            bool: 搜索是否成功
        """
        try:
            # 记录日志：开始搜索订单
            self.logger.info(f"📌 在销售订单页面输入订单号搜索：{order_no}")
            
            # 等待搜索输入框出现，最多等待一段时间
            search_input = self.wait.until(
                EC.visibility_of_element_located(self.ORDER_NO_SEARCH_INPUT),
                message="未找到订单号搜索输入框"
            )
            # 清空输入框中的内容
            search_input.clear()
            # 在输入框中输入订单号
            search_input.send_keys(order_no)
            # 记录日志：成功输入订单号
            self.logger.info(f"✅ 输入订单号：{order_no}")
            
            # 点击查询按钮
            self.click_element(self.SEARCH_CONFIRM_BTN)
            # 记录日志：点击了搜索按钮
            self.logger.info("🔍 点击搜索按钮")
            
            # 等待2秒，让搜索结果加载出来
            time.sleep(2)
            
            try:
                # 等待订单号元素出现，判断搜索是否成功
                self.wait.until(
                    EC.visibility_of_element_located(self.SEARCH_RESULT_ORDER_NO_ELEM),
                    message=f"搜索后未找到订单号元素：{order_no}"
                )
                
                # 找到所有订单号元素
                order_elements = self.driver.find_elements(*self.SEARCH_RESULT_ORDER_NO_ELEM)
                # 如果找到了元素
                if len(order_elements) > 0:
                    # 获取第一个元素的文本（订单号）
                    found_order_no = order_elements[0].text.strip()
                    # 记录日志：找到的订单号
                    self.logger.info(f"✅ 搜索成功，找到订单号：{found_order_no}")
                    
                    # 检查找到的订单号是否包含我们要搜索的订单号
                    if order_no in found_order_no:
                        # 包含的话返回True
                        return True
                    else:
                        # 不包含的话记录警告
                        self.logger.warning(f"⚠️ 找到的订单号 {found_order_no} 与期望的 {order_no} 不匹配")
                        return False
                # 如果没有找到元素，返回False
                return False
            except TimeoutException:
                # 如果超时了，尝试找"暂无数据"提示
                try:
                    self.find_element(self.NO_SEARCH_RESULT_TIP)
                    self.logger.warning(f"⚠️ 未找到订单：{order_no}")
                    return False
                except:
                    # 如果既没有找到订单号也没有找到"暂无数据"，记录错误
                    self.logger.error(f"❌ 搜索订单异常：{order_no}")
                    return False
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 搜索订单失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot(f"search_order_failure_{order_no}")
            # 返回False表示失败
            return False

    def click_edit_button(self):
        """点击编辑按钮"""
        try:
            # 记录日志：开始点击编辑按钮
            self.logger.info("📌 点击编辑按钮")
            # 点击编辑按钮
            self.click_element(self.EDIT_BTN)
            # 等待2秒，让编辑页面加载
            time.sleep(2)
            # 等待编辑页面标题出现，确认进入了编辑页面
            self.wait.until(
                EC.visibility_of_element_located(self.EDIT_PAGE_TITLE),
                message="未进入编辑页面"
            )
            # 记录日志：成功进入编辑页面
            self.logger.info("✅ 成功进入编辑页面")
            # 返回True表示成功
            return True
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 点击编辑按钮失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("click_edit_failure")
            # 返回False表示失败
            return False

    def is_edit_button_displayed(self):
        """检查编辑按钮是否显示"""
        try:
            # 记录日志：开始检查编辑按钮
            self.logger.info("🔍 检查编辑按钮是否显示...")
            # 找到所有编辑按钮元素
            elements = self.driver.find_elements(*self.EDIT_BTN)
            # 记录日志：找到了多少个编辑按钮
            self.logger.info(f"📋 找到 {len(elements)} 个编辑按钮元素")
            
            # 如果找到了编辑按钮
            if len(elements) > 0:
                # 取第一个编辑按钮元素
                element = elements[0]
                
                # 获取按钮的标签名
                tag_name = element.tag_name
                # 获取按钮的class属性
                class_name = element.get_attribute("class")
                # 获取按钮的style属性
                style = element.get_attribute("style")
                # 获取按钮的display CSS属性
                display = element.value_of_css_property("display")
                # 获取按钮的visibility CSS属性
                visibility = element.value_of_css_property("visibility")
                # 获取按钮的opacity CSS属性
                opacity = element.value_of_css_property("opacity")
                # 获取按钮的尺寸
                size = element.size
                # 获取按钮的位置
                location = element.location
                
                # 记录日志：按钮的详细信息
                self.logger.info(f"📋 按钮详情：tag={tag_name}, class={class_name}")
                self.logger.info(f"📋 按钮样式：style={style}, display={display}, visibility={visibility}, opacity={opacity}")
                self.logger.info(f"📋 按钮尺寸和位置：size={size}, location={location}")
                
                # 检查按钮是否显示
                is_displayed = element.is_displayed()
                # 记录日志：检查结果
                self.logger.info(f"✅ is_displayed()返回：{is_displayed}")
                
                # 如果按钮不显示
                if not is_displayed:
                    # 记录日志：尝试滚动到按钮位置
                    self.logger.info("⚠️ 尝试滚动到按钮位置...")
                    # 使用JavaScript滚动到按钮位置
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    # 等待1秒
                    time.sleep(1)
                    # 再次检查按钮是否显示
                    is_displayed_after_scroll = element.is_displayed()
                    # 记录日志：滚动后的检查结果
                    self.logger.info(f"✅ 滚动后is_displayed()返回：{is_displayed_after_scroll}")
                    # 返回滚动后的检查结果
                    return is_displayed_after_scroll
                
                # 如果按钮显示，直接返回True
                return is_displayed
            else:
                # 如果没有找到编辑按钮，记录日志
                self.logger.info("❌ 未找到编辑按钮")
                # 返回False
                return False
        except Exception as e:
            # 记录错误日志，包括堆栈信息
            self.logger.error(f"❌ 检查编辑按钮显示失败：{str(e)}", exc_info=True)
            # 返回False
            return False

    def get_order_status_from_list(self):
        """从订单列表中获取订单状态"""
        try:
            # 尝试多种定位器找到订单状态
            status_locators = [
                # 第一种定位方式：在表格行中找到订单状态后面的单元格
                (By.XPATH, "//tr[contains(@class, 'ant-table-row')]//td[contains(., '订单状态')]/following-sibling::td[1]"),
                # 第二种定位方式：找到订单状态文本后面的div
                (By.XPATH, "//tr[contains(@class, 'ant-table-row')]//div[contains(text(), '订单状态')]/following::div[1]"),
                # 第三种定位方式：找到ant-tag类的span
                (By.XPATH, "//tr[contains(@class, 'ant-table-row')]//span[contains(@class, 'ant-tag')]"),
            ]
            
            # 循环尝试每一种定位方式
            for locator in status_locators:
                try:
                    # 找到所有匹配的元素
                    elements = self.driver.find_elements(*locator)
                    # 如果找到了元素
                    if len(elements) > 0:
                        # 获取第一个元素的文本（订单状态）
                        status = elements[0].text.strip()
                        # 记录日志：获取到的订单状态
                        self.logger.info(f"✅ 从列表获取订单状态：{status}")
                        # 返回订单状态
                        return status
                except:
                    # 如果这种定位方式失败，继续尝试下一种
                    continue
            
            # 如果所有定位方式都失败，记录警告
            self.logger.warning("⚠️ 未找到订单状态元素")
            # 返回空字符串
            return ""
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 从列表获取订单状态失败：{str(e)}")
            # 返回空字符串
            return ""

    def is_field_editable(self, locator):
        """
        检查字段是否可编辑
        
        Args:
            locator: 字段的定位器
        Returns:
            bool: 字段是否可编辑
        """
        try:
            # 等待字段元素出现
            element = self.wait.until(
                EC.visibility_of_element_located(locator),
                message=f"未找到字段：{locator}"
            )
            
            # 获取元素的标签名
            tag_name = element.tag_name
            # 获取元素的disabled属性
            disabled = element.get_attribute("disabled")
            # 获取元素的readonly属性
            readonly = element.get_attribute("readonly")
            # 获取元素的class属性
            class_name = element.get_attribute("class")
            
            # 记录日志：字段的详细信息
            self.logger.info(f"📋 字段检查：tag={tag_name}, disabled={disabled}, readonly={readonly}, class={class_name}")
            
            # 如果有disabled或readonly属性，说明不可编辑
            if disabled or readonly:
                return False
            
            # 如果是input或textarea标签，说明可编辑
            if tag_name == "input" or tag_name == "textarea":
                return True
            # 如果class中包含ant-select，说明是选择框，可编辑
            elif "ant-select" in class_name:
                return True
            
            # 其他情况，默认不可编辑
            return False
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 检查字段可编辑性失败：{str(e)}")
            # 返回False表示不可编辑
            return False

    def is_order_no_editable(self):
        """检查订单编号是否可编辑"""
        try:
            # 先尝试查找订单编号显示元素（只读）
            elements = self.driver.find_elements(*self.ORDER_NO_DISPLAY)
            # 如果找到了只读的订单编号元素
            if len(elements) > 0:
                # 记录日志：找到只读元素
                self.logger.info("✅ 找到只读的订单编号元素，不可编辑")
                # 返回False表示不可编辑
                return False
            
            # 如果没有找到只读元素，再尝试检查输入框
            return self.is_field_editable(self.ORDER_NO_DISPLAY)
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 检查订单编号可编辑性失败：{str(e)}")
            # 返回False表示不可编辑
            return False

    def is_salesperson_editable(self):
        """检查业务员是否可编辑"""
        # 调用选择框检查方法
        return self.is_select_field_editable(self.SALESPERSON_SELECT)
    
    def is_select_field_editable(self, locator):
        """
        检查选择框字段是否可编辑
        
        Args:
            locator: 选择框的定位器
        Returns:
            bool: 选择框是否可编辑
        """
        try:
            # 尝试查找选择框元素
            elements = self.driver.find_elements(*locator)
            # 如果没有找到元素
            if len(elements) == 0:
                # 记录警告
                self.logger.warning(f"⚠️ 未找到选择框元素：{locator}")
                # 返回False表示不可编辑
                return False
            
            # 取第一个元素
            element = elements[0]
            # 检查父元素是否有disabled或readonly属性
            # 找到包含ant-select类的祖先元素
            parent = element.find_element(By.XPATH, "./ancestor::div[contains(@class, 'ant-select')]")
            # 如果找到了父元素
            if parent:
                # 获取父元素的disabled属性
                disabled = parent.get_attribute("disabled")
                # 获取父元素的aria-disabled属性
                aria_disabled = parent.get_attribute("aria-disabled")
                # 获取父元素的class属性
                class_name = parent.get_attribute("class")
                
                # 记录日志：选择框的详细信息
                self.logger.info(f"📋 选择框检查：disabled={disabled}, aria-disabled={aria_disabled}, class={class_name}")
                
                # 如果有disabled属性，或者aria-disabled为true，或者class中包含ant-select-disabled
                if disabled or aria_disabled == "true" or "ant-select-disabled" in class_name:
                    # 返回False表示不可编辑
                    return False
            
            # 如果没有发现禁用属性，返回True表示可编辑
            return True
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 检查选择框可编辑性失败：{str(e)}")
            # 返回False表示不可编辑
            return False

    def scan_and_check_transaction_detail_fields_disabled(self):
        """
        扫描交易明细模块的所有字段并验证它们都不可编辑
        
        Returns:
            (all_passed, results): 全部是否通过，每个字段的检查结果
        """
        # 初始化结果列表
        results = []
        # 初始化全部通过标记
        all_passed = True
        # 初始化已检查元素集合，避免重复检查
        checked_elements = set()
        
        # 记录日志：开始扫描
        self.logger.info("=" * 50)
        self.logger.info("🔍 开始扫描交易明细模块的所有字段，验证是否都不可编辑")
        self.logger.info("=" * 50)
        
        try:
            # 先找到交易明细模块区域
            transaction_detail_section = None
            try:
                # 等待交易明细模块标题出现
                transaction_detail_section = self.wait.until(
                    EC.visibility_of_element_located(self.TRANSACTION_DETAIL_SECTION),
                    message="未找到交易明细模块"
                )
                # 记录日志：找到交易明细模块
                self.logger.info("✅ 找到交易明细模块")
            except:
                # 如果没找到，记录警告
                self.logger.warning("⚠️ 未找到交易明细模块标题，尝试查找包含交易明细的区域")
            
            # 扫描交易明细相关输入框字段
            self.logger.info("📍 扫描交易明细相关输入框字段...")
            # 找到所有input和textarea元素
            all_inputs = self.driver.find_elements(By.XPATH, "//input[@type='text' or not(@type)] | //textarea")
            
            # 循环遍历每个输入框
            for idx, input_elem in enumerate(all_inputs):
                # 避免重复检查
                elem_id = input_elem.get_attribute("id") or ""
                elem_placeholder = input_elem.get_attribute("placeholder") or ""
                # 生成元素的唯一标识
                elem_key = elem_id or elem_placeholder or str(idx)
                # 如果已经检查过这个元素，跳过
                if elem_key in checked_elements:
                    continue
                # 将元素标记为已检查
                checked_elements.add(elem_key)
                
                placeholder = elem_placeholder
                # 获取readonly属性
                readonly = input_elem.get_attribute("readonly")
                # 获取disabled属性
                disabled = input_elem.get_attribute("disabled")
                # 获取value属性
                elem_value = input_elem.get_attribute("value") or ""
                
                # 定义交易明细相关的关键词
                detail_keywords = ["付款", "定金", "尾款", "应收", "约定", "payHandsel", "payBalance"]
                # 判断是否是交易明细相关的字段
                is_detail_field = any(keyword in placeholder or keyword in elem_id or keyword in elem_value for keyword in detail_keywords)
                
                # 如果不是交易明细相关的字段，跳过
                if not is_detail_field:
                    continue
                
                # 生成字段名称
                field_name = placeholder or elem_id or f"交易明细输入框_{idx+1}"
                
                # 记录日志：开始检查字段
                self.logger.info(f"🔍 检查交易明细字段：{field_name}")
                
                # 判断是否是日期选择器
                is_date_picker = "请选择日期" in placeholder
                if is_date_picker:
                    # 对于日期选择器，只检查disabled属性
                    is_disabled = disabled is not None
                else:
                    # 对于普通输入框，检查readonly或disabled属性
                    is_disabled = (readonly is not None) or (disabled is not None)
                
                # 将检查结果添加到结果列表
                results.append({
                    "name": field_name,
                    "type": "input",
                    "is_disabled": is_disabled,
                    "should_be_disabled": True,
                    "passed": is_disabled
                })
                
                # 根据检查结果记录日志
                if is_disabled:
                    self.logger.info(f"✅ {field_name}：不可编辑（符合预期）")
                else:
                    self.logger.error(f"❌ {field_name}：可编辑，但应该不可编辑")
                    all_passed = False
            
            # 扫描交易明细相关选择框
            self.logger.info("📍 扫描交易明细相关选择框字段...")
            # 找到所有ant-select类的div元素
            all_selects = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select')]")
            
            # 循环遍历每个选择框
            for idx, select_elem in enumerate(all_selects):
                # 避免重复检查
                class_name = select_elem.get_attribute("class") or ""
                try:
                    # 尝试获取选中项的标题
                    selected_item = select_elem.find_elements(By.XPATH, ".//span[@class='ant-select-selection-item']")
                    item_title = selected_item[0].get_attribute("title") if len(selected_item) > 0 else ""
                except:
                    item_title = ""
                
                # 生成元素的唯一标识
                elem_key = item_title or class_name or str(idx)
                # 如果已经检查过这个元素，跳过
                if elem_key in checked_elements:
                    continue
                # 将元素标记为已检查
                checked_elements.add(elem_key)
                
                # 获取disabled属性
                disabled = select_elem.get_attribute("disabled")
                # 获取aria-disabled属性
                aria_disabled = select_elem.get_attribute("aria-disabled")
                
                # 定义交易明细相关的关键词
                detail_keywords = ["付款", "定金", "尾款", "现货", "款到发货"]
                # 判断是否是交易明细相关的选择框
                is_detail_field = any(keyword in item_title or keyword in class_name for keyword in detail_keywords)
                
                # 如果不是交易明细相关的选择框，跳过
                if not is_detail_field:
                    continue
                
                # 如果已经有disabled类，说明是禁用状态，直接通过
                if "ant-select-disabled" in class_name:
                    field_name = item_title or f"交易明细选择框_{idx+1}"
                    self.logger.info(f"🔍 检查交易明细选择框：{field_name}")
                    results.append({
                        "name": field_name,
                        "type": "select",
                        "is_disabled": True,
                        "should_be_disabled": True,
                        "passed": True
                    })
                    self.logger.info(f"✅ {field_name}：不可编辑（符合预期）")
                    continue
                
                # 生成字段名称
                field_name = item_title or f"交易明细选择框_{idx+1}"
                
                # 记录日志：开始检查选择框
                self.logger.info(f"🔍 检查交易明细选择框：{field_name}")
                
                # 判断是否禁用
                is_disabled = (disabled is not None) or (aria_disabled == "true") or ("ant-select-disabled" in class_name)
                
                # 将检查结果添加到结果列表
                results.append({
                    "name": field_name,
                    "type": "select",
                    "is_disabled": is_disabled,
                    "should_be_disabled": True,
                    "passed": is_disabled
                })
                
                # 根据检查结果记录日志
                if is_disabled:
                    self.logger.info(f"✅ {field_name}：不可编辑（符合预期）")
                else:
                    self.logger.error(f"❌ {field_name}：可编辑，但应该不可编辑")
                    all_passed = False
            
            # 扫描交易明细相关按钮
            self.logger.info("📍 扫描交易明细相关按钮...")
            # 找到所有button元素
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            
            # 循环遍历每个按钮
            for idx, button_elem in enumerate(all_buttons):
                # 获取按钮文本
                button_text = button_elem.text.strip() or ""
                # 获取按钮class
                class_name = button_elem.get_attribute("class") or ""
                
                # 避免重复检查
                elem_key = button_text or class_name or str(idx)
                # 如果已经检查过这个元素，跳过
                if elem_key in checked_elements:
                    continue
                # 将元素标记为已检查
                checked_elements.add(elem_key)
                
                # 获取disabled属性
                disabled = button_elem.get_attribute("disabled")
                
                # 只检查交易明细相关的按钮（精确匹配，排除取消编辑等）
                if button_text not in ["新增", "编辑", "删除"]:
                    continue
                
                # 生成按钮名称
                field_name = button_text or f"交易明细按钮_{idx+1}"
                
                # 记录日志：开始检查按钮
                self.logger.info(f"🔍 检查交易明细按钮：{field_name}")
                
                # 判断是否禁用
                is_disabled = (disabled is not None) or ("ant-btn-disabled" in class_name)
                
                # 将检查结果添加到结果列表
                results.append({
                    "name": field_name,
                    "type": "button",
                    "is_disabled": is_disabled,
                    "should_be_disabled": True,
                    "passed": is_disabled
                })
                
                # 根据检查结果记录日志
                if is_disabled:
                    self.logger.info(f"✅ {field_name}：不可点击（符合预期）")
                else:
                    self.logger.error(f"❌ {field_name}：可点击，但应该不可点击")
                    all_passed = False
            
            # 如果没有找到任何交易明细字段，尝试更广泛的搜索
            if len(results) == 0:
                self.logger.warning("⚠️ 未找到明确标识的交易明细字段，尝试扫描交易明细区域附近的所有字段")
                
                # 简单扫描所有字段作为备选方案
                all_inputs_all = self.driver.find_elements(By.XPATH, "//input[@type='text' or not(@type)] | //textarea")
                for idx, input_elem in enumerate(all_inputs_all):
                    placeholder = input_elem.get_attribute("placeholder") or ""
                    elem_id = input_elem.get_attribute("id") or ""
                    readonly = input_elem.get_attribute("readonly")
                    disabled = input_elem.get_attribute("disabled")
                    
                    # 跳过基本信息字段（订单编号、联系人、联系方式等）
                    basic_info_keywords = ["订单编号", "联系人", "联系方式", "业务员", "订单备注", "约定签署时间"]
                    if any(keyword in placeholder or keyword in elem_id for keyword in basic_info_keywords):
                        continue
                    
                    field_name = placeholder or elem_id or f"字段_{idx+1}"
                    
                    self.logger.info(f"🔍 检查字段（备选）：{field_name}")
                    
                    is_date_picker = "请选择日期" in placeholder
                    if is_date_picker:
                        is_disabled = disabled is not None
                    else:
                        is_disabled = (readonly is not None) or (disabled is not None)
                    
                    results.append({
                        "name": field_name,
                        "type": "input",
                        "is_disabled": is_disabled,
                        "should_be_disabled": True,
                        "passed": is_disabled
                    })
                    
                    if is_disabled:
                        self.logger.info(f"✅ {field_name}：不可编辑（符合预期）")
                    else:
                        self.logger.error(f"❌ {field_name}：可编辑，但应该不可编辑")
                        all_passed = False
            
            # 记录日志：扫描完成
            self.logger.info("=" * 50)
            self.logger.info(f"✅ 扫描完成，共检查 {len(results)} 个交易明细字段/按钮")
            self.logger.info("=" * 50)
            
        except Exception as e:
            # 记录错误日志，包括堆栈信息
            self.logger.error(f"❌ 扫描交易明细字段时出错：{str(e)}", exc_info=True)
            all_passed = False
        
        # 返回全部是否通过和详细结果
        return all_passed, results

    def scan_and_check_all_editable_fields(self):
        """
        扫描页面上的所有可编辑字段并验证它们的可编辑性
        
        Returns:
            (all_passed, results): 全部是否通过，每个字段的检查结果
        """
        # 初始化结果列表
        results = []
        # 初始化全部通过标记
        all_passed = True
        
        # 记录日志：开始扫描
        self.logger.info("=" * 50)
        self.logger.info("🔍 开始扫描页面上的所有可编辑字段")
        self.logger.info("=" * 50)
        
        try:
            # 扫描所有输入框（排除只读的订单编号）
            self.logger.info("📍 扫描输入框字段...")
            # 找到所有input和textarea元素
            all_inputs = self.driver.find_elements(By.XPATH, "//input[@type='text' or not(@type)] | //textarea")
            
            # 循环遍历每个输入框
            for idx, input_elem in enumerate(all_inputs):
                # 获取字段标识信息
                placeholder = input_elem.get_attribute("placeholder") or ""
                elem_id = input_elem.get_attribute("id") or ""
                readonly = input_elem.get_attribute("readonly")
                disabled = input_elem.get_attribute("disabled")
                elem_value = input_elem.get_attribute("value") or ""
                
                # 跳过订单编号（只读）
                if "订单创建后自动生成" in placeholder or "订单编号" in placeholder:
                    self.logger.info(f"⏭️ 跳过订单编号字段（只读）")
                    continue
                
                # 跳过自动计算的字段
                if "自动计算" in placeholder or "自动计算" in elem_value:
                    self.logger.info(f"⏭️ 跳过自动计算字段：{placeholder or elem_value}")
                    continue
                
                # 跳过客户选择字段（可能是只读的）
                if "请选择客户" in placeholder:
                    self.logger.info(f"⏭️ 跳过客户选择字段：{placeholder}")
                    continue
                
                # 生成字段名称
                field_name = placeholder or elem_id or f"输入框_{idx+1}"
                
                # 记录日志：开始检查字段
                self.logger.info(f"🔍 检查字段：{field_name}")
                
                # 日期选择器虽然有readonly属性，但实际上是可以编辑的
                is_date_picker = "请选择日期" in placeholder
                if is_date_picker:
                    # 对于日期选择器，不检查readonly
                    is_editable = not disabled
                else:
                    # 对于普通输入框，检查readonly或disabled
                    is_editable = not (readonly or disabled)
                
                # 将检查结果添加到结果列表
                results.append({
                    "name": field_name,
                    "type": "input",
                    "is_editable": is_editable,
                    "should_be_editable": True,
                    "passed": is_editable
                })
                
                # 根据检查结果记录日志
                if is_editable:
                    self.logger.info(f"✅ {field_name}：可编辑")
                else:
                    self.logger.error(f"❌ {field_name}：不可编辑，但应该可编辑")
                    all_passed = False
            
            # 扫描所有选择框
            self.logger.info("📍 扫描选择框字段...")
            # 找到所有ant-select类的div元素
            all_selects = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select')]")
            
            # 循环遍历每个选择框
            for idx, select_elem in enumerate(all_selects):
                # 获取选择框的标识信息
                class_name = select_elem.get_attribute("class") or ""
                
                # 尝试获取选择项的标题
                try:
                    selected_item = select_elem.find_elements(By.XPATH, ".//span[@class='ant-select-selection-item']")
                    item_title = selected_item[0].get_attribute("title") if len(selected_item) > 0 else ""
                except:
                    item_title = ""
                
                # 获取disabled属性
                disabled = select_elem.get_attribute("disabled")
                # 获取aria-disabled属性
                aria_disabled = select_elem.get_attribute("aria-disabled")
                
                # 生成字段名称
                field_name = item_title or f"选择框_{idx+1}"
                
                # 检查是否真的需要检查（排除一些重复的选择框）
                if "ant-select-disabled" in class_name:
                    self.logger.info(f"⏭️ 跳过已禁用的选择框：{field_name}")
                    continue
                
                # 记录日志：开始检查字段
                self.logger.info(f"🔍 检查字段：{field_name}")
                
                # 判断是否可编辑
                is_editable = not (disabled or aria_disabled == "true" or "ant-select-disabled" in class_name)
                
                # 将检查结果添加到结果列表
                results.append({
                    "name": field_name,
                    "type": "select",
                    "is_editable": is_editable,
                    "should_be_editable": True,
                    "passed": is_editable
                })
                
                # 根据检查结果记录日志
                if is_editable:
                    self.logger.info(f"✅ {field_name}：可编辑")
                else:
                    self.logger.error(f"❌ {field_name}：不可编辑，但应该可编辑")
                    all_passed = False
            
            # 记录日志：扫描完成
            self.logger.info("=" * 50)
            self.logger.info(f"✅ 扫描完成，共检查 {len(results)} 个字段")
            self.logger.info("=" * 50)
            
        except Exception as e:
            # 记录错误日志，包括堆栈信息
            self.logger.error(f"❌ 扫描字段时出错：{str(e)}", exc_info=True)
            all_passed = False
        
        # 返回全部是否通过和详细结果
        return all_passed, results

    def is_agreed_sign_time_editable(self):
        """检查约定签署时间是否可编辑（日期选择器特殊处理）"""
        try:
            # 等待约定签署时间字段出现
            element = self.wait.until(
                EC.visibility_of_element_located(self.AGREED_SIGN_TIME_INPUT),
                message=f"未找到约定签署时间字段：{self.AGREED_SIGN_TIME_INPUT}"
            )
            
            # 获取元素的标签名
            tag_name = element.tag_name
            # 获取元素的disabled属性
            disabled = element.get_attribute("disabled")
            
            # 记录日志：字段的详细信息
            self.logger.info(f"📋 约定签署时间检查：tag={tag_name}, disabled={disabled}")
            
            # 日期选择器虽然有readonly属性，但只要不是disabled就是可编辑的
            return not disabled
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 检查约定签署时间可编辑性失败：{str(e)}")
            # 返回False表示不可编辑
            return False

    def is_contact_person_editable(self):
        """检查联系人是否可编辑"""
        # 调用字段检查方法
        return self.is_field_editable(self.CONTACT_PERSON_INPUT)

    def is_contact_phone_editable(self):
        """检查联系方式是否可编辑"""
        # 调用字段检查方法
        return self.is_field_editable(self.CONTACT_PHONE_INPUT)

    def is_order_remark_editable(self):
        """检查订单备注是否可编辑"""
        # 调用字段检查方法
        return self.is_field_editable(self.ORDER_REMARK_INPUT)

    def is_transaction_detail_editable(self):
        """
        检查交易明细是否可编辑（新增/编辑/删除按钮是否可用）
        
        交易明细可编辑性判断逻辑：
        - 如果新增、编辑或删除按钮中任意一个可用，则认为交易明细可编辑
        - 如果所有按钮都不可用，则认为交易明细不可编辑
        """
        try:
            # 找到新增按钮
            add_btn = self.driver.find_elements(*self.TRANSACTION_DETAIL_ADD_BTN)
            # 找到编辑按钮
            edit_btn = self.driver.find_elements(*self.TRANSACTION_DETAIL_EDIT_BTN)
            # 找到删除按钮
            delete_btn = self.driver.find_elements(*self.TRANSACTION_DETAIL_DELETE_BTN)
            
            # 判断新增按钮是否可用
            add_available = len(add_btn) > 0 and add_btn[0].is_enabled()
            # 判断编辑按钮是否可用
            edit_available = len(edit_btn) > 0 and edit_btn[0].is_enabled()
            # 判断删除按钮是否可用
            delete_available = len(delete_btn) > 0 and delete_btn[0].is_enabled()
            
            # 记录日志：按钮的状态
            self.logger.info(f"📋 交易明细按钮状态：新增={add_available}, 编辑={edit_available}, 删除={delete_available}")
            
            # 如果任意一个按钮可用，就认为交易明细可编辑
            return add_available or edit_available or delete_available
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 检查交易明细可编辑性失败：{str(e)}")
            # 返回False表示不可编辑
            return False

    def get_payment_status(self):
        """从订单列表页获取支付状态"""
        try:
            # 找到支付状态元素
            elements = self.driver.find_elements(*self.PAYMENT_STATUS_LABEL)
            # 如果找到了元素
            if len(elements) > 0:
                # 获取支付状态文本
                status = elements[0].text.strip()
                # 记录日志：支付状态
                self.logger.info(f"✅ 支付状态：{status}")
                # 返回支付状态
                return status
            # 如果没找到元素，记录警告
            self.logger.warning("⚠️ 未找到支付状态元素")
            # 返回空字符串
            return ""
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 获取支付状态失败：{str(e)}")
            # 返回空字符串
            return ""

    def get_invoice_status(self):
        """从订单列表页获取开票状态"""
        try:
            # 找到开票状态元素
            elements = self.driver.find_elements(*self.INVOICE_STATUS_LABEL)
            # 如果找到了元素
            if len(elements) > 0:
                # 获取开票状态文本
                status = elements[0].text.strip()
                # 记录日志：开票状态
                self.logger.info(f"✅ 开票状态：{status}")
                # 返回开票状态
                return status
            # 如果没找到元素，记录警告
            self.logger.warning("⚠️ 未找到开票状态元素")
            # 返回空字符串
            return ""
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 获取开票状态失败：{str(e)}")
            # 返回空字符串
            return ""

    def click_cancel_button(self):
        """点击取消按钮"""
        try:
            # 记录日志：开始点击取消按钮
            self.logger.info("📌 点击取消按钮")
            
            # 尝试多种定位方式
            cancel_button_locators = [
                (By.XPATH, "//div[contains(@class, 'ant-space-item')]//button[contains(@class, 'ant-btn-default') and .//span[text()='取消编辑']]"),
                (By.XPATH, "//span[contains(@class, 'w-button-group-item')]//button[contains(@class, 'ant-btn-default') and .//span[text()='取消编辑']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='取消新增']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn') and .//span[text()='取消新增']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='取消']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn') and .//span[text()='取消']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='取消编辑']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn') and .//span[text()='取消编辑']]")
            ]
            
            clicked = False
            for locator in cancel_button_locators:
                try:
                    self.click_element(locator)
                    # 等待2秒
                    time.sleep(2)
                    # 记录日志：成功点击
                    self.logger.info(f"✅ 取消按钮点击成功（使用定位器：{locator}")
                    clicked = True
                    break
                except Exception as e:
                    self.logger.debug(f"尝试定位器 {locator} 失败：{str(e)}")
                    continue
            
            if not clicked:
                # 记录错误日志
                self.logger.error("❌ 无法找到取消按钮")
                # 截图保存失败场景
                self.take_screenshot("click_cancel_failure")
                # 返回False表示失败
                return False
            
            # 返回True表示成功
            return True
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"❌ 点击取消按钮失败：{str(e)}")
            # 截图保存失败场景
            self.take_screenshot("click_cancel_failure")
            # 返回False表示失败
            return False

    def is_quick_select_module_displayed(self):
        """验证快速选择模块是否显示"""
        try:
            # 尝试查找快速选择模块
            elements = self.driver.find_elements(*self.QUICK_SELECT_MODULE)
            # 检查是否有可见的元素
            for elem in elements:
                if elem.is_displayed():
                    self.logger.info("✅ 快速选择模块显示")
                    return True
            
            # 尝试查找快速选择商品项
            item_elements = self.driver.find_elements(*self.QUICK_SELECT_ITEMS)
            if item_elements and any(item.is_displayed() for item in item_elements):
                self.logger.info("✅ 快速选择模块（通过商品项）显示")
                return True
                
            self.logger.info("❌ 快速选择模块未显示")
            return False
        except Exception as e:
            self.logger.error(f"❌ 检查快速选择模块显示失败：{str(e)}")
            return False

    def is_element_displayed(self, locator, timeout=3):
        """检查元素是否显示（不抛出异常）"""
        try:
            element = self.find_element(locator, timeout)
            return element.is_displayed()
        except:
            return False

    def select_customer(self, customer_name,
                        customer_select_locator=None,
                        customer_modal_locator=None,
                        radio_locators=None,
                        confirm_btn_locator=None):
        """
        选择客户（通过弹窗列表）
        :param customer_name: 客户名称
        :param customer_select_locator: 客户选择框定位器，默认 self.CUSTOMER_SELECT
        :param customer_modal_locator: 客户选择弹窗定位器，默认 self.CUSTOMER_MODAL
        :param radio_locators: 单选按钮定位器列表（支持模板），默认使用 self.CUSTOMER_RADIO_BY_NAME_TPL 和 self.CUSTOMER_RADIO_BY_CONTAINS_TPL
        :param confirm_btn_locator: 确认按钮定位器，默认 self.CONFIRM_BUTTON
        """
        # 默认定位器
        if customer_select_locator is None:
            customer_select_locator = self.CUSTOMER_SELECT
        if customer_modal_locator is None:
            customer_modal_locator = self.CUSTOMER_MODAL
        if confirm_btn_locator is None:
            confirm_btn_locator = self.CONFIRM_BUTTON

        if radio_locators is None:
            # 动态生成带客户名称的定位器
            radio_locators = [
                (self.CUSTOMER_RADIO_BY_NAME_TPL[0],
                 self.CUSTOMER_RADIO_BY_NAME_TPL[1].format(customer_name=customer_name)),
                (self.CUSTOMER_RADIO_BY_CONTAINS_TPL[0],
                 self.CUSTOMER_RADIO_BY_CONTAINS_TPL[1].format(customer_name=customer_name))
            ]

        try:
            self.logger.info(f"📌 选择客户：{customer_name}")
            # 1. 点击客户选择框
            self.click_element(customer_select_locator)
            time.sleep(3)

            # 2. 验证弹窗是否打开
            if not self.is_element_displayed(customer_modal_locator, timeout=5):
                self.logger.error("❌ 客户选择弹窗未打开")
                self.take_screenshot("customer_modal_not_opened")
                return False

            # 3. 点击单选按钮
            radio_clicked = False
            for locator in radio_locators:
                try:
                    radio = self.find_element(locator, timeout=5)
                    self.driver.execute_script("arguments[0].click();", radio)
                    self.logger.info(f"✅ 点击客户 {customer_name} 的单选按钮成功，使用定位器：{locator}")
                    radio_clicked = True
                    break
                except Exception as e:
                    self.logger.debug(f"定位器 {locator} 失败：{str(e)}")
                    continue

            if not radio_clicked:
                self.logger.error(f"❌ 无法找到客户 {customer_name} 的单选按钮")
                self.take_screenshot("customer_radio_not_found")
                return False

            time.sleep(1)

            # 4. 等待确认按钮启用并点击
            WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(confirm_btn_locator))
            self.click_element(confirm_btn_locator)
            time.sleep(2)
            self.logger.info("✅ 点击确认按钮成功")
            return True

        except Exception as e:
            self.logger.error(f"❌ 选择客户失败：{str(e)}")
            self.take_screenshot("select_customer_failure")
            return False

    def get_contact_person_value(self):
        """获取联系人字段值"""
        try:
            element = self.find_element(self.CONTACT_PERSON_INPUT)
            value = element.get_attribute('value') or element.text
            self.logger.info(f"✅ 获取联系人值：{value}")
            return value
        except Exception as e:
            self.logger.error(f"❌ 获取联系人值失败：{str(e)}")
            return ""

    def get_contact_phone_value(self):
        """获取联系方式字段值"""
        try:
            element = self.find_element(self.CONTACT_PHONE_INPUT)
            value = element.get_attribute('value') or element.text
            self.logger.info(f"✅ 获取联系方式值：{value}")
            return value
        except Exception as e:
            self.logger.error(f"❌ 获取联系方式值失败：{str(e)}")
            return ""

    def click_contact_person_input(self):
        """点击联系人输入框"""
        try:
            self.logger.info("📌 点击联系人输入框")
            self.click_element(self.CONTACT_PERSON_INPUT)
            time.sleep(1)
            self.logger.info("✅ 点击联系人输入框成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击联系人输入框失败：{str(e)}")
            return False

    def select_contact_from_dropdown(self, contact_name, contact_option_locators=None):
        """
        从下拉列表中选择联系人
        :param contact_name: 联系人名称
        :param contact_option_locators: 可选，联系人选项的定位器列表，默认使用类属性中的模板
        """
        if contact_option_locators is None:
            contact_option_locators = [
                (self.CONTACT_DROPDOWN_OPTION_BY_TITLE[0],
                 self.CONTACT_DROPDOWN_OPTION_BY_TITLE[1].format(contact_name=contact_name)),
                (self.CONTACT_DROPDOWN_OPTION_BY_NAME[0],
                 self.CONTACT_DROPDOWN_OPTION_BY_NAME[1].format(contact_name=contact_name)),
                (self.CONTACT_DROPDOWN_OPTION_BY_TEXT[0],
                 self.CONTACT_DROPDOWN_OPTION_BY_TEXT[1].format(contact_name=contact_name))
            ]
        self.logger.info(f"📌 从下拉列表选择联系人：{contact_name}")
        # 等待下拉菜单出现
        WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'ant-select-dropdown')]"))
        )
        for locator in contact_option_locators:
            try:
                option = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable(locator)
                )
                self.driver.execute_script("arguments[0].click();", option)
                time.sleep(1)
                self.logger.info(f"✅ 选择联系人成功：{contact_name}，使用定位器：{locator}")
                return True
            except Exception as e:
                self.logger.debug(f"定位器 {locator} 失败：{str(e)}")
                continue
        self.logger.error(f"❌ 无法找到联系人 {contact_name} 的下拉选项")
        self.take_screenshot("select_contact_failure")
        return False

    def click_new_order_button(self):
        """点击新增订单按钮"""
        try:
            self.logger.info("📌 点击新增订单按钮")
            self.click_element(self.NEW_ORDER_BUTTON)
            time.sleep(3)
            self.logger.info("✅ 点击新增订单按钮成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击新增订单按钮失败：{str(e)}")
            self.take_screenshot("click_new_order_failure")
            return False

    def click_supplier_select(self):
        """点击供应商选择框"""
        try:
            self.logger.info("📌 点击供应商选择框")
            self.click_element(self.SUPPLIER_SELECT)
            time.sleep(2)
            self.logger.info("✅ 点击供应商选择框成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击供应商选择框失败：{str(e)}")
            self.take_screenshot("click_supplier_select_failure")
            return False

    def is_supplier_modal_displayed(self):
        """验证供应商选择弹窗是否显示"""
        try:
            elements = self.driver.find_elements(*self.SUPPLIER_MODAL)
            for elem in elements:
                if elem.is_displayed():
                    self.logger.info("✅ 供应商选择弹窗显示")
                    return True
            self.logger.info("❌ 供应商选择弹窗未显示")
            return False
        except Exception as e:
            self.logger.error(f"❌ 检查供应商选择弹窗显示失败：{str(e)}")
            return False

    def select_supplier_by_index(self, index=0):
        """根据索引选择供应商"""
        try:
            self.logger.info(f"📌 选择第{index+1}个供应商")
            radio_buttons = self.driver.find_elements(*self.SUPPLIER_RADIO)
            if radio_buttons and index < len(radio_buttons):
                radio_buttons[index].click()
                time.sleep(1)
                self.logger.info(f"✅ 选择第{index+1}个供应商成功")
                return True
            else:
                self.logger.error(f"❌ 供应商选项不足，索引：{index}")
                return False
        except Exception as e:
            self.logger.error(f"❌ 选择供应商失败：{str(e)}")
            self.take_screenshot("select_supplier_failure")
            return False

    def click_confirm_button(self):
        """点击确认按钮"""
        try:
            self.logger.info("📌 点击确认按钮")
            self.click_element(self.CONFIRM_BUTTON)
            time.sleep(2)
            self.logger.info("✅ 点击确认按钮成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击确认按钮失败：{str(e)}")
            self.take_screenshot("click_confirm_failure")
            return False

    def click_detail_button(self):
        """点击详情按钮"""
        try:
            self.logger.info("📌 点击详情按钮")
            # 尝试多种定位方式
            detail_button_locators = [
                (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span[text()='详情']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-link') and contains(@class, '!text-[#ff8500]') and .//span[text()='详情']]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-link') and @type='button' and .//span[text()='详情']]")
            ]
            
            clicked = False
            for locator in detail_button_locators:
                try:
                    self.click_element(locator)
                    time.sleep(2)
                    self.logger.info(f"✅ 点击详情按钮成功（使用定位器：{locator}")
                    clicked = True
                    break
                except Exception as e:
                    self.logger.debug(f"尝试定位器 {locator} 失败：{str(e)}")
                    continue
            
            if not clicked:
                self.logger.error("❌ 无法找到详情按钮")
                self.take_screenshot("click_detail_failure")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击详情按钮失败：{str(e)}")
            self.take_screenshot("click_detail_failure")
            return False

    def click_reset(self):
        pass

    def is_relation_detail_entry_displayed(self):
        """验证关联明细入口是否显示"""
        try:
            self.logger.info("📍 检查关联明细入口是否显示")
            # 尝试查找关联明细入口
            elements = self.driver.find_elements(*self.RELATION_DETAIL_ENTRY)
            # 检查是否有可见的元素
            for elem in elements:
                if elem.is_displayed():
                    self.logger.info("✅ 关联明细入口显示")
                    return True
            self.logger.info("❌ 关联明细入口未显示")
            return False
        except Exception as e:
            self.logger.error(f"❌ 检查关联明细入口显示失败：{str(e)}")
            return False

    def get_relation_status(self):
        """获取关联状态"""
        try:
            self.logger.info("📍 获取关联状态")
            status_element = self.find_element(self.RELATION_STATUS)
            status_text = status_element.text
            self.logger.info(f"✅ 关联状态：{status_text}")
            return status_text
        except Exception as e:
            self.logger.error(f"❌ 获取关联状态失败：{str(e)}")
            return ""
