#!/usr/bin/env python3  # 这一行告诉操作系统这个脚本要用Python 3来执行
# -*- coding: utf-8 -*-  # 这一行告诉Python这个文件使用UTF-8编码，可以显示中文

"""
销售计划详情页 - 资金回执单/档案管理页面对象
====================================
封装销售计划详情页的资金回执单和档案管理相关操作和元素定位
"""

# 导入时间模块，用于添加等待时间，让页面有时间加载
import time

# 导入Selenium相关的异常类，当元素找不到时会抛出这个异常
from selenium.common.exceptions import TimeoutException
# 导入By类，用于指定元素定位方式（比如用XPATH、ID等）
from selenium.webdriver.common.by import By
# 导入ActionChains，用于鼠标操作（比如悬浮）
from selenium.webdriver.common.action_chains import ActionChains
# 导入WebDriver类型，用于类型注解，告诉别人这个参数是什么类型
from selenium.webdriver.remote.webdriver import WebDriver
# 导入expected_conditions模块，用于等待条件（比如等元素出现、等元素可点击等）
from selenium.webdriver.support import expected_conditions as EC
# 导入WebDriverWait类，用于显式等待，就是等某个条件满足才继续执行
from selenium.webdriver.support.wait import WebDriverWait

# 导入BasePage基类，所有页面对象都继承自这个基类，里面有一些通用的方法
from .base_page import BasePage
# 导入日志工具，用于记录操作日志，方便查看和排查问题
from ..utils.logger_utils import logger


class SalesPlanDocumentsPage(BasePage):
    """销售计划详情页 - 资金回执单/档案管理页面对象"""

    # ====================== 元素定位 ======================
    # 这一部分定义了页面上各种元素的定位方式
    # 使用XPATH定位是因为它功能强大，可以定位各种复杂的元素

    # ====================== 资金回执单相关定位器 ======================
    # 上传资金回执单按钮：找到里面的span包含"上传资金回执单"文本的按钮
    UPLOAD_RECEIPT_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'上传资金回执单')]]")
    # 上传回执单浮窗：找到包含upload-receipt-popup类或者包含ant-dropdown且ant-dropdown-visible类的div
    RECEIPT_UPLOAD_POPUP = (By.XPATH, "//div[contains(@class,'upload-receipt-popup') or contains(@class,'ant-dropdown') and contains(@class,'ant-dropdown-visible')]")
    # AI 智能上传按钮：找到里面的span包含"AI 智能上传"文本的按钮
    AI_UPLOAD_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'AI 智能上传')]]")
    # 回单正常上传按钮：找到包含ant-dropdown-menu-item类且里面的span是"回单正常"的li元素
    NORMAL_UPLOAD_BUTTON = (By.XPATH, "//li[contains(@class,'ant-dropdown-menu-item') and .//span[text()='回单正常']]")
    # 添加一个更可靠的菜单容器定位器：找到role是menu且包含ant-dropdown-menu类的ul
    RECEIPT_MENU = (By.XPATH, "//ul[@role='menu' and contains(@class,'ant-dropdown-menu')]")
    # 资金回执单tab：找到role是tab且文本是"资金回执单"的div
    RECEIPT_TAB = (By.XPATH, "//div[@role='tab' and text()='资金回执单']")
    # 删除当前回单按钮：先找到文本是"删除当前回单"的span，然后找它的祖先button
    DELETE_RECEIPT_BUTTON = (By.XPATH, "//span[text()='删除当前回单']/ancestor::button")
    # 删除确认弹窗的定位器：找到包含ant-modal-confirm类的div元素
    DELETE_CONFIRM_MODAL = (By.XPATH, "//div[contains(@class, 'ant-modal-confirm')]")
    # 删除确认弹窗标题的定位器：找到包含ant-modal-confirm-title类的span元素
    DELETE_MODAL_TITLE = (By.XPATH, "//span[contains(@class, 'ant-modal-confirm-title')]")
    # 删除确认弹窗内容区域（antd confirm 弹窗的内容区）：找到包含ant-modal-confirm-content类的div
    DELETE_MODAL_CONTENT = (By.XPATH, "//div[contains(@class, 'ant-modal-confirm-content')]")
    # 再想想按钮的定位器：找到包含ant-btn-default类并且里面有"再想想"文本的按钮
    THINK_AGAIN_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='再想想']]")
    # 确认删除按钮的定位器：找到包含ant-btn-primary类并且里面有"确认删除"文本的按钮
    CONFIRM_DELETE_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确认删除']]")
    # 资金回执单列表的定位器：找到包含receipt-list类的div元素
    RECEIPT_LIST = (By.XPATH, "//div[contains(@class, 'receipt-list')]")
    # 定金状态的定位器：找到包含"定金状态"文本的div元素后面的兄弟div元素
    DEPOSIT_STATUS = (By.XPATH, "//div[contains(text(), '定金状态')]/following-sibling::div")
    # 计划状态的定位器：找到包含"计划状态"文本的div附近，有rounded-6px类的span
    PLAN_STATUS = (By.XPATH, "//span[contains(@class, 'rounded-6px')]//span")

    # ====================== 其他档案相关定位器 ======================
    # 其他档案tab的定位器：找到role是tab且文本是"其他档案"的div
    OTHER_DOCUMENTS_TAB = (By.XPATH, "//div[@role='tab' and text()='其他档案']")
    # 其他档案模块的定位器：找到包含"其他档案"文本的div元素
    OTHER_DOCUMENTS_MODULE = (By.XPATH, "//div[contains(text(), '其他档案')]")
    # 文件上传按钮的定位器：找到包含"ant-upload"类的span元素
    FILE_UPLOAD_BUTTON = (By.XPATH, "//span[contains(@class, 'ant-upload')]")
    # 文件更多图标的定位器：找到w-20px h-20px类的img
    FILE_MORE_ICON = (By.XPATH, "//img[contains(@class, 'w-20px') and contains(@class, 'h-20px')]")
    # 悬浮后出现的重命名按钮的定位器：找到ant-popover-inner-content内的重命名
    HOVER_RENAME_BUTTON = (By.XPATH, "//div[contains(@class, 'ant-popover-inner-content')]//div[contains(text(), '重命名')]")
    # 重命名弹窗的定位器：找到包含"重命名文件"文本的div元素
    RENAME_MODAL = (By.XPATH, "//div[contains(text(), '重命名文件')]")
    # 重命名输入框的定位器：找到id是form_item_name的textarea
    RENAME_INPUT = (By.XPATH, "//textarea[@id='form_item_name']")
    # 重命名确认按钮的定位器：找到包含ant-btn-primary类并且里面有"确 认"文本的按钮
    RENAME_CONFIRM_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 认']]")
    # 重命名取消按钮的定位器：找到包含ant-btn-default类并且里面有"取 消"文本的按钮
    RENAME_CANCEL_BUTTON = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='取 消']]")
    # 文件名称的定位器：找到truncate w-200px类的div
    FILE_NAME = (By.XPATH, "//div[contains(@class, 'truncate') and contains(@class, 'w-200px')]")
    # Toast提示信息的定位器：找到包含ant-message-notice-content类的div元素
    TOAST_MESSAGE = (By.XPATH, "//div[contains(@class, 'ant-message-notice-content')]")
    # ====================== 新增：上传合同及附件相关定位器 ======================
    # 上传合同及附件按钮（独立按钮，不是资金回执单）
    UPLOAD_CONTRACT_ATTACH_BUTTON = (By.XPATH, "//button[.//span[text()='上传合同及附件']]")

    # 上传合同及附件弹窗标题
    UPLOAD_CONTRACT_ATTACH_MODAL = (By.XPATH, "//div[contains(@class, 'ant-modal-title') and text()='上传合同及附件']")

    # 弹窗内：上传购销合同区域的文件输入框（必填）
    CONTRACT_FILE_INPUT = (By.XPATH, "//div[.//label[contains(text(),'上传购销合同')]]//input[@type='file']")

    # 合同编号输入框
    CONTRACT_NUMBER_INPUT = (By.ID, "form_item_number")

    # 合同名称输入框（必填）
    CONTRACT_NAME_INPUT = (By.ID, "form_item_name")

    # 合同签署时间选择器（必填）
    CONTRACT_SIGN_TIME_PICKER = (By.ID, "form_item_signTime")

    # 弹窗确定按钮
    CONTRACT_MODAL_CONFIRM_BUTTON = (By.XPATH,
                                     "//div[contains(@class, 'ant-modal-footer')]//button[.//span[text()='确 定']]")

    # 合同状态显示
    CONTRACT_STATUS_SPAN = (By.XPATH, "//div[contains(@class, 'mb-10px')]//span[contains(@class, 'text-#1063FF')]")

    # 删除合同按钮
    DELETE_CONTRACT_BUTTON = (By.XPATH, "//button[.//span[text()='删除合同']]")

    # 删除确认弹窗标题
    DELETE_CONTRACT_CONFIRM_TITLE = (By.XPATH,
                                     "//span[@class='ant-modal-confirm-title' and contains(text(), '确认删除当前合同上传记录')]")

    # 删除确认按钮
    DELETE_CONTRACT_CONFIRM_BUTTON = (By.XPATH, "//button[.//span[text()='确认删除']]")

    # 合同列表空状态提示
    CONTRACT_EMPTY_TEXT = (By.XPATH, "//div[contains(@class, 'empty-text') and contains(text(), '暂无数据')]")

    def __init__(self, driver: WebDriver):
        """
        初始化销售计划详情页 - 资金回执单/档案管理页面对象
        
        参数:
            driver: WebDriver对象，用于控制浏览器
        """
        # 调用父类BasePage的初始化方法，把driver传进去
        super().__init__(driver)
        # 保存日志工具对象，方便后面用
        self.logger = logger
        # 设置默认等待时间为10秒，就是找元素最多等10秒
        self.wait_time = 10
        # 创建WebDriverWait对象，用于显式等待，参数是driver和等待时间
        self.wait = WebDriverWait(driver, self.wait_time)

    def navigate_to_sales_plan_detail(self, plan_id):
        """
        导航到销售计划详情页
        
        参数:
            plan_id: 销售计划的编号
            
        返回:
            bool: 导航成功返回True，失败返回False
        """
        try:
            # 记录日志：开始导航，告诉用户我们要去哪里
            self.logger.info(f"📌 导航到销售计划详情页，计划ID：{plan_id}")
            # 构造销售计划详情页的URL，把计划编号拼到URL里
            url = f"https://erpdm.jinsubao.cn/sales-plan-detail/{plan_id}"
            # 让浏览器访问这个URL，就是打开这个网页
            self.driver.get(url)
            # 等待3秒，让页面完全加载，不然可能元素还没出来
            time.sleep(3)
            # 记录日志：导航成功，告诉用户网页打开了
            self.logger.info("✅ 导航到销售计划详情页成功")
            # 返回True表示成功
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志，告诉用户哪里出错了
            self.logger.error(f"❌ 导航到销售计划详情页失败：{str(e)}")
            # 截图保存，方便排查问题，看看当时页面是什么样子
            self.take_screenshot("navigate_to_sales_plan_detail_failure")
            # 返回False表示失败
            return False

    def click_delete_receipt_button(self):
        """
        点击删除当前回单按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击按钮
            self.logger.info("📌 点击删除当前回单按钮")
            # 使用父类的click_element方法点击按钮，这个方法已经处理了等待等逻辑
            self.click_element(self.DELETE_RECEIPT_BUTTON)
            # 等待2秒，让弹窗显示出来，不然弹窗还没弹出来就继续了
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击删除当前回单按钮成功")
            # 返回True表示成功
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击删除当前回单按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_delete_receipt_failure")
            # 返回False表示失败
            return False

    def is_delete_confirm_modal_displayed(self):
        """
        验证删除确认弹窗是否显示
        
        返回:
            bool: 弹窗显示返回True，未显示返回False
        """
        try:
            # 查找所有匹配的弹窗元素，可能有多个，所以用find_elements
            elements = self.driver.find_elements(*self.DELETE_CONFIRM_MODAL)
            # 遍历找到的每个元素
            for elem in elements:
                # 检查元素是否显示在页面上，有些元素可能存在但是隐藏的
                if elem.is_displayed():
                    # 记录日志：弹窗显示了
                    self.logger.info("✅ 删除确认弹窗显示")
                    # 返回True，表示找到了显示的弹窗
                    return True
            # 如果没有找到显示的元素，记录日志：弹窗未显示
            self.logger.info("❌ 删除确认弹窗未显示")
            # 返回False，表示没有找到显示的弹窗
            return False
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 检查删除确认弹窗显示失败：{str(e)}")
            # 返回False
            return False

    def get_delete_modal_content(self):
        """
        获取删除确认弹窗的内容
        
        返回:
            str: 弹窗的文本内容，如果失败返回空字符串
        """
        try:
            # 记录日志：开始获取内容
            self.logger.info("📍 获取删除确认弹窗内容")
            # 查找弹窗内容元素，用find_element找单个元素
            content_element = self.find_element(self.DELETE_MODAL_CONTENT)
            # 获取元素的文本内容，就是弹窗里写的字
            content = content_element.text
            # 记录日志：获取成功，并把内容也记下来
            self.logger.info(f"✅ 删除确认弹窗内容：{content}")
            # 返回获取到的内容
            return content
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 获取删除确认弹窗内容失败：{str(e)}")
            # 返回空字符串，表示没获取到
            return ""

    def click_think_again_button(self):
        """
        点击再想想按钮（取消删除）
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击按钮
            self.logger.info("📌 点击再想想按钮")
            # 点击再想想按钮
            self.click_element(self.THINK_AGAIN_BUTTON)
            # 等待1秒，让弹窗关闭
            time.sleep(1)
            # 记录日志：点击成功
            self.logger.info("✅ 点击再想想按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击再想想按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_think_again_failure")
            # 返回False
            return False

    def click_confirm_delete_button(self):
        """
        点击确认删除按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击按钮
            self.logger.info("📌 点击确认删除按钮")
            # 点击确认删除按钮
            self.click_element(self.CONFIRM_DELETE_BUTTON)
            # 等待3秒，让删除操作完成，删除可能需要一点时间
            time.sleep(3)
            # 记录日志：点击成功
            self.logger.info("✅ 点击确认删除按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击确认删除按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_confirm_delete_failure")
            # 返回False
            return False

    def is_receipt_record_exists(self, receipt_name):
        """
        验证指定名称的回单记录是否存在
        
        参数:
            receipt_name: 回单的名称
            
        返回:
            bool: 存在返回True，不存在返回False
        """
        try:
            # 记录日志：开始验证，告诉用户要找哪个回单
            self.logger.info(f"📍 验证回单记录是否存在：{receipt_name}")
            # 构造包含回单名称的定位器，把回单名称拼到XPATH里
            receipt_locator = (By.XPATH, f"//div[contains(text(), '{receipt_name}')]")
            # 查找所有匹配的元素
            elements = self.driver.find_elements(*receipt_locator)
            # 如果找到至少一个元素，说明记录存在
            exists = len(elements) > 0
            # 记录日志：显示结果
            self.logger.info(f"✅ 回单记录存在：{exists}")
            # 返回结果
            return exists
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 验证回单记录存在失败：{str(e)}")
            # 返回False
            return False

    def get_deposit_status(self):
        """
        获取定金状态
        
        返回:
            str: 定金状态文本，如果失败返回空字符串
        """
        try:
            # 记录日志：开始获取
            self.logger.info("📍 获取定金状态")
            # 查找定金状态元素
            status_element = self.find_element(self.DEPOSIT_STATUS)
            # 获取元素的文本内容
            status = status_element.text
            # 记录日志：显示定金状态
            self.logger.info(f"✅ 定金状态：{status}")
            # 返回定金状态
            return status
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 获取定金状态失败：{str(e)}")
            # 返回空字符串
            return ""

    def is_other_documents_module_displayed(self):
        """
        验证其他档案模块是否显示
        
        返回:
            bool: 显示返回True，未显示返回False
        """
        try:
            # 查找所有匹配的模块元素
            elements = self.driver.find_elements(*self.OTHER_DOCUMENTS_MODULE)
            # 遍历找到的元素
            for elem in elements:
                # 检查元素是否显示在页面上
                if elem.is_displayed():
                    # 记录日志：模块显示
                    self.logger.info("✅ 其他档案模块显示")
                    # 返回True
                    return True
            # 如果没有找到显示的元素，记录日志：模块未显示
            self.logger.info("❌ 其他档案模块未显示")
            # 返回False
            return False
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 检查其他档案模块显示失败：{str(e)}")
            # 返回False
            return False

    def click_file_upload_button(self):
        """
        点击文件上传按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击文件上传按钮")
            # 点击文件上传按钮
            self.click_element(self.FILE_UPLOAD_BUTTON)
            # 等待2秒，让上传对话框显示
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击文件上传按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击文件上传按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_file_upload_failure")
            # 返回False
            return False

    def upload_file(self, file_path):
        """
        上传文件（仅触发上传动作，不等待结果）

        参数:
            file_path: 要上传的文件的完整路径

        返回:
            bool: 上传动作触发成功返回True，失败返回False
        """
        try:
            self.logger.info(f"📌 上传文件：{file_path}")
            upload_input = (By.XPATH, "//span[contains(@class, 'ant-upload')]//input[@type='file']")
            element = self.find_element(upload_input)
            element.send_keys(file_path)
            # 只等待极短时间确保上传请求已发送，不等待 Toast
            time.sleep(0.5)
            self.logger.info("✅ 文件上传动作已触发")
            return True
        except Exception as e:
            self.logger.error(f"❌ 文件上传失败：{str(e)}")
            self.take_screenshot("upload_file_failure")
            return False

    def get_toast_message(self, timeout=10):
        """
        获取Toast提示信息（使用显式等待）

        参数:
            timeout: 最大等待时间（秒），默认10秒

        返回:
            str: Toast提示文本，如果超时则返回空字符串
        """
        try:
            self.logger.info(f"📍 获取Toast提示信息（等待{timeout}秒）")
            # 等待 Toast 元素出现且可见
            toast_element = WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(self.TOAST_MESSAGE)
            )
            message = toast_element.text
            self.logger.info(f"✅ Toast提示信息：{message}")
            return message
        except TimeoutException:
            self.logger.info(f"❌ 等待{timeout}秒后仍未找到可见的Toast提示")
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取Toast提示信息失败：{str(e)}")
            return ""


    def click_rename_button(self, file_name):
        """
        点击指定文件的重命名按钮
        
        参数:
            file_name: 要重命名的文件的名称
            
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击，告诉用户要重命名哪个文件
            self.logger.info(f"📌 点击文件重命名按钮：{file_name}")
            # 构造包含文件名的重命名按钮定位器：找到包含文件名的div后面的第一个重命名按钮
            rename_button_locator = (By.XPATH, f"//div[contains(text(), '{file_name}')]/following::button[contains(text(), '重命名')][1]")
            # 点击重命名按钮
            self.click_element(rename_button_locator)
            # 等待2秒，让重命名弹窗显示
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击文件重命名按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击文件重命名按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_rename_failure")
            # 返回False
            return False

    def is_rename_modal_displayed(self):
        """
        验证重命名弹窗是否显示
        
        返回:
            bool: 显示返回True，未显示返回False
        """
        try:
            # 查找所有匹配的弹窗元素
            elements = self.driver.find_elements(*self.RENAME_MODAL)
            # 遍历找到的元素
            for elem in elements:
                # 检查元素是否显示在页面上
                if elem.is_displayed():
                    # 记录日志：弹窗显示
                    self.logger.info("✅ 重命名弹窗显示")
                    # 返回True
                    return True
            # 如果没有找到显示的元素，记录日志：弹窗未显示
            self.logger.info("❌ 重命名弹窗未显示")
            # 返回False
            return False
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 检查重命名弹窗显示失败：{str(e)}")
            # 返回False
            return False

    def enter_new_file_name(self, new_name):
        """
        在重命名输入框中输入新文件名
        
        参数:
            new_name: 新的文件名
            
        返回:
            bool: 输入成功返回True，失败返回False
        """
        try:
            # 记录日志：开始输入，告诉用户要改成什么名字
            self.logger.info(f"📌 输入新文件名：{new_name}")
            # 查找重命名输入框
            input_element = self.find_element(self.RENAME_INPUT)
            # 清空输入框中原有的内容，不然旧名字还在里面
            input_element.clear()
            # 在输入框中输入新文件名
            input_element.send_keys(new_name)
            # 记录日志：输入成功
            self.logger.info("✅ 输入新文件名成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 输入新文件名失败：{str(e)}")
            # 截图保存
            self.take_screenshot("enter_new_file_name_failure")
            # 返回False
            return False

    def click_rename_confirm_button(self):
        """
        点击重命名确认按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击重命名确认按钮")
            # 点击重命名确认按钮
            self.click_element(self.RENAME_CONFIRM_BUTTON)
            # 等待2秒，让重命名操作完成
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击重命名确认按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击重命名确认按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_rename_confirm_failure")
            # 返回False
            return False

    def click_rename_cancel_button(self):
        """
        点击重命名取消按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击重命名取消按钮")
            # 点击重命名取消按钮
            self.click_element(self.RENAME_CANCEL_BUTTON)
            # 等待1秒，让弹窗关闭
            time.sleep(1)
            # 记录日志：点击成功
            self.logger.info("✅ 点击重命名取消按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击重命名取消按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_rename_cancel_failure")
            # 返回False
            return False

    def is_upload_receipt_button_displayed(self):
        """检查上传资金回执单按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.UPLOAD_RECEIPT_BUTTON)
            # 遍历找到的每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    # 记录日志：按钮显示了
                    self.logger.info("✅ 上传资金回执单按钮显示")
                    # 返回True
                    return True
            # 如果没有找到可见的按钮，记录日志
            self.logger.info("❌ 上传资金回执单按钮不显示")
            # 返回False
            return False
        except Exception as e:
            # 如果出现异常，记录调试日志
            self.logger.debug(f"检查上传资金回执单按钮失败: {str(e)}")
            # 返回False
            return False

    def click_upload_receipt_button(self):
        """点击上传资金回执单按钮 - 优化版，支持ant-dropdown下拉菜单"""
        try:
            # 先检查按钮是否显示，如果不显示就不用继续了
            if self.is_upload_receipt_button_displayed():
                try:
                    # 等待按钮可点击，就是等按钮准备好了再点
                    upload_button = self.wait.until(EC.element_to_be_clickable(self.UPLOAD_RECEIPT_BUTTON))
                    # 点击按钮
                    upload_button.click()
                    # 记录日志：点击成功
                    self.logger.info("✅ 点击上传资金回执单按钮成功")
                except Exception:
                    # 如果普通点击失败了，尝试用JavaScript点击
                    self.logger.warning("⚠️ 普通点击失败，尝试JavaScript点击")
                    # 先找到按钮元素
                    upload_button = self.driver.find_element(*self.UPLOAD_RECEIPT_BUTTON)
                    # 用JavaScript点击，有些特殊按钮需要这样
                    self.driver.execute_script("arguments[0].click();", upload_button)
                    # 记录日志：JavaScript点击成功
                    self.logger.info("✅ JavaScript点击上传资金回执单按钮成功")
                # 等待3秒，让ant-dropdown下拉菜单有时间显示出来
                time.sleep(3)
                # 返回True
                return True
            # 如果按钮没显示，返回False
            return False
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击上传资金回执单按钮失败：{str(e)}")
            # 返回False
            return False

    def is_receipt_upload_popup_displayed(self, timeout=5):
        """检查上传回执单下拉菜单是否显示"""
        try:
            # 等待菜单元素可见
            self.wait.until(EC.visibility_of_element_located(self.RECEIPT_MENU))
            # 记录日志：菜单显示了
            self.logger.info("✅ 上传回执单下拉菜单已显示")
            # 返回True
            return True
        except TimeoutException:
            # 如果超时了，说明菜单没显示
            self.logger.info("❌ 上传回执单下拉菜单未显示")
            # 返回False
            return False

    def click_normal_upload_button(self):
        """点击"回单正常"菜单项"""
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击回单正常上传按钮")
            # 等待菜单项可点击
            normal_item = self.wait.until(
                EC.element_to_be_clickable(self.NORMAL_UPLOAD_BUTTON)
            )
            # 点击菜单项
            normal_item.click()
            # 等待2秒，让文件选择框或后续动作显示出来
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击回单正常上传按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击回单正常上传按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_normal_upload_failure")
            # 返回False
            return False
    
    @staticmethod
    def _get_test_file_path(file_name):
        """
        获取测试文件的绝对路径
        
        参数:
            file_name: 文件名
            
        返回:
            str: 文件绝对路径
        """
        # 导入os模块，用于处理文件路径
        import os
        # 获取当前脚本的绝对路径，就是这个文件在哪里
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # 测试文件存放目录：当前脚本目录→上一级→test_files文件夹
        test_files_dir = os.path.join(base_dir, "..", "test_files")
        # 拼接文件完整路径，把目录和文件名拼起来
        file_path = os.path.join(test_files_dir, file_name)
        # 检查文件是否存在，如果不存在就报错
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试文件不存在：{file_path}")
        # 返回文件绝对路径
        return os.path.abspath(file_path)

    def upload_receipt_file(self, file_path):
        """
        上传资金回执单文件
        
        参数:
            file_path: 要上传的文件的完整路径
            
        返回:
            bool: 上传成功返回True,失败返回False
        """
        # 导入os模块，用于处理文件路径
        import os
        try:
            # 记录日志：开始上传
            self.logger.info(f"📌 开始上传资金回执单文件：{file_path}")
            
            # 确保使用绝对路径，如果不是绝对路径就转换成绝对路径
            if not os.path.isabs(file_path):
                file_path = self._get_test_file_path(file_path)
            
            # 构造文件上传输入框的定位器
            upload_input = (By.XPATH, "//input[@type='file']")
            
            # 等待文件上传输入框出现
            file_input = self.wait.until(
                EC.presence_of_element_located(upload_input),
                message="未找到文件上传输入框"
            )
            # 记录日志：找到输入框了
            self.logger.info("✅ 上传输入框已找到")
            
            # 发送文件路径，就是把文件路径填到输入框里，触发上传
            file_input.send_keys(file_path)
            # 记录日志：文件上传成功
            self.logger.info(f"✅ 文件上传成功：{file_path}")
            
            # 等待并点击确定按钮
            time.sleep(1)
            # 准备多个确定按钮的定位策略，防止一个找不到
            confirm_btn_locators = [
                (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]"),
                (By.XPATH, "//button[.//span[text()='确 定']]"),
                (By.XPATH, "//button[contains(text(), '确 定')]")
            ]
            
            # 初始化确定按钮变量
            confirm_btn = None
            # 遍历每个定位策略
            for i, locator in enumerate(confirm_btn_locators):
                try:
                    # 记录日志：尝试第i+1种方法
                    self.logger.info(f"尝试定位确定按钮（方法{i+1}）：{locator[1]}")
                    # 等待按钮可点击
                    confirm_btn = self.wait.until(
                        EC.element_to_be_clickable(locator),
                        message=f"未找到确定按钮（方法{i+1}）"
                    )
                    # 记录日志：找到按钮了
                    self.logger.info(f"✅ 找到确定按钮（方法{i+1}）")
                    # 打印按钮信息，确保找到正确的按钮
                    self.logger.info(f"确定按钮信息：文本='{confirm_btn.text}', class='{confirm_btn.get_attribute('class')}'")
                    # 找到就跳出循环
                    break
                except Exception as e:
                    # 如果这个方法失败了，记录警告，继续试下一个
                    self.logger.warning(f"定位确定按钮失败（方法{i+1}）：{str(e)}")
                    continue
            
            # 如果找到了确定按钮
            if confirm_btn:
                # 确保按钮在可视区域内，不然可能点不到
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
                # 等0.5秒
                time.sleep(0.5)
                # 点击确定按钮
                confirm_btn.click()
                # 记录日志：点击成功
                self.logger.info("✅ 点击确定按钮")
            else:
                # 如果没找到确定按钮，记录警告，但继续执行
                self.logger.warning("⚠️  未找到确定按钮，继续执行后续操作")
            
            # 等待资金回执单信息核对弹窗出现
            time.sleep(2)
            
            # 点击资金回执单信息核对弹窗的确认按钮
            try:
                # 准备多个确认按钮的定位策略
                receipt_confirm_locators = [
                    (By.XPATH, "//button[contains(@class, 'css-1s5lla0') and contains(@class, 'ant-btn-primary') and .//span[text()='确 认']]"),
                    (By.XPATH, "//button[.//span[text()='确 认']]"),
                    (By.XPATH, "//button[contains(text(), '确 认')]")
                ]
                
                # 初始化确认按钮变量
                receipt_confirm_btn = None
                # 遍历每个定位策略
                for i, locator in enumerate(receipt_confirm_locators):
                    try:
                        # 记录日志：尝试第i+1种方法
                        self.logger.info(f"尝试定位资金回执单信息核对弹窗确认按钮（方法{i+1}）：{locator[1]}")
                        # 等待按钮可点击
                        receipt_confirm_btn = self.wait.until(
                            EC.element_to_be_clickable(locator),
                            message=f"未找到资金回执单信息核对弹窗确认按钮（方法{i+1}）"
                        )
                        # 记录日志：找到按钮了
                        self.logger.info(f"✅ 找到资金回执单信息核对弹窗确认按钮（方法{i+1}）")
                        # 找到就跳出循环
                        break
                    except Exception as e:
                        # 如果这个方法失败了，记录警告，继续试下一个
                        self.logger.warning(f"定位资金回执单信息核对弹窗确认按钮失败（方法{i+1}）：{str(e)}")
                        continue
                
                # 如果找到了确认按钮
                if receipt_confirm_btn:
                    # 确保按钮在可视区域内
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", receipt_confirm_btn)
                    # 等0.5秒
                    time.sleep(0.5)
                    # 点击确认按钮
                    receipt_confirm_btn.click()
                    # 记录日志：点击成功
                    self.logger.info("✅ 点击资金回执单信息核对弹窗确认按钮")
                else:
                    # 如果没找到，记录警告，但继续执行
                    self.logger.warning("⚠️  未找到资金回执单信息核对弹窗确认按钮，继续执行后续操作")
            except Exception as e:
                # 如果点击失败了，记录警告
                self.logger.warning(f"⚠️  点击资金回执单信息核对弹窗确认按钮失败：{str(e)}")
            
            # 等待上传完成
            time.sleep(3)
            
            # 记录日志：整个上传流程成功
            self.logger.info("✅ 资金回执单上传成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 上传资金回执单失败：{str(e)}")
            # 截图保存
            self.take_screenshot("upload_receipt_failure")
            # 返回False
            return False

    def click_receipt_tab(self):
        """点击资金回执单tab"""
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击资金回执单tab")
            # 点击资金回执单tab
            self.click_element(self.RECEIPT_TAB)
            # 等待2秒，让tab切换完成
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击资金回执单tab成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击资金回执单tab失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_receipt_tab_failure")
            # 返回False
            return False

    def click_other_documents_tab(self):
        """点击其他档案tab"""
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击其他档案tab")
            # 点击其他档案tab
            self.click_element(self.OTHER_DOCUMENTS_TAB)
            # 等待2秒，让tab切换完成
            time.sleep(2)
            # 记录日志：点击成功
            self.logger.info("✅ 点击其他档案tab成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击其他档案tab失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_other_documents_tab_failure")
            # 返回False
            return False

    def is_empty_data_displayed(self):
        """检查是否显示暂无数据提示"""
        try:
            # 查找暂无数据提示元素
            empty_data_locator = (By.XPATH, "//div[contains(@class, 'empty-text') and contains(text(), '暂无数据')]")
            # 查找所有匹配的元素
            elements = self.driver.find_elements(*empty_data_locator)
            # 遍历找到的元素
            for elem in elements:
                # 只处理可见的元素
                if elem.is_displayed():
                    # 记录日志：显示了
                    self.logger.info("✅ 显示暂无数据提示")
                    # 返回True
                    return True
            # 如果没找到可见的，记录日志
            self.logger.info("❌ 未显示暂无数据提示")
            # 返回False
            return False
        except Exception as e:
            # 如果出现异常，记录调试日志
            self.logger.debug(f"检查暂无数据提示失败: {str(e)}")
            # 返回False
            return False

    def get_plan_status(self):
        """获取计划状态（查找所有匹配的元素，只返回第一个可见的）"""
        try:
            # 直接查找所有计划状态元素，不使用等待
            plan_status_elements = self.driver.find_elements(*self.PLAN_STATUS)
            # 遍历找到的元素
            for elem in plan_status_elements:
                # 只处理可见的元素
                if elem.is_displayed():
                    # 获取计划状态文本
                    plan_status = elem.text
                    # 记录日志：显示计划状态
                    self.logger.info(f"✅ 计划状态：{plan_status}")
                    # 返回计划状态
                    return plan_status
            # 如果没有找到可见的计划状态，记录日志
            self.logger.info("❌ 未找到可见的计划状态")
            # 返回空字符串
            return ""
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 获取计划状态失败：{str(e)}")
            # 截图保存
            self.take_screenshot("get_plan_status_failure")
            # 返回空字符串
            return ""

    def hover_file_more_icon(self):
        """
        鼠标悬浮到文件的更多图标上
        
        返回:
            bool: 悬浮成功返回True，失败返回False
        """
        try:
            # 记录日志：开始悬浮
            self.logger.info("🖱️ 鼠标悬浮到文件更多图标上")
            # 查找更多图标元素
            more_icon = self.find_element(self.FILE_MORE_ICON)
            # 创建ActionChains对象
            actions = ActionChains(self.driver)
            # 移动鼠标到更多图标上
            actions.move_to_element(more_icon).perform()
            # 等待1秒，让悬浮菜单显示
            time.sleep(1)
            # 记录日志：悬浮成功
            self.logger.info("✅ 鼠标悬浮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 鼠标悬浮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("hover_file_more_icon_failure")
            # 返回False
            return False

    def click_hover_rename_button(self):
        """
        点击悬浮后出现的重命名按钮
        
        返回:
            bool: 点击成功返回True，失败返回False
        """
        try:
            # 记录日志：开始点击
            self.logger.info("📌 点击悬浮重命名按钮")
            # 点击悬浮重命名按钮
            self.click_element(self.HOVER_RENAME_BUTTON)
            # 等待1秒，让弹窗显示
            time.sleep(1)
            # 记录日志：点击成功
            self.logger.info("✅ 点击悬浮重命名按钮成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 点击悬浮重命名按钮失败：{str(e)}")
            # 截图保存
            self.take_screenshot("click_hover_rename_failure")
            # 返回False
            return False

    def get_file_name(self):
        """
        获取文件名称
        
        返回:
            str: 文件名称，如果失败返回空字符串
        """
        try:
            # 记录日志：开始获取
            self.logger.info("📍 获取文件名称")
            # 查找文件名称元素
            file_name_element = self.find_element(self.FILE_NAME)
            # 获取文件名称文本，去除首尾空白
            file_name = file_name_element.text.strip()
            # 打印一下原始文本和处理后的文本，方便调试
            self.logger.info(f"📝 原始文本：{repr(file_name_element.text)}")
            self.logger.info(f"📝 处理后文本：{repr(file_name)}")
            # 记录日志：显示文件名称
            self.logger.info(f"✅ 文件名称：{file_name}")
            # 返回文件名称
            return file_name
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 获取文件名称失败：{str(e)}")
            # 截图保存
            self.take_screenshot("get_file_name_failure")
            # 返回空字符串
            return ""

    def input_rename_text(self, new_name):
        """
        在重命名输入框中输入新文件名
        
        参数:
            new_name: 新的文件名
            
        返回:
            bool: 输入成功返回True，失败返回False
        """
        try:
            # 记录日志：开始输入
            self.logger.info(f"📝 输入新文件名：{new_name}")
            # 查找重命名输入框
            rename_input = self.find_element(self.RENAME_INPUT)
            # 先清空输入框
            rename_input.clear()
            # 输入新文件名
            rename_input.send_keys(new_name)
            # 记录日志：输入成功
            self.logger.info("✅ 输入新文件名成功")
            # 返回True
            return True
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 输入新文件名失败：{str(e)}")
            # 截图保存
            self.take_screenshot("input_rename_text_failure")
            # 返回False
            return False

    def click_upload_contract_attach_button(self):
        """点击【上传合同及附件】按钮"""
        try:
            self.logger.info("📌 点击上传合同及附件按钮")
            self.click_element(self.UPLOAD_CONTRACT_ATTACH_BUTTON)
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击上传合同及附件按钮失败：{str(e)}")
            return False

    def is_upload_contract_attach_modal_displayed(self):
        """检查上传合同及附件弹窗是否显示"""
        try:
            self.find_element(self.UPLOAD_CONTRACT_ATTACH_MODAL)
            self.logger.info("✅ 上传合同及附件弹窗显示")
            return True
        except Exception:
            self.logger.info("❌ 上传合同及附件弹窗不显示")
            return False

    def upload_contract_file(self, file_path):
        """在合同弹窗中上传购销合同文件（必填）"""
        try:
            self.logger.info(f"📂 上传购销合同文件：{file_path}")
            file_input = self.find_element(self.CONTRACT_FILE_INPUT)
            file_input.send_keys(file_path)
            # 等待识别完成，toast提示会出现
            time.sleep(3)
            # 可选：等待toast消失
            self.logger.info("✅ 购销合同文件上传成功")
            return True
        except Exception as e:
            self.logger.error(f"❌ 上传购销合同文件失败：{str(e)}")
            return False

    def input_contract_number(self, contract_number):
        """输入合同编号"""
        try:
            self.logger.info(f"📝 输入合同编号：{contract_number}")
            input_elem = self.find_element(self.CONTRACT_NUMBER_INPUT)
            input_elem.clear()
            input_elem.send_keys(contract_number)
            return True
        except Exception as e:
            self.logger.error(f"❌ 输入合同编号失败：{str(e)}")
            return False

    def input_contract_name(self, contract_name):
        """输入合同名称（必填）"""
        try:
            self.logger.info(f"📝 输入合同名称：{contract_name}")
            input_elem = self.find_element(self.CONTRACT_NAME_INPUT)
            input_elem.clear()
            input_elem.send_keys(contract_name)
            return True
        except Exception as e:
            self.logger.error(f"❌ 输入合同名称失败：{str(e)}")
            return False

    def input_contract_sign_time(self, date_str=None):
        """选择合同签署时间（必填），默认当天"""
        try:
            if date_str is None:
                date_str = time.strftime("%Y-%m-%d")
            self.logger.info(f"📅 选择合同签署时间：{date_str}")
            picker = self.find_element(self.CONTRACT_SIGN_TIME_PICKER)
            # 方法：直接通过JS设置值（避免复杂的日期选择器交互）
            self.driver.execute_script(f"arguments[0].value = '{date_str}';", picker)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", picker)
            time.sleep(0.5)
            return True
        except Exception as e:
            self.logger.error(f"❌ 选择合同签署时间失败：{str(e)}")
            return False

    def click_contract_modal_confirm_button(self):
        """点击合同弹窗确定按钮"""
        try:
            self.logger.info("📌 点击合同弹窗确定按钮")
            self.click_element(self.CONTRACT_MODAL_CONFIRM_BUTTON)
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击合同弹窗确定按钮失败：{str(e)}")
            return False

    def get_contract_status(self):
        """获取合同状态文本（从页面顶部合同卡片中获取）"""
        try:
            # 等待合同状态卡片出现
            status_card = (By.XPATH, "//div[contains(@class, 'p-[16px_20px]')]")
            self.wait.until(EC.visibility_of_element_located(status_card))
            # 获取状态值
            status_elem = self.find_element(
                (By.XPATH, "//div[contains(@class, 'p-[16px_20px]')]//span[contains(@class, 'text-#1063FF')]"))
            status = status_elem.text.strip()
            self.logger.info(f"✅ 合同状态：{status}")
            return status
        except Exception as e:
            self.logger.error(f"❌ 获取合同状态失败：{str(e)}")
            return ""

    def click_delete_contract_button(self):
        """点击删除合同按钮"""
        try:
            self.logger.info("📌 点击删除合同按钮")
            self.click_element(self.DELETE_CONTRACT_BUTTON)
            time.sleep(1)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击删除合同按钮失败：{str(e)}")
            return False

    def is_delete_contract_confirm_modal_displayed(self):
        """检查删除合同确认弹窗是否显示"""
        try:
            self.find_element(self.DELETE_CONTRACT_CONFIRM_TITLE)
            self.logger.info("✅ 删除合同确认弹窗显示")
            return True
        except Exception:
            self.logger.info("❌ 删除合同确认弹窗不显示")
            return False

    def click_delete_contract_confirm_button(self):
        """点击删除合同确认按钮"""
        try:
            self.logger.info("📌 点击删除合同确认按钮")
            self.click_element(self.DELETE_CONTRACT_CONFIRM_BUTTON)
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 点击删除合同确认按钮失败：{str(e)}")
            return False

    def is_contract_empty_displayed(self):
        """检查合同列表是否为空（显示暂无数据）"""
        try:
            self.find_element(self.CONTRACT_EMPTY_TEXT)
            self.logger.info("✅ 合同列表为空")
            return True
        except Exception:
            self.logger.info("❌ 合同列表不为空")
            return False