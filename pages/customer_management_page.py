"""
客户管理页面类
说明：基于页面对象模型（POM）封装客户管理页的所有元素操作和业务流程
"""
import time

from selenium.webdriver import Keys

from .base_page import BasePage
from ..utils.config_utils import get_config
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class CustomerManagementPage(BasePage):
    """客户管理页面类：封装客户管理页的所有元素操作"""

    # ====================== 页面元素定位器 ======================
    
    # 新增客户按钮和浮窗
    ADD_CUSTOMER_BUTTON = (By.XPATH, "//span[text()='新增客户']/ancestor::button")  # 新增客户按钮
    FLOAT_WINDOW = (By.XPATH, "//div[contains(text(), '人工建档') or contains(text(), 'AI快速建档')]/..")  # 浮窗容器
    MANUAL_CREATE_OPTION = (By.XPATH, "//div[contains(text(), '人工建档')]")  # 人工建档选项
    AI_QUICK_CREATE_OPTION = (By.XPATH, "//div[contains(text(), 'AI快速建档')]")  # AI快速建档选项

    # 上传文件弹窗
    UPLOAD_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal') and .//*[contains(text(), '上传文件')]]")  # 上传文件弹窗
    UPLOAD_INPUT = (By.XPATH, f"{UPLOAD_POPUP[1]}//input[@type='file']")  # 文件上传input
    UPLOAD_ERROR_TOAST = (By.XPATH, "//div[contains(@class, 'ant-message')]")  # 上传错误提示
    FILE_SELECT_ICON = (By.XPATH, "//span[contains(text(), '点击上传')]")  # 文件选择图标
    UPLOAD_MODAL = (By.XPATH, "//div[contains(@class, 'ant-modal') and .//*[contains(text(), '上传文件')]]")  # 上传弹窗
    UPLOADED_FILE_PREVIEW = (By.XPATH, f"{UPLOAD_POPUP[1]}//div[contains(@class, 'ant-upload-list-item')]")
    START_RECOGNITION_BUTTON = (By.XPATH,
                                f"{UPLOAD_POPUP[1]}//button[contains(@class, 'ant-btn-primary') and .//span[contains(text(), '开始识别并录入')]]")
    # 识别信息确认弹窗
    RECOGNITION_CONFIRM_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal') and .//*[contains(text(), '识别信息确认')]]")  # 识别信息确认弹窗
    SUBJECT_SELECT_DROPDOWN = (By.XPATH, "//div[contains(@class, 'ant-modal')]//div[contains(@class, 'ant-select')]")  # 主体选择下拉框
    SUBJECT_OPTIONS = (By.XPATH, "//div[contains(@class, 'ant-modal')]//div[contains(@class, 'ant-select-item')]")  # 主体选项列表
    SUBJECT_OPTION_TITLES = (By.XPATH, "//div[contains(@class, 'ant-modal')]//div[contains(@class, 'ant-select-item') and @aria-selected='true']")  # 当前选中的主体

    # 新增客户页面
    NEW_CUSTOMER_PAGE = (By.XPATH, "//div[contains(@class, 'customer-add') or contains(text(), '新增客户')]")  # 新增客户页面标识
    
    # 基本信息字段
    COMPANY_SHORT_NAME_LABEL = (By.XPATH, "//*[contains(text(), '企业简称')]")  # 企业简称标签
    LEGAL_PERSON_NAME_LABEL = (By.XPATH, "//label[@for='form_item_szyCustomerSupplier_legalPerson' or contains(text(), '法人姓名')]")  # 法人姓名标签
    CREDIT_CODE_LABEL = (By.XPATH, "//*[contains(text(), '社会信用代码')]")  # 社会信用代码标签
    COMPANY_SHORT_NAME_INPUT = (By.XPATH, "//input[@placeholder='请输入企业简称']")  # 企业简称输入框
    LEGAL_PERSON_NAME_INPUT = (By.XPATH, "//input[@placeholder='请输入法人姓名']")  # 法人姓名输入框
    CREDIT_CODE_INPUT = (By.XPATH, "//input[@placeholder='请输入社会信用代码']")  # 社会信用代码输入框

    # 企业联系人模块
    CONTACT_ADD_BUTTON = (By.XPATH, "//button[.//span[contains(text(), '新增')] and .//span[contains(@class, 'anticon-plus')]]")  # 新增联系人按钮
    CONTACT_PERSON_INPUT = (By.XPATH, "//input[@placeholder='请输入联系人' and contains(@id, 'contactList_')]")  # 联系人输入框
    CONTACT_PHONE_INPUT = (By.XPATH, "//input[@placeholder='请输入联系方式' and contains(@id, 'contactList_')]")  # 联系方式输入框
    CONTACT_REMARK_INPUT = (By.XPATH, "//input[@placeholder='请输入备注' and contains(@id, 'contactList_')]")  # 备注输入框
    CONTACT_DEFAULT_SWITCH = (By.XPATH, "//button[contains(@class, 'ant-switch') and contains(@id, 'contactList_')]")  # 是否默认开关
    CONTACT_DELETE_BUTTON = (By.XPATH, "//button[.//span[contains(text(), '删除')]]")  # 删除联系人按钮
    CONTACT_ERROR_MESSAGE = (By.XPATH, "//div[contains(@class, 'ant-form-item-explain-error') and contains(text(), '请输入')]")  # 错误提示
    SUBMIT_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[contains(text(), '提交')]]")  # 提交按钮

    # 开票信息模块
    BANK_ACCOUNT_INPUT = (By.XPATH, "//input[@placeholder='请输入银行账号']")  # 银行账号输入框
    # 企业信息（修复版稳定定位器，适配ant-design select组件）
    COMPANY_NAME_INPUT = (By.XPATH, "//input[@id='form_item_szyCustomerSupplier_name']")  # 企业全称输入框
    # 企业类型：基于label定位，页面结构变了也不会失效
    COMPANY_TYPE_FORM_ITEM = (By.XPATH,
                              "//div[contains(@class, 'ant-form-item') and .//label[contains(text(), '企业类型')]]")
    COMPANY_TYPE_SELECT = (By.XPATH, f"{COMPANY_TYPE_FORM_ITEM[1]}//div[contains(@class, 'ant-select-selector')]")
    # 企业类型下拉选项（ant-design下拉框是全局渲染在body下，固定稳定定位）
    COMPANY_TYPE_OPTIONS = (By.XPATH,
                            "//div[contains(@class, 'ant-select-dropdown')]//div[contains(@class, 'ant-select-item')]")
    # 提交按钮和提示
    SUCCESS_TOAST = (By.XPATH, "//div[contains(@class, 'ant-message-success')]")  # 成功提示
    ERROR_TOAST = (By.XPATH, "//div[contains(@class, 'ant-message-error')]")  # 错误提示

    # 客户列表操作
    CUSTOMER_MORE_BUTTON = (By.XPATH, "//span[contains(@class, 'ant-dropdown-trigger')]")  # 更多按钮（图标）
    DELETE_OPTION = (By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item')]//span[text()='删除']")  # 删除选项
    CONFIRM_DELETE_BUTTON = (By.XPATH,
                             "//button[contains(@class, 'ant-btn-primary') and normalize-space(.)='确 认']")  # 确认删除按钮
    CUSTOMER_LIST = (By.XPATH, "//table[contains(@class, 'ant-table')]")  # 客户列表

    def __init__(self, driver):
        """页面类初始化方法：继承基类能力，初始化页面URL、等待对象"""
        super().__init__(driver)
        self.logger.info("初始化客户管理页面类")
        self.wait = WebDriverWait(driver, 5)
        self.base_config = get_config().get('test_env', {})
        self.base_url = self.base_config.get('base_url', 'http://erp.jinsubao.test')
        self.customer_list_url = f"{self.base_url}/customer/list"

    # ====================== 页面导航方法 ======================

    def navigate_to_customer_list(self):
        """导航到客户管理列表页 - 通过菜单点击"""
        self.logger.info("导航到客户管理列表页")
        try:
            # 客户管理菜单定位器（根据用户提供的HTML）
            customer_locators = [
                (By.XPATH, "//li[@data-menu-id='CustomerManagementTable']"),
                (By.XPATH, "//span[contains(@class, 'menu-title') and contains(text(), '客户管理')]"),
                (By.XPATH, "//span[text()='客户管理']")
            ]
            
            # 尝试找到并点击客户管理菜单
            customer_found = False
            for locator in customer_locators:
                try:
                    self.click_element(locator)
                    self.logger.info(f"✅ 点击客户管理菜单（定位器：{locator}）")
                    customer_found = True
                    break
                except:
                    continue
            
            if not customer_found:
                raise Exception("未找到客户管理菜单")
            
            # 等待页面跳转和加载完成
            time.sleep(3)  # 等待页面跳转
            self.wait_for_page_load()
            
            # 验证页面是否成功跳转
            current_url = self.driver.current_url
            if 'dashboard' in current_url and 'CustomerManagementTable' not in current_url:
                # 可能需要再次点击或页面没有正确跳转
                self.logger.warning("⚠️ 页面可能未成功跳转，再次尝试点击")
                # 再次尝试点击
                for locator in customer_locators:
                    try:
                        self.click_element(locator)
                        self.logger.info(f"✅ 再次点击客户管理菜单（定位器：{locator}）")
                        break
                    except:
                        continue
                time.sleep(3)
                self.wait_for_page_load()
            
            current_url = self.driver.current_url
            self.logger.info(f"当前页面URL：{current_url}")
            self.logger.info(f"当前页面标题：{self.driver.title}")
            
            self.logger.info("✅ 已进入客户管理列表页")
            
        except Exception as e:
            self.logger.error(f"❌ 导航到客户管理列表页失败：{str(e)}")
            self.take_screenshot("navigate_customer_failure")
            raise

    # ====================== 新增客户浮窗操作 ======================

    def hover_add_customer_button(self):
        """鼠标移入【+ 新增客户】按钮"""
        self.logger.info("鼠标移入【+ 新增客户】按钮")
        try:
            # 先等待页面稳定
            time.sleep(1)

            # 查找新增客户按钮
            add_button = self.wait.until(
                EC.element_to_be_clickable(self.ADD_CUSTOMER_BUTTON)
            )

            # 关键修复：去掉多余的click，仅执行hover悬浮（click会导致页面跳转，破坏浮窗逻辑）
            from selenium.webdriver.common.action_chains import ActionChains
            action = ActionChains(self.driver)
            action.move_to_element(add_button).perform()

            self.logger.info("✅ 鼠标移入新增客户按钮成功")
            time.sleep(1.5)  # 等待浮窗稳定显示
        except TimeoutException:
            self.logger.error("新增客户按钮未找到")
            self.take_screenshot("add_customer_button_not_found")
            raise

    def is_float_window_displayed(self):
        """判断浮窗是否显示"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.FLOAT_WINDOW)
            )
            return True
        except:
            return False

    def get_float_window_options(self):
        """获取浮窗显示的选项文本"""
        self.logger.info("获取浮窗显示的选项")
        options = []
        try:
            # 等待一小段时间让浮窗显示
            time.sleep(1.5)
            
            # 获取人工建档选项
            try:
                manual_option = self.find_element(self.MANUAL_CREATE_OPTION, timeout=5)
                options.append(manual_option.text.strip())
            except:
                pass
            
            # 获取AI快速建档选项
            try:
                ai_option = self.find_element(self.AI_QUICK_CREATE_OPTION, timeout=5)
                options.append(ai_option.text.strip())
            except:
                pass
            
            self.logger.info(f"浮窗选项: {options}")
            return options
        except Exception as e:
            self.logger.error(f"获取浮窗选项失败: {str(e)}")
            self.take_screenshot("get_float_window_options_failure")
            return []

    def click_manual_create(self):
        """鼠标悬浮到新增客户按钮并点击人工建档选项（链式操作，避免浮窗消失）"""
        self.logger.info("点击【人工建档】选项")
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            # 等待新增客户按钮可见
            add_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.ADD_CUSTOMER_BUTTON)
            )
            # 等待人工建档选项可见（但不要求立即可点，因为悬浮后才出现）
            manual_option = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(self.MANUAL_CREATE_OPTION)
            )
            # 链式操作：悬浮到新增按钮 -> 移动到人工建档选项 -> 点击
            ActionChains(self.driver).move_to_element(add_button).pause(0.5).move_to_element(
                manual_option).click().perform()
            self.logger.info("✅ 点击人工建档成功")
        except Exception as e:
            self.logger.error(f"点击人工建档失败: {str(e)}")
            self.take_screenshot("click_manual_create_failure")
            raise

    def click_ai_quick_create(self):
        """点击【AI 快速建档】选项"""
        self.logger.info("点击【AI 快速建档】选项")
        try:
            self.wait.until(
                EC.element_to_be_clickable(self.AI_QUICK_CREATE_OPTION)
            ).click()
            self.logger.info("✅ 点击AI快速建档成功")
        except TimeoutException:
            self.logger.error("AI快速建档选项未找到或不可点击")
            self.take_screenshot("ai_quick_create_option_not_found")
            raise

    # ====================== 上传文件弹窗操作 ======================

    def is_upload_popup_displayed(self):
        """判断上传文件弹窗是否显示"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.UPLOAD_POPUP)
            )
            return True
        except:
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

    def upload_file(self, file_path):
        """选择并上传文件，验证前端渲染结果，确保真正上传成功（修复 stale element 报错）"""
        try:
            import os
            # 路径处理
            if not os.path.isabs(file_path):
                if hasattr(self, '_get_test_file_path'):
                    file_path = self._get_test_file_path(file_path)
                else:
                    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    file_path = os.path.join(base_dir, 'test_files', file_path)

            # 关键修复：每次都重新获取元素，杜绝 stale 失效
            self.wait.until(EC.visibility_of_element_located(self.UPLOAD_POPUP))
            time.sleep(0.5)

            # 重新获取 input（每次都查最新DOM，不会失效）
            file_input = self.wait.until(
                EC.presence_of_element_located(self.UPLOAD_INPUT),
                message="未找到弹窗内的文件上传输入框"
            )

            # JS 确保可输入
            self.driver.execute_script("""
                arguments[0].style.display = 'block';
                arguments[0].style.width = '1px';
                arguments[0].style.height = '1px';
                arguments[0].style.opacity = 1;
            """, file_input)

            # 写入文件
            file_input.send_keys(file_path)
            self.logger.info(f"✅ 文件路径已写入输入框：{file_path}")

            # 关键修复：触发 change 时，重新获取一次元素
            file_input_new = self.driver.find_element(*self.UPLOAD_INPUT)
            self.driver.execute_script("""
                arguments[0].dispatchEvent(new Event('change', { bubbles: true }));
            """, file_input_new)
            self.logger.info("✅ 已触发input的change事件")

            # 等待文件上传中/上传成功（你要的效果）
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.visibility_of_element_located(self.UPLOADED_FILE_PREVIEW)
                )
                self.logger.info("✅ 前端已展示上传文件（上传中/上传成功）")
            except:
                self.logger.warning("⚠️ 文件预览未立即显示，但继续执行")

            # 等待识别按钮
            self.wait.until(
                EC.element_to_be_clickable(self.START_RECOGNITION_BUTTON),
                message="识别按钮不可点击"
            )

            return True

        except Exception as e:
            self.logger.error(f"❌ 上传文件失败：{str(e)}")
            self.take_screenshot("upload_file_failed")
            return False

    def get_toast_message(self):
        """获取toast提示信息"""
        try:
            toast = self.wait.until(
                EC.visibility_of_element_located(self.UPLOAD_ERROR_TOAST)
            )
            return toast.text.strip()
        except:
            return ""

    def is_file_size_error_toast_visible(self):
        """检测文件大小超过限制的错误提示是否显示 - 参考AIIntelligentRecordPage的实现"""
        try:
            self.logger.info("🔍 检测文件大小错误提示...")

            # 立即尝试查找错误提示元素
            # 尝试多种定位策略
            xpaths = [
                "//span[contains(text(), '文件大小不能超过50MB')]",
                "//span[contains(text(), '文件大小超过')]",
                "//span[contains(text(), '50MB')]",
                "//div[contains(@class, 'ant-message-custom-content ant-message-error')]",
                "//div[contains(@class, 'ant-message-notice-content')]",
            ]

            for xpath in xpaths:
                try:
                    # 立即查找，不等待
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    for element in elements:
                        try:
                            if element.is_displayed():
                                text = element.text
                                self.logger.info(f"检测到元素: {xpath}, 文本: '{text}'")
                                if text and any(
                                        keyword in text for keyword in ['文件大小不能超过', '文件大小超过', '50MB']):
                                    self.logger.info(f"✅ 检测到文件大小错误提示: {text}")
                                    return True
                        except:
                            continue
                except:
                    continue

            self.logger.error("❌ 未检测到文件大小错误提示")
            return False

        except Exception as e:
            self.logger.error(f"❌ 检测文件大小错误提示失败: {e}")
            return False

    def is_upload_modal_displayed(self):
        """判断上传弹窗是否显示（与 is_upload_popup_displayed 类似，可复用）"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.UPLOAD_MODAL))
            return True
        except:
            return False


    def click_file_select_icon(self):
        """点击文件选择图标（触发文件选择器）"""
        self.logger.info("点击文件选择图标")
        try:
            element = self.wait.until(EC.element_to_be_clickable(self.FILE_SELECT_ICON))
            element.click()
            self.logger.info("✅ 点击文件选择图标成功")
        except Exception as e:
            self.logger.error(f"点击文件选择图标失败: {e}")
            raise

    def click_start_recognition_button(self):
        """点击开始识别按钮"""
        self.logger.info("点击开始识别按钮")
        try:
            start_button = self.wait.until(
                EC.element_to_be_clickable(self.START_RECOGNITION_BUTTON)
            )
            start_button.click()
            self.logger.info("✅ 点击开始识别按钮成功")
        except TimeoutException:
            self.logger.error("开始识别按钮未找到或不可点击")
            self.take_screenshot("start_recognition_button_not_found")
            raise

    # ====================== 识别信息确认弹窗操作 ======================

    def is_recognition_confirm_popup_displayed(self):
        """判断识别信息确认弹窗是否显示"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.RECOGNITION_CONFIRM_POPUP)
            )
            return True
        except:
            return False

    def click_subject_dropdown(self):
        """点击主体下拉框"""
        try:
            self.logger.info("🔍 点击主体下拉框...")
            dropdown = self.wait.until(
                EC.element_to_be_clickable(self.SUBJECT_SELECT_DROPDOWN)
            )
            dropdown.click()
            self.logger.info("✅ 点击主体下拉框成功")
            time.sleep(1)  # 等待下拉选项展开
            return True
        except Exception as e:
            self.logger.warning(f"⚠️ 点击主体下拉框失败: {e}")
            return False

    def get_subject_options_count(self):
        """获取主体选项数量"""
        try:
            # 先点击下拉框
            self.click_subject_dropdown()
            
            options = self.driver.find_elements(*self.SUBJECT_OPTIONS)
            self.logger.info(f"✅ 找到 {len(options)} 个主体选项")
            return len(options)
        except Exception as e:
            self.logger.warning(f"⚠️ 获取主体选项数量失败: {e}")
            return 0

    def get_first_subject_text(self):
        """获取第一个主体的文本"""
        try:
            # 先点击下拉框
            self.click_subject_dropdown()
            
            options = self.driver.find_elements(*self.SUBJECT_OPTIONS)
            if len(options) > 0:
                text = options[0].get_attribute('title') or options[0].text.strip()
                self.logger.info(f"✅ 第一个主体文本: {text}")
                return text
            return None
        except Exception as e:
            self.logger.warning(f"⚠️ 获取第一个主体文本失败: {e}")
            return None

    def get_selected_subject_text(self):
        """获取当前选中的主体文本（从下拉框显示的内容中获取）"""
        try:
            # 从下拉框的选择器中获取当前选中的文本
            selected_element = self.driver.find_element(*self.SUBJECT_SELECT_DROPDOWN)
            # 查找下拉框中显示的选中项文本
            try:
                # 查找 ant-select-selection-item 元素
                selection_item = selected_element.find_element(By.XPATH, ".//span[contains(@class, 'ant-select-selection-item')]")
                text = selection_item.get_attribute('title') or selection_item.text.strip()
                self.logger.info(f"✅ 当前选中的主体: {text}")
                return text
            except:
                self.logger.warning("⚠️ 未找到ant-select-selection-item，尝试其他方式")
                return None
        except Exception as e:
            self.logger.warning(f"⚠️ 获取选中的主体失败: {e}")
            return None

    def is_first_subject_selected(self):
        """判断第一个主体是否默认选中"""
        try:
            # 先获取下拉框中显示的选中项
            selected_subject = self.get_selected_subject_text()
            
            # 然后点击下拉框，获取第一个选项
            self.click_subject_dropdown()
            first_subject = self.get_first_subject_text()
            
            is_selected = first_subject and selected_subject and first_subject == selected_subject
            self.logger.info(f"✅ 第一个主体是否默认选中: {is_selected} (第一个: {first_subject}, 选中: {selected_subject})")
            return is_selected
        except Exception as e:
            self.logger.warning(f"⚠️ 判断第一个主体是否选中失败: {e}")
            return False

    # ====================== 新增客户页面操作 ======================

    def is_new_customer_page_displayed(self):
        """判断新增客户页面是否显示"""
        try:
            self.wait.until(
                EC.visibility_of_element_located(self.NEW_CUSTOMER_PAGE)
            )
            return True
        except:
            return False

    def check_basic_info_fields_displayed(self):
        """检查基本信息字段是否显示"""
        self.logger.info("检查基本信息字段是否显示")
        fields = {
            "企业简称": False,
            "法人姓名": False,
            "社会信用代码": False
        }
        
        try:
            if self.find_element(self.COMPANY_SHORT_NAME_LABEL, timeout=5):
                fields["企业简称"] = True
        except:
            pass
        
        try:
            if self.find_element(self.LEGAL_PERSON_NAME_LABEL, timeout=5):
                fields["法人姓名"] = True
        except:
            pass
        
        try:
            if self.find_element(self.CREDIT_CODE_LABEL, timeout=5):
                fields["社会信用代码"] = True
        except:
            pass
        
        self.logger.info(f"基本信息字段显示情况: {fields}")
        return fields

    # ====================== 企业联系人操作 ======================

    def add_contact(self, name, phone, is_default=False):
        """添加联系人"""
        self.logger.info(f"添加联系人: {name}, {phone}")
        try:
            # 点击添加联系人按钮
            self.wait.until(
                EC.element_to_be_clickable(self.CONTACT_ADD_BUTTON)
            ).click()
            
            # 输入联系人姓名
            self.wait.until(
                EC.visibility_of_element_located(self.CONTACT_PERSON_INPUT)
            ).send_keys(name)
            
            # 输入联系方式
            self.find_element(self.CONTACT_PHONE_INPUT).send_keys(phone)
            
            # 设置是否默认
            if is_default:
                # 这里需要根据实际UI调整
                pass
            
            self.logger.info("✅ 添加联系人成功")
        except Exception as e:
            self.logger.error(f"添加联系人失败: {str(e)}")
            self.take_screenshot("add_contact_failure")
            raise

    def click_contact_add_button(self):
        """点击企业联系人下的新增按钮"""
        try:
            self.logger.info("🔍 点击企业联系人下的新增按钮...")
            add_button = self.wait.until(
                EC.presence_of_element_located(self.CONTACT_ADD_BUTTON)
            )
            
            # 使用JavaScript点击，避免被遮挡
            self.driver.execute_script("arguments[0].click();", add_button)
            
            self.logger.info("✅ 点击企业联系人下的新增按钮成功")
            time.sleep(1)  # 等待新增行显示
            return True
        except Exception as e:
            self.logger.warning(f"⚠️ 点击企业联系人下的新增按钮失败: {e}")
            return False

    def submit_empty_contact_form(self):
        """提交空联系人表单"""
        self.logger.info("提交空联系人表单")
        try:
            self.wait.until(
                EC.element_to_be_clickable(self.SUBMIT_BUTTON)
            ).click()
            self.logger.info("✅ 点击提交按钮成功")
            time.sleep(1)  # 等待错误提示显示
        except Exception as e:
            self.logger.error(f"提交空表单失败: {str(e)}")
            raise

    def is_contact_error_message_displayed(self):
        """检查联系人错误提示是否显示"""
        try:
            self.logger.info("🔍 检查联系人错误提示是否显示...")
            
            # 等待更长时间让错误提示显示
            time.sleep(2)
            
            # 尝试多种定位策略
            xpaths = [
                "//div[contains(@class, 'ant-form-item-explain-error')]",
                "//div[contains(@class, 'ant-form-item-explain-error') and contains(text(), '请输入')]",
                "//*[contains(text(), '请输入') and contains(@class, 'ant-form-item-explain')]",
            ]
            
            for xpath in xpaths:
                try:
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    if len(elements) > 0:
                        self.logger.info(f"✅ 检测到 {len(elements)} 个错误提示（使用定位器：{xpath}）")
                        for elem in elements:
                            try:
                                text = elem.text.strip()
                                if text:
                                    self.logger.info(f"错误提示: '{text}'")
                            except:
                                pass
                        return True
                except Exception as e:
                    self.logger.warning(f"⚠️ 使用定位器 {xpath} 查找失败: {e}")
                    continue
            
            self.logger.warning("⚠️ 未检测到任何错误提示")
            return False
        except Exception as e:
            self.logger.warning(f"⚠️ 检查错误提示失败: {e}")
            return False

    def get_contact_default_switch(self, index=0):
        """获取指定索引的联系人默认开关"""
        try:
            switch_locator = (By.XPATH, f"//button[contains(@id, 'contactList_{index}_defaultFlag')]")
            switch = self.find_element(switch_locator, timeout=5)
            self.logger.info(f"✅ 找到联系人 {index} 的默认开关")
            return switch
        except Exception as e:
            self.logger.warning(f"⚠️ 未找到联系人 {index} 的默认开关: {e}")
            return None

    def is_contact_default_switch_on(self, index=0):
        """检查指定索引的联系人默认开关是否开启"""
        try:
            switch = self.get_contact_default_switch(index)
            if switch:
                aria_checked = switch.get_attribute('aria-checked')
                is_on = aria_checked == '1'
                self.logger.info(f"联系人 {index} 的默认开关状态: {is_on} (aria-checked: {aria_checked})")
                return is_on
            return False
        except Exception as e:
            self.logger.warning(f"⚠️ 检查联系人 {index} 的默认开关状态失败: {e}")
            return False

    def click_contact_default_switch(self, index=0):
        """点击指定索引的联系人默认开关"""
        try:
            self.logger.info(f"🔍 点击联系人 {index} 的默认开关...")
            switch = self.get_contact_default_switch(index)
            if switch:
                # 使用JavaScript点击，避免被遮挡
                self.driver.execute_script("arguments[0].click();", switch)
                time.sleep(1)
                self.logger.info(f"✅ 点击联系人 {index} 的默认开关成功")
                return True
            return False
        except Exception as e:
            self.logger.warning(f"⚠️ 点击联系人 {index} 的默认开关失败: {e}")
            return False

    # ====================== 开票信息操作 ======================

    def input_bank_account(self, value):
        """输入银行账号"""
        self.logger.info(f"输入银行账号: {value}")
        try:
            bank_input = self.wait.until(
                EC.visibility_of_element_located(self.BANK_ACCOUNT_INPUT)
            )
            bank_input.clear()
            bank_input.send_keys(value)
            time.sleep(0.5)
            actual_value = bank_input.get_attribute('value')
            self.logger.info(f"实际输入值: {actual_value}")
            return actual_value
        except Exception as e:
            self.logger.error(f"输入银行账号失败: {str(e)}")
            raise

    def input_company_name(self, company_name):
        """输入企业全称"""
        self.logger.info(f"输入企业全称: {company_name}")
        try:
            name_input = self.wait.until(
                EC.visibility_of_element_located(self.COMPANY_NAME_INPUT)
            )
            name_input.clear()
            name_input.send_keys(company_name)
            time.sleep(0.5)
            actual_value = name_input.get_attribute('value')
            self.logger.info(f"实际输入值: {actual_value}")
            return actual_value
        except Exception as e:
            self.logger.error(f"输入企业全称失败: {str(e)}")
            raise

    def select_company_type(self, select_text="贸易"):
        """
        选择企业类型（修复版：解决下拉菜单不展开的问题）
        """
        try:
            self.logger.info("=" * 50)
            self.logger.info(f"开始：点击企业类型选择框，目标选项：{select_text}")
            self.logger.info("=" * 50)

            # ====================== 第一步：关闭所有遮挡 ======================
            self.logger.info("1. 点击空白处，关闭所有遮挡的下拉框...")
            self.driver.find_element(By.TAG_NAME, "body").click()
            time.sleep(1)

            # ====================== 第二步：定位并点击选择框 ======================
            self.logger.info("2. 定位企业类型选择框...")
            # 直接定位到 ant-select-selector 元素（可点击区域）
            select_selector_locator = (By.XPATH,
                                       '//input[@id="form_item_szyCustomerSupplier_typeList"]/ancestor::div[contains(@class,"ant-select-selector")]')
            select_box = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(select_selector_locator),
                message="❌ 未找到企业类型选择框"
            )
            self.logger.info("✅ 企业类型选择框定位成功")

            # 滚动到可视区域中央
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", select_box)
            time.sleep(0.5)

            # 强制点击选择框
            self.driver.execute_script("arguments[0].click();", select_box)
            self.logger.info("✅ 企业类型选择框已点击")
            time.sleep(1)

            # ====================== 第三步：发送向下箭头键展开下拉菜单 ======================
            self.logger.info("3. 发送向下箭头键以展开下拉菜单...")
            input_element = self.driver.find_element(By.ID, "form_item_szyCustomerSupplier_typeList")
            input_element.send_keys(Keys.ARROW_DOWN)
            self.logger.info("✅ 已发送向下箭头键")
            time.sleep(1)  # 等待下拉菜单动画

            # ====================== 第四步：等待下拉选项出现 ======================
            self.logger.info("4. 等待下拉选项加载...")
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'ant-select-item-option')]")),
                message="下拉选项未出现"
            )
            self.logger.info("✅ 下拉选项已出现")

            # ====================== 第五步：点击目标选项 ======================
            self.logger.info(f"5. 定位并点击选项【{select_text}】...")
            # 使用contains和normalize-space，忽略前后空白及大小写（按需）
            option_locator = (By.XPATH,
                              f"//div[contains(@class,'ant-select-item-option') and contains(normalize-space(), '{select_text}')]")
            target_option = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(option_locator),
                message=f"❌ 未找到包含'{select_text}'的下拉选项"
            )
            self.driver.execute_script("arguments[0].click();", target_option)
            self.logger.info(f"✅ 选项【{select_text}】点击成功")
            time.sleep(1)

            # 关闭下拉菜单（可选）
            self.driver.find_element(By.TAG_NAME, "body").click()
            time.sleep(0.5)

            self.logger.info("=" * 50)
            self.logger.info("🎉 企业类型选择全部完成")
            self.logger.info("=" * 50)
            return True

        except Exception as e:
            self.logger.error("=" * 50)
            self.logger.error(f"❌ 选择失败：{str(e)}", exc_info=True)
            self.logger.error("=" * 50)
            self.take_screenshot("select_company_type_final_fail")
            return False

    def submit_form(self):
        """提交表单（简化版：点击提交，等待跳转）"""
        self.logger.info("点击提交按钮")
        try:
            # 检查提交前的表单错误
            error_items = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-form-item-explain-error')]")
            visible_errors = [e.text.strip() for e in error_items if e.is_displayed()]
            if visible_errors:
                self.logger.error(f"❌ 表单存在校验错误：{visible_errors}")
                self.take_screenshot("form_errors_before_submit")
                return False

            # 定位并点击提交按钮
            submit_button = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(self.SUBMIT_BUTTON),
                message="提交按钮未找到"
            )
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_button)
            time.sleep(0.5)

            is_disabled = submit_button.get_attribute("disabled") or submit_button.get_attribute("aria-disabled")
            if is_disabled:
                self.logger.error(f"❌ 提交按钮处于禁用状态: disabled={is_disabled}")
                self.take_screenshot("submit_button_disabled")
                return False

            self.driver.execute_script("arguments[0].click();", submit_button)
            self.logger.info("✅ 已执行提交按钮点击（JS）")

            # 等待页面跳转回客户列表页
            self.logger.info("⏳ 等待页面跳转回客户列表页...")
            WebDriverWait(self.driver, 15).until(
                EC.url_contains("customer-management-table"),
                message="提交后未跳转回客户管理列表页"
            )
            self.wait_for_page_load()
            self.logger.info("✅ 表单提交成功，已跳转回客户管理列表页")
            time.sleep(1)  # 等待列表数据初步加载
            return True

        except Exception as e:
            self.logger.error(f"❌ 提交表单失败：{str(e)}", exc_info=True)
            self.take_screenshot("submit_form_exception")
            return False

    def is_customer_in_list(self, company_name):
        """检查客户是否在列表中（直接定位包含名称的td）"""
        self.logger.info(f"检查客户 {company_name} 是否在列表中")
        try:
            # 确保当前在客户列表页
            current_url = self.driver.current_url
            if "customer-management-table" not in current_url:
                self.logger.error(f"当前页面不在客户列表页: {current_url}")
                return False

            # 直接查找包含企业名称的td（不依赖特定class）
            customer_cell_locator = (By.XPATH, f"//td[contains(normalize-space(), '{company_name}')]")
            WebDriverWait(self.driver, 15).until(
                EC.visibility_of_element_located(customer_cell_locator),
                message=f"未找到客户 {company_name}"
            )
            self.logger.info(f"✅ 客户 {company_name} 在列表中")
            return True
        except TimeoutException:
            self.logger.warning(f"⚠️ 客户 {company_name} 不在列表中")
            return False
        except Exception as e:
            self.logger.error(f"检查客户列表失败: {e}", exc_info=True)
            self.take_screenshot("check_customer_list_failed")
            return False

    def delete_customer(self, company_name):
        self.logger.info(f"删除客户: {company_name}")
        try:
            # 定位客户所在行
            row = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(
                    (By.XPATH, f"//tr[.//td[contains(normalize-space(), '{company_name}')]]"))
            )
            self.logger.info("✅ 找到客户所在行")

            # 找到更多按钮（参考销售计划模块的多种定位策略）
            more_selectors = [
                ".//span[contains(@class, 'ant-dropdown-trigger')]",
                ".//span[contains(@class, 'vertical-text-top')]",
                ".//*[contains(@class, 'anticon') and contains(@class, 'ant-dropdown-trigger')]",
                ".//*[text()='...']"
            ]

            more_button = None
            for selector in more_selectors:
                try:
                    elements = row.find_elements(By.XPATH, selector)
                    if elements and elements[0].is_displayed():
                        more_button = elements[0]
                        self.logger.info(f"✅ 使用选择器找到更多按钮: {selector}")
                        break
                except:
                    continue

            if not more_button:
                self.logger.error("❌ 未找到更多按钮")
                self.take_screenshot("more_button_not_found")
                return False

            # 滚动到可视区域
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_button)
            time.sleep(0.5)

            # 点击更多按钮（多种点击方式）
            try:
                more_button.click()
                self.logger.info("✅ 使用普通点击方式成功点击更多按钮")
            except:
                try:
                    self.driver.execute_script("arguments[0].click();", more_button)
                    self.logger.info("✅ 使用JS点击方式成功点击更多按钮")
                except:
                    more_button.send_keys(Keys.ENTER)
                    self.logger.info("✅ 使用键盘回车方式成功点击更多按钮")

            time.sleep(1)  # 等待下拉菜单动画

            # 在下拉菜单中查找删除选项（参考销售计划模块的多种定位策略）
            dropdown_selectors = [
                "//div[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '删除')]",
                "//ul[contains(@class, 'ant-dropdown-menu')]//*[contains(text(), '删除')]",
                "//div[contains(@class, 'dropdown-menu')]//*[contains(text(), '删除')]",
                "//*[contains(@class, 'ant-dropdown-menu-item')][contains(., '删除')]",
                "//li[contains(., '删除')]"
            ]

            delete_opt = None
            for selector in dropdown_selectors:
                try:
                    dropdown_items = self.driver.find_elements(By.XPATH, selector)
                    if dropdown_items:
                        for item in dropdown_items:
                            if "删除" in item.text and item.is_displayed():
                                delete_opt = item
                                self.logger.info(f"✅ 使用选择器找到删除选项: {selector}")
                                break
                    if delete_opt:
                        break
                except:
                    continue

            if not delete_opt:
                self.logger.error("❌ 未找到删除选项")
                self.take_screenshot("delete_option_not_found")
                return False

            # 点击删除选项（多种点击方式）
            try:
                delete_opt.click()
                self.logger.info("✅ 使用普通点击方式成功点击删除选项")
            except:
                try:
                    self.driver.execute_script("arguments[0].click();", delete_opt)
                    self.logger.info("✅ 使用JS点击方式成功点击删除选项")
                except:
                    delete_opt.send_keys(Keys.ENTER)
                    self.logger.info("✅ 使用键盘回车方式成功点击删除选项")

            time.sleep(1)

            # 等待确认按钮并点击（参考销售计划模块的多种定位策略）
            confirm_selectors = [
                "//button[contains(@class, 'ant-btn-danger') and .//span[contains(text(), '确认')]]",
                "//button[contains(@class, 'ant-btn-primary') and .//span[contains(text(), '确 认')]]",
                "//button[.//span[contains(text(), '确 认')]]",
                "//button[.//span[contains(text(), '确认')]]"
            ]

            confirm_btn = None
            for selector in confirm_selectors:
                try:
                    btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    if btn.is_displayed():
                        confirm_btn = btn
                        self.logger.info(f"✅ 使用选择器找到确认按钮: {selector}")
                        break
                except:
                    continue

            if not confirm_btn:
                self.logger.error("❌ 未找到确认按钮")
                self.take_screenshot("confirm_button_not_found")
                return False

            # 点击确认按钮（多种点击方式）
            try:
                confirm_btn.click()
                self.logger.info("✅ 使用普通点击方式成功点击确认按钮")
            except:
                try:
                    self.driver.execute_script("arguments[0].click();", confirm_btn)
                    self.logger.info("✅ 使用JS点击方式成功点击确认按钮")
                except:
                    confirm_btn.send_keys(Keys.ENTER)
                    self.logger.info("✅ 使用键盘回车方式成功点击确认按钮")

            time.sleep(3)
            
            # 刷新页面，确保列表更新
            self.driver.refresh()
            self.wait_for_page_load()
            time.sleep(2)
            
            return True
        except Exception as e:
            self.logger.error(f"删除客户失败: {str(e)}", exc_info=True)
            self.take_screenshot("delete_customer_failed")
            return False

    def get_current_url(self):
        """获取当前页面URL"""
        return self.driver.current_url

    def wait_for_page_load(self, timeout=15):
        """等待页面加载完成"""
        super().wait_for_page_load(timeout)

    def save_screenshot(self, param):
        pass
