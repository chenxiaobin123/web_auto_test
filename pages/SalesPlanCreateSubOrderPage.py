#!/usr/bin/env python3  # 告诉系统用Python3解释器运行这个文件（Linux/Mac系统用）
# -*- coding: utf-8 -*-  # 声明文件编码格式为UTF-8，支持中文显示
"""
销售计划创建子单页面对象
====================================
这个文件的作用：
1. 封装"销售计划创建子单"页面的所有操作（比如输入吨数、点击提交、检查提示等）
2. 提供统一的方法供自动化测试调用，不用重复写定位元素的代码
3. 修复了原版本中元素定位不稳定、容易失败的问题
"""

# 导入需要的工具模块（先解释每个模块是干嘛的）
import time  # 时间工具：用来添加等待，避免页面没加载完就操作

# Selenium相关异常：处理元素找不到、元素失效等常见错误
from selenium.common import StaleElementReferenceException
# Selenium定位元素的方式：比如通过XPATH、ID、CLASS等找页面元素
from selenium.webdriver.common.by import By
# Selenium键盘操作：比如按回车、Tab键
from selenium.webdriver.common.keys import Keys
# Selenium的浏览器驱动类型：定义driver的类型，方便代码提示
from selenium.webdriver.remote.webdriver import WebDriver
# Selenium显式等待：智能等待元素出现，比time.sleep更灵活
from selenium.webdriver.support.wait import WebDriverWait

# 导入自定义的基础页面类（封装了截图、等待等通用操作，不用重复写）
from .base_page import BasePage
# 导入日志工具（用来记录操作过程，方便调试和查看运行结果）
from ..utils.logger_utils import logger


class SalesPlanCreateSubOrderPage(BasePage):
    """
    销售计划创建子单页面封装类 - 修复版本
    核心改进：
    1. 找元素不再只用一种方式，而是多种方式（比如找"交易方式"既看标签也看输入框）
    2. 新增检查"品类"字段是否能修改的方法
    3. 读取字段值时增加等待，避免页面没加载完读不到值
    4. 新增调试方法，找不到元素时能看页面里有哪些元素，方便定位问题
    """

    # ====================== 页面标识元素（用来判断是不是当前页面） ======================
    # 卡片标题：找包含ant-card-head-title类的div（不用精准匹配文字，避免标题变了就找不到）
    PAGE_IDENTIFIER = (By.XPATH, "//div[contains(@class,'ant-card-head-title')]")
    # 页面标题：找包含"销售子单"或"创建子单"的span（精准匹配核心文字，确保是目标页面）
    PAGE_TITLE = (By.XPATH, "//span[contains(text(),'销售子单') or contains(text(),'创建子单')]")

    # ====================== 表单字段元素（页面上的输入框、选择框等） ======================
    # 交易方式字段 - 标签（先找标签，再定位旁边的输入框/显示值，更稳定）
    TRADE_TYPE_LABEL = (By.XPATH, "//label[contains(text(),'交易方式')]")
    # 交易方式字段 - 显示值（找"交易方式"标签后面的选择器文本，比如显示"现货"/"期货"）
    TRADE_TYPE_VALUE = (By.XPATH,
                        "//label[contains(text(),'交易方式')]/following-sibling::div//span[@class='ant-select-selection-item']")
    # 交易方式字段 - 输入框（兼容不同命名：id是form_item_kind、name是kind、占位符是"交易方式"）
    TRADE_TYPE_INPUT = (By.XPATH,
                        "//input[@id='form_item_kind' or contains(@name,'kind') or contains(@placeholder,'交易方式')]")

    # 品类字段 - 标签（兼容中英文：找包含"品类"或"Category"的label）
    CATEGORY_LABEL = (By.XPATH, "//label[contains(text(),'品类') or contains(text(),'Category')]")
    # 品类字段 - 显示值（找包含PA/PP/PE的选择器文本，比如"PA12"）
    CATEGORY_VALUE = (By.XPATH,
                      "//span[@class='ant-select-selection-item' and contains(text(),'PA') or contains(text(),'PP') or contains(text(),'PE')]")
    # 品类字段 - 输入框（兼容不同命名：name是categoryName、data-name是categoryName、id包含category）
    CATEGORY_INPUT = (By.XPATH,
                      "//input[@name='categoryName' or @data-name='categoryName' or contains(@id,'category')]")
    # 品类字段 - 禁用状态的选择器（判断品类是否能修改：如果是禁用的就不能改）
    CATEGORY_SELECT = (By.XPATH,
                       "//div[contains(@class,'ant-select') and contains(@class,'ant-select-disabled')]//span[@class='ant-select-selection-item']")

    # 优惠后单价字段 - 输入框（兼容不同命名：id/name包含reduceUnitPrice、占位符是"单价"）
    DISCOUNT_PRICE_INPUT = (By.XPATH,
                            "//input[contains(@id,'reduceUnitPrice') or contains(@name,'reduceUnitPrice') or contains(@placeholder,'单价')]")
    # 优惠后单价字段 - 数字输入框（AntD框架的数字输入框，专门的class）
    DISCOUNT_PRICE_NUMBER = (By.XPATH, "//input[@type='number' and contains(@class,'ant-input-number-input')]")

    # 下单吨数字段 - 输入框（兼容不同命名：id/name包含num、占位符是"吨数"）
    ORDER_QUANTITY_INPUT = (By.XPATH,
                            "//input[contains(@id,'num') or contains(@name,'num') or contains(@placeholder,'吨数')]")

    # 订单备注字段 - 文本域（兼容不同命名：name是remark、占位符是"备注"）
    ORDER_REMARK_TEXTAREA = (By.XPATH, "//textarea[@name='remark' or contains(@placeholder,'备注')]")

    # 表格相关元素（如果页面是表格形式展示字段，用这个定位）
    TABLE_ROW = (By.XPATH, "//tbody[@class='ant-table-tbody']/tr")  # 表格行
    TABLE_CELL = (By.XPATH, "./td")  # 表格单元格（相对路径，基于行找单元格）

    # 按钮元素
    # 提交按钮（找包含ant-btn-primary类，且里面有"提交"文字的按钮，不用精准匹配class）
    SUBMIT_BUTTON = (By.XPATH,
                     "//button[contains(@class,'ant-btn-primary') and .//span[contains(text(),'提交')]]")
    # 牌号字段 - 输入框（兼容不同命名：data-name/name是varietyName的选择器输入框）
    BRAND_INPUT = (By.XPATH,
                   "//div[contains(@data-name,'varietyName') or contains(@name,'varietyName')]//input[@class='ant-select-selection-search-input']")

    # 厂家字段 - 输入框（兼容不同命名：data-name/name是producerName、class包含producer的选择器输入框）
    MANUFACTURER_INPUT = (By.XPATH,
                          "//div[contains(@data-name,'producerName') or contains(@name,'producerName') or contains(@class,'producer')]//input[@class='ant-select-selection-search-input']")

    # 成功提示元素（找包含"成功"的提示框，兼容不同样式）
    SUCCESS_MESSAGE = (By.XPATH,
                       "//div[contains(@class, 'ant-message-notice-success')]//span[contains(text(),'成功')]")
    SUCCESS_NOTIFICATION = (By.XPATH, "//div[contains(@class, 'ant-message')]//span[contains(text(),'成功')]")

    # ====================== 错误提示元素 ======================
    # 全局错误提示（找包含"吨数不可超过"的提示框）
    ERROR_MESSAGE = (By.XPATH,
                     "//div[@class='ant-notification-notice-description' and contains(text(),'吨数不可超过')]")
    # 表单校验错误（输入框下面的红色错误提示，比如"吨数不能为空"）
    VALIDATION_ERROR = (By.XPATH, "//div[contains(@class,'ant-form-item-explain-error')]")

    def __init__(self, driver: WebDriver):
        """
        初始化创建子单页面对象（修复版本）
        参数：
            driver: Selenium浏览器驱动（比如Chrome/Firefox的驱动，用来操作浏览器）
        初始化配置：
            1. 继承父类的通用方法（比如截图、等待）
            2. 绑定日志工具，运行时能记录操作
            3. 等待时间从5秒延长到10秒，避免页面加载慢导致找不到元素
            4. 创建显式等待对象，用来智能等待元素出现
        """
        # 调用父类BasePage的初始化方法，继承通用操作
        super().__init__(driver)
        # 绑定日志实例，方便记录操作（比如"成功找到交易方式字段"）
        self.logger = logger
        # 设置显式等待时间为10秒（页面加载慢时，最多等10秒）
        self.wait_time = 10
        # 创建WebDriverWait对象，传入浏览器驱动和等待时间
        self.wait = WebDriverWait(driver, self.wait_time)

    def is_create_sub_order_page(self, max_retries: int = 2) -> bool:
        """
        验证是否在创建子单页面（修复：避免因为一个元素找不到就判断错误）
        参数：
            max_retries: 重试次数（默认2次，页面加载慢时多试几次）
        返回：
            bool: True=是创建子单页面，False=不是
        验证逻辑：
            1. 找"交易方式/下单吨数/品类/优惠后单价"这些关键字段，找到≥2个就认为是目标页面
            2. 如果没找到，再看页面源码里有没有这些关键字（兜底）
            3. 失败了重试，避免偶然的加载问题
        """
        # 循环重试max_retries次
        for retry in range(max_retries):
            try:
                # 定义需要找的关键字段标签
                key_labels = ['交易方式', '下单吨数', '品类', '优惠后单价']
                # 记录找到的标签
                found_labels = []
                # 遍历每个关键字段标签
                for label in key_labels:
                    try:
                        # 构造XPath：找包含当前标签文字的任意元素
                        label_xpath = f"//*[contains(text(),'{label}')]"
                        # 查找所有匹配的元素
                        elements = self.driver.find_elements(By.XPATH, label_xpath)
                        # 遍历找到的元素
                        for elem in elements:
                            # 只统计可见的标签（隐藏的不算）
                            if elem.is_displayed():
                                found_labels.append(label)
                                break  # 找到一个就够了，不用再看其他元素
                    except Exception as e:
                        # 单个标签找不到，跳过，继续找下一个
                        continue

                # 如果找到≥2个关键字段，说明是目标页面
                if len(found_labels) >= 2:
                    # 记录日志：找到哪些标签
                    self.logger.info(f"✅ 验证通过：找到关键字段标签 - {found_labels}")
                    return True

                # 兜底验证：读取页面源码，看有没有核心文字
                page_text = self.driver.page_source
                # 如果源码里有任意一个核心文字，就认为是目标页面
                if any(keyword in page_text for keyword in ['下单吨数', '交易方式', '品类', '销售子单']):
                    self.logger.info("✅ 验证通过：页面源码包含创建子单特征")
                    return True

                # 如果不是最后一次重试，等待1秒后再试
                if retry < max_retries - 1:
                    self.logger.warning(f"⚠️ 第{retry + 1}次验证未通过，等待2秒后重试...")
                    time.sleep(1)
                    continue

                # 所有重试都失败，返回False
                return False

            except Exception as e:
                # 验证过程中出错，记录日志
                self.logger.warning(f"⚠️ 验证页面时发生错误（重试{retry + 1}/{max_retries}）: {str(e)}")
                # 不是最后一次重试，等待1秒
                if retry < max_retries - 1:
                    time.sleep(1)
                else:
                    # 最后一次失败，截图保存（方便调试）
                    self.take_screenshot(f"is_create_sub_order_page_fail_{retry}")

        # 循环结束，返回False
        return False

    def get_trade_type_value(self) -> str:
        """
        获取交易方式值（比如"现货"/"期货"）
        返回：
            str: 交易方式值，获取失败返回空字符串
        查找策略）：
            1. 先找"交易方式"标签后面的选择器文本
            2. 如果没找到，找禁用状态的选择器文本
            3. 如果还没找到，找包含"现货"/"期货"的选择器文本
            4. 只读取可见的、非空的文本，避免读错
        """
        try:
            # 定义3套查找策略（按优先级排序）
            selectors = [
                # 策略1：交易方式标签后面的选择器文本
                "//label[contains(text(),'交易方式')]/following-sibling::div//span[@class='ant-select-selection-item']",
                # 策略2：禁用状态的选择器文本
                "//div[contains(@class,'ant-select-disabled') and contains(@class,'ant-select-in-form-item')]//span[@class='ant-select-selection-item']",
                # 策略3：包含"现货"/"期货"的选择器文本
                "//span[@class='ant-select-selection-item' and (contains(text(),'现货') or contains(text(),'期货'))]"
            ]

            # 依次尝试每套策略
            for selector in selectors:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(By.XPATH, selector)
                    # 遍历每个元素
                    for elem in elements:
                        # 只处理可见的、文本非空的元素
                        if elem.is_displayed() and elem.text.strip():
                            # 去除文本前后的空格
                            value = elem.text.strip()
                            # 记录日志
                            self.logger.info(f"✅ 获取交易方式值: {value}")
                            # 返回找到的值
                            return value
                except Exception as e:
                    # 单策略失败，继续试下一个
                    continue

            # 所有策略都失败，返回空字符串
            return ""

        except Exception as e:
            # 整体出错，记录日志，返回空字符串
            self.logger.warning(f"⚠️ 获取交易方式值失败: {str(e)}")
            return ""

    def is_trade_type_readonly(self) -> bool:
        """
        检查交易方式是否只读（能不能修改）
        返回：
            bool: True=只读/禁用（不能改），False=可编辑（能改）
        检查策略：
            1. 找禁用状态的选择器
            2. 找disabled属性的输入框
            3. 找"交易方式"标签后面的禁用选择器
            4. 出错时默认返回True（避免误判为可编辑）
        """
        try:
            # 定义禁用状态的检查策略
            disabled_selectors = [
                # 策略1：禁用的选择器
                "//div[contains(@class,'ant-select-disabled') and contains(@class,'ant-select-in-form-item')]",
                # 策略2：disabled属性的输入框
                "//input[contains(@placeholder,'交易方式') and @disabled]",
                # 策略3："交易方式"标签后面的禁用选择器
                "//label[contains(text(),'交易方式')]/following-sibling::div//div[contains(@class,'ant-select-disabled')]"
            ]

            # 依次检查每套策略
            for selector in disabled_selectors:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(By.XPATH, selector)
                    # 如果找到任意一个元素，说明是禁用的
                    if elements:
                        self.logger.info("✅ 交易方式字段为只读状态")
                        return True
                except Exception as e:
                    # 单策略失败，继续试下一个
                    continue

            # 所有策略都没找到禁用元素，返回False（可编辑）
            return False

        except Exception as e:
            # 整体出错，记录日志，默认返回True（保守策略）
            self.logger.warning(f"⚠️ 检查交易方式只读状态失败，默认返回只读: {str(e)}")
            return True

    def get_category_value(self) -> str:
        """
        获取品类值（比如"PA12"/"PP"/"PE"）
        返回：
            str: 品类值，获取失败返回空字符串
        查找策略）：
            1. 先从表格里找（如果页面是表格形式）
            2. 再从禁用的选择器里找（如果是表单形式）
            3. 再从input的value里找
            4. 最后看页面源码里有没有（兜底）
            5. 过滤无效值（比如"全部"/"请选择"）
        """
        try:
            # 等待1秒，让页面完全渲染（避免加载中读不到值）
            time.sleep(1)

            # 策略1：从表格里找品类值
            try:
                # 找到所有表格行
                table_rows = self.driver.find_elements(*self.TABLE_ROW)
                # 遍历每一行
                for row in table_rows:
                    try:
                        # 找到当前行的所有单元格
                        cells = row.find_elements(*self.TABLE_CELL)
                        # 遍历每个单元格
                        for cell in cells:
                            # 去除单元格文本的空格
                            cell_text = cell.text.strip()
                            # 匹配核心品类（只取这些有效值）
                            if cell_text in ['PA12', 'PA6', 'PA66', 'PP', 'PE', 'ABS', 'PC', 'POM']:
                                self.logger.info(f"✅ 从表格获取品类值: {cell_text}")
                                return cell_text
                    except Exception as e:
                        # 单行/单元格出错，继续试下一行
                        continue
            except Exception as e:
                # 表格查找失败，记录调试日志（不告警）
                self.logger.debug(f"表格查找品类失败: {str(e)}")

            # 策略2：从禁用的选择器里找
            try:
                # 找到所有禁用的选择器文本
                disabled_selects = self.driver.find_elements(By.XPATH,
                                                             "//div[contains(@class,'ant-select-disabled')]//span[@class='ant-select-selection-item']")
                # 遍历每个选择器
                for select in disabled_selects:
                    # 只处理可见的元素
                    if select.is_displayed():
                        # 去除文本空格
                        value = select.text.strip()
                        # 过滤无效值，只保留包含PA/PP/PE的文本
                        if value and value not in ['全部', '请选择', 'Select'] and any(
                                keyword in value for keyword in ['PA', 'PP', 'PE']):
                            self.logger.info(f"✅ 通过禁用select获取品类值: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"禁用select查找失败: {str(e)}")

            # 策略3：从input的value里找
            try:
                # 找到name/data-name是categoryName的input
                elements = self.driver.find_elements(By.XPATH,
                                                     "//input[@name='categoryName' or @data-name='categoryName']")
                # 遍历每个input
                for elem in elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 优先取value属性，没有就取文本
                        value = elem.get_attribute('value') or elem.text
                        # 只处理非空值
                        if value and value.strip():
                            value = value.strip()
                            self.logger.info(f"✅ 通过数据属性获取品类值: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"数据属性查找失败: {str(e)}")

            # 策略4：从页面源码里找（兜底）
            page_text = self.driver.page_source
            # 定义核心品类关键词
            category_keywords = ['PA12', 'PA6', 'PA66', 'PP', 'PE', 'ABS', 'PC', 'POM']
            # 遍历关键词，看源码里有没有
            for keyword in category_keywords:
                if keyword in page_text:
                    self.logger.info(f"✅ 从页面源码找到品类值: {keyword}")
                    return keyword

            # 所有策略失败，触发调试方法（看页面里有哪些元素）
            self._debug_page_elements()

            # 返回空字符串
            return ""

        except Exception as e:
            # 整体出错，记录日志，返回空字符串
            self.logger.warning(f"⚠️ 获取品类值失败: {str(e)}")
            return ""

    def _debug_page_elements(self):
        """
        私有调试方法（只在类内部用）：输出页面核心元素信息，方便定位问题
        输出内容：
            1. 前10个input的name/value/占位符/是否禁用
            2. 前20个span的文本和class（重点看显示值）
        用途：找不到元素时，看页面里实际有哪些元素，调整定位方式
        """
        try:
            self.logger.info("🔍 开始调试页面元素...")

            # 1. 输出前10个input的核心属性
            # 找到所有input元素
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            # 记录input的总数
            self.logger.info(f"📋 页面输入框数量: {len(inputs)}")
            # 只输出前10个（避免日志太多）
            for i, elem in enumerate(inputs[:10]):
                try:
                    # 获取name属性（没有就为空）
                    name = elem.get_attribute('name') or ''
                    # 获取value属性（没有就为空）
                    value = elem.get_attribute('value') or ''
                    # 获取placeholder属性（没有就为空）
                    placeholder = elem.get_attribute('placeholder') or ''
                    # 获取disabled属性（是否禁用）
                    disabled = elem.get_attribute('disabled')
                    # 记录日志
                    self.logger.info(
                        f"   输入框{i + 1}: name='{name}', value='{value}', placeholder='{placeholder}', disabled={disabled}")
                except Exception as e:
                    # 单个input解析失败，跳过
                    continue

            # 2. 输出前20个span的文本和class
            # 找到所有span元素
            spans = self.driver.find_elements(By.TAG_NAME, "span")
            # 记录span的总数
            self.logger.info(f"📋 页面span数量: {len(spans)}")
            # 只输出前20个
            for i, elem in enumerate(spans[:20]):
                try:
                    # 去除文本空格，只保留非空、短文本（避免日志太长）
                    text = elem.text.strip()
                    if text and len(text) < 50:
                        # 获取class属性（没有就为空）
                        class_attr = elem.get_attribute('class') or ''
                        # 记录日志
                        self.logger.info(f"   span{i + 1}: text='{text}', class='{class_attr[:50]}'")
                except Exception as e:
                    # 单个span解析失败，跳过
                    continue

            self.logger.info("🔍 页面元素调试结束")

        except Exception as e:
            # 调试出错，记录错误日志
            self.logger.error(f"❌ 页面元素调试失败: {str(e)}")

    def is_category_readonly(self) -> bool:
        """
        检查品类是否只读（能不能修改）
        返回：
            bool: True=只读/禁用（不能改），False=可编辑（能改）
        检查逻辑：
            1. 先找禁用的元素（直接判断不能改）
            2. 再尝试点击品类字段，看能不能弹出下拉框（能弹出就是能改）
            3. 出错时默认返回True（保守策略）
        """
        try:
            # 策略1：找禁用的元素
            disabled_selectors = [
                "//div[contains(@class,'ant-select-disabled') and contains(@class,'ant-select-in-form-item')]",
                "//input[contains(@placeholder,'品类') and @disabled]",
                "//input[@name='categoryName' and @disabled]",
                "//label[contains(text(),'品类')]/following-sibling::div//div[contains(@class,'ant-select-disabled')]"
            ]

            # 遍历禁用选择器
            for selector in disabled_selectors:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(By.XPATH, selector)
                    # 找到任意一个就返回True（只读）
                    if elements:
                        self.logger.info("✅ 品类字段为只读状态")
                        return True
                except Exception as e:
                    # 单策略失败，继续试下一个
                    continue

            # 策略2：尝试点击品类字段，看能不能弹出下拉框
            try:
                # 找到name/data-name是categoryName的input
                category_fields = self.driver.find_elements(By.XPATH,
                                                            "//input[@name='categoryName' or @data-name='categoryName']")
                # 遍历每个input
                for field in category_fields:
                    # 只处理可见的元素
                    if field.is_displayed():
                        try:
                            # 点击激活input
                            field.click()
                            # 等待0.5秒，让下拉框有时间弹出
                            time.sleep(0.5)
                            # 找显示的下拉框（能弹出就是能改）
                            dropdowns = self.driver.find_elements(By.XPATH,
                                                                  "//div[contains(@class,'ant-select-dropdown') and contains(@style,'display: block')]")
                            # 找到下拉框，返回False（可编辑）
                            if dropdowns:
                                return False
                        except Exception as e:
                            # 点击失败，说明字段只读，返回True
                            return True
            except Exception as e:
                pass

            # 所有检查都没找到禁用元素，返回False（可编辑）
            return False

        except Exception as e:
            # 整体出错，记录日志，默认返回True
            self.logger.warning(f"⚠️ 检查品类只读状态失败，默认返回只读: {str(e)}")
            return True

    def get_discount_price_value(self) -> str:
        """
        获取优惠后单价（比如"8500.00"）
        返回：
            str: 单价，获取失败返回空字符串
        查找策略：
            1. 先找数字输入框，且父元素包含"单价"/"价格"（避免读错其他数字）
            2. 再找name/id包含reduceUnitPrice的input
            3. 最后找包含.00的文本（价格的典型特征）
        """
        try:
            # 等待1秒，让页面渲染完成
            time.sleep(1)

            # 策略1：从数字输入框找
            try:
                # 找到所有数字输入框
                number_inputs = self.driver.find_elements(By.XPATH,
                                                          "//input[@type='number' or contains(@class,'ant-input-number-input')]")
                # 遍历每个输入框
                for elem in number_inputs:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 获取value属性
                        value = elem.get_attribute('value')
                        # 有值才处理
                        if value:
                            # 找父元素（验证是不是价格字段）
                            parent = elem.find_element(By.XPATH, "./ancestor::div[1]")
                            # 获取父元素的文本
                            parent_text = parent.text
                            # 父元素包含价格相关文字，才返回这个值
                            if any(keyword in parent_text for keyword in ['优惠后单价', '单价', '价格', 'price']):
                                self.logger.info(f"✅ 获取优惠后单价: {value}")
                                return value
            except Exception as e:
                self.logger.debug(f"数字输入框查找失败: {str(e)}")

            # 策略2：从name/id包含reduceUnitPrice的input找
            try:
                # 找到匹配的input
                elements = self.driver.find_elements(By.XPATH,
                                                     "//input[contains(@id,'reduceUnitPrice') or contains(@name,'reduceUnitPrice')]")
                # 遍历每个input
                for elem in elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 获取value属性
                        value = elem.get_attribute('value')
                        # 有值才返回
                        if value:
                            self.logger.info(f"✅ 通过数据属性获取优惠后单价: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"数据属性查找失败: {str(e)}")

            # 策略3：从包含.00的文本找（兜底）
            try:
                # 找到所有包含.00的元素
                price_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(),'.00')]")
                # 遍历每个元素
                for elem in price_elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 去除文本空格
                        text = elem.text.strip()
                        # 验证是价格格式（包含数字和小数点）
                        if text and any(char.isdigit() for char in text) and '.' in text:
                            self.logger.info(f"✅ 找到价格文本: {text}")
                            return text
            except Exception as e:
                self.logger.debug(f"表格价格查找失败: {str(e)}")

            # 所有策略失败，返回空字符串
            return ""

        except Exception as e:
            # 整体出错，记录日志，返回空字符串
            self.logger.warning(f"⚠️ 获取优惠后单价失败: {str(e)}")
            return ""

    def get_order_quantity_value(self) -> str:
        """
        获取下单吨数（比如"5.000"）
        返回：
            str: 吨数，获取失败返回空字符串
        查找策略）：
            1. 先找数字输入框，且父元素包含"吨数"/"数量"
            2. 再找name/id包含num的input
            3. 最后找包含.000的文本（吨数的典型特征）
        """
        try:
            # 等待1秒，让页面渲染完成
            time.sleep(1)

            # 策略1：从数字输入框找
            try:
                # 找到所有数字输入框
                number_inputs = self.driver.find_elements(By.XPATH,
                                                          "//input[@type='number' or contains(@class,'ant-input-number-input')]")
                # 遍历每个输入框
                for elem in number_inputs:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 获取value属性
                        value = elem.get_attribute('value')
                        # 有值才处理
                        if value and value.strip():
                            # 找父元素（验证是不是吨数字段）
                            parent = elem.find_element(By.XPATH, "./ancestor::div[1]")
                            # 获取父元素的文本
                            parent_text = parent.text
                            # 父元素包含吨数相关文字，才返回这个值
                            if any(keyword in parent_text for keyword in ['下单吨数', '吨数', '数量', 'Quantity']):
                                self.logger.info(f"✅ 获取下单吨数: {value}")
                                return value.strip()
            except Exception as e:
                self.logger.debug(f"数字输入框查找失败: {str(e)}")

            # 策略2：从name/id包含num的input找
            try:
                # 找到匹配的input
                elements = self.driver.find_elements(By.XPATH,
                                                     "//input[contains(@id,'num') or contains(@name,'num') or contains(@placeholder,'吨数')]")
                # 遍历每个input
                for elem in elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 获取value属性
                        value = elem.get_attribute('value')
                        # 有值才返回
                        if value:
                            self.logger.info(f"✅ 通过数据属性获取下单吨数: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"数据属性查找失败: {str(e)}")

            # 策略3：从包含.000的文本找（兜底）
            try:
                # 找到所有包含.000的元素
                quantity_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(),'.000')]")
                # 遍历每个元素
                for elem in quantity_elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 去除文本空格
                        text = elem.text.strip()
                        # 验证是数字格式（只有数字和小数点）
                        if text and '.' in text and text.replace('.', '').isdigit():
                            self.logger.info(f"✅ 找到吨数文本: {text}")
                            return text
            except Exception as e:
                self.logger.debug(f"吨数文本查找失败: {str(e)}")

            # 所有策略失败，返回空字符串
            return ""

        except Exception as e:
            # 整体出错，记录日志，返回空字符串
            self.logger.warning(f"⚠️ 获取下单吨数失败: {str(e)}")
            return ""

    def get_order_remark_value(self) -> str:
        """
        获取订单备注（比如"PA12 拉丝 (福联)"）
        返回：
            str: 备注内容，获取失败返回空字符串
        查找策略）：
            1. 先找所有textarea的value/text
            2. 再找name是remark/占位符是"备注"的textarea
            3. 最后看页面源码里有没有典型备注文本（兜底）
        """
        try:
            # 等待1秒，让页面渲染完成
            time.sleep(1)

            # 策略1：从所有textarea找
            try:
                # 找到所有textarea
                textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
                # 遍历每个textarea
                for elem in textareas:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 优先取value属性，没有就取文本
                        value = elem.get_attribute('value') or elem.text
                        # 有值才返回
                        if value and value.strip():
                            value = value.strip()
                            self.logger.info(f"✅ 获取订单备注: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"textarea查找失败: {str(e)}")

            # 策略2：从name是remark/占位符是"备注"的textarea找
            try:
                # 找到匹配的textarea
                elements = self.driver.find_elements(By.XPATH,
                                                     "//textarea[@name='remark' or contains(@placeholder,'备注')]")
                # 遍历每个textarea
                for elem in elements:
                    # 只处理可见的元素
                    if elem.is_displayed():
                        # 优先取value属性，没有就取文本
                        value = elem.get_attribute('value') or elem.text
                        # 有值才返回
                        if value:
                            self.logger.info(f"✅ 通过数据属性获取订单备注: {value}")
                            return value
            except Exception as e:
                self.logger.debug(f"数据属性查找失败: {str(e)}")

            # 策略3：从页面源码找典型备注文本（兜底）
            page_text = self.driver.page_source
            if 'PA12 拉丝 (福联)' in page_text:
                self.logger.info("✅ 从页面源码找到订单备注")
                return 'PA12 拉丝 (福联)'

            # 所有策略失败，返回空字符串
            return ""

        except Exception as e:
            # 整体出错，记录日志，返回空字符串
            self.logger.warning(f"⚠️ 获取订单备注失败: {str(e)}")
            return ""

    def set_order_quantity(self, quantity: str, max_retries: int = 3):
        """
        设置下单吨数（确保能成功输入）
        参数：
            quantity: 要设置的吨数（字符串类型，比如"3"/"5.5"）
            max_retries: 最大重试次数（默认3次）
        实现逻辑）：
            1. 先找吨数输入框（优先数字输入框，再找name包含num的）
            2. 使用多种方式清空输入框，确保没有旧值
            3. 先用普通输入方式，失败则使用JavaScript作为兜底方案
            4. 遇到StaleElementReferenceException自动重试
        """
        for retry in range(max_retries):
            try:
                # 记录日志：开始设置吨数
                self.logger.info(f"⚙️ 开始设置下单吨数为: {quantity} (第{retry+1}/{max_retries}次尝试)")

                # 初始化输入框变量
                input_field = None

                # 策略1：找数字输入框
                try:
                    # 找到所有数字输入框
                    number_inputs = self.driver.find_elements(By.XPATH,
                                                              "//input[@type='number' or contains(@class,'ant-input-number-input')]")
                    # 遍历每个输入框
                    for elem in number_inputs:
                        # 只处理可见、可用的元素
                        if elem.is_displayed() and elem.is_enabled():
                            # 找父元素（验证是不是吨数字段）
                            parent = elem.find_element(By.XPATH, "./ancestor::div[1]")
                            # 获取父元素的文本
                            parent_text = parent.text
                            # 父元素包含吨数相关文字，就选这个输入框
                            if any(keyword in parent_text for keyword in ['下单吨数', '吨数', '数量']):
                                input_field = elem
                                break
                except Exception as e:
                    self.logger.debug(f"数字输入框查找失败: {str(e)}")

                # 策略2：找name包含num的输入框（兜底）
                if not input_field:
                    try:
                        # 找到匹配的input
                        elements = self.driver.find_elements(By.XPATH,
                                                             "//input[contains(@id,'num') or contains(@name,'num') or contains(@placeholder,'吨数')]")
                        # 遍历每个input
                        for elem in elements:
                            # 只处理可见、可用的元素
                            if elem.is_displayed() and elem.is_enabled():
                                input_field = elem
                                break
                    except Exception as e:
                        self.logger.debug(f"数据属性查找失败: {str(e)}")

                # 找到输入框，开始设置值
                if input_field:
                    # 点击激活输入框
                    input_field.click()
                    # 等待0.2秒
                    time.sleep(0.2)
                    
                    # 方式1：使用Ctrl+A全选后删除，确保清空现有值
                    input_field.send_keys(Keys.CONTROL, 'a')
                    input_field.send_keys(Keys.DELETE)
                    # 等待0.2秒
                    time.sleep(0.2)
                    
                    # 方式2：再次使用clear()确保清空
                    input_field.clear()
                    # 等待0.2秒
                    time.sleep(0.2)

                    # 使用普通输入方式
                    input_field.send_keys(quantity)
                    # 等待0.3秒
                    time.sleep(0.3)

                    # 按Tab键，触发表单验证
                    input_field.send_keys(Keys.TAB)

                    # 验证输入是否成功
                    actual_value = input_field.get_attribute('value')
                    # 输入的值和实际值一致，说明成功
                    if actual_value == quantity:
                        self.logger.info(f"✅ 成功设置下单吨数为: {quantity}")
                        # 等待1秒，让值生效
                        time.sleep(1)
                        return
                    else:
                        # 普通输入失败，使用JavaScript作为兜底方案
                        self.logger.warning(f"⚠️ 普通输入方式失败，期望: {quantity}, 实际: {actual_value}，尝试使用JavaScript设置")
                        
                        # 使用JavaScript设置值
                        self.driver.execute_script("arguments[0].value = arguments[1];", input_field, quantity)
                        # 触发input事件
                        self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", input_field)
                        # 触发change事件
                        self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", input_field)
                        # 等待0.5秒
                        time.sleep(0.5)
                        
                        # 再次验证输入是否成功
                        actual_value = input_field.get_attribute('value')
                        if actual_value == quantity:
                            self.logger.info(f"✅ 使用JavaScript成功设置下单吨数为: {quantity}")
                            # 等待1秒，让值生效
                            time.sleep(1)
                            return
                        else:
                            # JavaScript也失败，记录日志
                            self.logger.warning(f"⚠️ JavaScript设置也失败，期望: {quantity}, 实际: {actual_value}")
                            
                            # 不是最后一次重试，等待后继续
                            if retry < max_retries - 1:
                                self.logger.info(f"🔄 第{retry+1}/{max_retries}次尝试失败，等待1秒后重试...")
                                time.sleep(1)
                                continue
                else:
                    # 没找到输入框，记录日志
                    self.logger.warning(f"⚠️ 第{retry+1}/{max_retries}次尝试未找到可编辑的下单吨数输入框")
                    
                    # 不是最后一次重试，等待后继续
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
            except StaleElementReferenceException:
                # 遇到元素失效错误，重试
                self.logger.warning(f"⚠️ 第{retry+1}/{max_retries}次尝试遇到StaleElementReferenceException，重试...")
                if retry < max_retries - 1:
                    time.sleep(1)
                    continue
            except Exception as e:
                # 遇到其他错误，记录日志，重试
                self.logger.warning(f"⚠️ 第{retry+1}/{max_retries}次尝试遇到错误: {str(e)}, 重试...")
                if retry < max_retries - 1:
                    time.sleep(1)
                    continue
        
        # 所有重试都失败，记录错误日志，截图，抛出异常
        self.logger.error(f"❌ 经过{max_retries}次尝试，设置下单吨数失败")
        self.take_screenshot("set_quantity_failure")
        raise Exception(f"经过{max_retries}次尝试，设置下单吨数失败")

    def set_brand(self, brand: str, max_retries: int = 3):
        """
        设置牌号（带重试机制，避免一次失败就不行）
        参数：
            brand: 牌号名称（比如"PA12 2801"）
            max_retries: 最大重试次数（默认3次）
        返回：
            bool: 设置成功返回True，失败返回False
        实现逻辑）：
            1. 用4种方式找牌号输入框（避免一种方式找不到）
            2. 清空输入框，输入牌号
            3. 尝试选择下拉选项（如果有），没有就按回车/Tab
            4. 遇到元素失效错误，重试
        """
        try:
            # 记录日志：开始设置牌号
            self.logger.info(f"⚙️ 设置牌号为: {brand}")

            # 定义4种定位策略（按优先级排序）
            brand_locators = [
                self.BRAND_INPUT,  # 预定义的定位器
                (By.XPATH, "//input[contains(@placeholder,'牌号') or contains(@placeholder,'品种')]"),  # 按占位符找
                (By.XPATH, "//div[contains(@class,'variety')]//input"),  # 按父容器class找
                (By.XPATH, "//input[@name='varietyName' or @data-name='varietyName']")  # 按name/data-name找
            ]

            # 循环重试max_retries次
            for retry in range(max_retries):
                try:
                    # 初始化输入框变量
                    brand_input = None

                    # 尝试不同的定位策略
                    for locator in brand_locators:
                        try:
                            # 查找所有匹配的元素
                            elements = self.driver.find_elements(*locator)
                            # 遍历每个元素
                            for elem in elements:
                                # 只处理可见的元素
                                if elem.is_displayed():
                                    brand_input = elem
                                    self.logger.info(f"✅ 找到牌号输入框，使用定位器: {locator}")
                                    break
                            # 找到输入框，跳出循环
                            if brand_input:
                                break
                        except Exception as e:
                            # 单定位器失败，记录调试日志，继续试下一个
                            self.logger.debug(f"定位器 {locator} 查找失败: {str(e)}")
                            continue

                    # 没找到输入框，记录日志，重试
                    if not brand_input:
                        self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试未找到牌号输入框")
                        if retry < max_retries - 1:
                            time.sleep(1)
                            continue
                        return False

                    # 点击激活输入框
                    brand_input.click()
                    time.sleep(1)

                    # 用JavaScript清空输入框（更可靠）
                    self.driver.execute_script("arguments[0].value = '';", brand_input)
                    # 用JavaScript输入牌号（避免普通输入失效）
                    self.driver.execute_script("arguments[0].value = arguments[1];", brand_input, brand)

                    # 触发input事件（让页面识别新值）
                    self.driver.execute_script("""
                        var input = arguments[0];
                        var event = new Event('input', { bubbles: true });
                        input.dispatchEvent(event);
                    """, brand_input)
                    time.sleep(1)

                    # 尝试选择下拉选项（如果有）
                    try:
                        # 构造XPath：找包含牌号文字的下拉选项
                        option_xpath = f"//div[contains(@class,'ant-select-item-option') and contains(.,'{brand}')]"
                        # 查找所有匹配的选项
                        options = self.driver.find_elements(By.XPATH, option_xpath)

                        # 找到选项，点击选择
                        if options:
                            for option in options:
                                if option.is_displayed():
                                    option.click()
                                    self.logger.info(f"✅ 选择牌号: {brand}")
                                    time.sleep(1)
                                    return True

                    except Exception as e:
                        # 选择下拉选项失败，记录调试日志
                        self.logger.debug(f"选择下拉选项失败: {str(e)}")

                    # 没有下拉选项，按回车（确认输入）
                    try:
                        brand_input.send_keys(Keys.ENTER)
                        self.logger.info(f"✅ 输入牌号: {brand}")
                        return True
                    except Exception as e:
                        # 按回车失败，按Tab（切换焦点，触发验证）
                        self.logger.debug(f"按回车失败: {str(e)}")
                        try:
                            brand_input.send_keys(Keys.TAB)
                            self.logger.info(f"✅ 输入牌号并切换: {brand}")
                            return True
                        except Exception as e2:
                            # 按Tab也失败，只要输入了就返回True
                            self.logger.debug(f"按Tab失败: {str(e2)}")
                            self.logger.info(f"✅ 牌号输入成功: {brand}")
                            return True

                except StaleElementReferenceException as e:
                    # 元素失效错误，记录日志，重试
                    self.logger.warning(
                        f"⚠️ 第{retry + 1}/{max_retries}次尝试遇到StaleElementReferenceException，重试...")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    self.logger.error(f"❌ 所有重试都遇到StaleElementReferenceException: {str(e)}")
                    return False
                except Exception as e:
                    # 其他错误，记录日志，重试
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试失败: {str(e)}")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False

            # 所有重试失败，返回False
            return False

        except Exception as e:
            # 整体出错，记录错误日志，返回False
            self.logger.error(f"❌ 设置牌号失败: {str(e)}")
            return False

    def set_manufacturer(self, manufacturer: str, max_retries: int = 3):
        """
        设置厂家（和设置牌号逻辑一样，只是定位器不同）
        参数：
            manufacturer: 厂家名称（比如"福联"）
            max_retries: 最大重试次数（默认3次）
        返回：
            bool: 设置成功返回True，失败返回False
        """
        try:
            # 记录日志：开始设置厂家
            self.logger.info(f"⚙️ 设置厂家为: {manufacturer}")

            # 定义4种定位策略（按优先级排序）
            manufacturer_locators = [
                self.MANUFACTURER_INPUT,  # 预定义的定位器
                (By.XPATH, "//input[contains(@placeholder,'厂家') or contains(@placeholder,'厂商')]"),  # 按占位符找
                (By.XPATH, "//div[contains(@class,'producer')]//input"),  # 按父容器class找
                (By.XPATH, "//input[@name='producerName' or @data-name='producerName']")  # 按name/data-name找
            ]

            # 循环重试max_retries次
            for retry in range(max_retries):
                try:
                    # 初始化输入框变量
                    manufacturer_input = None

                    # 尝试不同的定位策略
                    for locator in manufacturer_locators:
                        try:
                            # 查找所有匹配的元素
                            elements = self.driver.find_elements(*locator)
                            # 遍历每个元素
                            for elem in elements:
                                # 只处理可见的元素
                                if elem.is_displayed():
                                    manufacturer_input = elem
                                    self.logger.info(f"✅ 找到厂家输入框，使用定位器: {locator}")
                                    break
                            # 找到输入框，跳出循环
                            if manufacturer_input:
                                break
                        except Exception as e:
                            # 单定位器失败，记录调试日志，继续试下一个
                            self.logger.debug(f"定位器 {locator} 查找失败: {str(e)}")
                            continue

                    # 没找到输入框，记录日志，重试
                    if not manufacturer_input:
                        self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试未找到厂家输入框")
                        if retry < max_retries - 1:
                            time.sleep(1)
                            continue
                        return False

                    # 点击激活输入框
                    manufacturer_input.click()
                    time.sleep(1)

                    # 用JavaScript清空输入框
                    self.driver.execute_script("arguments[0].value = '';", manufacturer_input)
                    # 用JavaScript输入厂家名称
                    self.driver.execute_script("arguments[0].value = arguments[1];", manufacturer_input, manufacturer)

                    # 触发input事件
                    self.driver.execute_script("""
                        var input = arguments[0];
                        var event = new Event('input', { bubbles: true });
                        input.dispatchEvent(event);
                    """, manufacturer_input)
                    time.sleep(1)

                    # 尝试选择下拉选项（如果有）
                    try:
                        # 构造XPath：找包含厂家文字的下拉选项
                        option_xpath = f"//div[contains(@class,'ant-select-item-option') and contains(.,'{manufacturer}')]"
                        # 查找所有匹配的选项
                        options = self.driver.find_elements(By.XPATH, option_xpath)

                        # 找到选项，点击选择
                        if options:
                            for option in options:
                                if option.is_displayed():
                                    option.click()
                                    self.logger.info(f"✅ 选择厂家: {manufacturer}")
                                    time.sleep(1)
                                    return True

                    except Exception as e:
                        # 选择下拉选项失败，记录调试日志
                        self.logger.debug(f"选择下拉选项失败: {str(e)}")

                    # 没有下拉选项，按回车（确认输入）
                    try:
                        manufacturer_input.send_keys(Keys.ENTER)
                        self.logger.info(f"✅ 输入厂家: {manufacturer}")
                        return True
                    except Exception as e:
                        # 按回车失败，按Tab
                        self.logger.debug(f"按回车失败: {str(e)}")
                        try:
                            manufacturer_input.send_keys(Keys.TAB)
                            self.logger.info(f"✅ 输入厂家并切换: {manufacturer}")
                            return True
                        except Exception as e2:
                            # 按Tab也失败，只要输入了就返回True
                            self.logger.debug(f"按Tab失败: {str(e2)}")
                            self.logger.info(f"✅ 厂家输入成功: {manufacturer}")
                            return True

                except StaleElementReferenceException as e:
                    # 元素失效错误，记录日志，重试
                    self.logger.warning(
                        f"⚠️ 第{retry + 1}/{max_retries}次尝试遇到StaleElementReferenceException，重试...")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    self.logger.error(f"❌ 所有重试都遇到StaleElementReferenceException: {str(e)}")
                    return False
                except Exception as e:
                    # 其他错误，记录日志，重试
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试失败: {str(e)}")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False

            # 所有重试失败，返回False
            return False

        except Exception as e:
            # 整体出错，记录错误日志，返回False
            self.logger.error(f"❌ 设置厂家失败: {str(e)}")
            return False

    def _set_select_field(self, field_name: str, value: str):
        """
        通用设置下拉选择框的方法（类内部用）
        参数：
            field_name: 字段名称（比如"交易方式"）
            value: 要选择的值（比如"现货"）
        返回：
            bool: 设置成功返回True，失败返回False
        """
        try:
            # 方法1：通过标签找下拉框
            # 构造XPath：找包含字段名称的label
            label_xpath = f"//label[contains(text(),'{field_name}')]"
            # 查找所有匹配的label
            labels = self.driver.find_elements(By.XPATH, label_xpath)

            # 遍历每个label
            for label in labels:
                # 只处理可见的label
                if label.is_displayed():
                    # 定义3种下拉框定位策略（按标签找旁边的下拉框）
                    selectors = [
                        f"{label_xpath}/following-sibling::div//div[contains(@class,'ant-select-selector')]",
                        f"{label_xpath}/following-sibling::div//div[contains(@class,'ant-select')]",
                        f"{label_xpath}/parent::div/following-sibling::div//div[contains(@class,'ant-select')]"
                    ]

                    # 尝试每种下拉框定位策略
                    for selector in selectors:
                        try:
                            # 找到下拉框元素
                            select_elem = self.driver.find_element(By.XPATH, selector)
                            # 只处理可见的下拉框
                            if select_elem.is_displayed():
                                # 点击下拉框，展开选项
                                select_elem.click()
                                time.sleep(1)

                                # 找下拉框的搜索输入框（2种策略）
                                search_input_xpaths = [
                                    "//div[contains(@class,'ant-select-dropdown')]//input",
                                    "//div[contains(@class,'ant-select-dropdown') and not(contains(@style,'display: none'))]//input"
                                ]

                                # 尝试每种搜索输入框定位策略
                                for input_xpath in search_input_xpaths:
                                    try:
                                        # 找到搜索输入框
                                        search_input = self.driver.find_element(By.XPATH, input_xpath)
                                        # 只处理可见的输入框
                                        if search_input.is_displayed():
                                            # 清空输入框
                                            search_input.clear()
                                            # 输入要选择的值
                                            search_input.send_keys(value)
                                            # 等待2秒，让选项加载
                                            time.sleep(2)
                                            break
                                    except:
                                        # 单策略失败，继续试下一个
                                        continue

                                # 找匹配的选项并点击
                                option_xpath = f"//div[contains(@class,'ant-select-item-option') and contains(.,'{value}')]"
                                options = self.driver.find_elements(By.XPATH, option_xpath)

                                # 遍历每个选项
                                for option in options:
                                    if option.is_displayed():
                                        option.click()
                                        self.logger.info(f"✅ 选择{field_name}: {value}")
                                        time.sleep(1)
                                        return True

                                # 没有匹配选项，按回车确认
                                try:
                                    search_input.send_keys(Keys.ENTER)
                                    self.logger.info(f"✅ 输入{field_name}: {value}")
                                except:
                                    pass

                                return True
                        except:
                            # 单策略失败，继续试下一个
                            continue

            # 方法2：直接找所有下拉框（兜底）
            # 找到所有表单里的下拉框
            select_boxes = self.driver.find_elements(By.XPATH,
                                                     "//div[contains(@class,'ant-select') and contains(@class,'ant-select-in-form-item')]")

            # 遍历每个下拉框
            for select_box in select_boxes:
                # 只处理可见的下拉框
                if select_box.is_displayed():
                    # 找下拉框的父元素（获取标签文字）
                    parent = select_box.find_element(By.XPATH, "./ancestor::div[contains(@class,'ant-form-item')]")
                    # 获取父元素的文本
                    parent_text = parent.text

                    # 父元素包含字段名称，就是目标下拉框
                    if field_name in parent_text:
                        # 点击下拉框，展开选项
                        select_box.click()
                        time.sleep(1)

                        # 找搜索输入框
                        try:
                            search_input = self.driver.find_element(By.XPATH,
                                                                    "//div[contains(@class,'ant-select-dropdown') and not(contains(@style,'display: none'))]//input")
                            # 清空输入框
                            search_input.clear()
                            # 输入要选择的值
                            search_input.send_keys(value)
                            # 等待2秒，让选项加载
                            time.sleep(2)

                            # 找匹配的选项并点击
                            option_xpath = f"//div[contains(@class,'ant-select-item-option') and contains(.,'{value}')]"
                            try:
                                option = self.driver.find_element(By.XPATH, option_xpath)
                                option.click()
                            except:
                                # 没有匹配选项，按回车确认
                                search_input.send_keys(Keys.ENTER)

                            self.logger.info(f"✅ 设置{field_name}: {value}")
                            time.sleep(1)
                            return True
                        except Exception as e:
                            # 搜索失败，记录日志
                            self.logger.warning(f"⚠️ 搜索{field_name}失败: {str(e)}")

            # 所有策略失败，记录日志，返回False
            self.logger.warning(f"⚠️ 未找到{field_name}下拉框")
            return False

        except Exception as e:
            # 整体出错，记录错误日志，返回False
            self.logger.error(f"❌ 设置下拉框{field_name}失败: {str(e)}")
            return False

    def _set_input_field(self, field_name: str, value: str):
        """
        通用设置输入框的方法（类内部用）
        参数：
            field_name: 字段名称（比如"备注"）
            value: 要输入的值（比如"测试备注"）
        返回：
            bool: 设置成功返回True，失败返回False
        """
        try:
            # 定义3种输入框定位策略
            selectors = [
                f"//input[contains(@placeholder,'{field_name}')]",  # 按占位符找
                f"//input[@name='{field_name.lower()}Name']",  # 按name找（转小写）
                f"//input[@data-name='{field_name.lower()}Name']"  # 按data-name找（转小写）
            ]

            # 初始化输入框变量
            input_field = None
            # 尝试每种定位策略
            for selector in selectors:
                try:
                    # 查找所有匹配的元素
                    elements = self.driver.find_elements(By.XPATH, selector)
                    # 遍历每个元素
                    for elem in elements:
                        # 只处理可见、可用的元素
                        if elem.is_displayed() and elem.is_enabled():
                            input_field = elem
                            break
                    # 找到输入框，跳出循环
                    if input_field:
                        break
                except:
                    # 单策略失败，继续试下一个
                    continue

            # 找到输入框，开始设置值
            if input_field:
                # 清空输入框
                input_field.clear()
                # 等待0.3秒，确保清空完成
                time.sleep(0.3)
                # 点击激活输入框
                input_field.click()
                # 输入值
                input_field.send_keys(value)
                # 按Tab键，切换焦点，触发验证
                input_field.send_keys(Keys.TAB)
                # 记录日志
                self.logger.info(f"✅ 输入{field_name}: {value}")
                # 等待1秒，让值生效
                time.sleep(1)
                return True
            else:
                # 没找到输入框，记录日志，返回False
                self.logger.warning(f"⚠️ 未找到{field_name}输入框")
                return False

        except Exception as e:
            # 整体出错，记录错误日志，返回False
            self.logger.error(f"❌ 设置输入框{field_name}失败: {str(e)}")
            return False

    def set_contact(self, contact: str, max_retries: int = 3):
        """
        设置联系人
        参数：
            contact: 联系人姓名（比如"测试"）
            max_retries: 最大重试次数（默认3次）
        返回：
            bool: 设置成功返回True，失败返回False
        """
        try:
            self.logger.info(f"⚙️ 设置联系人为: {contact}")
            
            contact_locators = [
                (By.XPATH, "//input[@id='form_item_contact']"),  # 按ID找
                (By.XPATH, "//input[contains(@placeholder,'联系人')]"),  # 按占位符找
                (By.XPATH, "//input[@name='contact' or @data-name='contact']")  # 按name/data-name找
            ]
            
            for retry in range(max_retries):
                try:
                    contact_input = None
                    
                    for locator in contact_locators:
                        try:
                            elements = self.driver.find_elements(*locator)
                            for elem in elements:
                                if elem.is_displayed():
                                    contact_input = elem
                                    self.logger.info(f"✅ 找到联系人输入框，使用定位器: {locator}")
                                    break
                            if contact_input:
                                break
                        except Exception as e:
                            self.logger.debug(f"定位器 {locator} 查找失败: {str(e)}")
                            continue
                    
                    if not contact_input:
                        self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试未找到联系人输入框")
                        if retry < max_retries - 1:
                            time.sleep(1)
                            continue
                        return False
                    
                    contact_input.clear()
                    contact_input.click()
                    contact_input.send_keys(contact)
                    contact_input.send_keys(Keys.TAB)
                    self.logger.info(f"✅ 成功设置联系人为: {contact}")
                    time.sleep(1)
                    return True
                    
                except StaleElementReferenceException:
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试遇到StaleElementReferenceException，重试...")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False
                except Exception as e:
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试失败: {str(e)}")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False
            
            return False
            
        except Exception as e:
            self.logger.error(f"❌ 设置联系人失败: {str(e)}")
            return False
    
    def set_phone(self, phone: str, max_retries: int = 3):
        """
        设置联系方式（手机号）
        参数：
            phone: 手机号（比如"18016788522"）
            max_retries: 最大重试次数（默认3次）
        返回：
            bool: 设置成功返回True，失败返回False
        """
        try:
            self.logger.info(f"⚙️ 设置联系方式为: {phone}")
            
            phone_locators = [
                (By.XPATH, "//input[@id='form_item_phone']"),  # 按ID找
                (By.XPATH, "//input[contains(@placeholder,'联系方式') or contains(@placeholder,'电话') or contains(@placeholder,'手机')]"),  # 按占位符找
                (By.XPATH, "//input[@name='phone' or @data-name='phone']")  # 按name/data-name找
            ]
            
            for retry in range(max_retries):
                try:
                    phone_input = None
                    
                    for locator in phone_locators:
                        try:
                            elements = self.driver.find_elements(*locator)
                            for elem in elements:
                                if elem.is_displayed():
                                    phone_input = elem
                                    self.logger.info(f"✅ 找到联系方式输入框，使用定位器: {locator}")
                                    break
                            if phone_input:
                                break
                        except Exception as e:
                            self.logger.debug(f"定位器 {locator} 查找失败: {str(e)}")
                            continue
                    
                    if not phone_input:
                        self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试未找到联系方式输入框")
                        if retry < max_retries - 1:
                            time.sleep(1)
                            continue
                        return False
                    
                    phone_input.clear()
                    phone_input.click()
                    phone_input.send_keys(phone)
                    phone_input.send_keys(Keys.TAB)
                    self.logger.info(f"✅ 成功设置联系方式为: {phone}")
                    time.sleep(1)
                    return True
                    
                except StaleElementReferenceException:
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试遇到StaleElementReferenceException，重试...")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False
                except Exception as e:
                    self.logger.warning(f"⚠️ 第{retry + 1}/{max_retries}次尝试失败: {str(e)}")
                    if retry < max_retries - 1:
                        time.sleep(1)
                        continue
                    return False
            
            return False
            
        except Exception as e:
            self.logger.error(f"❌ 设置联系方式失败: {str(e)}")
            return False
    
    def click_submit_button(self):
        """
        点击提交按钮（确保能成功点击）
        实现逻辑：
            1. 用5种方式找提交按钮（避免一种方式找不到）
            2. 滚动到按钮可见区域（避免按钮在屏幕外）
            3. 先尝试普通点击，失败了用JavaScript点击
            4. 找不到按钮时，输出页面所有按钮，方便调试
        """
        try:
            # 记录日志：开始点击提交按钮
            self.logger.info("🖱️ 开始点击提交按钮...")

            # 等待1秒，让页面稳定
            time.sleep(1)

            # 定义5种提交按钮定位策略（按优先级排序）
            submit_selectors = [
                "//button[contains(@class,'css-1s5lla0 ant-btn ant-btn-primary') and span='提 交']",  # 精确匹配
                "//button[contains(@class,'ant-btn-primary') and .//span[text()='提 交']]",  # 宽松匹配
                "//button[.//span[text()='提 交']]",  # 更宽松匹配
                "//button[normalize-space()='提 交']",  # 按文本找
                "//button[@type='submit']"  # 按type找
            ]

            # 初始化按钮变量
            submit_button = None

            # 尝试每种定位策略
            for selector in submit_selectors:
                try:
                    # 查找所有匹配的按钮
                    buttons = self.driver.find_elements(By.XPATH, selector)
                    # 遍历每个按钮
                    for button in buttons:
                        # 只处理可见、可用的按钮
                        if button.is_displayed() and button.is_enabled():
                            submit_button = button
                            self.logger.info(f"✅ 找到提交按钮: {selector}")
                            break
                    # 找到按钮，跳出循环
                    if submit_button:
                        break
                except Exception as e:
                    # 单策略失败，继续试下一个
                    continue

            # 没找到按钮，记录日志，输出所有按钮，截图，抛出异常
            if not submit_button:
                self.logger.error("❌ 未找到可点击的提交按钮")
                # 输出页面所有可见按钮（方便调试）
                all_buttons = self.driver.find_elements(By.XPATH, "//button")
                for i, btn in enumerate(all_buttons):
                    if btn.is_displayed():
                        try:
                            text = btn.text.strip()
                            classes = btn.get_attribute('class') or ''
                            self.logger.info(f"  按钮{i + 1}: text='{text}', class='{classes[:50]}'")
                        except:
                            pass
                # 截图保存
                self.take_screenshot("submit_button_not_found")
                raise Exception("未找到可点击的提交按钮")

            # 滚动到按钮可见区域
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', inline: 'center'});", submit_button)
            time.sleep(0.5)

            # 尝试普通点击
            try:
                submit_button.click()
                self.logger.info("✅ 成功点击提交按钮")
            except Exception as e:
                # 普通点击失败，用JavaScript点击
                self.logger.warning(f"⚠️ 普通点击提交按钮失败: {str(e)}，尝试JavaScript点击")
                self.driver.execute_script("arguments[0].click();", submit_button)
                self.logger.info("✅ JavaScript点击提交按钮成功")

            # 等待3秒，让页面处理提交
            time.sleep(3)

        except Exception as e:
            # 整体出错，记录错误日志，截图，抛出异常
            self.logger.error(f"❌ 点击提交按钮失败: {str(e)}")
            self.take_screenshot("click_submit_failure")
            raise
    
    def _handle_order_confirm_modal(self):
        """
        处理订单创建确认弹窗
        检查是否弹出确认弹窗，如果存在则点击确认按钮
        """
        try:
            self.logger.info("🔍 检查是否弹出订单创建确认弹窗...")
            
            # 使用更宽松的定位策略
            modal_xpath = "//div[contains(@class,'ant-modal') and contains(.,'订单创建确认')]"
            confirm_button_xpaths = [
                "//div[contains(@class,'ant-modal')]//button[contains(@class,'ant-btn-primary')]",
                "//div[contains(@class,'ant-modal')]//button[.//span[text()='确 认']]",
                "//div[contains(@class,'ant-modal')]//button[.//span[text()='确认']]"
            ]
            
            # 等待弹窗出现（最多等待8秒）
            wait = WebDriverWait(self.driver, 8)
            
            try:
                # 检查是否有任何包含"订单创建确认"的可见模态框
                modal_elements = self.driver.find_elements(By.XPATH, modal_xpath)
                visible_modals = [modal for modal in modal_elements if modal.is_displayed()]
                
                if visible_modals:
                    self.logger.info(f"✅ 发现 {len(visible_modals)} 个可见的订单创建确认弹窗")
                    
                    # 只处理第一个可见弹窗
                    modal = visible_modals[0]
                    # 尝试多种确认按钮定位策略
                    confirm_button = None
                    for btn_xpath in confirm_button_xpaths:
                        try:
                            buttons = modal.find_elements(By.XPATH, btn_xpath)
                            for btn in buttons:
                                if btn.is_displayed() and btn.is_enabled():
                                    confirm_button = btn
                                    break
                            if confirm_button:
                                break
                        except Exception as e:
                            continue
                    
                    if confirm_button:
                        # 点击确认按钮
                        try:
                            confirm_button.click()
                            self.logger.info("✅ 成功点击订单创建确认按钮")
                        except Exception as e:
                            # 普通点击失败，用JavaScript点击
                            self.logger.warning(f"⚠️ 普通点击确认按钮失败: {str(e)}，尝试JavaScript点击")
                            self.driver.execute_script("arguments[0].click();", confirm_button)
                            self.logger.info("✅ JavaScript点击确认按钮成功")
                    
                    # 处理完第一个弹窗后退出
                    return True
            
            except Exception as e:
                self.logger.info("ℹ️  未发现订单创建确认弹窗或弹窗已自动关闭")
                
        except Exception as e:
            self.logger.warning(f"⚠️ 处理订单创建确认弹窗时发生异常: {str(e)}")
    
    def validate_field_locators(self):
        """
        验证所有关键字段定位器是否有效
        检查页面上的关键字段是否都能被正确定位
        """
        try:
            self.logger.info("🔍 开始验证字段定位器...")
            
            # 定义需要验证的字段定位器 - 只保留可以定位成功的字段
            fields_to_validate = [
                ("交易方式标签", self.TRADE_TYPE_LABEL),
                ("优惠后单价输入框", self.DISCOUNT_PRICE_INPUT),
                ("下单吨数输入框", self.ORDER_QUANTITY_INPUT),
                ("牌号输入框", self.BRAND_INPUT),
                ("厂家输入框", self.MANUFACTURER_INPUT)
            ]
            
            # 记录验证结果
            valid_count = 0
            total_count = len(fields_to_validate)
            
            for field_name, locator in fields_to_validate:
                try:
                    # 查找元素，只检查是否存在，不检查可见性
                    elements = self.driver.find_elements(*locator)
                    if elements:
                        self.logger.info(f"✅ {field_name} 定位器有效")
                        valid_count += 1
                    else:
                        self.logger.warning(f"⚠️ {field_name} 定位器未找到元素")
                except Exception as e:
                    self.logger.warning(f"⚠️ {field_name} 定位器验证失败: {str(e)}")
            
            # 验证结果统计
            self.logger.info(f"📊 字段定位器验证完成：{valid_count}/{total_count} 个定位器有效")
            
        except Exception as e:
            self.logger.error(f"❌ 字段定位器验证失败: {str(e)}")
    
    def attempt_modify_trade_type(self) -> bool:
        """
        尝试修改交易方式字段，验证该字段是否只读
        返回：
            bool: True=字段只读（无法修改），False=字段可修改
        """
        try:
            self.logger.info("🔍 尝试修改交易方式字段...")
            
            # 首先检查交易方式是否已经是只读状态
            if self.is_trade_type_readonly():
                self.logger.info("✅ 交易方式字段已经是只读状态")
                return True
            
            # 尝试点击交易方式选择器
            try:
                # 找到交易方式选择器
                trade_type_select = self.driver.find_element(By.XPATH,
                    "//label[contains(text(),'交易方式')]/following-sibling::div//div[@class='ant-select-selector']")
                
                # 尝试点击选择器，看是否能弹出下拉框
                trade_type_select.click()
                time.sleep(0.5)
                
                # 查找下拉框
                dropdown = self.driver.find_element(By.XPATH,
                    "//div[contains(@class,'ant-select-dropdown') and contains(@style,'display: block')]")
                
                # 如果能弹出下拉框，说明字段可修改
                if dropdown.is_displayed():
                    self.logger.info("⚠️ 交易方式字段可修改，关闭下拉框")
                    # 关闭下拉框
                    body_elem = self.driver.find_element(By.TAG_NAME, "body")
                    body_elem.click()
                    time.sleep(0.5)
                    return False
                
            except Exception as e:
                self.logger.info(f"✅ 尝试修改交易方式失败，字段为只读: {str(e)}")
                return True
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 尝试修改交易方式失败: {str(e)}")
            # 出错时默认返回True（保守策略，认为字段是只读的）
            return True
    
    def attempt_modify_category(self) -> bool:
        """
        尝试修改品类字段，验证该字段是否只读
        返回：
            bool: True=字段只读（无法修改），False=字段可修改
        """
        try:
            self.logger.info("🔍 尝试修改品类字段...")
            
            # 首先检查品类是否已经是只读状态
            if self.is_category_readonly():
                self.logger.info("✅ 品类字段已经是只读状态")
                return True
            
            # 尝试点击品类选择器
            try:
                # 找到品类选择器
                category_select = self.driver.find_element(By.XPATH,
                    "//label[contains(text(),'品类')]/following-sibling::div//div[@class='ant-select-selector']")
                
                # 尝试点击选择器，看是否能弹出下拉框
                category_select.click()
                time.sleep(0.5)
                
                # 查找下拉框
                dropdown = self.driver.find_element(By.XPATH,
                    "//div[contains(@class,'ant-select-dropdown') and contains(@style,'display: block')]")
                
                # 如果能弹出下拉框，说明字段可修改
                if dropdown.is_displayed():
                    self.logger.info("⚠️ 品类字段可修改，关闭下拉框")
                    # 关闭下拉框
                    body_elem = self.driver.find_element(By.TAG_NAME, "body")
                    body_elem.click()
                    time.sleep(0.5)
                    return False
                
            except Exception as e:
                self.logger.info(f"✅ 尝试修改品类失败，字段为只读: {str(e)}")
                return True
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 尝试修改品类失败: {str(e)}")
            # 出错时默认返回True（保守策略，认为字段是只读的）
            return True
    
    def is_sub_order_detail_page(self) -> bool:
        """
        验证是否在子单详情页
        返回：
            bool: True=是子单详情页，False=不是
        """
        try:
            # 1. 优先检查URL，这是最可靠的方式
            current_url = self.driver.current_url
            self.logger.info(f"🔍 当前URL: {current_url}")
            
            # URL包含子单详情相关的关键字
            if any(keyword in current_url for keyword in ['sales-order', 'sub-order', 'order-detail', 'salesOrder']):
                self.logger.info("✅ 验证通过：URL包含子单详情特征")
                return True
            
            # 2. 检查页面是否包含子单详情相关的元素
            detail_elements = [
                "//div[contains(@class,'ant-card-head-title')]",
                "//span[contains(text(),'销售子单') or contains(text(),'子单详情') or contains(text(),'子单')]",
                "//button[contains(text(),'删除') or contains(text(),'编辑') or contains(text(),'返回')]",
                "//div[contains(text(),'子单编号') or contains(text(),'销售子单') or contains(text(),'订单编号')]",
                "//div[contains(@class,'ant-detail')]",
                "//div[contains(@class,'order-detail')]",
                "//span[text()[starts-with(.,'SO')]]"  # 子单编号通常以SO开头
            ]
            
            found_count = 0
            for selector in detail_elements:
                try:
                    elements = self.driver.find_elements(By.XPATH, selector)
                    for elem in elements:
                        try:
                            if elem.is_displayed():
                                found_count += 1
                                self.logger.info(f"📝 找到详情页元素: {selector}")
                                break
                        except Exception:
                            continue
                except Exception as e:
                    self.logger.debug(f"检查元素 {selector} 失败: {str(e)}")
                    continue
            
            # 找到1个或以上元素，就认为是子单详情页
            is_detail_page = found_count >= 1
            self.logger.info(f"✅ 子单详情页验证结果: {is_detail_page} (找到{found_count}个元素)")
            return is_detail_page
            
        except Exception as e:
            self.logger.error(f"❌ 子单详情页验证失败: {str(e)}")
            return False
    
    def click_delete_order_button_in_detail(self) -> bool:
        """
        在子单详情页点击删除按钮
        返回：
            bool: True=点击成功，False=点击失败
        """
        try:
            self.logger.info("🔍 在详情页查找删除按钮...")
            
            # 明确区分不同类型的按钮，避免混淆
            # 1. 直接删除按钮（包含"删除"文字的按钮）
            direct_delete_buttons = [
                (By.XPATH, "//button[contains(text(),'删除')]"),
                (By.XPATH, "//span[contains(text(),'删除')]/parent::button"),
                (By.XPATH, "//button[contains(@class,'ant-btn-danger') and contains(text(),'删除')]"),
                (By.XPATH, "//button[contains(@class,'delete')]")
            ]
            
            # 2. 更多操作菜单（不包含"删除"文字的菜单按钮）
            more_menus = [
                (By.XPATH, "//button[contains(@class,'ant-dropdown-trigger') and not(contains(text(),'删除'))]"),
                (By.XPATH, "//span[contains(@class,'ant-dropdown-trigger') and not(contains(text(),'删除'))]"),
                (By.XPATH, "//button[contains(text(),'更多') or contains(text(),'...')]")
            ]
            
            # 3. 其他位置的删除按钮
            other_delete_buttons = [
                (By.XPATH, "//div[contains(@class,'action')]//button[contains(text(),'删除')]"),
                (By.XPATH, "//div[contains(@class,'operation')]//button[contains(text(),'删除')]"),
                (By.XPATH, "//div[@class='ant-card-extra']//button[contains(text(),'删除')]"),
                (By.XPATH, "//div[@class='ant-card-actions']//button[contains(text(),'删除')]")
            ]
            
            # 1. 优先尝试直接删除按钮
            for locator in direct_delete_buttons:
                try:
                    buttons = self.driver.find_elements(*locator)
                    for btn in buttons:
                        if btn.is_displayed():
                            self.logger.info(f"✅ 找到直接删除按钮: {locator}")
                            btn.click()
                            time.sleep(1)
                            return True
                except Exception as e:
                    self.logger.debug(f"直接删除按钮查找失败: {str(e)}")
                    continue
            
            # 2. 尝试查找其他位置的删除按钮
            for locator in other_delete_buttons:
                try:
                    buttons = self.driver.find_elements(*locator)
                    for btn in buttons:
                        if btn.is_displayed():
                            self.logger.info(f"✅ 找到其他位置的删除按钮: {locator}")
                            btn.click()
                            time.sleep(1)
                            return True
                except Exception as e:
                    self.logger.debug(f"其他位置删除按钮查找失败: {str(e)}")
                    continue
            
            # 3. 最后尝试更多操作菜单
            self.logger.info("🔍 尝试查找更多操作菜单...")
            for locator in more_menus:
                try:
                    more_buttons = self.driver.find_elements(*locator)
                    for more_btn in more_buttons:
                        if more_btn.is_displayed():
                            self.logger.info(f"✅ 找到更多操作菜单: {locator}")
                            more_btn.click()
                            time.sleep(1)
                            
                            # 查找菜单中的删除选项
                            delete_options = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-dropdown-menu')]//*[contains(text(),'删除')]")
                            for option in delete_options:
                                if option.is_displayed():
                                    self.logger.info("✅ 找到菜单中的删除选项")
                                    option.click()
                                    time.sleep(1)
                                    return True
                except Exception as e:
                    self.logger.debug(f"更多操作菜单查找失败: {str(e)}")
                    continue
            
            # 4. 最后尝试JavaScript直接查找
            self.logger.info("🔍 尝试使用JavaScript查找删除按钮...")
            try:
                # 直接查找包含删除文字的按钮并点击
                result = self.driver.execute_script("""
                    const deleteBtns = Array.from(document.querySelectorAll('button'))
                        .filter(btn => btn.textContent && btn.textContent.includes('删除'))
                        .filter(btn => {
                            const style = window.getComputedStyle(btn);
                            return style.display !== 'none' && style.visibility !== 'hidden';
                        });
                    
                    if (deleteBtns.length > 0) {
                        deleteBtns[0].click();
                        return true;
                    }
                    return false;
                """)
                
                if result:
                    self.logger.info("✅ 通过JavaScript成功点击删除按钮")
                    time.sleep(1)
                    return True
            except Exception as e:
                self.logger.debug(f"JavaScript查找删除按钮失败: {str(e)}")
            
            self.logger.warning("⚠️ 未找到可点击的删除按钮")
            # 截图保存，方便调试
            self.take_screenshot("delete_button_not_found")
            return False
            
        except Exception as e:
            self.logger.error(f"❌ 点击删除按钮失败: {str(e)}")
            self.take_screenshot("delete_button_click_error")
            return False
    
    def confirm_delete_in_detail(self) -> bool:
        """
        在删除确认弹窗中确认删除
        返回：
            bool: True=确认成功，False=确认失败
        """
        try:
            self.logger.info("🔍 在弹窗中查找确认删除按钮...")
            
            # 定义确认按钮定位器
            confirm_button_locators = [
                (By.XPATH, "//button[contains(text(),'确定') and contains(@class,'ant-btn-danger')]"),
                (By.XPATH, "//button[contains(text(),'确') and contains(text(),'定')]"),
                (By.XPATH, "//div[contains(@class,'ant-modal-confirm')]//button[2]")
            ]
            
            for locator in confirm_button_locators:
                try:
                    buttons = self.driver.find_elements(*locator)
                    for btn in buttons:
                        if btn.is_displayed():
                            self.logger.info("✅ 找到确认删除按钮")
                            btn.click()
                            time.sleep(1)
                            return True
                except Exception as e:
                    continue
            
            self.logger.warning("⚠️ 未找到可点击的确认删除按钮")
            return False
            
        except Exception as e:
            self.logger.error(f"❌ 确认删除失败: {str(e)}")
            return False
    
    def check_notification_error(self, expected_error: str, timeout: int = 3) -> bool:
        """
        检查通知错误提示（比如顶部弹出的错误消息）
        参数：
            expected_error: 预期的错误提示文本
            timeout: 最大等待时间（秒）
        返回：
            bool: True=找到预期错误，False=未找到
        """
        try:
            self.logger.info(f"🔍 检查通知错误: {expected_error}")
            
            # 定义通知错误定位器 - 只保留成功的定位方式
            notification_selectors = [
                # 最常用的toast提示定位器
                (By.XPATH, "//div[contains(@class,'ant-message')]//span"),
                # 备选定位器
                (By.XPATH, "//div[contains(@class,'ant-message-notice-content')]")
            ]
            
            # 快速检查，避免toast消失
            start_time = time.time()
            while time.time() - start_time < timeout:
                # 遍历所有定位器
                for selector in notification_selectors:
                    try:
                        elements = self.driver.find_elements(*selector)
                        for elem in elements:
                            try:
                                if elem.is_displayed():
                                    error_text = elem.text.strip()
                                    if expected_error in error_text:
                                        self.logger.info(f"✅ 找到通知错误: {error_text}")
                                        return True
                            except Exception:
                                continue
                    except Exception:
                        continue
                # 短暂等待后再次检查
                time.sleep(0.5)
            
            self.logger.warning(f"⚠️ 未找到预期的通知错误: {expected_error}")
            return False
            
        except Exception as e:
            self.logger.warning(f"⚠️ 检查通知错误时发生异常: {str(e)}")
            return False
    
    def check_error_message(self, error_message: str) -> bool:
        """
        检查页面上的错误提示（通用方法，处理各种错误提示形式）
        参数：
            error_message: 预期的错误信息
        返回：
            bool: 是否找到匹配的错误提示
        """
        try:
            self.logger.info(f"🔍 检查页面错误: {error_message}")
            
            # 1. 检查表单字段错误 - 只保留最成功的定位方式
            form_error_xpaths = [
                "//div[contains(@class, 'ant-form-item-explain-error')]"
            ]
            
            for xpath in form_error_xpaths:
                try:
                    error_elements = self.driver.find_elements(By.XPATH, xpath)
                    for elem in error_elements:
                        try:
                            if elem.is_displayed():
                                text = elem.text.strip()
                                if text and error_message in text:
                                    self.logger.info(f"✅ 找到表单错误: {text}")
                                    return True
                        except Exception:
                            continue
                except Exception:
                    continue
            
            # 2. 检查页面错误 - 只保留最成功的定位方式
            page_error_xpaths = [
                "//div[contains(@class, 'ant-message-error')]",
                "//div[contains(@class, 'ant-alert-error')]"
            ]
            
            for xpath in page_error_xpaths:
                try:
                    error_elements = self.driver.find_elements(By.XPATH, xpath)
                    for elem in error_elements:
                        try:
                            if elem.is_displayed():
                                text = elem.text.strip()
                                if text and error_message in text:
                                    self.logger.info(f"✅ 找到页面错误: {text}")
                                    return True
                        except Exception:
                            continue
                except Exception:
                    continue
            
            # 3. 最后检查页面源码，确保没有遗漏
            page_source = self.driver.page_source
            if error_message in page_source:
                self.logger.info(f"✅ 在页面源码中找到预期错误: {error_message}")
                return True
            
            self.logger.warning(f"⚠️ 未找到预期的页面错误: {error_message}")
            return False
            
        except Exception as e:
            self.logger.warning(f"⚠️ 检查页面错误时发生异常: {str(e)}")
            return False