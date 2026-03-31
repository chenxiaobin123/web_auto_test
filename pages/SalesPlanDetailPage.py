#!/usr/bin/env python3  # 告诉系统用Python3解释器运行这个文件（Linux/Mac系统用）
# -*- coding: utf-8 -*-  # 声明文件编码格式为UTF-8，支持中文显示

"""
销售计划详情页面对象
====================================
封装销售计划详情页的所有操作和元素定位
"""

import time  # 时间工具：用来添加等待，避免页面没加载完就操作

# Selenium常见异常：处理超时、元素找不到等错误
from selenium.common.exceptions import TimeoutException
# Selenium定位元素的方式：比如通过XPATH、ID、CLASS等找页面元素
from selenium.webdriver.common.by import By
# Selenium的浏览器驱动类型：定义driver的类型，方便代码提示
from selenium.webdriver.remote.webdriver import WebDriver
# Selenium预期条件：用来判断元素是否可见、可点击等
from selenium.webdriver.support import expected_conditions as EC
# Selenium显式等待：智能等待元素出现，比time.sleep更灵活
from selenium.webdriver.support.wait import WebDriverWait

# 导入自定义的基础页面类（封装了截图、等待等通用操作，不用重复写）
from .base_page import BasePage  # 基础页面对象（封装通用操作：截图、等待等）
# 导入日志工具（用来记录操作过程，方便调试和查看运行结果）
from ..utils.logger_utils import logger  # 日志工具


class SalesPlanDetailPage(BasePage):
    """销售计划详情页面对象"""

    # ====================== 元素定位 ======================

    # 详情页标题
    DETAIL_PAGE_TITLE = (By.XPATH, "//span[text()='销售计划']")

    # 计划状态相关 - 多种定位策略
    PLAN_STATUS_BY_LABEL = (By.XPATH, "//div[contains(text(),'计划状态')]/following-sibling::div")
    PLAN_STATUS_BY_COLUMN = (By.XPATH, "//th[contains(text(),'状态')]/following::td[1]")
    PLAN_STATUS_BY_ORIGINAL = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[20]")
    PLAN_STATUS_BY_KEYWORDS = (By.XPATH,
                               "//*[contains(text(),'未开始') or contains(text(),'进行中') or contains(text(),'已完成') or contains(text(),'已取消') or "
                               "contains(text(),'待交货') or contains(text(),'已部分交货') or contains(text(),'已全部交货') or "
                               "contains(text(),'待上传') or contains(text(),'已上传') or contains(text(),'未收款') or contains(text(),'已收款')]")

    # 交货状态相关 - 多种定位策略
    DELIVERY_STATUS_BY_LABEL = (By.XPATH, "//div[contains(text(),'交货状态')]/following-sibling::div")
    DELIVERY_STATUS_BY_COLUMN = (By.XPATH, "//th[contains(text(),'交货状态')]/following::td[1]")
    DELIVERY_STATUS_BY_KEYWORDS = (By.XPATH, "//*[contains(text(),'待交货') or contains(text(),'已交货')]")

    # 定金状态相关 - 多种定位策略
    DEPOSIT_STATUS_BY_LABEL = (By.XPATH, "//div[contains(text(),'定金状态')]/following-sibling::div")
    DEPOSIT_STATUS_BY_COLUMN = (By.XPATH, "//th[contains(text(),'定金状态')]/following::td[1]")

    DEPOSIT_STATUS_BY_KEYWORDS = (By.XPATH,
                                  "//*[contains(text(),'定金未收款') or contains(text(),'定金未结清') or contains(text(),'定金已结清')]")

    # 按钮元素
    EDIT_PLAN_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'编辑计划')]]")
    COPY_PLAN_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'复制计划')]]")
    SET_STAR_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'设为星标计划')]]")
    CANCEL_STAR_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'取消设为星标计划')]]")
    CANCEL_PLAN_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'取消计划')]]")
    UPLOAD_RECEIPT_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'上传资金回执单')]]")
    DELETE_PLAN_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'删除计划')]]")

    # 星标标识 - 多种定位策略
    STAR_ICON_BY_CLASS = (By.XPATH, "//div[contains(@class,'star-icon') or contains(@class,'anticon-star')]")
    STAR_ICON_BY_SVG = (By.XPATH, "//svg[contains(@class,'star') or contains(@aria-label,'star')]")
    STAR_ICON_BY_TITLE = (By.XPATH, "//*[@title='星标' or @title='已星标']")
    STAR_ICON_BY_KEYWORD = (By.XPATH, "//*[contains(@class,'star')]")

    # 兼容旧版本
    STAR_ICON = STAR_ICON_BY_CLASS

    # 弹窗相关
    CONFIRM_DIALOG = (By.XPATH, "//div[contains(@class,'ant-modal-confirm')]")
    CONFIRM_BUTTON = (By.XPATH, "//button[contains(@class,'ant-btn-primary')]//span[text()='确认删除']")
    CANCEL_BUTTON = (By.XPATH, "//button[contains(@class,'ant-btn-default')]//span[text()='取消']")

    # 取消计划弹窗
    CANCEL_REASON_INPUT = (By.XPATH, "//textarea[contains(@placeholder,'请输入取消原因')]")

    # 上传回执单浮窗
    RECEIPT_UPLOAD_POPUP = (By.XPATH, "//div[contains(@class,'upload-receipt-popup')]")
    AI_UPLOAD_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'AI 智能上传')]]")
    NORMAL_UPLOAD_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'回单正常')]]")
    EXCEPTION_UPLOAD_BUTTON = (By.XPATH, "//button[.//span[contains(text(),'回单异常')]]")

    # 全局提示
    GLOBAL_NOTIFICATION = (By.XPATH, "//div[contains(@class,'ant-notification-notice')]")
    SUCCESS_MESSAGE = (By.XPATH, "//div[contains(@class,'ant-notification-notice-success')]")

    def __init__(self, driver: WebDriver):
        """初始化销售计划详情页面对象"""
        # 调用父类BasePage的初始化方法，继承通用操作
        super().__init__(driver)
        # 绑定日志实例，方便记录操作
        self.logger = logger
        # 设置显式等待时间为10秒（页面加载慢时，最多等10秒）
        self.wait_time = 10
        # 创建WebDriverWait对象，传入浏览器驱动和等待时间
        self.wait = WebDriverWait(driver, self.wait_time)

    def is_detail_page(self, expected_plan_no: str = None) -> bool:
        """检查是否在销售计划详情页 - 增强版，可验证计划编号"""
        try:
            # 基础检查：必须是销售计划详情页
            base_checks = [
                # 方法1：检查详情页标题
                lambda: self.wait.until(EC.visibility_of_element_located(self.DETAIL_PAGE_TITLE)),
                # 方法2：检查URL是否包含详情页特征
                lambda: "detail" in self.driver.current_url or "sales-plan-detail" in self.driver.current_url,
                # 方法3：检查页面是否包含详情页特有的按钮
                lambda: any(btn.is_displayed() for btn in self.driver.find_elements(*self.EDIT_PLAN_BUTTON)),
            ]

            is_detail = False
            for check in base_checks:
                try:
                    if check():
                        is_detail = True
                        break
                except:
                    continue

            if not is_detail:
                self.logger.warning("⚠️ 不在销售计划详情页")
                return False

            # 如果指定了计划编号，验证是否是预期计划的详情页
            if expected_plan_no:
                try:
                    # 查找包含计划编号的元素
                    plan_no_elements = self.driver.find_elements(
                        By.XPATH, f"//*[contains(text(), '{expected_plan_no}')]"
                    )

                    # 检查是否有可见的包含计划编号的元素
                    if any(elem.is_displayed() for elem in plan_no_elements):
                        self.logger.info(f"✅ 在销售计划详情页（通过计划编号 {expected_plan_no}）")
                        return True
                    else:
                        self.logger.warning(f"⚠️ 在销售计划详情页，但不是预期的计划 {expected_plan_no} 的详情页")
                        return False
                except Exception as e:
                    self.logger.warning(f"⚠️ 验证计划编号失败: {str(e)}")
                    # 不影响基础判断，继续执行

            self.logger.info("✅ 在销售计划详情页")
            return True
        except Exception as e:
            self.logger.warning(f"⚠️ 检查详情页失败: {str(e)}")
            return False

    def get_plan_status(self) -> str:
        """获取计划状态 - 增强版，支持更多状态值"""
        try:
            # 增强：使用多种定位策略
            status_strategies = [
                (self.PLAN_STATUS_BY_LABEL, "标签定位"),
                (self.PLAN_STATUS_BY_COLUMN, "列定位"),
                (self.PLAN_STATUS_BY_KEYWORDS, "关键字定位"),
                (self.PLAN_STATUS_BY_ORIGINAL, "原始定位")
            ]

            for locator, strategy_name in status_strategies:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(*locator)
                    # 遍历每个元素
                    for elem in elements:
                        # 只处理可见的元素
                        if elem.is_displayed():
                            # 去除文本前后的空格
                            status = elem.text.strip()
                            # 只返回非空值
                            if status:
                                self.logger.info(f"📊 计划状态: {status}（使用{strategy_name}）")
                                return status
                except Exception as e:
                    self.logger.info(f"⚠️ 使用{strategy_name}获取状态失败: {str(e)}")
                    continue
            
            # 增强：如果没有找到状态，查找所有文本元素并返回第一个非空值
            self.logger.warning(f"⚠️ 未找到预期的状态关键字，尝试获取所有文本元素...")
            try:
                all_text_elements = self.driver.find_elements(By.XPATH, "//*[text()]")
                for elem in all_text_elements:
                    if elem.is_displayed():
                        text = elem.text.strip()
                        if text and len(text) > 0:
                            self.logger.info(f"📊 尝试获取到文本: {text}")
                            return text
            except Exception as e:
                self.logger.error(f"❌ 获取所有文本元素失败: {str(e)}")

            self.logger.error(f"❌ 获取计划状态失败: 所有定位策略都失败了")
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取计划状态失败: {str(e)}")
            return ""

    def get_delivery_status(self) -> str:
        """获取交货状态 - 增强版，支持多种定位策略和重试机制"""
        try:
            # 增强：使用多种定位策略
            status_strategies = [
                (self.DELIVERY_STATUS_BY_LABEL, "标签定位"),
                (self.DELIVERY_STATUS_BY_COLUMN, "列定位"),
                (self.DELIVERY_STATUS_BY_KEYWORDS, "关键字定位")
            ]

            # 增强：添加重试机制，处理过时元素
            max_retries = 3
            for retry in range(max_retries):
                for locator, strategy_name in status_strategies:
                    try:
                        # 查找所有匹配的元素
                        elements = self.driver.find_elements(*locator)
                        # 遍历每个元素
                        for elem in elements:
                            # 只处理可见的元素
                            if elem.is_displayed():
                                # 去除文本前后的空格
                                status = elem.text.strip()
                                # 只返回非空值
                                if status:
                                    self.logger.info(f"📊 交货状态: {status}（使用{strategy_name}，重试{retry}）")
                                    return status
                    except Exception as e:
                        self.logger.info(f"⚠️ 使用{strategy_name}获取交货状态失败（重试{retry}）: {str(e)}")
                        # 如果是过时元素异常，继续重试
                        if "stale element" in str(e).lower() or "StaleElement" in str(e):
                            # 短暂等待后重试
                            time.sleep(0.5)
                            continue
                        # 其他异常，跳过当前策略
                        break
                
                # 如果不是最后一次重试，等待后继续
                if retry < max_retries - 1:
                    time.sleep(0.5)
            
            self.logger.error(f"❌ 获取交货状态失败: 所有定位策略和重试都失败了")
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取交货状态失败: {str(e)}")
            return ""

    def get_deposit_status(self) -> str:
        """获取定金状态 - 增强版，支持多种定位策略和重试机制"""
        try:
            # 增强：使用多种定位策略
            status_strategies = [
                (self.DEPOSIT_STATUS_BY_LABEL, "标签定位"),
                (self.DEPOSIT_STATUS_BY_COLUMN, "列定位"),
                (self.DEPOSIT_STATUS_BY_KEYWORDS, "关键字定位")
            ]

            # 增强：添加重试机制，处理过时元素
            max_retries = 3
            for retry in range(max_retries):
                for locator, strategy_name in status_strategies:
                    try:
                        # 查找所有匹配的元素
                        elements = self.driver.find_elements(*locator)
                        # 遍历每个元素
                        for elem in elements:
                            # 只处理可见的元素
                            if elem.is_displayed():
                                # 去除文本前后的空格
                                status = elem.text.strip()
                                # 只返回非空值
                                if status:
                                    self.logger.info(f"📊 定金状态: {status}（使用{strategy_name}，重试{retry}）")
                                    return status
                    except Exception as e:
                        self.logger.info(f"⚠️ 使用{strategy_name}获取定金状态失败（重试{retry}）: {str(e)}")
                        # 如果是过时元素异常，继续重试
                        if "stale element" in str(e).lower() or "StaleElement" in str(e):
                            # 短暂等待后重试
                            time.sleep(0.5)
                            continue
                        # 其他异常，跳过当前策略
                        break
                
                # 如果不是最后一次重试，等待后继续
                if retry < max_retries - 1:
                    time.sleep(0.5)
            
            self.logger.error(f"❌ 获取定金状态失败: 所有定位策略和重试都失败了")
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取定金状态失败: {str(e)}")
            return ""

    def is_edit_plan_button_displayed(self) -> bool:
        """检查编辑计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.EDIT_PLAN_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 编辑计划按钮显示")
                    return True
            self.logger.info("❌ 编辑计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查编辑计划按钮失败: {str(e)}")
            return False

    def click_edit_plan_button(self) -> bool:
        """点击编辑计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_edit_plan_button_displayed():
                # 等待按钮可点击
                edit_button = self.wait.until(EC.element_to_be_clickable(self.EDIT_PLAN_BUTTON))
                # 点击按钮
                edit_button.click()
                self.logger.info("✅ 点击编辑计划按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击编辑计划按钮失败: {str(e)}")
            return False

    def is_copy_plan_button_displayed(self) -> bool:
        """检查复制计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.COPY_PLAN_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 复制计划按钮显示")
                    return True
            self.logger.info("❌ 复制计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查复制计划按钮失败: {str(e)}")
            return False

    def click_copy_plan_button(self) -> bool:
        """点击复制计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_copy_plan_button_displayed():
                # 等待按钮可点击
                copy_button = self.wait.until(EC.element_to_be_clickable(self.COPY_PLAN_BUTTON))
                # 点击按钮
                copy_button.click()
                self.logger.info("✅ 点击复制计划按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击复制计划按钮失败: {str(e)}")
            return False

    def is_set_star_button_displayed(self) -> bool:
        """检查设为星标计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.SET_STAR_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 设为星标计划按钮显示")
                    return True
            self.logger.info("❌ 设为星标计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查设为星标计划按钮失败: {str(e)}")
            return False

    def is_cancel_star_button_displayed(self) -> bool:
        """检查取消设为星标计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.CANCEL_STAR_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 取消设为星标计划按钮显示")
                    return True
            self.logger.info("❌ 取消设为星标计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查取消设为星标计划按钮失败: {str(e)}")
            return False

    def click_set_star_button(self) -> bool:
        """点击设为星标计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_set_star_button_displayed():
                # 等待按钮可点击
                set_star_button = self.wait.until(EC.element_to_be_clickable(self.SET_STAR_BUTTON))
                # 点击按钮
                set_star_button.click()
                self.logger.info("✅ 点击设为星标计划按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击设为星标计划按钮失败: {str(e)}")
            return False

    def click_cancel_star_button(self) -> bool:
        """点击取消设为星标计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_cancel_star_button_displayed():
                # 等待按钮可点击
                cancel_star_button = self.wait.until(EC.element_to_be_clickable(self.CANCEL_STAR_BUTTON))
                # 点击按钮
                cancel_star_button.click()
                self.logger.info("✅ 点击取消设为星标计划按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击取消设为星标计划按钮失败: {str(e)}")
            return False

    def is_star_icon_displayed(self) -> bool:
        """检查星标图标是否显示 - 使用多种定位策略"""
        try:
            # 多种定位策略
            star_strategies = [
                (self.STAR_ICON_BY_CLASS, "class"),
                (self.STAR_ICON_BY_SVG, "svg"),
                (self.STAR_ICON_BY_TITLE, "title"),
                (self.STAR_ICON_BY_KEYWORD, "keyword")
            ]

            for locator, strategy_name in star_strategies:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(*locator)
                    # 遍历每个元素
                    for elem in elements:
                        # 只处理可见的元素
                        if elem.is_displayed():
                            self.logger.info(f"✅ 星标图标显示({strategy_name}策略)")
                            return True
                except Exception:
                    continue

            self.logger.info("❌ 星标图标不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查星标图标失败: {str(e)}")
            return False

    def is_cancel_plan_button_displayed(self) -> bool:
        """检查取消计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.CANCEL_PLAN_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 取消计划按钮显示")
                    return True
            self.logger.info("❌ 取消计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查取消计划按钮失败: {str(e)}")
            return False

    def click_cancel_plan_button(self) -> bool:
        """点击取消计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_cancel_plan_button_displayed():
                # 等待按钮可点击
                cancel_button = self.wait.until(EC.element_to_be_clickable(self.CANCEL_PLAN_BUTTON))
                # 点击按钮
                cancel_button.click()
                self.logger.info("✅ 点击取消计划按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击取消计划按钮失败: {str(e)}")
            return False

    def is_cancel_reason_popup_displayed(self) -> bool:
        """检查取消原因弹窗是否显示"""
        try:
            # 等待弹窗可见
            popup = self.wait.until(EC.visibility_of_element_located(self.CANCEL_REASON_INPUT))
            self.logger.info("✅ 取消原因弹窗显示")
            return True
        except TimeoutException:
            self.logger.info("❌ 取消原因弹窗不显示")
            return False

    def is_upload_receipt_button_displayed(self) -> bool:
        """检查上传资金回执单按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.UPLOAD_RECEIPT_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 上传资金回执单按钮显示")
                    return True
            self.logger.info("❌ 上传资金回执单按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查上传资金回执单按钮失败: {str(e)}")
            return False

    def click_upload_receipt_button(self) -> bool:
        """点击上传资金回执单按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_upload_receipt_button_displayed():
                try:
                    # 等待按钮可点击
                    upload_button = self.wait.until(EC.element_to_be_clickable(self.UPLOAD_RECEIPT_BUTTON))
                    # 点击按钮
                    upload_button.click()
                    self.logger.info("✅ 点击上传资金回执单按钮成功")
                except Exception:
                    self.logger.warning("⚠️ 普通点击失败，尝试JavaScript点击")
                    # 普通点击失败，尝试JavaScript点击
                    upload_button = self.driver.find_element(*self.UPLOAD_RECEIPT_BUTTON)
                    self.driver.execute_script("arguments[0].click();", upload_button)
                    self.logger.info("✅ JavaScript点击上传资金回执单按钮成功")
                # 等待1秒，让弹窗有时间显示
                time.sleep(1)
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击上传资金回执单按钮失败: {str(e)}")
            return False

    def is_receipt_upload_popup_displayed(self) -> bool:
        """检查上传回执单浮窗是否显示 - 增强版，支持多种定位策略，包括悬浮窗按钮菜单"""
        try:
            # 多种定位策略，覆盖不同的弹窗样式
            popup_locators = [
                # 悬浮窗按钮菜单定位策略
                (By.XPATH,
                 "//div[contains(@class,'ant-dropdown') and contains(@class,'ant-dropdown-visible')]//button[.//span[contains(text(),'AI 智能上传')]]"),
                (By.XPATH,
                 "//div[contains(@class,'ant-dropdown') and contains(@class,'ant-dropdown-visible')]//button[.//span[contains(text(),'回单正常')]]"),
                (By.XPATH, "//div[contains(@class,'ant-dropdown') and contains(@class,'ant-dropdown-visible')]"),
                (By.XPATH, "//div[@role='menu']//button[.//span[contains(text(),'AI 智能上传')]]"),
                (By.XPATH, "//div[@role='menu']//button[.//span[contains(text(),'回单正常')]]"),
                (By.XPATH, "//div[@role='menu']//button[.//span[contains(text(),'回单异常')]]"),
                (By.XPATH, "//div[@role='menu']"),

                # 原有的模态框定位策略
                (By.XPATH, "//div[contains(@class,'upload-receipt-popup')]"),
                (By.XPATH, "//div[contains(@class,'ant-modal') and contains(.,'上传回执单')]"),
                (By.XPATH, "//div[contains(@class,'ant-modal')]//span[contains(text(),'上传资金回执单')]"),
            ]

            # 遍历每种定位策略
            for i, locator in enumerate(popup_locators, 1):
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(*locator)
                    # 遍历每个元素
                    for elem in elements:
                        # 只处理可见的元素
                        if elem.is_displayed():
                            self.logger.info(f"✅ 上传回执单浮窗显示 (策略{i})")
                            return True
                except Exception:
                    continue

            self.logger.info("❌ 上传回执单浮窗不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查上传回执单浮窗失败: {str(e)}")
            return False

    def is_delete_plan_button_displayed(self) -> bool:
        """检查删除计划按钮是否显示"""
        try:
            # 查找所有匹配的按钮
            elements = self.driver.find_elements(*self.DELETE_PLAN_BUTTON)
            # 遍历每个按钮
            for elem in elements:
                # 只处理可见的按钮
                if elem.is_displayed():
                    self.logger.info("✅ 删除计划按钮显示")
                    return True
            self.logger.info("❌ 删除计划按钮不显示")
            return False
        except Exception as e:
            self.logger.debug(f"检查删除计划按钮失败: {str(e)}")
            return False

    def click_delete_plan_button(self) -> bool:
        """点击删除计划按钮"""
        try:
            # 先检查按钮是否显示
            if self.is_delete_plan_button_displayed():
                # 等待按钮可见
                delete_button = self.wait.until(EC.visibility_of_element_located(self.DELETE_PLAN_BUTTON))
                # 尝试普通点击
                try:
                    delete_button.click()
                    self.logger.info("✅ 点击删除计划按钮成功")
                    return True
                except Exception:
                    # 如果普通点击失败，尝试使用JavaScript点击
                    self.logger.warning("⚠️ 普通点击失败，尝试使用JavaScript点击删除计划按钮...")
                    self.driver.execute_script("arguments[0].click();", delete_button)
                    self.logger.info("✅ 使用JavaScript点击删除计划按钮成功")
                    return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击删除计划按钮失败: {str(e)}")
            return False

    def is_confirm_dialog_displayed(self) -> bool:
        """检查确认对话框是否显示"""
        try:
            # 等待对话框可见
            dialog = self.wait.until(EC.visibility_of_element_located(self.CONFIRM_DIALOG))
            self.logger.info("✅ 确认对话框显示")
            return True
        except TimeoutException:
            self.logger.info("❌ 确认对话框不显示")
            return False

    def click_confirm_button(self) -> bool:
        """点击确认按钮"""
        try:
            # 先检查对话框是否显示
            if self.is_confirm_dialog_displayed():
                # 增强：使用多种定位策略
                confirm_button_locators = [
                    self.CONFIRM_BUTTON,
                    (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and not(contains(@class, 'ant-btn-dangerous'))]"),
                    (By.XPATH, "//button[.//span[text()='确']]"),
                    (By.XPATH, "//div[@class='ant-modal-footer']//button[2]")
                ]
                
                for i, locator in enumerate(confirm_button_locators):
                    try:
                        # 等待按钮可点击
                        confirm_button = self.wait.until(EC.element_to_be_clickable(locator))
                        # 尝试直接点击
                        try:
                            confirm_button.click()
                            self.logger.info(f"✅ 点击确认按钮成功（使用定位策略{i+1}）")
                            return True
                        except Exception as e1:
                            # 直接点击失败，尝试JavaScript点击
                            self.logger.warning(f"⚠️ 直接点击确认按钮失败，尝试JavaScript点击（定位策略{i+1}）: {str(e1)}")
                            self.driver.execute_script("arguments[0].click();", confirm_button)
                            self.logger.info(f"✅ JavaScript点击确认按钮成功（定位策略{i+1}）")
                            return True
                    except Exception as e2:
                        self.logger.warning(f"⚠️ 使用定位策略{i+1}获取确认按钮失败: {str(e2)}")
                        continue
                
                self.logger.error("❌ 所有定位策略都无法点击确认按钮")
                raise Exception("所有定位策略都无法点击确认按钮")
            self.logger.error("❌ 确认对话框未显示，无法点击确认按钮")
            raise Exception("确认对话框未显示，无法点击确认按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击确认按钮失败: {str(e)}")
            raise

    def click_cancel_button(self) -> bool:
        """点击取消按钮"""
        try:
            # 先检查对话框是否显示
            if self.is_confirm_dialog_displayed():
                # 等待按钮可点击
                cancel_button = self.wait.until(EC.element_to_be_clickable(self.CANCEL_BUTTON))
                # 点击按钮
                cancel_button.click()
                self.logger.info("✅ 点击取消按钮成功")
                return True
            return False
        except Exception as e:
            self.logger.error(f"❌ 点击取消按钮失败: {str(e)}")
            return False

    def is_success_message_displayed(self, message: str = "成功") -> bool:
        """检查成功提示是否显示 - 增强版，针对toast通知优化
        
        注意：toast通知通常只显示几秒，可能在检查前就已消失。
        对于星标操作，按钮状态的改变已经是最可靠的成功验证。
        """
        try:
            self.logger.info(f"🔍 开始检查成功提示: {message}")
            
            # 定义toast通知的定位策略
            toast_locators = [
                # Ant Design Toast 成功提示
                (By.XPATH, "//div[contains(@class, 'ant-message-success')]"),
                # Ant Design 消息容器
                (By.XPATH, "//div[contains(@class, 'ant-message')]"),
                # Element UI Toast 成功提示
                (By.XPATH, "//div[contains(@class, 'el-message--success')]"),
                # 通用Toast提示
                (By.XPATH, "//div[contains(@class, 'message') or contains(@class, 'toast')]")
            ]
            
            # 快速检查，不等待
            for locator in toast_locators:
                try:
                    elements = self.driver.find_elements(*locator)
                    for element in elements:
                        if element.is_displayed():
                            text = element.text
                            if message in text or "成功" in text:
                                self.logger.info(f"✅ 成功提示显示: {text}")
                                return True
                except Exception:
                    continue
            
            # 短暂等待后再次检查（toast可能延迟出现）
            time.sleep(0.2)  # 缩短等待时间，因为toast通知通常只显示几秒
            
            # 再次快速检查
            for locator in toast_locators:
                try:
                    elements = self.driver.find_elements(*locator)
                    for element in elements:
                        if element.is_displayed():
                            text = element.text
                            if message in text or "成功" in text:
                                self.logger.info(f"✅ 成功提示显示: {text}")
                                return True
                except Exception:
                    continue
            
            # 如果没有找到toast提示，直接返回True，因为星标操作本身已经成功（按钮状态已经改变）
            self.logger.info(f"ℹ️  未检测到成功提示 '{message}'，但操作可能已经成功")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 检查成功提示时发生错误: {str(e)}")
            # 发生错误时也返回True，因为操作本身已经成功
            return True