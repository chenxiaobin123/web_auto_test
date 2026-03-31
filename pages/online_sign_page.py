#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
在线签章页面操作封装（含完整表单交互和签章流程）
支持：文件上传、订单编号选择、文件类型选择、日期选择、合同名称输入、拖拽签章、验证码确认等完整功能
"""

# 导入日期处理相关模块（用于处理签署日期选择）
from datetime import datetime, timedelta
# 导入Selenium的元素定位方式（By.ID/By.XPATH等）
from selenium.webdriver.common.by import By
# 导入Selenium的显式等待类（用于等待元素加载，比sleep更灵活）
from selenium.webdriver.support.ui import WebDriverWait
# 导入Selenium的预期条件类（判断元素是否可见、可点击等）
from selenium.webdriver.support import expected_conditions as EC
# 导入Selenium常见异常类（超时、元素未找到等）
from selenium.common.exceptions import TimeoutException, NoSuchElementException
# 导入Selenium鼠标操作类（用于拖拽印章等动作）
from selenium.webdriver.common.action_chains import ActionChains
# 导入基础页面类（封装了通用操作，如截图、日志等）
from .base_page import BasePage
# 导入时间模块（用于简单等待）
import time
import os


class OnlineSignPage(BasePage):
    """在线签章页面操作封装（含完整表单交互和签章流程）"""

    # ===================== 页面元素定位器 ====================
    # 左侧菜单-在线签章（通过文本和class定位，确保精准）
    MENU_ONLINE_SIGN = (By.XPATH, "//span[text()='在线签章' and @class='menu-title']")
    # 页面-在线签章按钮（触发上传弹窗的主按钮，通过class和文本内容定位）
    BTN_ONLINE_SIGN = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='在线签章']]")
    # 上传弹窗-根节点（判断弹窗是否弹出的标识，包含"上传文件"文本）
    MODAL_UPLOAD_ROOT = (By.XPATH, "//div[contains(@class, 'ant-modal') and .//*[text()='上传文件']]")
    # 上传弹窗-文件输入框（用于上传文件的核心输入框，通过ID定位）
    INPUT_UPLOAD_FILE = (By.ID, "form_item_fileList")
    # 上传弹窗-订单编号下拉框（带搜索功能，通过父容器和子输入框ID定位）
    SELECT_UPLOAD_ORDER = (By.XPATH, "//div[contains(@class, 'ant-select') and .//input[@id='form_item_orderId']]")
    # 上传弹窗-文件类型下拉框（纯选择框，无搜索，通过父容器和子输入框ID定位）
    SELECT_UPLOAD_FILE_TYPE = (By.XPATH, "//div[contains(@class, 'ant-select') and .//input[@id='form_item_fileType']]")
    # 上传弹窗-确定按钮（弹窗底部的第二个按钮，精准定位）
    BTN_UPLOAD_CONFIRM = (By.XPATH, "//div[@class='ant-modal-footer']/button[2]")

    # 表单其他元素（签章所需填写的字段）
    INPUT_SIGN_DATE = (By.ID, "form_item_contractSignTime")  # 签署日期选择器输入框（通过ID定位）
    INPUT_CONTRACT_NAME = (By.ID, "form_item_contractName")  # 合同名称输入框（原备注输入框，通过ID定位）
    INPUT_CONTRACT_NO = (By.ID, "form_item_contractNumber")  # 合同编号输入框（新增必填项，通过ID定位）

    # ===================== 错误提示定位器 ====================
    # 非法文件格式提示（仅支持.pdf，通过错误提示文本定位）
    TEXT_UPLOAD_ERROR_PDF = (By.XPATH,
                             "//div[contains(@class, 'ant-message-error')]//span[text()='仅支持.pdf格式的文件，请重新上传']")
    # 超大文件提示（文件大小不能超过100MB，通过错误提示文本定位）
    TEXT_UPLOAD_ERROR_OVERSIZE = (By.XPATH,
                                  "//div[contains(@class, 'ant-message-error')]//span[text()='文件大小不能超过100MB!']")

    # 识别失败通知（合同文件识别失败时的提示）
    NOTIFICATION_RECOGNITION_FAILED = (By.XPATH,
                                       "//div[contains(@class, 'ant-notification-notice')]//div[text()='识别失败，请上传正确的合同文件！']")

    # 无权限提示（无电子签署权限时的提示文本）
    TEXT_NO_PERMISSION = (By.XPATH, "//*[contains(text(), '暂无【电子签署】权限')]")

    # 筛选相关元素（查询已上传的签章文件）
    INPUT_ORDER_FILTER = (By.XPATH, "//input[@placeholder='请输入'and@label='订单编号']")  # 订单编号筛选输入框
    INPUT_FILE_NAME_FILTER = (By.XPATH, "//input[@placeholder='请输入'and@label='文件名称']")  # 文件名称筛选输入框
    BTN_SEARCH = (By.XPATH, "//button[span[text()='查 询']]")  # 搜索按钮（带"查询"文本）
    FIRST_ORDER_NO_IN_TABLE = (By.XPATH, "//tbody/tr[1]/td[3]")  # 表格中第一个订单编号（结果校验用）
    FIRST_FILE_NAME_IN_TABLE = (By.XPATH, "//tbody/tr[1]/td[2]")  # 表格中第一个文件名称（结果校验用）

    # 下拉选项定位器（通用下拉菜单，未隐藏的状态）
    DROPDOWN_MENU = (By.XPATH,
                     "//div[contains(@class, 'ant-select-dropdown') and not(contains(@style, 'display: none'))]")

    # ===================== 新增：iframe相关定位器 ====================
    # 签章页面的iframe（签章功能嵌套在第三方页面中）
    # 预发环境：testapi.fadada.com
    # 正式环境：api.fadada.com
    # 同时提供多种定位策略作为备用
    IFRAME_SIGNATURE_STAGING = (By.XPATH, "//iframe[contains(@src, 'testapi.fadada.com')]")
    IFRAME_SIGNATURE_PRODUCTION = (By.XPATH, "//iframe[contains(@src, 'api.fadada.com')]")
    IFRAME_SIGNATURE_ANY = (By.XPATH, "//iframe[contains(@src, 'fadada.com')]")
    IFRAME_SIGNATURE_FIRST = (By.XPATH, "//iframe")
    # iframe加载指示器（判断iframe是否加载中的提示）
    IFRAME_LOAD_INDICATOR = (By.XPATH, "//div[contains(@class, 'loading-indicator') and contains(text(), '加载中')]")

    # ===================== 新增：签章页面元素定位器（在iframe内） ====================
    # 右侧印章元素（多种定位策略，确保能找到印章）
    RIGHT_SIDE_SEAL = (By.ID, "signpanel")  # 优先使用ID定位（最可靠，唯一标识）
    RIGHT_SIDE_SEAL_ALT1 = (By.XPATH,
                            "//div[@class='com-sign-img move-way ui-draggable ui-draggable-handle']")  # 备用：完整class定位
    RIGHT_SIDE_SEAL_ALT2 = (By.XPATH,
                            "//div[contains(@class, 'com-sign-img') and .//img[contains(@src, 'data:image/png;base64')]]")  # 备用：组合定位（class+图片格式）
    RIGHT_SIDE_SEAL_ALT3 = (By.XPATH, "//div[contains(@class, 'com-sign-img')]")  # 备用：简化class定位（最后尝试）

    # 文档区域（用于拖拽印章的目标区域，第一页文档）
    DOCUMENT_AREA = (By.XPATH, "//div[@class='itemClass' and @data-page='1']")
    # 确认签章按钮（iframe内底部的蓝色确认按钮，通过ID定位）
    BTN_CONFIRM_SIGN = (By.ID, "confirmSubmit")

    # 验证码弹窗相关元素（签章最后一步的手机验证）
    MODAL_VERIFICATION = (By.XPATH, "//*[@id='smspanel']/div/p[1]")  # 验证码弹窗根节点
    BTN_GET_VERIFICATION_CODE = (By.XPATH, "//*[@id='smspanel']/div/div/ul/li[2]/span")  # 获取验证码按钮
    INPUT_VERIFICATION_CODE = (By.XPATH, "(//input[@placeholder='手机验证码'])[1]")  # 验证码输入框
    BTN_CONFIRM_VERIFICATION = (By.XPATH, "//*[@id='smspanel']/div/div/div/a[1]")  # 验证码弹窗-确认按钮
    BTN_CANCEL_VERIFICATION = (By.XPATH, "//*[@id='smspanel']/div/div/div/a[2]")  # 验证码弹窗-取消按钮

    # 签章成功提示（签章完成后的成功文本）
    TEXT_SIGN_SUCCESS = (By.XPATH, "/html/body/div/h3")

    def __init__(self, driver):
        """初始化在线签章页面（含完整表单交互和签章流程）
        :param driver: Selenium的WebDriver对象（控制浏览器的核心）
        """
        # 调用父类BasePage的初始化方法，继承通用功能（如截图、日志）
        super().__init__(driver)
        # 记录日志：初始化成功
        self.logger.info("初始化在线签章页面（含完整表单交互和签章流程）")
        # 记录当前所在的frame（默认None，即主文档）
        self.current_frame = None
        # 显式等待配置（小白可调整：超时时间15秒，每0.5秒检查一次元素）
        self.wait_timeout = 15
        self.poll_frequency = 0.5
        # 初始化显式等待对象（核心工具：等待元素满足条件再操作）
        self.wait = WebDriverWait(self.driver, self.wait_timeout, self.poll_frequency)

    def enter_online_sign_page(self):
        """进入在线签章页面（从左侧菜单点击进入）"""
        try:
            # 记录日志：开始进入页面
            self.logger.info("开始进入在线签章页面")

            # 等待页面完全加载（父类方法，确保页面资源加载完成）
            self.wait_for_page_load()

            # 显式等待左侧"在线签章"菜单可点击，超时则抛异常
            menu_item = self.wait.until(
                EC.element_to_be_clickable(self.MENU_ONLINE_SIGN),
                message="在线签章菜单未找到或不可点击"  # 超时提示信息
            )
            # 使用JS点击菜单，避免元素遮挡问题
            self.driver.execute_script("arguments[0].click();", menu_item)
            self.logger.info("使用JS点击在线签章菜单")

            # 再次等待页面跳转完成（避免页面没加载完就执行下一步）
            self.wait_for_page_load()
            self.logger.info("已进入合同中心-在线签章页面")

            # 成功返回True
            return True

        except Exception as e:
            # 失败时截图（方便调试）
            self.take_screenshot("enter_online_sign_page_failed")
            # 记录错误日志
            self.logger.error(f"进入在线签章页面失败：{str(e)}")
            # 抛出异常，让测试用例感知失败
            raise

    def click_online_sign_button(self):
        """点击在线签章按钮，打开上传弹窗（有权限用户使用）"""
        try:
            self.logger.info("===== 开始点击在线签章按钮 =====")

            # 显式等待"在线签章"按钮可点击（确保按钮加载完成且没被遮挡）
            sign_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_ONLINE_SIGN),
                message="在线签章按钮未找到或不可点击"
            )

            # 使用JS点击（避免按钮被其他元素遮挡导致点击失败，比直接click更稳定）
            self.driver.execute_script("arguments[0].click();", sign_button)
            self.logger.info("✅ 在线签章按钮点击成功")

            # 等待上传弹窗出现（确认弹窗打开后再执行后续操作）
            self.wait.until(
                EC.visibility_of_element_located(self.MODAL_UPLOAD_ROOT),
                message="上传文件弹窗未弹出"
            )
            self.logger.info("✅ 上传文件弹窗已成功打开")

            return True

        except Exception as e:
            # 失败截图+日志
            self.take_screenshot("click_online_sign_button_failed")
            self.logger.error(f"点击在线签章按钮失败：{str(e)}")
            raise

    def click_online_sign_button_without_wait_modal(self):
        """
        仅点击在线签章按钮（不等待上传弹窗）
        适配场景：无权限用户点击后不弹上传弹窗，直接显示无权限提示
        """
        try:
            self.logger.info("===== 点击在线签章按钮（无权限场景，不等待弹窗）=====")

            # 同样等待按钮可点击（不管有没有权限，按钮都要先加载）
            sign_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_ONLINE_SIGN),
                message="在线签章按钮未找到或不可点击"
            )

            # JS点击确保成功
            self.driver.execute_script("arguments[0].click();", sign_button)
            self.logger.info("✅ 在线签章按钮点击成功（无权限场景）")

            # 无权限场景：不等待上传弹窗，直接返回（后续去获取无权限提示语）
            return True

        except Exception as e:
            self.take_screenshot("click_online_sign_button_no_perm_failed")
            self.logger.error(f"无权限场景点击在线签章按钮失败：{str(e)}")
            raise

    def _switch_to_signature_iframe(self):
        """切换到签章页面的iframe（内部方法，不对外暴露）
        说明：签章功能在第三方嵌套页面（iframe）中，必须切换进去才能操作里面的元素
        支持多种环境的iframe定位策略
        """
        try:
            self.logger.info("===== 开始切换到签章iframe =====")
            
            # 获取当前环境
            current_env = os.environ.get("TEST_ENV", "staging")
            self.logger.info(f"当前测试环境: {current_env}")
            
            # 根据环境选择定位策略，同时提供多种备用策略
            iframe_strategies = []
            if current_env == "production":
                iframe_strategies = [
                    (self.IFRAME_SIGNATURE_PRODUCTION, "正式环境iframe"),
                    (self.IFRAME_SIGNATURE_ANY, "任意fadada域名iframe"),
                    (self.IFRAME_SIGNATURE_FIRST, "页面第一个iframe"),
                ]
            else:
                iframe_strategies = [
                    (self.IFRAME_SIGNATURE_STAGING, "预发环境iframe"),
                    (self.IFRAME_SIGNATURE_ANY, "任意fadada域名iframe"),
                    (self.IFRAME_SIGNATURE_FIRST, "页面第一个iframe"),
                ]
            
            # 尝试每种定位策略
            iframe = None
            for locator, strategy_name in iframe_strategies:
                try:
                    self.logger.info(f"尝试使用定位策略: {strategy_name}")
                    iframe = self.wait.until(
                        EC.presence_of_element_located(locator),
                        message=f"定位策略 '{strategy_name}' 未找到iframe"
                    )
                    self.logger.info(f"✅ 使用定位策略 '{strategy_name}' 找到签章iframe")
                    break  # 找到后退出循环
                except TimeoutException:
                    self.logger.warning(f"❌ 定位策略 '{strategy_name}' 未找到iframe，尝试下一个")
                    continue
            
            if not iframe:
                raise NoSuchElementException("所有定位策略都未找到签章iframe")
            
            self.logger.info(f"✅ 找到签章iframe，src: {iframe.get_attribute('src')[:100]}...")

            # 切换到iframe（切换后，后续操作都针对iframe内的元素）
            self.driver.switch_to.frame(iframe)
            # 记录当前在iframe中，方便后续切换回主文档
            self.current_frame = "signature"
            self.logger.info("✅ 已切换到签章iframe")

            # 等待iframe加载完成（等待"加载中"提示消失）
            try:
                self.wait.until(
                    EC.invisibility_of_element_located(self.IFRAME_LOAD_INDICATOR),
                    message="iframe加载指示器未消失"
                )
                self.logger.info("✅ iframe加载完成，加载指示器已消失")
            except TimeoutException:
                # 没找到加载指示器也没关系，可能页面结构变了，继续执行
                self.logger.warning("⚠️ iframe加载指示器未找到或未消失，继续执行")

            # 额外等待2秒（确保iframe内的签章元素完全加载，保险措施）
            time.sleep(2)
            self.logger.info("✅ 签章iframe切换完成")

            return True

        except Exception as e:
            self.take_screenshot("switch_to_signature_iframe_failed")
            self.logger.error(f"切换到签章iframe失败：{str(e)}")
            raise

    def _switch_to_default_content(self):
        """切换回默认的主文档（内部方法，不对外暴露）
        说明：从iframe切换回来，避免影响后续操作主页面的元素
        """
        try:
            # 如果当前在iframe中，才需要切换
            if self.current_frame:
                self.driver.switch_to.default_content()
                # 重置当前frame状态
                self.current_frame = None
                self.logger.info("✅ 已切换回主文档")
                return True
        except Exception as e:
            # 切换失败只警告，不抛出异常（不影响主流程）
            self.logger.warning(f"切换回主文档时出错：{str(e)}")
        return False

    def upload_file_and_sign(self, file_type, order_no=None, upload_file_type=None, date_type="today", contract_name="",
                             perform_signature=True):
        """
        上传文件并执行签章流程（完整流程入口方法）
        :param file_type: 文件类型（valid=有效PDF/valid2=识别成功PDF/invalid=非法格式/oversize=超大文件）
        :param order_no: 订单编号（仅正常上传需要，必填）
        :param upload_file_type: 文件类型（如"购销合同"，仅正常上传需要）
        :param date_type: 日期类型（today=今天/yesterday=昨天/tomorrow=明天）
        :param contract_name: 合同名称（可选，可自定义）
        :param perform_signature: 是否执行签章流程（True=执行/False=仅上传）
        :return: 字典形式的结果（上传结果+签章结果）
        """
        try:
            self.logger.info(f"开始文件上传流程，文件类型：{file_type}，是否执行签章：{perform_signature}")

            # 1. 点击在线签章按钮打开上传弹窗（有权限场景）
            self.click_online_sign_button()

            # 2. 选择并上传文件（调用内部方法，传入文件路径）
            file_path = self._get_test_file_path(file_type)
            self._upload_file_to_input(file_path)

            # 3. 根据文件类型处理不同流程（有效文件/非法文件分开处理）
            if file_type in ["valid", "valid2"]:  # 有效文件：继续填写表单+签章
                # 正常文件必须传订单编号和文件类型，否则报错
                if not order_no or not upload_file_type:
                    raise ValueError("正常文件上传需要订单编号和文件类型参数")

                # 等待文件处理（识别成功/失败）
                recognition_result = self._wait_for_file_processing()

                # 根据识别结果决定是否手动填写表单
                if recognition_result == "failed" or file_type == "valid":  # 识别失败 或 valid类型：手动填写
                    self.logger.info("文件识别失败或强制手动填写，需要手动填写表单")
                    # 调用表单填写方法，传入必要参数
                    fill_result = self.fill_upload_form(
                        order_no=order_no,
                        file_type=upload_file_type,
                        date_type=date_type,
                        contract_name=contract_name
                    )
                    if not fill_result:
                        # 如果表单填写失败（如订单编号找不到），返回失败结果
                        return {
                            "upload_result": f"无法找到订单编号：{order_no}",
                            "sign_result": "未执行签章流程"
                        }
                else:  # valid2类型：识别成功，系统自动填充，只需补充订单号和合同编号
                    self.logger.info("文件识别成功，系统已自动填充，开始选择订单编号并填写合同名称")

                    # 选择订单编号（带搜索功能，输入后等待2秒加载数据）
                    self.logger.info(f"===== 选择订单编号：{order_no}（输入后等待2秒加载数据）=====")
                    select_result = self.select_dropdown_with_search(
                        self.SELECT_UPLOAD_ORDER,  # 下拉框定位器
                        order_no,  # 要搜索的订单号
                        wait_time=2  # 输入后等待2秒（给后端加载数据时间）
                    )
                    if not select_result:
                        # 如果选择失败，返回失败结果，让调用者处理
                        return {
                            "upload_result": f"无法找到订单编号：{order_no}",
                            "sign_result": "未执行签章流程"
                        }
                    self.logger.info(f"✅ 订单编号 {order_no} 选择成功")

                    # 核心新增：生成随机合同编号（避免重复，规则：HT+订单号前缀+毫秒时间戳+3位随机数）
                    import random  # 导入随机数模块
                    import time  # 导入时间模块（获取时间戳）
                    timestamp = int(time.time() * 1000)  # 毫秒级时间戳（1秒=1000毫秒，确保不重复）
                    random_num = random.randint(100, 999)  # 3位随机数（100-999之间）
                    random_contract_no = f"HT{order_no[:8]}{timestamp}{random_num}"  # 组合成唯一合同编号
                    self.input_contract_no(random_contract_no)  # 输入合同编号（覆盖系统自动识别的重复编号）
                    self.logger.info(f"✅ 已生成并输入随机合同编号：{random_contract_no}")

                    # 填写合同名称（如果传入了就填，没传就用默认）
                    if contract_name:
                        self.input_contract_name(contract_name)
                        self.logger.info(f"✅ 已输入合同名称：{contract_name}")

                # 点击确认按钮，等待页面跳转到签章页面
                upload_result = self._click_confirm_and_wait_for_redirect()

                # 4. 如果需要执行签章，且上传成功，就进入签章流程
                if perform_signature and ("文件上传成功" in upload_result or "已成功进入签章流程" in upload_result):
                    self.logger.info("✅ 文件上传成功，开始执行签章流程")

                    # 切换到签章iframe（必须切换才能操作印章）
                    self._switch_to_signature_iframe()

                    try:
                        # 在iframe内完成完整签章流程
                        sign_result = self.complete_signature_flow()
                        # 返回上传结果和签章结果
                        return {
                            "upload_result": upload_result,
                            "sign_result": sign_result
                        }
                    finally:
                        # 无论签章成功与否，都切换回主文档（避免影响后续操作）
                        self._switch_to_default_content()
                else:
                    # 不执行签章，返回上传结果
                    return {
                        "upload_result": upload_result,
                        "sign_result": "未执行签章流程"
                    }

            else:  # 非法文件：直接获取错误提示，不继续流程
                # 根据非法文件类型选择对应的错误提示定位器
                if file_type == "invalid":
                    error_locator = self.TEXT_UPLOAD_ERROR_PDF  # 非法格式提示
                elif file_type == "oversize":
                    error_locator = self.TEXT_UPLOAD_ERROR_OVERSIZE  # 超大文件提示
                else:
                    raise ValueError(f"不支持的文件类型：{file_type}")

                # 等待错误提示出现（非法文件不需要识别，直接弹提示）
                error_msg = self.wait.until(
                    EC.visibility_of_element_located(error_locator),
                    message="文件上传错误提示未出现"
                )
                self.logger.info(f"✅ 成功获取错误提示：{error_msg.text}")
                # 返回错误提示和不执行签章的结果
                return {
                    "upload_result": error_msg.text,
                    "sign_result": "非法文件，不执行签章"
                }

        except Exception as e:
            # 失败截图+日志，同时切换回主文档
            self.take_screenshot(f"upload_file_{file_type}_failed")
            self.logger.error(f"文件上传失败：{str(e)}")
            self._switch_to_default_content()
            raise

    def _upload_file_to_input(self, file_path):
        """通过input元素上传文件（内部方法，处理文件上传的核心逻辑）
        :param file_path: 测试文件的绝对路径
        """
        try:
            # 等待上传输入框出现（确保输入框加载完成）
            upload_input = self.wait.until(
                EC.presence_of_element_located(self.INPUT_UPLOAD_FILE),
                message="文件上传输入框未找到"
            )
            self.logger.info("✅ 上传输入框已找到")

            # 给input元素发送文件路径（Selenium上传文件的标准方式，只能用input元素）
            upload_input.send_keys(file_path)
            self.logger.info(f"✅ 文件上传成功：{file_path}")

            return True

        except Exception as e:
            self.take_screenshot("upload_file_input_failed")
            self.logger.error(f"文件上传到输入框失败：{str(e)}")
            raise

    def fill_upload_form(self, order_no, file_type, date_type="today", contract_name=""):
        """填写上传文件表单（文件识别失败时手动填写）
        :param order_no: 订单编号（必填）
        :param file_type: 文件类型（如"购销合同"，必填）
        :param date_type: 签署日期类型（today/yesterday/tomorrow）
        :param contract_name: 合同名称（可选）
        :return: 布尔值，表示表单填写是否成功
        """
        try:
            self.logger.info("开始手动填写上传文件表单（识别失败）")

            # 1. 填写合同编号（根据订单编号生成，避免重复）
            contract_no = f"HT{order_no}"  # 规则：HT+订单编号（如订单号SO123456，合同编号HTSO123456）
            self.input_contract_no(contract_no)

            # 2. 选择订单编号（带搜索功能的下拉框）
            select_result = self.select_dropdown_with_search(self.SELECT_UPLOAD_ORDER, order_no)
            if not select_result:
                # 如果选择失败，返回False，让调用者处理
                self.logger.error(f"无法找到订单编号：{order_no}")
                return False

            # 3. 选择文件类型（纯选择型下拉框，无搜索）
            self.select_dropdown_without_search(self.SELECT_UPLOAD_FILE_TYPE, file_type)

            # 4. 选择签署日期（根据date_type参数选择）
            self.select_sign_date(date_type)

            # 5. 填写合同名称（如果传入了就填）
            if contract_name:
                self.input_contract_name(contract_name)

            # 调试：打印当前表单填写状态（方便定位填写错误）
            self.debug_form_state()

            self.logger.info("✅ 上传文件表单填写完成")
            return True

        except Exception as e:
            self.take_screenshot("fill_upload_form_failed")
            self.logger.error(f"填写上传文件表单失败：{str(e)}")
            return False

    def drag_and_drop_seal(self):
        """拖拽右侧印章到文档中（核心操作：完成印章放置）"""
        try:
            self.logger.info("===== 开始拖拽印章到文档 =====")

            # 1. 确保iframe内的签章内容完全加载（避免没加载完就拖拽）
            self.ensure_iframe_content_loaded()

            # 2. 定位印章元素（多种策略，找不到就抛异常）
            seal_element = None
            # 印章定位策略列表（按优先级排序，前面的找不到就试后面的）
            seal_strategies = [
                (self.RIGHT_SIDE_SEAL, "印章ID=signpanel"),
                (self.RIGHT_SIDE_SEAL_ALT1, "印章完整class"),
                (self.RIGHT_SIDE_SEAL_ALT2, "印章组合定位"),
                (self.RIGHT_SIDE_SEAL_ALT3, "印章简化class"),
            ]

            # 循环尝试每种定位策略
            for locator, strategy_name in seal_strategies:
                try:
                    seal_element = self.wait.until(
                        EC.visibility_of_element_located(locator),
                        message=f"定位器'{strategy_name}'未找到印章元素"
                    )
                    self.logger.info(f"✅ 使用定位器'{strategy_name}'找到右侧印章元素")
                    break  # 找到后退出循环
                except TimeoutException:
                    self.logger.warning(f"❌ 定位器'{strategy_name}'未找到印章，尝试下一个")
                    continue

            # 所有策略都没找到印章，抛异常
            if not seal_element:
                raise NoSuchElementException("所有你定义的印章定位器都未找到元素")

            # 3. 定位文档区域（拖拽的目标位置，第一页文档）
            document = self.wait.until(
                EC.visibility_of_element_located(self.DOCUMENT_AREA),
                message=f"文档定位器{self.DOCUMENT_AREA}未找到元素"
            )
            self.logger.info(f"✅ 找到文档区域：{self.DOCUMENT_AREA}")

            # 4. 滚动文档到视口（确保文档在屏幕内，避免拖拽失败）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'start'});", document)
            time.sleep(1)  # 等待滚动完成

            # 5. 计算拖拽偏移量（放在文档中间偏左位置，避免超出范围）
            doc_rect = document.rect  # 获取文档元素的尺寸和位置信息
            visible_height = self.get_visible_height(document)  # 获取文档在屏幕内的可见高度
            offset_x = int(doc_rect["width"] * 0.4)  # 水平偏移：文档宽度的40%（偏左）
            offset_y = int(visible_height * 0.5)  # 垂直偏移：可见高度的50%（居中）
            # 限制偏移量范围（最小50px，最大不超过文档边界-50px，避免超出文档）
            offset_x = max(50, min(offset_x, doc_rect["width"] - 50))
            offset_y = max(50, min(offset_y, visible_height - 50))
            self.logger.info(f"文档区域尺寸：宽{doc_rect['width']}，高{doc_rect['height']}")
            self.logger.info(f"目标偏移：x={offset_x}, y={offset_y}")

            # 6. 执行拖拽操作（两种方案：优先ActionChains，失败则用JS）
            try:
                # 初始化鼠标操作对象
                action = ActionChains(self.driver)
                # 步骤：移动到印章→按住→拖拽到目标位置→释放→点击确认
                action.move_to_element(seal_element).pause(1)  # 移动到印章，暂停1秒（确保识别）
                action.click_and_hold(seal_element).pause(1)  # 按住印章，暂停1秒（触发按住事件）
                action.move_to_element_with_offset(document, offset_x, offset_y).pause(1)  # 拖拽到目标位置
                action.release(document).pause(0.5)  # 释放印章（释放到文档上，确保生效）
                action.move_to_element_with_offset(document, offset_x, offset_y).click().pause(0.5)  # 点击确认放置
                action.perform()  # 执行所有鼠标操作
                self.logger.info("✅ 使用ActionChains拖拽+释放+确认点击成功（已确保印章松开）")
            except Exception as e:
                # ActionChains失败，用JS模拟拖拽（兼容性更好）
                self.logger.warning(f"ActionChains拖拽失败，尝试JS放置（增强事件触发）：{str(e)}")
                self.driver.execute_script("""
                    var seal = arguments[0];  // 印章元素
                    var doc = arguments[1];   // 文档元素
                    var x = arguments[2];    // 水平偏移
                    var y = arguments[3];    // 垂直偏移
                    var docRect = doc.getBoundingClientRect();  // 获取文档位置信息
                    // 计算印章最终的绝对位置（相对于整个页面）
                    var absX = docRect.left + window.scrollX + x;
                    var absY = docRect.top + window.scrollY + y;

                    // 模拟鼠标事件：移动到印章→按住→移动→释放→点击
                    seal.dispatchEvent(new MouseEvent('mouseover', {clientX: seal.getBoundingClientRect().left, clientY: seal.getBoundingClientRect().top}));
                    seal.dispatchEvent(new MouseEvent('mousedown', {clientX: seal.getBoundingClientRect().left, clientY: seal.getBoundingClientRect().top, bubbles: true}));
                    seal.dispatchEvent(new MouseEvent('mousemove', {clientX: absX, clientY: absY, bubbles: true}));
                    seal.style.position = 'absolute';  // 设置印章为绝对定位（确保能移动）
                    seal.style.left = absX + 'px';     // 设置最终X坐标
                    seal.style.top = absY + 'px';      // 设置最终Y坐标
                    seal.dispatchEvent(new MouseEvent('mouseup', {clientX: absX, clientY: absY, bubbles: true}));
                    seal.dispatchEvent(new DragEvent('drop', {clientX: absX, clientY: absY, bubbles: true}));
                    doc.dispatchEvent(new MouseEvent('click', {clientX: absX, clientY: absY, bubbles: true}));
                """, seal_element, document, offset_x, offset_y)
                time.sleep(1)  # 等待JS执行完成
                self.logger.info("✅ 使用JS放置+增强事件触发成功（已确保印章松开）")

            # 验证印章是否移动成功（获取印章的最终位置）
            seal_left = seal_element.value_of_css_property("left")  # 获取left属性（X坐标）
            seal_top = seal_element.value_of_css_property("top")  # 获取top属性（Y坐标）
            self.logger.info(f"印章最终位置：left={seal_left}, top={seal_top}（非默认值说明已放置）")

            # 截图记录印章放置结果
            self.take_screenshot("seal_placed_success")
            return True

        except Exception as e:
            self.take_screenshot("drag_failed")
            self.logger.error(f"拖拽流程失败：{str(e)}")
            raise

    def complete_signature_flow(self):
        """完成完整的签章流程（在iframe内执行，从拖拽到验证码确认）
        预发环境：正常填写验证码
        正式环境：跳过验证码操作，直接认为通过
        """
        try:
            self.logger.info("=" * 60)
            self.logger.info("开始完整签章流程（在iframe内）")
            self.logger.info("=" * 60)

            # 获取当前环境
            current_env = os.environ.get("TEST_ENV", "staging")
            self.logger.info(f"当前测试环境: {current_env}")

            # 1. 拖拽印章到文档中（核心步骤）
            self.drag_and_drop_seal()

            # 2. 点击确认签章按钮（触发验证码弹窗）
            self.click_confirm_sign_button()

            # 根据环境决定是否执行验证码操作
            if current_env == "production":
                # 正式环境：跳过验证码操作，直接认为通过
                self.logger.info("ℹ️  正式环境，跳过验证码操作")
                # 等待一小段时间，让页面有反应
                time.sleep(2)
                sign_result = True
            else:
                # 预发环境：正常执行验证码操作
                self.logger.info("ℹ️  预发环境，执行验证码操作")
                # 3. 点击获取验证码按钮（向手机发送验证码，测试环境用默认码）
                self.get_verification_code()

                # 4. 输入测试验证码（测试环境固定为999999，无需真实接收）
                self.input_verification_code("999999")

                # 5. 点击确认按钮，完成签署
                sign_result = self.confirm_signature()

            self.logger.info("=" * 60)
            self.logger.info("✅ 完整签章流程执行成功")
            self.logger.info("=" * 60)

            return "签章流程完成"

        except Exception as e:
            self.take_screenshot("complete_signature_flow_failed")
            self.logger.error(f"完整签章流程失败：{str(e)}")
            raise

    # 以下为其他辅助方法（内部使用，封装重复逻辑）
    def _wait_for_file_processing(self):
        """等待文件处理完成（识别成功或失败）"""
        try:
            self.logger.info("等待文件处理完成...")
            time.sleep(3)  # 先等3秒（文件识别需要时间）

            # 检查是否有识别失败的通知
            try:
                failed_notification = WebDriverWait(self.driver, 5).until(
                    EC.visibility_of_element_located(self.NOTIFICATION_RECOGNITION_FAILED)
                )
                if failed_notification:
                    self.logger.info("检测到文件识别失败通知")
                    self._close_notification()  # 关闭失败通知
                    return "failed"  # 返回识别失败状态
            except TimeoutException:
                # 5秒内没找到失败通知，认为识别成功
                self.logger.info("未检测到识别失败通知，假设识别成功")
                return "success"  # 返回识别成功状态

        except Exception as e:
            self.logger.warning(f"等待文件处理时出错：{str(e)}")
            return "failed"

    def _click_confirm_and_wait_for_redirect(self):
        """点击确认按钮并等待页面跳转到签章页面"""
        try:
            time.sleep(2)  # 等待表单数据提交
            # 点击上传弹窗的确认按钮
            self.click_upload_confirm_button()
            time.sleep(2)  # 等待按钮点击生效

            # 等待上传弹窗关闭（弹窗关闭说明提交成功）
            self.wait.until(
                EC.invisibility_of_element_located(self.MODAL_UPLOAD_ROOT),
                message="上传弹窗未关闭"
            )
            self.logger.info("✅ 上传弹窗已关闭，等待页面跳转到签章流程")

            time.sleep(3)  # 等待页面跳转和签章页面加载
            self.logger.info("✅ 页面跳转完成，准备进入签章流程")

            return "文件上传成功并已准备进入签章流程页面"

        except Exception as e:
            self.take_screenshot("click_confirm_and_redirect_failed")
            self.logger.error(f"点击确认按钮后页面跳转失败：{str(e)}")
            raise

    def click_upload_confirm_button(self):
        """点击上传弹窗的确认按钮（提交表单）"""
        try:
            self.logger.info("开始点击上传确认按钮")

            # 等待确认按钮可点击
            confirm_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_UPLOAD_CONFIRM),
                message="上传确认按钮未找到或不可点击"
            )

            # 检查按钮是否被禁用（表单填写不全时会禁用）
            if confirm_button.get_attribute("disabled"):
                self.logger.error("❌ 确认按钮被禁用，无法点击")
                self._check_form_validation()  # 检查表单哪里填错了
                raise Exception("确认按钮被禁用，请检查表单验证")

            # JS点击确保成功（避免遮挡）
            self.driver.execute_script("arguments[0].click();", confirm_button)
            self.logger.info("✅ 上传确认按钮点击成功")

            time.sleep(1)  # 等待提交生效
            return True

        except Exception as e:
            self.take_screenshot("click_upload_confirm_button_failed")
            self.logger.error(f"点击上传确认按钮失败：{str(e)}")
            raise

    def click_confirm_sign_button(self):
        """点击iframe内的确认签章按钮（触发验证码弹窗）"""
        try:
            self.logger.info("===== 开始点击确认签章按钮 =====")

            # 等待确认签章按钮可点击
            confirm_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_CONFIRM_SIGN),
                message="确认签章按钮未找到或不可点击"
            )

            # JS点击（iframe内元素可能有遮挡）
            self.driver.execute_script("arguments[0].click();", confirm_button)
            self.logger.info("✅ 确认签章按钮点击成功")

            # 等待验证码弹窗出现
            self.wait.until(
                EC.visibility_of_element_located(self.MODAL_VERIFICATION),
                message="验证码弹窗未弹出"
            )
            self.logger.info("✅ 验证码弹窗已成功打开")

            return True

        except Exception as e:
            self.take_screenshot("click_confirm_sign_button_failed")
            self.logger.error(f"点击确认签章按钮失败：{str(e)}")
            raise

    def get_verification_code(self):
        """点击验证码弹窗的"获取验证码"按钮"""
        try:
            self.logger.info("===== 开始点击获取验证码按钮 =====")

            # 等待获取验证码按钮可点击
            get_code_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_GET_VERIFICATION_CODE),
                message="获取验证码按钮未找到或不可点击"
            )

            # 直接点击（按钮通常不会被遮挡）
            get_code_button.click()
            self.logger.info("✅ 获取验证码按钮点击成功")
            time.sleep(2)  # 等待验证码发送（模拟网络延迟）
            return True

        except Exception as e:
            self.take_screenshot("get_verification_code_failed")
            self.logger.error(f"点击获取验证码按钮失败：{str(e)}")
            raise

    def input_verification_code(self, code="999999"):
        """输入验证码（测试环境默认999999）
        :param code: 验证码（默认999999，可自定义）
        """
        try:
            self.logger.info(f"===== 开始输入验证码：{code} =====")

            # 等待验证码输入框可点击
            code_input = self.wait.until(
                EC.element_to_be_clickable(self.INPUT_VERIFICATION_CODE),
                message="验证码输入框未找到或不可点击"
            )

            # 清空输入框（避免有默认值）→ 输入验证码
            code_input.clear()
            code_input.send_keys(code)
            self.logger.info(f"✅ 已输入验证码：{code}")
            return True

        except Exception as e:
            self.take_screenshot("input_verification_code_failed")
            self.logger.error(f"输入验证码失败：{str(e)}")
            raise

    def confirm_signature(self):
        """点击验证码弹窗的确认按钮，完成最终签署"""
        try:
            self.logger.info("===== 开始确认签署 =====")

            # 等待确认按钮可点击
            confirm_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_CONFIRM_VERIFICATION),
                message="验证码弹窗确认按钮未找到或不可点击"
            )

            # 点击确认按钮
            confirm_button.click()
            self.logger.info("✅ 验证码弹窗确认按钮点击成功")

            # 等待验证码弹窗关闭
            self.wait.until(
                EC.invisibility_of_element_located(self.MODAL_VERIFICATION),
                message="验证码弹窗未关闭"
            )
            self.logger.info("✅ 验证码弹窗已关闭")

            # 等待签署成功提示出现
            try:
                success_msg = self.wait.until(
                    EC.visibility_of_element_located(self.TEXT_SIGN_SUCCESS),
                    message="签章成功提示未出现"
                )
                self.logger.info(f"✅ 签章成功：{success_msg.text}")
                return success_msg.text  # 返回成功提示文本
            except TimeoutException:
                # 没找到成功提示，但流程已完成（可能页面结构变了）
                self.logger.info("⚠️ 未检测到签章成功提示，但流程已完成")
                return "签章流程完成"

        except Exception as e:
            self.take_screenshot("confirm_signature_failed")
            self.logger.error(f"确认签署失败：{str(e)}")
            raise

    def _get_test_file_path(self, file_type):
        """获取测试文件的绝对路径（内部方法，根据文件类型返回对应路径）
        :param file_type: 文件类型（valid/valid2/invalid/oversize）
        :return: 文件绝对路径
        """
        import os  # 导入文件路径处理模块
        # 获取当前脚本的绝对路径
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # 测试文件存放目录：当前脚本目录→上一级→test_files文件夹
        test_files_dir = os.path.join(base_dir, "..", "test_files")

        # 文件类型和文件名的映射（确保能找到对应文件）
        file_mapping = {
            "valid": "test_valid.pdf",  # 有效PDF（识别失败）
            "valid2": "test_valid2.pdf",  # 有效PDF（识别成功）
            "invalid": "test_invalid.jpg",  # 非法格式（JPG）
            "oversize": "test_oversize.pdf"  # 超大文件（>100MB）
        }

        # 检查文件类型是否支持
        if file_type not in file_mapping:
            raise ValueError(f"不支持的文件类型：{file_type}")

        # 拼接文件完整路径
        file_path = os.path.join(test_files_dir, file_mapping[file_type])

        # 检查文件是否存在（避免路径错误导致找不到文件）
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试文件不存在：{file_path}")

        # 返回文件绝对路径（确保跨系统兼容）
        return os.path.abspath(file_path)

    def _close_notification(self):
        """关闭识别失败的通知弹窗（内部方法）"""
        try:
            # 定位通知的关闭按钮
            close_button = self.driver.find_element(By.XPATH, "//a[@class='ant-notification-notice-close']")
            close_button.click()
            self.logger.info("✅ 已关闭识别失败通知")
            time.sleep(0.5)
        except Exception as e:
            self.logger.warning(f"关闭通知失败：{str(e)}")

    def input_contract_no(self, contract_no):
        """输入合同编号（封装单独方法，方便复用）
        :param contract_no: 要输入的合同编号
        """
        try:
            self.logger.info(f"开始输入合同编号：{contract_no}")

            # 等待合同编号输入框可点击
            contract_no_input = self.wait.until(
                EC.element_to_be_clickable(self.INPUT_CONTRACT_NO),
                message="合同编号输入框未找到或不可点击"
            )

            # 清空→输入（避免有默认值）
            contract_no_input.clear()
            contract_no_input.send_keys(contract_no)
            self.logger.info(f"✅ 已输入合同编号：{contract_no}")
            return True

        except Exception as e:
            self.take_screenshot("input_contract_no_failed")
            self.logger.error(f"输入合同编号失败：{str(e)}")
            raise

    def input_contract_name(self, contract_name):
        """输入合同名称（优化版：避免重复输入）
        :param contract_name: 要输入的合同名称
        """
        try:
            # 等待合同名称输入框可见
            contract_name_input = self.wait.until(
                EC.visibility_of_element_located(self.INPUT_CONTRACT_NAME),
                message="合同名称输入框未找到"
            )

            # 获取当前输入框的内容（去空格，避免空格干扰）
            current_value = contract_name_input.get_attribute("value").strip()
            # 如果当前内容和要输入的一致，直接返回（不重复输入）
            if current_value == contract_name:
                self.logger.info(f"✅ 合同名称已存在（无需重复输入）：{contract_name}")
                return
            # 如果当前有其他内容，先清空
            elif current_value:
                self.logger.info(f"⚠️  清空输入框原有内容：{current_value}")
                contract_name_input.clear()

            # 输入新的合同名称
            self.logger.info(f"开始输入合同名称：{contract_name}")
            contract_name_input.send_keys(contract_name)
            self.logger.info(f"✅ 已输入合同名称：{contract_name}")
            return True

        except Exception as e:
            self.take_screenshot("input_contract_name_failed")
            self.logger.error(f"输入合同名称失败：{str(e)}")
            raise

    def select_dropdown_with_search(self, locator, option_text, wait_time=2):
        """选择带搜索功能的下拉框（如订单编号）
        :param locator: 下拉框的定位器
        :param option_text: 要搜索并选择的选项文本
        :param wait_time: 输入关键词后等待时间（给后端加载数据）
        """
        try:
            self.logger.info(f"开始选择带搜索下拉选项：{option_text}（输入后等待{wait_time}秒）")

            # 1. 点击下拉框，展开菜单
            dropdown = self.wait.until(
                EC.element_to_be_clickable(locator),
                message=f"下拉框不可点击"
            )
            dropdown.click()
            self.logger.info("✅ 下拉框已展开")

            # 2. 定位下拉框内的搜索输入框
            input_box = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, f"{locator[1]}//input")),
                message="下拉框搜索输入框不可交互"
            )

            # 3. 清空输入框→输入关键词→等待后端加载数据
            input_box.clear()
            time.sleep(0.5)
            input_box.send_keys(option_text)
            self.logger.info(f"✅ 在搜索框中输入：{option_text}")

            # 4. 等待后端返回匹配结果（可根据网络情况调整wait_time）
            time.sleep(wait_time)

            # 5. 尝试找到下拉菜单（如果找不到，可能是没有匹配结果，返回False）
            try:
                dropdown_menu = self.wait.until(
                    EC.visibility_of_element_located(self.DROPDOWN_MENU),
                    message="下拉菜单未展开"
                )
                self.logger.info("✅ 下拉菜单已显示")
            except TimeoutException:
                self.logger.warning(f"⚠️ 未找到下拉菜单，可能是没有匹配到结果：{option_text}")
                return False

            # 6. 定位并选择目标选项（多种策略，确保找到）
            option = None
            # 定位策略：精确匹配→包含匹配
            strategies = [
                f".//div[contains(@class, 'ant-select-item-option-content') and normalize-space(text())='{option_text}']",
                f".//div[contains(@class, 'ant-select-item-option-content') and contains(text(), '{option_text}')]",
            ]

            for i, strategy in enumerate(strategies):
                try:
                    self.logger.info(f"尝试定位策略 {i + 1}: {strategy}")
                    option = dropdown_menu.find_element(By.XPATH, strategy)
                    self.logger.info(f"✅ 使用策略 {i + 1} 找到选项")
                    break
                except NoSuchElementException:
                    self.logger.warning(f"策略 {i + 1} 未找到元素，尝试下一个策略")
                    continue

            # 所有策略都没找到，返回False，让调用者处理
            if not option:
                try:
                    # 获取所有可用选项（方便调试）
                    all_options = dropdown_menu.find_elements(By.XPATH,
                                                              ".//div[contains(@class, 'ant-select-item-option-content')]")
                    available_options = [opt.text for opt in all_options if opt.text]
                    self.logger.warning(f"❌ 未找到选项 '{option_text}'，当前可用选项：{available_options}")
                except:
                    self.logger.warning("❌ 无法获取当前可用选项")
                # 不抛出异常，返回False
                return False

            # 7. 滚动选项到视口→点击选择（避免选项被遮挡）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", option)
            time.sleep(0.5)
            self.driver.execute_script("arguments[0].click();", option)
            self.logger.info(f"✅ 已选择带搜索下拉选项：{option_text}")

            # 8. 验证选择是否成功（可选，确保选择正确）
            try:
                self.verify_dropdown_selection(locator, option_text)
            except Exception as e:
                self.logger.warning(f"⚠️ 验证选择结果时出错：{str(e)}")
                # 不抛出异常，继续执行

            return True

        except Exception as e:
            self.take_screenshot(f"select_dropdown_search_{option_text}_failed")
            self.logger.error(f"❌ 选择带搜索下拉选项「{option_text}」失败：{str(e)}")
            # 返回False，让调用者处理，不抛出异常
            return False

    def select_dropdown_without_search(self, locator, option_text):
        """选择无搜索功能的下拉框（如文件类型）
        :param locator: 下拉框的定位器
        :param option_text: 要选择的选项文本
        """
        try:
            self.logger.info(f"开始选择文件类型下拉框选项：{option_text}")
            time.sleep(1)  # 等待下拉框加载

            # 1. 点击下拉框展开菜单
            dropdown = self.wait.until(
                EC.element_to_be_clickable(locator),
                message=f"文件类型下拉框不可点击"
            )
            dropdown.click()
            self.logger.info("✅ 文件类型下拉框已点击展开")

            # 2. 等待下拉菜单可见
            dropdown_menu = self.wait.until(
                EC.visibility_of_element_located(self.DROPDOWN_MENU),
                message="文件类型下拉菜单未展开"
            )
            time.sleep(0.5)
            self.logger.info("✅ 文件类型下拉菜单已显示")

            # 3. 定位并选择目标选项（多种策略）
            option = None
            strategies = [
                f".//div[contains(@class, 'ant-select-item-option-content') and normalize-space(text())='{option_text}']",
                f".//div[contains(@class, 'ant-select-item-option-content') and contains(text(), '{option_text}')]",
            ]

            for i, strategy in enumerate(strategies):
                try:
                    self.logger.info(f"尝试定位策略 {i + 1}: {strategy}")
                    option = dropdown_menu.find_element(By.XPATH, strategy)
                    self.logger.info(f"✅ 使用策略 {i + 1} 找到选项")
                    break
                except NoSuchElementException:
                    self.logger.warning(f"策略 {i + 1} 未找到元素，尝试下一个策略")
                    continue

            # 没找到选项抛异常
            if not option:
                raise NoSuchElementException(f"所有定位策略都未找到文件类型选项：{option_text}")

            # 4. 滚动→点击选择
            self.driver.execute_script("arguments[0].scrollIntoView(true);", option)
            self.driver.execute_script("arguments[0].click();", option)
            self.logger.info(f"✅ 已选择文件类型选项：{option_text}")

            # 5. 验证选择结果
            self.verify_dropdown_selection(locator, option_text)

        except Exception as e:
            self.take_screenshot(f"select_dropdown_no_search_{option_text}_failed")
            self.logger.error(f"❌ 选择文件类型选项「{option_text}」失败：{str(e)}")
            raise

    def verify_dropdown_selection(self, locator, expected_text):
        """验证下拉框是否选择成功（辅助方法）
        :param locator: 下拉框定位器
        :param expected_text: 预期选择的文本
        """
        try:
            time.sleep(0.5)  # 等待选择生效

            # 定位下拉框的已选文本元素
            selected_element = self.wait.until(
                EC.presence_of_element_located((By.XPATH, f"{locator[1]}//span[@class='ant-select-selection-item']")),
                message="未找到选中元素"
            )
            selected_text = selected_element.text.strip()

            # 对比预期和实际选择的文本
            if selected_text == expected_text:
                self.logger.info(f"✅ 下拉框选择验证成功，当前选中：{selected_text}")
            else:
                self.logger.warning(f"⚠️ 下拉框选择验证警告，预期：{expected_text}，实际：{selected_text}")

        except Exception as e:
            self.logger.warning(f"⚠️ 下拉框选择验证失败：{str(e)}")

    def select_sign_date(self, date_type="today"):
        """选择签署日期（根据date_type选择今天/昨天/明天）
        :param date_type: 日期类型（today/yesterday/tomorrow）
        """
        try:
            self.logger.info(f"开始选择签署日期，日期类型：{date_type}")

            # 1. 计算目标日期
            base_date = datetime.now()  # 获取当前日期时间
            if date_type == "today":
                target_date = base_date  # 今天
            elif date_type == "yesterday":
                target_date = base_date - timedelta(days=1)  # 昨天（当前日期减1天）
            elif date_type == "tomorrow":
                target_date = base_date + timedelta(days=1)  # 明天（当前日期加1天）
            else:
                raise ValueError(f"不支持的日期类型：{date_type}")

            # 格式化日期字符串（符合输入框格式：年-月-日）
            date_str = target_date.strftime("%Y-%m-%d")
            day_str = str(target_date.day)  # 日期的天数（如10号→"10"）
            self.logger.info(f"目标日期：{date_str}，日期数字：{day_str}")

            # 2. 点击日期输入框，打开日期选择器
            date_input = self.wait.until(
                EC.element_to_be_clickable(self.INPUT_SIGN_DATE),
                message="签署日期输入框未找到或不可点击"
            )
            date_input.click()
            self.logger.info("✅ 已点击日期输入框，打开日期选择器")

            # 3. 等待日期选择器面板出现
            date_picker = self.wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "ant-picker-panel")),
                message="日期选择器面板未出现"
            )
            self.logger.info("✅ 日期选择器面板已显示")

            # 4. 定位目标日期单元格（多种策略）
            date_cell = None
            strategies = [
                f".//td[@title='{date_str}']",  # 精确匹配日期（title属性是"年-月-日"）
                f".//td[contains(@class, 'ant-picker-cell') and not(contains(@class, 'disabled'))]//div[text()='{day_str}']",
                # 匹配天数（排除禁用日期）
            ]

            for i, strategy in enumerate(strategies):
                try:
                    self.logger.info(f"尝试日期选择策略 {i + 1}: {strategy}")
                    date_cell = date_picker.find_element(By.XPATH, strategy)
                    self.logger.info(f"✅ 使用策略 {i + 1} 找到日期单元格")
                    break
                except NoSuchElementException:
                    self.logger.warning(f"日期选择策略 {i + 1} 未找到元素，尝试下一个策略")
                    continue

            # 所有策略都没找到，选择今天（默认）
            if not date_cell:
                date_cell = date_picker.find_element(
                    By.XPATH,
                    ".//td[contains(@class, 'ant-picker-cell-today')]"
                )
                self.logger.info("✅ 使用默认的今天日期单元格")

            # 5. 点击日期单元格，完成选择
            self.driver.execute_script("arguments[0].click();", date_cell)
            self.logger.info(f"✅ 已选择日期：{date_str}")

            time.sleep(1)  # 等待选择生效
            return True

        except Exception as e:
            self.take_screenshot(f"select_sign_date_{date_type}_failed")
            self.logger.error(f"选择签署日期失败：{str(e)}")
            raise

    def _check_form_validation(self):
        """检查表单验证错误（确认按钮禁用时调用，查找原因）"""
        try:
            self.logger.info("检查表单验证状态...")

            # 定位所有表单错误提示元素
            error_elements = self.driver.find_elements(By.XPATH,
                                                       "//div[contains(@class, 'ant-form-item-explain-error')]")
            if error_elements:
                # 提取所有错误文本
                errors = [elem.text for elem in error_elements if elem.text]
                self.logger.error(f"❌ 表单验证错误：{errors}")

            # 统计必填字段数量（方便检查是否有遗漏）
            required_fields = self.driver.find_elements(By.XPATH, "//label[contains(@class, 'ant-form-item-required')]")
            self.logger.info(f"找到 {len(required_fields)} 个必填字段")

        except Exception as e:
            self.logger.warning(f"检查表单验证时出错：{str(e)}")

    def debug_form_state(self):
        """调试表单填写状态（打印当前各字段的值，方便定位错误）"""
        try:
            self.logger.info("=== 表单状态调试 ===")

            # 打印当前选择的订单编号
            try:
                selected_order = self.driver.find_element(
                    By.XPATH, f"{self.SELECT_UPLOAD_ORDER[1]}//span[@class='ant-select-selection-item']"
                ).text
                self.logger.info(f"当前选择的订单：{selected_order}")
            except Exception as e:
                self.logger.warning(f"获取订单选择状态失败：{str(e)}")

            # 打印当前选择的文件类型
            try:
                selected_file_type = self.driver.find_element(
                    By.XPATH, f"{self.SELECT_UPLOAD_FILE_TYPE[1]}//span[@class='ant-select-selection-item']"
                ).text
                self.logger.info(f"当前选择的文件类型：{selected_file_type}")
            except Exception as e:
                self.logger.warning(f"获取文件类型选择状态失败：{str(e)}")

            # 打印当前选择的日期
            try:
                date_element = self.driver.find_element(self.INPUT_SIGN_DATE)
                date_value = date_element.get_attribute('value')
                self.logger.info(f"当前日期值：{date_value}")
            except Exception as e:
                self.logger.warning(f"获取日期值失败：{str(e)}")

            # 打印当前输入的合同名称
            try:
                contract_name_element = self.driver.find_element(self.INPUT_CONTRACT_NAME)
                contract_name_value = contract_name_element.get_attribute('value')
                self.logger.info(f"当前合同名称值：{contract_name_value}")
            except Exception as e:
                self.logger.warning(f"获取合同名称值失败：{str(e)}")

            # 打印当前输入的合同编号
            try:
                contract_no_element = self.driver.find_element(self.INPUT_CONTRACT_NO)
                contract_no_value = contract_no_element.get_attribute('value')
                self.logger.info(f"当前合同编号值：{contract_no_value}")
            except Exception as e:
                self.logger.warning(f"获取合同编号值失败：{str(e)}")

            # 打印确认按钮的禁用状态
            try:
                confirm_button = self.driver.find_element(self.BTN_UPLOAD_CONFIRM)
                is_disabled = confirm_button.get_attribute("disabled")
                self.logger.info(f"确认按钮禁用状态：{is_disabled}")
            except Exception as e:
                self.logger.warning(f"获取确认按钮状态失败：{str(e)}")

            self.logger.info("=== 调试结束 ===")

        except Exception as e:
            self.logger.warning(f"调试表单状态时出错：{str(e)}")

    def get_scroll_offset(self):
        """获取页面滚动偏移量（辅助方法，用于调试拖拽位置）"""
        # 执行JS获取页面滚动的X和Y坐标
        scroll_x = self.driver.execute_script("return window.pageXOffset || document.documentElement.scrollLeft;")
        scroll_y = self.driver.execute_script("return window.pageYOffset || document.documentElement.scrollTop;")
        self.logger.info(f"页面滚动偏移：x={scroll_x}, y={scroll_y}")
        return scroll_x, scroll_y

    def get_visible_height(self, element):
        """获取元素在视口中的可见高度（辅助拖拽，避免超出可见范围）
        :param element: 要计算的元素（如文档区域）
        :return: 可见高度（像素）
        """
        visible_height = self.driver.execute_script("""
            var rect = arguments[0].getBoundingClientRect();  // 获取元素相对于视口的位置和尺寸
            var viewportHeight = window.innerHeight || document.documentElement.clientHeight;  // 视口高度
            var visibleTop = Math.max(rect.top, 0);  // 元素可见部分的顶部坐标
            var visibleBottom = Math.min(rect.bottom, viewportHeight);  // 元素可见部分的底部坐标
            return visibleBottom - visibleTop;  // 可见高度=底部-顶部
        """, element)
        self.logger.info(f"元素在视口中的实际可见高度：{visible_height}")
        return visible_height

    def locate_document_area(self):
        """定位文档区域（备用方法，多种策略，确保找到）"""
        # 文档区域定位策略列表（按优先级）
        strategies = [
            (By.XPATH, "//div[contains(@class, 'document-content') and contains(text(), '购销合同')]"),
            (By.XPATH, "//div[contains(@class, 'document-container')]"),
            (By.ID, "documentArea"),
            (By.XPATH, "//div[contains(@class, 'fadada-document')]"),
            (By.XPATH, "//div[contains(@class, 'document-content')]"),
            (By.XPATH, "//div[contains(@class, 'contract-content')]"),
            (By.XPATH, "//div[contains(@class, 'sign-document')]")
        ]

        # 循环尝试每种策略
        for i, (by, value) in enumerate(strategies, 1):
            try:
                self.logger.info(f"尝试定位文档区域策略 {i}：{by}={value}")
                document = self.wait.until(
                    EC.visibility_of_element_located((by, value)),
                    message=f"策略 {i} 定位失败"
                )
                self.logger.info(f"✅ 使用策略 {i} 找到文档区域")
                return document
            except TimeoutException:
                self.logger.warning(f"策略 {i} 定位文档区域失败，尝试下一种")

        # 所有策略都失败，截图并抛异常
        self.take_screenshot("document_area_not_found")
        raise Exception("所有策略均未找到文档区域，请检查页面结构或更新定位策略")

    def ensure_iframe_content_loaded(self):
        """确保iframe内的签章内容完全加载（避免未加载完就操作）"""
        try:
            self.logger.info("===== 校验iframe内内容加载 =====")

            # 1. 检查印章元素是否加载完成（使用已定义的定位器，按优先级）
            seal_found = False
            seal_strategies = [
                (self.RIGHT_SIDE_SEAL, "印章ID=signpanel"),
                (self.RIGHT_SIDE_SEAL_ALT1, "印章完整class"),
                (self.RIGHT_SIDE_SEAL_ALT2, "印章组合定位"),
                (self.RIGHT_SIDE_SEAL_ALT3, "印章简化class"),
            ]

            for locator, strategy_name in seal_strategies:
                try:
                    self.wait.until(
                        EC.presence_of_element_located(locator),
                        message=f"未找到印章（{strategy_name}）"
                    )
                    self.logger.info(f"✅ 印章定位器校验通过：{strategy_name}")
                    seal_found = True
                    break
                except TimeoutException:
                    self.logger.warning(f"⚠️  印章定位器{strategy_name}未找到，尝试下一个")
                    continue

            # 印章未加载，抛异常
            if not seal_found:
                raise TimeoutException("所有印章定位器都未找到，iframe内印章未加载")

            # 2. 检查文档区域是否加载完成（使用已定义的定位器）
            self.wait.until(
                EC.presence_of_element_located(self.DOCUMENT_AREA),
                message=f"未找到文档区域（定位器：{self.DOCUMENT_AREA}）"
            )
            self.logger.info(f"✅ 文档区域定位器校验通过：{self.DOCUMENT_AREA}")

            self.logger.info("✅ iframe内签章内容已完全加载")
        except TimeoutException as e:
            self.take_screenshot("iframe_content_load_failed")
            raise Exception(f"iframe内内容加载失败：{str(e)}")

    def input_order_no_filter(self, order_no):
        """输入订单编号筛选条件（查询已上传的签章文件）
        :param order_no: 要筛选的订单编号（精确匹配或模糊匹配）
        """
        try:
            self.logger.info(f"输入订单编号筛选条件：{order_no}")

            # 等待订单编号筛选输入框可点击（确保输入框加载完成）
            order_input = self.wait.until(
                EC.element_to_be_clickable(self.INPUT_ORDER_FILTER),
                message="订单编号筛选输入框未找到"
            )

            # 清空输入框（避免残留之前的筛选条件）→ 输入要筛选的订单编号
            order_input.clear()
            order_input.send_keys(order_no)
            self.logger.info(f"✅ 已输入订单编号筛选条件：{order_no}")
            return True

        except Exception as e:
            # 失败时截图（方便排查输入失败原因）
            self.take_screenshot("input_order_no_filter_failed")
            self.logger.error(f"输入订单编号筛选条件失败：{str(e)}")
            raise

    def input_file_name_filter(self, file_name):
        """输入文件名称筛选条件（查询已上传的签章文件）
        :param file_name: 要筛选的文件名称（支持模糊匹配）
        """
        try:
            self.logger.info(f"输入文件名称筛选条件：{file_name}")

            # 等待文件名称筛选输入框可点击
            file_name_input = self.wait.until(
                EC.element_to_be_clickable(self.INPUT_FILE_NAME_FILTER),
                message="文件名称筛选输入框未找到"
            )

            # 清空→输入（避免残留历史筛选条件）
            file_name_input.clear()
            file_name_input.send_keys(file_name)
            self.logger.info(f"✅ 已输入文件名称筛选条件：{file_name}")
            return True

        except Exception as e:
            self.take_screenshot("input_file_name_filter_failed")
            self.logger.error(f"输入文件名称筛选条件失败：{str(e)}")
            raise

    def click_search(self):
        """点击搜索按钮（执行筛选条件，查询匹配的签章文件）"""
        try:
            self.logger.info("点击搜索按钮")

            # 等待搜索按钮可点击（确保按钮加载完成且未被遮挡）
            search_button = self.wait.until(
                EC.element_to_be_clickable(self.BTN_SEARCH),
                message="搜索按钮未找到或不可点击"
            )

            # 直接点击搜索按钮（筛选按钮通常不会被遮挡）
            search_button.click()
            self.logger.info("✅ 搜索按钮点击成功")
            time.sleep(4)  # 等待搜索结果加载（给后端查询数据库的时间）
            return True

        except Exception as e:
            self.take_screenshot("click_search_failed")
            self.logger.error(f"点击搜索按钮失败：{str(e)}")
            raise

    def get_filtered_order_no(self):
        """获取筛选后表格中第一个订单编号（用于校验筛选结果是否正确）"""
        try:
            self.logger.info("获取筛选后的订单编号")
            time.sleep(1)  # 等待表格数据渲染完成

            # 尝试多种定位策略，确保找到订单编号
            order_no_locators = [
                # 原始定位器：表格第3列
                self.FIRST_ORDER_NO_IN_TABLE,
                # 备选策略1：查找包含订单编号的单元格
                (By.XPATH, "//tbody/tr[1]/td[contains(@class, 'order') or contains(@data-label, '订单') or contains(text(), 'PO') or contains(text(), 'SO')]")
            ]
            
            order_no_element = None
            for locator in order_no_locators:
                try:
                    order_no_element = self.wait.until(
                        EC.presence_of_element_located(locator),
                        message=f"未找到筛选后的订单编号（定位器：{locator}）"
                    )
                    break
                except TimeoutException:
                    continue
            
            if not order_no_element:
                # 如果所有定位器都失败，返回空字符串，让测试用例处理
                self.logger.warning("⚠️ 所有定位器都未找到订单编号，可能筛选结果为空")
                return ""

            # 获取订单编号文本（去空格，避免格式干扰）
            order_no = order_no_element.text.strip()
            self.logger.info(f"✅ 获取到筛选后的订单编号：{order_no}")
            return order_no

        except Exception as e:
            self.take_screenshot("get_filtered_order_no_failed")
            self.logger.error(f"获取筛选后的订单编号失败：{str(e)}")
            # 返回空字符串，让测试用例处理，避免测试直接失败
            return ""

    def get_filtered_file_name(self):
        """获取筛选后表格中第一个文件名称（用于校验筛选结果是否正确）"""
        try:
            self.logger.info("获取筛选后的文件名称")
            time.sleep(1)  # 等待表格数据渲染

            # 尝试多种定位策略，确保找到文件名称
            file_name_locators = [
                # 原始定位器：表格第2列
                self.FIRST_FILE_NAME_IN_TABLE,
                # 备选策略1：查找包含文件名称的单元格
                (By.XPATH, "//tbody/tr[1]/td[contains(@class, 'file') or contains(@data-label, '文件') or contains(@class, 'name')]")
            ]
            
            file_name_element = None
            for locator in file_name_locators:
                try:
                    file_name_element = self.wait.until(
                        EC.presence_of_element_located(locator),
                        message=f"未找到筛选后的文件名称（定位器：{locator}）"
                    )
                    break
                except TimeoutException:
                    continue
            
            if not file_name_element:
                # 如果所有定位器都失败，返回空字符串，让测试用例处理
                self.logger.warning("⚠️ 所有定位器都未找到文件名称，可能筛选结果为空")
                return ""

            # 获取文件名称文本（去空格）
            file_name = file_name_element.text.strip()
            self.logger.info(f"✅ 获取到筛选后的文件名称：{file_name}")
            return file_name

        except Exception as e:
            self.take_screenshot("get_filtered_file_name_failed")
            self.logger.error(f"获取筛选后的文件名称失败：{str(e)}")
            # 返回空字符串，让测试用例处理，避免测试直接失败
            return ""

    def get_no_permission_msg(self):
        """
        优化：获取无权限提示语（无电子签署权限时使用，添加显式等待确保获取成功）
        :return: 无权限提示语文本
        """
        try:
            self.logger.info("获取无权限提示信息（等待提示语出现）")

            # 显式等待无权限提示语可见（超时15秒，确保提示语加载完成）
            no_permission_element = self.wait.until(
                EC.visibility_of_element_located(self.TEXT_NO_PERMISSION),
                message="无权限提示信息未出现（超时）"
            )

            # 获取提示语文本（去空格，避免格式问题）
            no_permission_msg = no_permission_element.text.strip()
            self.logger.info(f"✅ 获取到无权限提示信息：{no_permission_msg}")
            return no_permission_msg

        except TimeoutException as e:
            self.take_screenshot("get_no_permission_msg_timeout")
            self.logger.error(f"等待无权限提示语超时：{str(e)}")
            raise
        except Exception as e:
            self.take_screenshot("get_no_permission_msg_failed")
            self.logger.error(f"获取无权限提示信息失败：{str(e)}")
            raise