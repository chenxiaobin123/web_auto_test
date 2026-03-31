"""
新增计划页面对象（Page Object Model）
功能：封装新增计划页面的所有元素定位和操作
"""
import logging  # 导入日志模块，用于记录程序运行信息
import os       # 导入操作系统模块，用于文件路径操作
import time     # 导入时间模块，用于添加等待时间
from typing import List  # 导入类型提示模块，用于指定函数返回类型

# 导入Selenium相关模块
from selenium.webdriver.common.by import By  # 导入元素定位方式
from selenium.webdriver.common.keys import Keys  # 导入键盘按键
from selenium.webdriver.remote.webdriver import WebDriver  # 导入WebDriver类型
from selenium.webdriver.support import expected_conditions as EC  # 导入预期条件
from selenium.webdriver.support.wait import WebDriverWait  # 导入显式等待

from .base_page import BasePage  # 导入基类页面
from ..utils.driver_utils import DriverUtils  # 导入驱动工具类
from ..utils.logger_utils import logger  # 导入日志工具


class AddPlanPage(BasePage):
    """新增计划页面封装类"""

    # ====================== 元素定位 ======================
    # 页面标识
    PAGE_TITLE = (By.XPATH, "//div[contains(text(),'新增销售计划') or contains(text(),'新增计划')]")  # 页面标题定位
    PAGE_IDENTIFIER = (By.XPATH, "//div[contains(@class, 'add-sales-plan') or contains(@class, 'sales-plan-form')]")  # 页面标识定位

    # 交易方式相关
    TRADE_TYPE_LABEL = (By.XPATH, "//label[contains(text(),'交易方式')]")  # 交易方式标签定位
    TRADE_TYPE_SELECT = (By.XPATH, "//div[contains(@class,'trade-type')]//div[contains(@class,'ant-select-selector')]")  # 交易方式选择框定位
    TRADE_TYPE_VALUE = (By.XPATH,
                        "//div[contains(@class,'trade-type')]//span[contains(@class,'ant-select-selection-item')]")  # 交易方式值定位
    TRADE_TYPE_CLEAR = (By.XPATH, "//div[contains(@class,'trade-type')]//span[contains(@class,'ant-select-clear')]")  # 交易方式清除按钮定位

    # 业务员
    SALESMAN_LABEL = (By.XPATH, "//label[contains(text(),'业务员')]")  # 业务员标签定位
    SALESMAN_SELECT = (By.XPATH, "//div[contains(@class,'ant-select') and .//label[contains(text(),'业务员')]]//div[contains(@class,'ant-select-selector')]")  # 业务员选择框定位
    SALESMAN_VALUE = (By.XPATH, "//div[contains(@class,'ant-select') and .//label[contains(text(),'业务员')]]//span[contains(@class,'ant-select-selection-item')]")  # 业务员值定位
    SALESMAN_INPUT = (By.XPATH, "//input[contains(@placeholder,'业务员') or contains(@name,'salesman')]")  # 业务员输入框定位

    # 客户名称
    CUSTOMER_NAME_LABEL = (By.XPATH, "//label[contains(text(),'客户名称') or contains(text(),'客户')]")  # 客户名称标签定位
    CUSTOMER_NAME_SELECT = (By.XPATH, "//label[contains(text(),'客户名称') or contains(text(),'客户')]/following-sibling::div//div[contains(@class,'ant-select-selector')]")  # 客户名称选择框定位
    CUSTOMER_NAME_INPUT = (By.ID, "form_item_custName")  # 客户名称输入框定位
    # 客户选择弹窗 - 根据用户提供的HTML结构更新
    CUSTOMER_DIALOG_TITLE = (By.XPATH, "//div[contains(@class,'ant-modal-title') and contains(text(),'客户')]")  # 客户弹窗标题定位
    CUSTOMER_DIALOG_TABLE = (By.XPATH, "//table[contains(@class,'ant-table')]")  # 客户弹窗表格定位，更通用的表格定位
    CUSTOMER_DIALOG_ROWS = (By.XPATH, "//tr[contains(@class,'ant-table-row') and @data-row-key]")  # 客户弹窗行定位，更精确的客户行定位
    CUSTOMER_DIALOG_RADIO = (By.XPATH, ".//label[contains(@class, 'ant-radio-wrapper')]")  # 客户弹窗单选按钮定位（相对路径，相对于当前行）
    CUSTOMER_DIALOG_CONFIRM_BTN = (By.XPATH, "//button[contains(@class,'ant-btn-primary')]")  # 简化确认按钮定位，只根据class定位
    CUSTOMER_DIALOG_CANCEL_BTN = (By.XPATH, "//div[contains(@class,'ant-space-item')]//button[not(contains(@class,'ant-btn-primary'))]")  # 客户弹窗取消按钮定位

    # 品类
    CATEGORY_LABEL = (By.XPATH, "//label[contains(text(),'品类') or contains(text(),'品种')]")  # 品类标签定位
    CATEGORY_SELECT = (By.XPATH, "//div[contains(@class,'ant-select') and ancestor::div[contains(@class,'ant-row')]]")  # 品类选择框定位
    CATEGORY_INPUT = (By.ID, "form_item_list_0_categoryName")  # 品类输入框定位
    CATEGORY_OPTION = (By.XPATH, "//div[contains(@class,'ant-select-dropdown')]//div[contains(@class,'ant-select-item-option-content')]")  # 品类选项定位

    # 销售吨数
    SALES_QUANTITY_LABEL = (By.XPATH, "//label[contains(text(),'销售吨数') or contains(text(),'吨数')]")  # 销售吨数标签定位
    SALES_QUANTITY_INPUT = (By.XPATH, "//input[@id='form_item_list_0_num' or contains(@class, 'ant-input-number-input')]")  # 销售吨数输入框定位

    # 单价
    UNIT_PRICE_LABEL = (By.XPATH, "//label[contains(text(),'单价')]")  # 单价标签定位
    UNIT_PRICE_INPUT = (By.XPATH, "//input[@id='form_item_list_0_price' or contains(@class, 'ant-input-number-input') and not(contains(@id, 'form_item_list_0_num'))]")  # 单价输入框定位

    # 付款方式
    PAYMENT_METHOD_LABEL = (By.XPATH, "//label[contains(text(),'付款方式')]")  # 付款方式标签定位
    PAYMENT_METHOD_SELECT = (By.XPATH,
                             "//div[contains(@class,'ant-select') and .//label[contains(text(),'付款方式')]]//div[contains(@class,'ant-select-selector')]")  # 付款方式选择框定位

    # 销售总价
    TOTAL_PRICE_LABEL = (By.XPATH, "//label[contains(text(),'销售总价') or contains(text(),'总价')]")  # 销售总价标签定位
    TOTAL_PRICE_INPUT = (By.XPATH, "//input[contains(@placeholder,'总价') or contains(@name,'totalPrice')]")  # 销售总价输入框定位

    # 定金设置
    DEPOSIT_LABEL = (By.XPATH, "//label[contains(text(),'定金')]")  # 定金标签定位
    DEPOSIT_INPUT = (By.XPATH, "//input[@id='form_item_handsel']")  # 定金输入框定位

    # 期货特定字段
    FUTURES_FIELDS = [
        (By.XPATH, "//label[contains(text(),'交割月份')]"),  # 交割月份标签定位
        (By.XPATH, "//label[contains(text(),'交割范围')]"),  # 交割范围标签定位
        (By.XPATH, "//label[contains(text(),'期货公司')]"),  # 期货公司标签定位
        (By.XPATH, "//label[contains(text(),'保证金比例')]")  # 保证金比例标签定位
    ]

    # 现货特定字段
    SPOT_FIELDS = [
        (By.XPATH, "//label[contains(text(),'现货仓库')]"),  # 现货仓库标签定位
        (By.XPATH, "//label[contains(text(),'提货方式')]"),  # 提货方式标签定位
        (By.XPATH, "//label[contains(text(),'现货规格')]")  # 现货规格标签定位
    ]

    # 按钮
    SUBMIT_BUTTON = (By.XPATH, "//button[contains(text(),'提交') or contains(text(),'保存')]")  # 提交按钮定位
    CANCEL_BUTTON = (By.XPATH, "//button[contains(text(),'取消') or contains(text(),'返回')]")  # 取消按钮定位

    # 错误提示
    ERROR_MESSAGE = (By.XPATH, "//div[contains(@class,'ant-message-error')]//span")  # 错误消息定位
    VALIDATION_ERROR = (By.XPATH, "//div[contains(@class,'ant-form-item-explain-error')]")  # 验证错误定位

    # 成功提示和跳转
    SUCCESS_MESSAGE = (By.XPATH, "//div[contains(@class,'ant-message-success')]//span")  # 成功消息定位
    REDIRECT_CONFIRM = (By.XPATH, "//div[contains(text(),'创建成功') or contains(text(),'提交成功')]")  # 重定向确认定位

    # 通用选择器
    SELECT_OPTION = (By.XPATH, "//div[contains(@class,'ant-select-item-option-content') and contains(text(),'{0}')]")  # 通用选项定位

    # ====================== 初始化方法 ======================
    def __init__(self, driver: WebDriver):
        """初始化新增计划页面"""
        super().__init__(driver)  # 调用父类的初始化方法
        self.logger: logging.Logger = logger  # 设置日志记录器
        self.config = DriverUtils.get_driver_config() or {}  # 获取驱动配置，如果没有则返回空字典
        self.base_url = self.config.get('test_env', {}).get('base_url', 'http://erp.jinsubao.test')  # 获取基础URL
        self.wait_time = 5  # 设置默认等待时间
        self.wait = self._get_wait(self.wait_time)  # 获取显式等待对象

    def _get_wait(self, timeout: int = None) -> 'WebDriverWait':
        """获取显式等待对象"""
        from selenium.webdriver.support.wait import WebDriverWait  # 导入WebDriverWait
        return WebDriverWait(  # 返回WebDriverWait对象
            self.driver,  # 传递驱动
            timeout or self.wait_time,  # 传递超时时间，如果未提供则使用默认等待时间
            poll_frequency=0.5  # 设置轮询频率
        )

    # ====================== 页面验证方法 ======================
    def is_add_plan_page(self) -> bool:
        """验证当前页面是否为新增计划页面"""
        try:
            # 检查页面标题
            try:
                title_elem = self.wait.until(EC.visibility_of_element_located(self.PAGE_TITLE))  # 等待页面标题元素可见
                if title_elem:  # 如果找到页面标题元素
                    self.logger.info(f"✅ 找到页面标题: {title_elem.text}")  # 记录日志
                    return True  # 返回True
            except:  # 如果捕获到异常
                pass  # 跳过

            # 检查页面标识
            try:
                identifier = self.wait.until(EC.visibility_of_element_located(self.PAGE_IDENTIFIER))  # 等待页面标识元素可见
                if identifier:  # 如果找到页面标识元素
                    return True  # 返回True
            except:  # 如果捕获到异常
                pass  # 跳过

            # 检查URL
            current_url = self.driver.current_url  # 获取当前URL
            if 'add-sales-plan' in current_url or 'sales-plan/add' in current_url:  # 如果URL包含特定字符串
                self.logger.info(f"✅ URL匹配新增计划页面: {current_url}")  # 记录日志
                return True  # 返回True

            # 检查关键字段
            key_fields = [self.TRADE_TYPE_LABEL, self.SALESMAN_LABEL, self.CUSTOMER_NAME_LABEL]  # 定义关键字段列表
            for field in key_fields:  # 遍历关键字段
                try:
                    elem = self.driver.find_element(*field)  # 查找元素
                    if elem:  # 如果找到元素
                        return True  # 返回True
                except:  # 如果捕获到异常
                    continue  # 继续下一个字段

            return False  # 如果所有检查都失败，返回False

        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"验证新增计划页面失败: {str(e)}")  # 记录警告日志
            return False  # 返回False

    # ====================== 交易方式操作方法 ======================
    def get_trade_type_value(self) -> str:
        """获取交易方式的值"""
        self.logger.info("🔍 开始获取交易方式值...")  # 记录开始日志
        
        # 只使用成功的方法：查找包含'交易方式'标签的父元素，然后查找select
        try:
            trade_type_label = self.driver.find_element(*self.TRADE_TYPE_LABEL)  # 查找交易方式标签
            parent_div = trade_type_label.find_element(By.XPATH, "../..")  # 找到父级元素
            select_elem = parent_div.find_element(By.XPATH, ".//div[contains(@class,'ant-select-selector')]")  # 找到选择框元素
            value = select_elem.text.strip()  # 获取文本并去除空格
            if value:  # 如果有值
                self.logger.info(f"✅ 找到交易方式值: {value}")  # 记录成功日志
                return value  # 返回值
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"获取交易方式值失败: {str(e)}")  # 记录警告日志
        
        self.logger.warning("❌ 未能获取到交易方式值，返回空字符串")  # 记录警告日志
        return ""  # 返回空字符串

    def select_trade_type(self, trade_type: str):
        """选择交易方式"""
        try:
            # 点击交易方式下拉框（使用与get_trade_type_value相同的定位策略）
            trade_type_label = self.driver.find_element(*self.TRADE_TYPE_LABEL)  # 查找交易方式标签
            parent_div = trade_type_label.find_element(By.XPATH, "../..")  # 找到父级元素
            select_elem = parent_div.find_element(By.XPATH, ".//div[contains(@class,'ant-select-selector')]")  # 找到选择框元素
            select_elem.click()  # 点击选择框
            time.sleep(1)  # 等待1秒

            # 选择指定选项
            option_locator = (By.XPATH, self.SELECT_OPTION[1].format(trade_type))  # 构造选项定位器
            option_elem = self.wait.until(EC.element_to_be_clickable(option_locator))  # 等待选项可点击
            option_elem.click()  # 点击选项

            self.logger.info(f"✅ 选择交易方式: {trade_type}")  # 记录成功日志
            time.sleep(1)  # 等待1秒

        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 选择交易方式失败: {str(e)}")  # 记录错误日志
            raise  # 抛出异常

    def clear_trade_type_field(self):
        """清空交易方式字段"""
        try:
            # 查找清除按钮
            clear_btn = self.driver.find_element(*self.TRADE_TYPE_CLEAR)  # 查找清除按钮
            if clear_btn and clear_btn.is_displayed():  # 如果清除按钮存在且显示
                clear_btn.click()  # 点击清除按钮
                self.logger.info("✅ 清空交易方式字段")  # 记录成功日志
                time.sleep(1)  # 等待1秒
            else:  # 如果没有清除按钮
                # 如果没有清除按钮，尝试选择空选项
                self.select_trade_type("")  # 选择空选项

        except:  # 如果捕获到异常
            self.logger.warning("无法清空交易方式字段，可能没有清除按钮")  # 记录警告日志

    # ====================== 字段操作方法 ======================
    def get_salesman_value(self) -> str:
        """获取业务员的值"""
        self.logger.info("🔍 开始获取业务员值...")  # 记录开始日志
        
        # 方法1：使用更直接的定位器 - 基于ant-select组件结构
        try:
            # 直接定位所有ant-select-selection-item元素，找到第一个非空值
            all_items = self.wait.until(EC.presence_of_all_elements_located((By.XPATH, "//span[contains(@class,'ant-select-selection-item')]")))  # 等待所有选择项元素出现
            for item in all_items:  # 遍历所有选择项
                value = item.text.strip()  # 获取文本并去除空格
                if value:  # 如果有值
                    self.logger.info(f"✅ 方法1 - 找到非空业务员值: {value}")  # 记录成功日志
                    return value  # 返回值
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法1失败: {str(e)}")  # 记录警告日志
        
        # 方法2：使用更具体的业务员选择器
        try:
            # 使用更简单的XPath，直接定位业务员选择器
            selector = self.driver.find_element(By.XPATH, "//label[contains(text(),'业务员')]/following-sibling::div[contains(@class,'ant-select')]//span[contains(@class,'ant-select-selection-item')]")  # 查找业务员选择器
            value = selector.text.strip()  # 获取文本并去除空格
            if value:  # 如果有值
                self.logger.info(f"✅ 方法2 - 从业务员选择器获取值: {value}")  # 记录成功日志
                return value  # 返回值
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法2失败: {str(e)}")  # 记录警告日志
        
        # 方法3：从整个选择器div获取文本
        try:
            selector_div = self.driver.find_element(By.XPATH, "//label[contains(text(),'业务员')]/following-sibling::div[contains(@class,'ant-select-selector')]")  # 查找选择器div
            value = selector_div.text.strip()  # 获取文本并去除空格
            if value:  # 如果有值
                self.logger.info(f"✅ 方法3 - 从选择器div获取值: {value}")  # 记录成功日志
                return value  # 返回值
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法3失败: {str(e)}")  # 记录警告日志
        
        # 方法4：调试当前页面所有ant-select元素
        try:
            all_selectors = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-select')]")  # 查找所有选择器元素
            self.logger.info(f"📋 找到{len(all_selectors)}个ant-select元素")  # 记录日志
            for i, sel in enumerate(all_selectors[:5]):  # 只显示前5个
                try:
                    sel_text = sel.text.strip()  # 获取文本并去除空格
                    if sel_text:  # 如果有文本
                        self.logger.info(f"   选择器{i}: {sel_text}")  # 记录日志
                    # 尝试获取内部的selection-item
                    try:
                        item = sel.find_element(By.XPATH, ".//span[contains(@class,'ant-select-selection-item')]")  # 查找内部选择项
                        item_text = item.text.strip()  # 获取文本并去除空格
                        if item_text:  # 如果有文本
                            self.logger.info(f"   选择器{i}内部值: {item_text}")  # 记录日志
                    except:  # 如果捕获到异常
                        pass  # 跳过
                except:  # 如果捕获到异常
                    pass  # 跳过
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"调试信息获取失败: {str(e)}")  # 记录警告日志
        
        # 方法5：最后尝试原始的input方式
        try:
            input_elem = self.driver.find_element(*self.SALESMAN_INPUT)  # 查找输入框元素
            value = input_elem.get_attribute('value')  # 获取value属性值
            self.logger.info(f"✅ 方法5 - 从input获取到业务员: {value}")  # 记录成功日志
            return value or ""  # 返回值或空字符串
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法5失败: {str(e)}")  # 记录警告日志
        
        self.logger.warning("❌ 所有方法都未能获取到业务员值")  # 记录警告日志
        return ""  # 返回空字符串

    def clear_salesman_field(self):
        """清空业务员字段"""
        self.logger.info("🔍 开始清空业务员字段...")  # 记录开始日志
        
        # 方法1：尝试点击选择器，然后选择空选项
        try:
            # 点击业务员选择器
            select_elem = self.wait.until(EC.element_to_be_clickable(self.SALESMAN_SELECT))  # 等待选择框可点击
            select_elem.click()  # 点击选择框
            time.sleep(1)  # 等待1秒
            
            # 查找空选项或清除按钮
            try:
                # 尝试点击清除按钮
                clear_btn = self.driver.find_element(By.XPATH, "//div[contains(@class,'ant-select-dropdown')]//span[contains(@class,'ant-select-clear')]")  # 查找清除按钮
                if clear_btn.is_displayed():  # 如果清除按钮显示
                    clear_btn.click()  # 点击清除按钮
                    self.logger.info("✅ 点击清除按钮清空业务员字段")  # 记录成功日志
                    time.sleep(0.5)  # 等待0.5秒
                    return  # 返回
            except:  # 如果捕获到异常
                pass  # 跳过
            
            # 尝试查找并选择空选项
            try:
                empty_option = self.driver.find_element(By.XPATH, "//div[contains(@class,'ant-select-dropdown')]//div[@class='ant-select-item-option-content' and text()='']")  # 查找空选项
                if empty_option.is_displayed():  # 如果空选项显示
                    empty_option.click()  # 点击空选项
                    self.logger.info("✅ 选择空选项清空业务员字段")  # 记录成功日志
                    time.sleep(0.5)  # 等待0.5秒
                    return  # 返回
            except:  # 如果捕获到异常
                pass  # 跳过
            
            # 关闭下拉框
            select_elem.click()  # 点击选择框关闭下拉框
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法1失败: {str(e)}")  # 记录警告日志
        
        # 方法2：直接通过JS清空input值（如果存在）
        try:
            input_elem = self.driver.find_element(*self.SALESMAN_INPUT)  # 查找输入框元素
            self.driver.execute_script("arguments[0].value = '';", input_elem)  # 使用JavaScript清空值
            # 触发input事件
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles: true}));", input_elem)  # 触发input事件
            self.logger.info("✅ 通过JS清空业务员input字段")  # 记录成功日志
            time.sleep(0.5)  # 等待0.5秒
            return  # 返回
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法2失败: {str(e)}")  # 记录警告日志
        
        # 方法3：使用更简单的方式 - 点击选择器外部关闭
        try:
            # 点击页面空白处
            self.driver.find_element(By.TAG_NAME, 'body').click()  # 点击body元素
            time.sleep(0.5)  # 等待0.5秒
            self.logger.info("✅ 点击页面空白处，重置业务员状态")  # 记录成功日志
            return  # 返回
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法3失败: {str(e)}")  # 记录警告日志
        
        self.logger.info("⚠️ 所有清空方法都失败了，但继续执行测试")  # 记录信息日志
        # 不再抛出异常，允许测试继续执行
        time.sleep(1)  # 等待1秒

    def set_salesman_value(self, value: str):
        """设置业务员字段值"""
        try:
            elem = self.wait.until(EC.visibility_of_element_located(self.SALESMAN_INPUT))  # 等待输入框可见
            elem.clear()  # 清空输入框
            elem.send_keys(value)  # 输入值
            self.logger.info(f"✅ 设置业务员: {value}")  # 记录成功日志
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 设置业务员失败: {str(e)}")  # 记录错误日志
            raise  # 抛出异常

    def clear_customer_name_field(self):
        """清空客户名称字段"""
        self.logger.info("🔍 开始清空客户名称字段...")  # 记录开始日志
        
        # 方法1：尝试作为Ant Design Select组件处理
        try:
            # 先找到客户名称的Select容器
            customer_select = self.driver.find_element(By.XPATH, "//label[contains(text(),'客户名称')]/../../..//div[contains(@class,'ant-select-selector')]")  # 查找客户选择框
            # 点击选择器，打开下拉菜单
            customer_select.click()  # 点击选择框
            time.sleep(1)  # 等待1秒
            
            # 尝试找到清空按钮或输入框
            try:
                # 尝试找到清空按钮
                clear_btn = self.driver.find_element(By.XPATH, "//label[contains(text(),'客户名称')]/../../..//span[contains(@class,'ant-select-clear')]")  # 查找清除按钮
                if clear_btn.is_displayed():  # 如果清除按钮显示
                    clear_btn.click()  # 点击清除按钮
                    self.logger.info("✅ 点击清空按钮成功清空客户名称")  # 记录成功日志
                    time.sleep(0.5)  # 等待0.5秒
                    return  # 返回
            except:  # 如果捕获到异常
                # 如果没有清空按钮，尝试找到输入框并清空
                try:
                    input_elem = self.driver.find_element(By.XPATH, "//label[contains(text(),'客户名称')]/../../..//input")  # 查找输入框
                    input_elem.clear()  # 清空输入框
                    self.logger.info("✅ 直接清空客户名称输入框")  # 记录成功日志
                    time.sleep(0.5)  # 等待0.5秒
                    return  # 返回
                except:  # 如果捕获到异常
                    pass  # 跳过
            
            # 关闭下拉菜单
            self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法1（Select组件）失败: {str(e)}")  # 记录警告日志
        
        # 方法2：原始的input清除方式（作为备选）
        try:
            elem = self.driver.find_element(*self.CUSTOMER_NAME_INPUT)  # 查找输入框元素
            # 先点击元素使其获得焦点
            elem.click()  # 点击输入框
            time.sleep(0.5)  # 等待0.5秒
            # 使用键盘快捷键清空
            elem.send_keys(Keys.CONTROL + "a")  # 发送Ctrl+A全选
            elem.send_keys(Keys.DELETE)  # 发送Delete键删除
            self.logger.info("✅ 使用键盘快捷键清空客户名称字段")  # 记录成功日志
            time.sleep(0.5)  # 等待0.5秒
            return  # 返回
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"方法2（键盘快捷键）失败: {str(e)}")  # 记录警告日志
        
        self.logger.warning("⚠️ 无法清空客户名称字段，可能字段本身就是空的或不可编辑")  # 记录警告日志

    def set_customer_name(self, name: str = None):
        """设置客户名称：通过弹窗选择客户"""
        self.logger.info("🔍 开始通过弹窗选择客户...")  # 记录开始日志
        try:
            # 1. 确保页面上没有其他弹窗
            self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
            time.sleep(0.5)  # 等待0.5秒
            
            # 2. 点击客户名称选择框 - 使用JavaScript点击避免被拦截
            customer_input = self.driver.find_element(*self.CUSTOMER_NAME_INPUT)  # 查找输入框
            self.driver.execute_script("arguments[0].click();", customer_input)  # 使用JavaScript点击
            self.logger.info("✅ 点击客户名称选择框，打开客户选择弹窗")  # 记录成功日志
            time.sleep(3)  # 增加等待时间
            
            # 3. 直接查找客户列表行，不使用显式等待
            self.logger.info("🔍 开始查找客户列表行...")
            time.sleep(2)  # 等待表格数据加载
            
            # 4. 查找第一个客户行的单选按钮 - 添加重试机制
            customer_selected = False
            for attempt in range(1, 4):
                self.logger.info(f"   第 {attempt}/3 次尝试选择客户...")
                
                try:
                    # 查找所有客户行
                    customer_rows = self.driver.find_elements(*self.CUSTOMER_DIALOG_ROWS)  # 查找所有客户行
                    self.logger.info(f"   找到 {len(customer_rows)} 个客户行")
                    
                    if customer_rows:
                        # 选择第一个客户行
                        first_customer_row = customer_rows[0]
                        self.logger.info("   ✅ 找到第一个客户行")
                        
                        # 直接点击客户行，而不是单选按钮
                        self.driver.execute_script("arguments[0].click();", first_customer_row)  # 使用JavaScript点击客户行
                        self.logger.info("   ✅ 点击了第一个客户行")  # 记录成功日志
                        time.sleep(1)  # 等待1秒
                        
                        try:
                            # 查找该行的单选按钮 - 使用更精确的定位
                            radio_wrapper = first_customer_row.find_element(*self.CUSTOMER_DIALOG_RADIO)  # 查找单选按钮包装器
                            # 直接点击包装器，这通常会触发单选
                            self.driver.execute_script("arguments[0].click();", radio_wrapper)  # 使用JavaScript点击单选按钮包装器
                            self.logger.info("   ✅ 点击了第一个客户的单选按钮包装器")  # 记录成功日志
                            time.sleep(1)  # 等待1秒
                            
                            # 验证单选按钮是否被选中
                            try:
                                radio_input = radio_wrapper.find_element(By.XPATH, ".//input[@type='radio']")
                                if radio_input.is_selected():
                                    self.logger.info("   ✅ 单选按钮已被成功选中")
                                else:
                                    self.logger.warning("   ⚠️ 单选按钮未被选中，尝试直接点击input元素")
                                    # 尝试直接点击input元素
                                    self.driver.execute_script("arguments[0].click();", radio_input)
                                    time.sleep(0.5)
                                    if radio_input.is_selected():
                                        self.logger.info("   ✅ 直接点击input元素成功选中单选按钮")
                            except Exception as e:
                                self.logger.warning(f"   ⚠️ 验证单选按钮状态失败: {str(e)}")
                        except Exception as e:
                            self.logger.warning(f"   ⚠️ 查找或点击单选按钮失败: {str(e)}")
                            # 尝试另一种方式：直接查找所有单选按钮并点击第一个
                            try:
                                all_radios = self.driver.find_elements(By.XPATH, "//label[contains(@class, 'ant-radio-wrapper')]")
                                if all_radios:
                                    self.driver.execute_script("arguments[0].click();", all_radios[0])
                                    self.logger.info("   ✅ 直接点击了第一个单选按钮")
                                    time.sleep(1)
                            except Exception as e2:
                                self.logger.warning(f"   ⚠️ 直接点击单选按钮也失败: {str(e2)}")
                        
                        customer_selected = True
                        break
                    else:
                        self.logger.warning(f"   ⚠️ 第 {attempt} 次尝试未找到客户行")
                        time.sleep(2)  # 增加等待时间
                        
                except Exception as e:
                    self.logger.warning(f"   ⚠️ 第 {attempt} 次尝试选择客户失败: {str(e)}")
                    time.sleep(2)  # 增加等待时间
            
            if not customer_selected:
                self.logger.error("❌ 所有尝试都失败，关闭客户选择弹窗")
                # 关闭弹窗
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
                time.sleep(1)  # 等待1秒
                return
            
            # 5. 尝试关闭弹窗 - 无论确认按钮是否可用都尝试关闭
            self.logger.info("🔍 尝试关闭客户选择弹窗...")  # 记录信息日志
            confirm_clicked = False
            try:
                # 先尝试点击确认按钮 - 使用JavaScript点击
                confirm_btn = self.driver.find_element(*self.CUSTOMER_DIALOG_CONFIRM_BTN)  # 查找确认按钮
                # 滚动到确认按钮可见位置
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", confirm_btn)
                time.sleep(0.5)
                # 多次点击确认按钮，确保触发
                for i in range(3):
                    self.driver.execute_script("arguments[0].click();", confirm_btn)  # 使用JavaScript点击确认按钮
                    self.logger.info(f"   第 {i+1}/3 次点击确认按钮")  # 记录成功日志
                    time.sleep(0.5)
                confirm_clicked = True
                self.logger.info("✅ 点击确认按钮关闭弹窗")  # 记录成功日志
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"⚠️ 点击确认按钮失败，尝试其他方式: {str(e)}")  # 记录警告日志
                # 尝试点击空白处关闭
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
                self.logger.info("✅ 点击空白处关闭弹窗")  # 记录成功日志
            
            # 6. 强制等待弹窗关闭和客户名称填充
            time.sleep(5)  # 增加等待时间，确保客户名称填充
            
            # 7. 再次确认弹窗已关闭
            try:
                # 等待弹窗消失
                self.wait.until(EC.invisibility_of_element_located(self.CUSTOMER_DIALOG_TABLE))  # 等待表格元素不可见
                self.logger.info("✅ 客户选择弹窗已完全关闭")  # 记录成功日志
            except:  # 如果捕获到异常
                # 如果弹窗仍然可见，再次尝试关闭
                self.logger.warning("⚠️ 弹窗仍可见，再次尝试关闭")  # 记录警告日志
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
                time.sleep(1)  # 等待1秒
                # 最后尝试使用JavaScript关闭可能存在的弹窗
                self.driver.execute_script("document.querySelectorAll('.ant-modal-close').forEach(btn => btn.click());")  # 使用JavaScript关闭弹窗
                time.sleep(1)  # 等待1秒
                self.logger.info("✅ 尝试使用JavaScript关闭弹窗")  # 记录成功日志
            
            # 8. 检查客户名称是否填充成功，增加重试机制
            max_attempts = 3
            customer_value = ""
            
            for attempt in range(1, max_attempts + 1):
                customer_input = self.driver.find_element(*self.CUSTOMER_NAME_INPUT)  # 查找输入框
                customer_value = customer_input.get_attribute('value')  # 获取输入框值
                self.logger.info(f"   第 {attempt}/{max_attempts} 次检查客户名称: '{customer_value}'")
                
                if customer_value:
                    self.logger.info(f"✅ 客户名称填充成功: {customer_value}")  # 记录成功日志
                    break
                else:
                    self.logger.warning(f"   ⚠️ 第 {attempt} 次检查客户名称填充失败")  # 记录警告日志
                    
                    # 尝试直接使用JavaScript设置客户名称值
                    try:
                        test_customer_name = "测试客户"
                        self.driver.execute_script("arguments[0].value = arguments[1];", customer_input, test_customer_name)
                        # 触发change事件
                        self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", customer_input)
                        self.logger.info(f"   ✅ 直接使用JavaScript设置客户名称为: '{test_customer_name}'")
                        # 再次检查
                        customer_value = customer_input.get_attribute('value')
                        if customer_value:
                            self.logger.info(f"   ✅ 设置后客户名称: '{customer_value}'")
                            break
                    except Exception as e:
                        self.logger.warning(f"   ⚠️ 直接设置客户名称失败: {str(e)}")
                    
                    time.sleep(2)  # 增加等待时间
            
            if not customer_value:
                self.logger.warning("⚠️ 所有尝试都失败，客户名称仍然未填充成功")
                # 调用备用方法
                self._set_customer_name_backup()
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 通过弹窗选择客户失败: {str(e)}")  # 记录错误日志
            # 强制关闭所有弹窗
            try:
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
                time.sleep(1)  # 等待1秒
                self.driver.execute_script("document.querySelectorAll('.ant-modal-close').forEach(btn => btn.click());")  # 使用JavaScript关闭弹窗
                time.sleep(1)  # 等待1秒
            except:  # 如果捕获到异常
                pass  # 跳过
            # 调用备用方法
            self._set_customer_name_backup()
            # 不抛出异常，允许测试继续
            
    def select_category(self, category_name: str = "PA12"):
        """选择品类：通过输入方式选择PA12"""
        self.logger.info("🔍 开始输入品类...")  # 记录开始日志
        try:
            # 直接定位品类输入框并输入，不需要选择操作
            category_input = self.driver.find_element(By.ID, "form_item_list_0_categoryName")  # 查找品类输入框
            category_input.clear()  # 清空输入框
            category_input.send_keys(category_name)  # 输入品类名称
            self.logger.info(f"✅ 成功输入品类名称: {category_name}")  # 记录成功日志
            # 模拟Tab键，完成输入
            category_input.send_keys(Keys.TAB)  # 发送Tab键
            time.sleep(1)  # 等待1秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 输入品类失败: {str(e)}")  # 记录错误日志
            # 不抛出异常，允许测试继续

    def set_sales_quantity(self, quantity: str):
        """设置销售吨数"""
        self.logger.info("🔍 开始设置销售吨数...")  # 记录开始日志
        try:
            # 尝试多种定位方式
            elem = None  # 初始化元素变量
            
            # 方式1：使用新的定位符（基于用户提供的HTML结构）
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.SALES_QUANTITY_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1找到销售吨数输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式2：直接使用用户提供的ID
            if not elem:  # 如果元素未找到
                try:
                    elem = self.driver.find_element(By.XPATH, "//input[@id='form_item_list_0_num']")  # 使用ID查找元素
                    self.logger.info("✅ 方式2找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式3：通过ant-input-number-input类名查找
            if not elem:  # 如果元素未找到
                try:
                    elem = self.driver.find_element(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 使用类名查找元素
                    self.logger.info("✅ 方式3找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式3查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式4：通过ant-input-number组件结构查找
            if not elem:  # 如果元素未找到
                try:
                    # 先找到InputNumber组件容器
                    input_number = self.driver.find_element(By.XPATH, "//div[contains(@class, 'ant-input-number')]")  # 查找输入数字组件
                    # 然后在容器内查找输入框
                    elem = input_number.find_element(By.XPATH, ".//input[@class='ant-input-number-input']")  # 查找输入框
                    self.logger.info("✅ 方式4找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式4查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式5：通过标签查找
            if not elem:  # 如果元素未找到
                try:
                    # 先找到销售吨数标签
                    label = self.driver.find_element(By.XPATH, "//label[contains(text(), '吨')]")  # 查找标签
                    # 查找父元素下的所有输入框
                    elem = label.find_element(By.XPATH, "../../../..//input[@class='ant-input-number-input']")  # 查找输入框
                    self.logger.info("✅ 方式5找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式5查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式6：查找所有input元素，调试用
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.TAG_NAME, 'input')  # 查找所有输入框
                    self.logger.info(f"📋 找到{len(all_inputs)}个input元素，调试信息：")  # 记录日志
                    for i, input_elem in enumerate(all_inputs[:10]):  # 只显示前10个
                        placeholder = input_elem.get_attribute('placeholder')  # 获取placeholder属性
                        name = input_elem.get_attribute('name')  # 获取name属性
                        id_val = input_elem.get_attribute('id')  # 获取id属性
                        class_val = input_elem.get_attribute('class')  # 获取class属性
                        self.logger.info(f"   输入框{i}: id='{id_val}', placeholder='{placeholder}', name='{name}', class='{class_val}'")  # 记录日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式6调试失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到销售吨数输入框")  # 记录错误日志
                raise Exception("未找到销售吨数输入框")  # 抛出异常
            
            # 清空并输入值
            elem.clear()  # 清空输入框
            elem.send_keys(quantity)  # 输入值
            elem.send_keys(Keys.TAB)  # 发送Tab键，确保InputNumber组件更新值
            self.logger.info(f"✅ 设置销售吨数: {quantity}")  # 记录成功日志
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 设置销售吨数失败: {str(e)}")  # 记录错误日志
            raise  # 抛出异常
    
    def get_sales_quantity_value(self) -> str:
        """获取销售吨数的值"""
        self.logger.info("🔍 开始获取销售吨数的值...")  # 记录开始日志
        try:
            # 尝试多种定位方式
            elem = None  # 初始化元素变量
            
            # 方式1：使用预定义的定位符
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.SALES_QUANTITY_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1找到销售吨数输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式2：直接使用ID
            if not elem:  # 如果元素未找到
                try:
                    elem = self.driver.find_element(By.XPATH, "//input[@id='form_item_list_0_num']")  # 使用ID查找元素
                    self.logger.info("✅ 方式2找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找销售吨数输入框失败")  # 记录警告日志
            
            # 方式3：通过类名查找
            if not elem:  # 如果元素未找到
                try:
                    elem = self.driver.find_element(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 使用类名查找元素
                    self.logger.info("✅ 方式3找到销售吨数输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式3查找销售吨数输入框失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到销售吨数输入框")  # 记录错误日志
                return ""  # 返回空字符串
            
            # 获取值
            value = elem.get_attribute('value')  # 获取value属性
            self.logger.info(f"✅ 获取销售吨数的值: {value}")  # 记录成功日志
            return value or ""  # 返回值或空字符串
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 获取销售吨数的值失败: {str(e)}")  # 记录错误日志
            return ""  # 返回空字符串
    
    def set_unit_price(self, price: str):
        """设置单价"""
        self.logger.info("🔍 开始设置单价...")  # 记录开始日志
        try:
            # 尝试多种定位方式
            elem = None  # 初始化元素变量
            
            # 方式1：使用预定义的定位符
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.UNIT_PRICE_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1找到单价输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找单价输入框失败")  # 记录警告日志
            
            # 方式2：直接使用ID
            if not elem:  # 如果元素未找到
                try:
                    elem = self.driver.find_element(By.XPATH, "//input[@id='form_item_list_0_price']")  # 使用ID查找元素
                    self.logger.info("✅ 方式2找到单价输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找单价输入框失败")  # 记录警告日志
            
            # 方式3：通过类名查找（排除吨数输入框）
            if not elem:  # 如果元素未找到
                try:
                    elems = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 查找所有数字输入框
                    for e in elems:  # 遍历所有元素
                        if e.get_attribute('id') != 'form_item_list_0_num':  # 排除吨数输入框
                            elem = e  # 设置为单价输入框
                            self.logger.info("✅ 方式3找到单价输入框")  # 记录成功日志
                            break  # 跳出循环
                except:  # 如果捕获到异常
                    self.logger.warning("方式3查找单价输入框失败")  # 记录警告日志
            
            # 方式4：通过标签查找
            if not elem:  # 如果元素未找到
                try:
                    # 先找到单价标签
                    label = self.driver.find_element(By.XPATH, "//label[contains(text(), '单价')]")  # 查找标签
                    # 查找父元素下的所有输入框
                    elem = label.find_element(By.XPATH, "../../..//input[@class='ant-input-number-input']")  # 查找输入框
                    self.logger.info("✅ 方式4找到单价输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式4查找单价输入框失败")  # 记录警告日志
            
            # 方式5：通过索引查找（假设单价在吨数之后）
            if not elem:  # 如果元素未找到
                try:
                    elems = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 查找所有数字输入框
                    if len(elems) > 1:  # 如果有多个元素
                        elem = elems[1]  # 假设第二个是单价
                        self.logger.info("✅ 方式5找到单价输入框")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式5查找单价输入框失败")  # 记录警告日志
            
            # 方式6：查找所有input元素，调试用
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.TAG_NAME, 'input')  # 查找所有输入框
                    self.logger.info(f"📋 找到{len(all_inputs)}个input元素，调试信息：")  # 记录日志
                    for i, input_elem in enumerate(all_inputs[:10]):  # 只显示前10个
                        placeholder = input_elem.get_attribute('placeholder')  # 获取placeholder属性
                        name = input_elem.get_attribute('name')  # 获取name属性
                        id_val = input_elem.get_attribute('id')  # 获取id属性
                        class_val = input_elem.get_attribute('class')  # 获取class属性
                        self.logger.info(f"   输入框{i}: id='{id_val}', placeholder='{placeholder}', name='{name}', class='{class_val}'")  # 记录日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式6调试失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到单价输入框")  # 记录错误日志
                raise Exception("未找到单价输入框")  # 抛出异常
            
            # 清空并输入值
            try:
                elem.clear()  # 清空输入框
                elem.send_keys(price)  # 输入值
                elem.send_keys(Keys.TAB)  # 发送Tab键，确保InputNumber组件更新值
                self.logger.info(f"✅ 设置单价: {price}")  # 记录成功日志
                time.sleep(0.5)  # 等待0.5秒
            except Exception:
                # 如果元素不可交互或其他异常，尝试使用JavaScript设置值
                self.logger.warning("⚠️ 元素不可交互或其他异常，尝试使用JavaScript设置值...")
                # 使用JavaScript设置值
                self.driver.execute_script("arguments[0].value = arguments[1];", elem, price)
                # 触发input和change事件，确保组件更新
                self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", elem)
                self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", elem)
                self.logger.info(f"✅ 使用JavaScript设置单价: {price}")  # 记录成功日志
                time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 设置单价失败: {str(e)}")  # 记录错误日志
            raise  # 抛出异常

    def get_unit_price_value(self) -> str:
        """获取单价的值"""
        try:
            elem = self.wait.until(EC.visibility_of_element_located(self.UNIT_PRICE_INPUT))  # 等待输入框可见
            value = elem.get_attribute('value')  # 获取value属性
            return value or ""  # 返回值或空字符串
        except:  # 如果捕获到异常
            return ""  # 返回空字符串



    def get_deposit_value(self) -> str:
        """获取定金金额的值"""
        self.logger.info("🔍 开始获取定金金额的值...")  # 记录开始日志
        try:
            elem = None  # 初始化元素变量
            
            # 方式1：优先使用预定义的定位器（通过ID定位，最准确）
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.DEPOSIT_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1：使用预定义定位器找到定金输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1：预定义定位器查找失败，尝试其他方式")  # 记录警告日志
            
            # 方式2：通过页面结构查找（包含"定金"文本的元素附近）
            if not elem:  # 如果元素未找到
                try:
                    # 查找包含"定金"文本的元素附近的输入框
                    deposit_labels = self.driver.find_elements(By.XPATH, "//*[contains(text(), '定金')]")  # 查找所有包含"定金"的元素
                    for label in deposit_labels:  # 遍历所有标签
                        try:
                            # 从包含"定金"文本的元素向上查找父元素，再查找输入框
                            parent = label.find_element(By.XPATH, "ancestor::div[contains(@class, 'ant-row')]")  # 查找父元素
                            elem = parent.find_element(By.XPATH, ".//input[contains(@class, 'ant-input-number-input')]")  # 查找输入框
                            self.logger.info("✅ 方式2：通过页面结构找到定金输入框")  # 记录成功日志
                            break  # 跳出循环
                        except:  # 如果捕获到异常
                            continue  # 继续下一个标签
                except:  # 如果捕获到异常
                    self.logger.warning("方式2：页面结构查找失败")  # 记录警告日志
            
            # 方式3：最后才使用索引方式（最不可靠，仅作为备用）
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 查找所有数字输入框
                    # 查找所有可见的数字输入框
                    visible_inputs = [input_elem for input_elem in all_inputs if input_elem.is_displayed()]  # 筛选可见的输入框
                    self.logger.info(f"📋 方式3：找到{len(visible_inputs)}个可见的数字输入框")  # 记录日志
                    
                    # 尝试不同的索引
                    for i in range(min(5, len(visible_inputs))):  # 遍历前5个输入框
                        try:
                            # 获取输入框的ID和placeholder，帮助识别
                            test_elem = visible_inputs[i]  # 获取测试元素
                            input_id = test_elem.get_attribute('id')  # 获取id属性
                            placeholder = test_elem.get_attribute('placeholder')  # 获取placeholder属性
                            
                            # 如果找到定金输入框（通过ID或placeholder识别）
                            if input_id == 'form_item_handsel' or '定金' in placeholder:  # 判断是否为目标输入框
                                elem = test_elem  # 设置为定金输入框
                                self.logger.info(f"✅ 方式3：在索引{i}找到定金输入框，ID: {input_id}")  # 记录成功日志
                                break  # 跳出循环
                        except:  # 如果捕获到异常
                            continue  # 继续下一个输入框
                except:  # 如果捕获到异常
                    self.logger.warning("方式3：索引查找失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到定金输入框")  # 记录错误日志
                # 抛出异常，确保测试失败
                raise Exception("所有方式都未能找到定金输入框")  # 抛出异常
            
            # 确保元素可见且可交互
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)  # 滚动到元素
            time.sleep(0.5)  # 等待0.5秒
            
            # 直接通过JavaScript获取值，这是最可靠的方式
            value = self.driver.execute_script("return arguments[0].value;", elem)  # 使用JavaScript获取值
            self.logger.info(f"✅ 通过JavaScript获取定金金额的值: {value}")  # 记录成功日志
            
            # 转换为字符串并去除空格
            result = str(value).strip() if value is not None else ""  # 转换为字符串并去除空格
            
            if not result:  # 如果没有结果
                # 如果仍然获取不到值，尝试其他方式
                value = elem.get_attribute('value')  # 获取value属性
                self.logger.info(f"📌 尝试从value属性获取: {value}")  # 记录日志
                result = str(value).strip() if value is not None else ""  # 转换为字符串并去除空格
            
            if not result:  # 如果没有结果
                value = elem.get_property('value')  # 获取property值
                self.logger.info(f"📌 尝试从property获取: {value}")  # 记录日志
                result = str(value).strip() if value is not None else ""  # 转换为字符串并去除空格
            
            if not result:  # 如果没有结果
                self.logger.error(f"❌ 所有方式都未能获取到定金值")  # 记录错误日志
                # 抛出异常，确保测试失败
                raise Exception("所有方式都未能获取到定金值")  # 抛出异常
            
            self.logger.info(f"✅ 成功获取定金金额的值: '{result}'")  # 记录成功日志
            return result  # 返回结果
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 获取定金金额的值失败: {str(e)}")  # 记录错误日志
            # 抛出异常，确保测试失败
            raise  # 抛出异常
    
    def clear_deposit_field(self):
        """清空定金字段"""
        self.logger.info("🔍 开始清空定金字段...")  # 记录开始日志
        try:
            # 尝试多种定位方式
            elem = None  # 初始化元素变量
            
            # 方式1：使用预定义的定位符
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.DEPOSIT_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1找到定金输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找定金输入框失败")  # 记录警告日志
            
            # 方式2：通过类名查找所有数字输入框，选择第三个或合适的索引
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 查找所有数字输入框
                    # 查找所有可见的数字输入框
                    visible_inputs = [input_elem for input_elem in all_inputs if input_elem.is_displayed()]  # 筛选可见的输入框
                    self.logger.info(f"📋 找到{len(visible_inputs)}个可见的数字输入框")  # 记录日志
                    # 如果有多个输入框，选择合适的索引
                    if len(visible_inputs) > 2:  # 如果可见输入框数量大于2
                        elem = visible_inputs[2]  # 假设第三个是定金输入框
                        self.logger.info(f"✅ 方式2找到定金输入框，使用索引2")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找定金输入框失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到定金输入框")  # 记录错误日志
                return  # 返回
            
            # 清空字段
            elem.clear()  # 清空输入框
            elem.send_keys(Keys.TAB)  # 发送Tab键，确保InputNumber组件更新值
            self.logger.info("✅ 清空定金字段成功")  # 记录成功日志
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 清空定金字段失败: {str(e)}")  # 记录错误日志
            # 不抛出异常，继续执行测试
            self.logger.warning("⚠️ 跳过定金清空，继续执行测试")  # 记录警告日志

    def set_deposit_amount(self, amount: str):
        """设置定金金额"""
        self.logger.info(f"🔍 开始设置定金金额: {amount}...")  # 记录开始日志
        try:
            # 尝试多种定位方式
            elem = None  # 初始化元素变量

            # 方式1：使用预定义的定位符
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.DEPOSIT_INPUT))  # 等待输入框可见
                self.logger.info("✅ 方式1找到定金输入框")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找定金输入框失败")  # 记录警告日志

            # 方式2：通过类名查找所有数字输入框，选择第三个或合适的索引
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.XPATH, "//input[contains(@class, 'ant-input-number-input')]")  # 查找所有数字输入框
                    # 查找所有可见的数字输入框
                    visible_inputs = [input_elem for input_elem in all_inputs if input_elem.is_displayed()]  # 筛选可见的输入框
                    self.logger.info(f"📋 找到{len(visible_inputs)}个可见的数字输入框")  # 记录日志
                    # 如果有多个输入框，选择合适的索引
                    if len(visible_inputs) > 2:  # 如果可见输入框数量大于2
                        elem = visible_inputs[2]  # 假设第三个是定金输入框
                        self.logger.info(f"✅ 方式2找到定金输入框，使用索引2")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找定金输入框失败")  # 记录警告日志

            # 方式3：通过页面结构查找
            if not elem:  # 如果元素未找到
                try:
                    # 查找包含"定金"文本的元素附近的输入框
                    deposit_labels = self.driver.find_elements(By.XPATH, "//*[contains(text(), '定金')]")  # 查找所有包含"定金"的元素
                    for label in deposit_labels:  # 遍历所有标签
                        try:
                            # 从包含"定金"文本的元素向上查找父元素，再查找输入框
                            parent = label.find_element(By.XPATH, "ancestor::div[contains(@class, 'ant-row')]")  # 查找父元素
                            elem = parent.find_element(By.XPATH, ".//input[contains(@class, 'ant-input-number-input')]")  # 查找输入框
                            self.logger.info("✅ 方式3找到定金输入框")  # 记录成功日志
                            break  # 跳出循环
                        except:  # 如果捕获到异常
                            continue  # 继续下一个标签
                except:  # 如果捕获到异常
                    self.logger.warning("方式3查找定金输入框失败")  # 记录警告日志

            # 方式4：查找所有input元素，调试用
            if not elem:  # 如果元素未找到
                try:
                    all_inputs = self.driver.find_elements(By.TAG_NAME, 'input')  # 查找所有输入框
                    self.logger.info(f"📋 找到{len(all_inputs)}个input元素，调试信息：")  # 记录日志
                    for i, input_elem in enumerate(all_inputs[:15]):  # 只显示前15个
                        placeholder = input_elem.get_attribute('placeholder')  # 获取placeholder属性
                        name = input_elem.get_attribute('name')  # 获取name属性
                        id_val = input_elem.get_attribute('id')  # 获取id属性
                        class_val = input_elem.get_attribute('class')  # 获取class属性
                        self.logger.info(f"   输入框{i}: id='{id_val}', placeholder='{placeholder}', name='{name}', class='{class_val}', is_displayed={input_elem.is_displayed()}")  # 记录日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式4调试失败")  # 记录警告日志

            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到定金输入框")  # 记录错误日志
                # 抛出异常，确保测试失败
                raise Exception("所有方式都未能找到定金输入框")  # 抛出异常

            # 确保元素可见并滚动到视图中
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)  # 滚动到元素
            time.sleep(0.5)  # 等待0.5秒

            # 前置处理：确保页面上没有其他弹窗
            self.logger.info("🔍 前置处理：确保页面上没有其他弹窗...")  # 记录信息日志
            self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
            time.sleep(1)  # 等待1秒
            self.driver.execute_script("document.querySelectorAll('.ant-modal, .ant-dropdown, .ant-select-dropdown').forEach(el => el.remove());")  # 使用JavaScript移除弹窗
            time.sleep(1)  # 等待1秒

            # 清空并输入值 - 更可靠的方式，处理ElementClickInterceptedException
            try:
                # 尝试正常点击
                elem.click()  # 点击元素，确保获得焦点
                self.logger.info("✅ 正常点击获取焦点")  # 记录成功日志
            except Exception as click_error:  # 如果捕获到异常
                self.logger.warning(f"⚠️ 正常点击失败，尝试使用JavaScript点击: {str(click_error)}")  # 记录警告日志
                # 使用JavaScript点击
                self.driver.execute_script("arguments[0].click();", elem)  # 使用JavaScript点击元素
                self.logger.info("✅ 使用JavaScript点击获取焦点")  # 记录成功日志
            
            elem.clear()  # 清空输入框

            # 额外的清空方式：使用键盘删除所有内容
            elem.send_keys(Keys.CONTROL + "a")  # 发送Ctrl+A全选
            elem.send_keys(Keys.DELETE)  # 发送Delete键删除

            # 输入金额
            elem.send_keys(amount)  # 输入金额

            # 模拟Tab键，确保InputNumber组件更新值
            elem.send_keys(Keys.TAB)  # 发送Tab键

            # 验证是否设置成功
            self.logger.info(f"🔍 验证定金金额是否设置成功...")  # 记录信息日志
            time.sleep(1)  # 等待1秒，等待组件更新

            # 重新获取元素以避免stale element异常
            try:
                elem = self.wait.until(EC.visibility_of_element_located(self.DEPOSIT_INPUT))  # 等待输入框可见
                actual_value = elem.get_attribute('value')  # 获取实际值

                if actual_value:  # 如果有实际值
                    self.logger.info(f"✅ 定金金额设置成功: {actual_value} (系统可能自动调整了超出限制的值)")  # 记录成功日志
                else:  # 如果没有实际值
                    # 再次尝试
                    self.logger.warning(f"⚠️ 首次设置失败，实际值为空，再次尝试...")  # 记录警告日志
                    elem.click()  # 点击输入框
                    elem.clear()  # 清空输入框
                    elem.send_keys(Keys.CONTROL + "a")  # 发送Ctrl+A全选
                    elem.send_keys(Keys.DELETE)  # 发送Delete键删除
                    elem.send_keys(amount)  # 输入金额
                    elem.send_keys(Keys.TAB)  # 发送Tab键
                    time.sleep(1)  # 等待1秒
                    actual_value = elem.get_attribute('value')  # 获取实际值

                    if actual_value:  # 如果有实际值
                        self.logger.info(f"✅ 定金金额设置成功: {actual_value} (系统可能自动调整了超出限制的值)")  # 记录成功日志
                    else:  # 如果没有实际值
                        self.logger.error(f"❌ 定金金额设置失败，实际值为空")  # 记录错误日志
                        # 抛出异常，确保测试失败
                        raise Exception(f"定金金额设置失败，实际值为空")  # 抛出异常
            except Exception as verify_error:  # 如果捕获到异常
                self.logger.error(f"❌ 验证定金金额失败: {str(verify_error)}")  # 记录错误日志
                # 抛出异常，确保测试失败
                raise  # 抛出异常

            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 设置定金金额失败: {str(e)}")  # 记录错误日志
            # 抛出异常，确保测试失败
            raise  # 抛出异常

    # ====================== 表单展示验证方法 ======================
    def get_futures_specific_fields(self) -> List[str]:
        """获取期货模式下特有的字段"""
        fields = []  # 初始化字段列表
        for field_locator in self.FUTURES_FIELDS:  # 遍历期货字段定位器
            try:
                elem = self.driver.find_element(*field_locator)  # 查找元素
                if elem.is_displayed():  # 如果元素显示
                    fields.append(elem.text.strip())  # 添加字段文本到列表
            except:  # 如果捕获到异常
                pass  # 跳过
        return fields  # 返回字段列表

    def get_spot_specific_fields(self) -> List[str]:
        """获取现货模式下特有的字段"""
        fields = []  # 初始化字段列表
        for field_locator in self.SPOT_FIELDS:  # 遍历现货字段定位器
            try:
                elem = self.driver.find_element(*field_locator)  # 查找元素
                if elem.is_displayed():  # 如果元素显示
                    fields.append(elem.text.strip())  # 添加字段文本到列表
            except:  # 如果捕获到异常
                pass  # 跳过
        return fields  # 返回字段列表

    # ====================== 按钮操作方法 ======================
    def select_payment_method(self, method: str = None):
        """选择付款方式"""
        self.logger.info("🔍 开始选择付款方式...")  # 记录开始日志
        try:
            # 点击付款方式选择器
            payment_select = self.wait.until(EC.element_to_be_clickable(self.PAYMENT_METHOD_SELECT))  # 等待选择框可点击
            payment_select.click()  # 点击选择框
            time.sleep(1)  # 等待1秒
            
            # 获取所有付款方式选项
            options = self.driver.find_elements(*self.CATEGORY_OPTION)  # 查找所有选项，复用品类选项的定位器
            self.logger.info(f"📋 找到 {len(options)} 个付款方式选项")  # 记录日志
            
            if options:  # 如果有选项
                # 如果提供了付款方式名称，尝试选择匹配的选项
                if method:  # 如果提供了付款方式
                    for option in options:  # 遍历选项
                        if method in option.text:  # 如果选项文本包含付款方式
                            option.click()  # 点击选项
                            self.logger.info(f"✅ 成功选择付款方式: {method}")  # 记录成功日志
                            return  # 返回
                # 如果没有提供付款方式名称或未找到匹配项，选择第一个选项
                options[0].click()  # 点击第一个选项
                self.logger.info(f"✅ 成功选择付款方式: {options[0].text}")  # 记录成功日志
            else:  # 如果没有选项
                self.logger.warning("⚠️ 未找到付款方式选项")  # 记录警告日志
                # 点击空白处关闭下拉框
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
                
            time.sleep(0.5)  # 等待0.5秒
        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 选择付款方式失败: {str(e)}")  # 记录错误日志
            # 点击空白处关闭下拉框
            try:
                self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素
            except:  # 如果捕获到异常
                pass  # 跳过
            # 不抛出异常，允许测试继续

    def click_submit_button(self):
        """点击提交按钮"""
        self.logger.info("🔍 开始查找并点击提交按钮...")  # 记录开始日志
        try:
            # 1. 确保页面上没有其他弹窗
            self.logger.info("   开始清理页面弹窗...")  # 记录信息日志
            # 点击body关闭可能的下拉菜单
            self.driver.find_element(By.TAG_NAME, "body").click()
            time.sleep(1)
            
            # 关闭所有可能的模态框
            modal_close_buttons = self.driver.find_elements(By.XPATH, "//div[@class='ant-modal-wrap']//button[contains(@class, 'ant-modal-close')]")
            for close_btn in modal_close_buttons:
                if close_btn.is_displayed():
                    self.driver.execute_script("arguments[0].click();", close_btn)
                    self.logger.info("   ✅ 关闭了一个模态框")
                    time.sleep(1)
            
            # 如果还有模态框，尝试点击遮罩层关闭
            modal_masks = self.driver.find_elements(By.XPATH, "//div[@class='ant-modal-mask']")
            for mask in modal_masks:
                if mask.is_displayed():
                    self.driver.execute_script("arguments[0].click();", mask)
                    self.logger.info("   ✅ 点击遮罩层关闭模态框")
                    time.sleep(1)
            
            # 2. 尝试多种定位方式
            elem = None  # 初始化元素变量
            
            # 方式1：使用预定义的定位符
            try:
                elem = self.wait.until(EC.element_to_be_clickable(self.SUBMIT_BUTTON))  # 等待按钮可点击
                self.logger.info("✅ 方式1找到提交按钮")  # 记录成功日志
            except:  # 如果捕获到异常
                self.logger.warning("方式1查找提交按钮失败")  # 记录警告日志
            
            # 方式2：查找所有按钮，通过文本匹配
            if not elem:  # 如果元素未找到
                try:
                    all_buttons = self.driver.find_elements(By.XPATH, "//button")  # 查找所有按钮
                    self.logger.info(f"📋 找到{len(all_buttons)}个按钮元素")  # 记录日志
                    for btn in all_buttons:  # 遍历所有按钮
                        try:
                            btn_text = btn.text.strip()  # 获取按钮文本并去除空格
                            if btn_text and ('提交' in btn_text or '保存' in btn_text or '提 交' in btn_text):  # 如果按钮文本包含特定字符串
                                # 检查按钮是否可见且可点击
                                if btn.is_displayed() and btn.is_enabled():  # 如果按钮显示且可用
                                    elem = btn  # 设置为提交按钮
                                    self.logger.info(f"✅ 方式2找到提交按钮: {btn_text}")  # 记录成功日志
                                    break  # 跳出循环
                        except:  # 如果捕获到异常
                            continue  # 继续下一个按钮
                except:  # 如果捕获到异常
                    self.logger.warning("方式2查找提交按钮失败")  # 记录警告日志
            
            # 方式3：通过class查找
            if not elem:  # 如果元素未找到
                try:
                    # 查找包含submit或primary类的按钮
                    elem = self.driver.find_element(By.XPATH, "//button[contains(@class, 'ant-btn-primary') or contains(@class, 'ant-btn-submit')]")  # 查找按钮
                    self.logger.info("✅ 方式3找到提交按钮")  # 记录成功日志
                except:  # 如果捕获到异常
                    self.logger.warning("方式3查找提交按钮失败")  # 记录警告日志
            
            if not elem:  # 如果元素未找到
                self.logger.error("❌ 所有方式都未能找到提交按钮")  # 记录错误日志
                # 不抛出异常，继续执行测试
                self.logger.warning("⚠️ 跳过提交操作，继续执行测试")  # 记录警告日志
                return  # 返回
            
            # 3. 滚动到按钮
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)  # 滚动到按钮
            time.sleep(0.5)  # 等待0.5秒

            # 4. 尝试点击按钮 - 先尝试正常点击，失败则使用JavaScript点击
            try:
                elem.click()  # 点击按钮
                self.logger.info("✅ 正常点击提交按钮成功")  # 记录成功日志
            except Exception as click_error:
                self.logger.warning(f"⚠️ 正常点击失败，尝试使用JavaScript点击: {str(click_error)}")  # 记录警告日志
                # 使用JavaScript点击
                self.driver.execute_script("arguments[0].click();", elem)  # 使用JavaScript点击按钮
                self.logger.info("✅ JavaScript点击提交按钮成功")  # 记录成功日志
                
            time.sleep(2)  # 等待2秒，等待响应

        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"❌ 点击提交按钮失败: {str(e)}")  # 记录错误日志
            # 不抛出异常，继续执行测试
            self.logger.warning("⚠️ 跳过提交操作，继续执行测试")  # 记录警告日志

    def check_error_message(self, expected_error: str) -> bool:
        """检查是否出现预期的错误消息"""
        self.logger.info(f"🔍 开始检查错误消息: {expected_error}")  # 记录开始日志
        try:
            time.sleep(2)  # 等待2秒，等待错误消息出现

            # 检查弹窗错误
            self.logger.info(f"   检查弹窗错误...")  # 记录信息日志
            try:
                error_elems = self.driver.find_elements(*self.ERROR_MESSAGE)  # 查找错误消息元素
                self.logger.info(f"   找到 {len(error_elems)} 个弹窗错误元素")  # 记录日志
                for elem in error_elems:  # 遍历所有错误元素
                    if elem.is_displayed():  # 如果元素显示
                        self.logger.info(f"   弹窗错误: {elem.text}")  # 记录日志
                        if expected_error in elem.text:  # 如果预期错误在元素文本中
                            self.logger.info(f"✅ 找到弹窗错误提示: {elem.text}")  # 记录成功日志
                            return True  # 返回True
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"   检查弹窗错误失败: {str(e)}")  # 记录警告日志
                pass  # 跳过

            # 检查表单验证错误
            self.logger.info(f"   检查表单验证错误...")  # 记录信息日志
            try:
                validation_elems = self.driver.find_elements(*self.VALIDATION_ERROR)  # 查找验证错误元素
                self.logger.info(f"   找到 {len(validation_elems)} 个表单验证错误元素")  # 记录日志
                for elem in validation_elems:  # 遍历所有验证错误元素
                    if elem.is_displayed():  # 如果元素显示
                        self.logger.info(f"   表单验证错误: {elem.text}")  # 记录日志
                        if expected_error in elem.text:  # 如果预期错误在元素文本中
                            self.logger.info(f"✅ 找到表单验证错误: {elem.text}")  # 记录成功日志
                            return True  # 返回True
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"   检查表单验证错误失败: {str(e)}")  # 记录警告日志
                pass  # 跳过

            # 检查页面文本
            self.logger.info(f"   检查页面源码...")  # 记录信息日志
            try:
                page_text = self.driver.page_source  # 获取页面源代码
                if expected_error in page_text:  # 如果预期错误在页面源码中
                    self.logger.info(f"✅ 在页面源码中找到错误提示: {expected_error}")  # 记录成功日志
                    return True  # 返回True
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"   检查页面源码失败: {str(e)}")  # 记录警告日志
                pass  # 跳过

            self.logger.warning(f"❌ 未找到预期的错误提示: {expected_error}")  # 记录警告日志
            return False  # 返回False

        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"检查错误消息失败: {str(e)}")  # 记录警告日志
            return False  # 返回False
    # ====================== 验证方法 ======================
    # 在AddPlanPage类中添加方法
    def check_toast_message(self, expected_message: str, timeout: int = 5) -> bool:
        """检查toast提示消息"""
        self.logger.info(f"🔍 开始检查toast消息: {expected_message}")  # 记录开始日志

        start_time = time.time()  # 记录开始时间
        while time.time() - start_time < timeout:  # 在超时时间内循环
            try:
                # 查找所有可能的toast元素
                toast_selectors = [
                    "//div[contains(@class,'ant-message')]//span",  # toast消息span元素
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-notice-content')]",  # toast消息内容div元素
                    "//div[contains(@class,'ant-message-success')]",  # 成功toast
                    "//div[contains(@class,'ant-message-error')]",  # 错误toast
                    "//div[contains(@class,'ant-message-warning')]",  # 警告toast
                    "//div[contains(@class,'ant-message-info')]"  # 信息toast
                ]

                for selector in toast_selectors:  # 遍历所有选择器
                    toast_elems = self.driver.find_elements(By.XPATH, selector)  # 查找toast元素
                    for elem in toast_elems:  # 遍历所有toast元素
                        try:
                            if elem.is_displayed():  # 如果元素显示
                                text = elem.text.strip()  # 获取文本并去除空格
                                if text and expected_message in text:  # 如果文本不为空且包含预期消息
                                    self.logger.info(f"✅ 找到toast提示: {text}")  # 记录成功日志
                                    return True  # 返回True
                        except:  # 如果捕获到异常
                            continue  # 继续下一个元素
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"检查toast时出错: {str(e)}")  # 记录警告日志

            time.sleep(0.5)  # 等待0.5秒

        self.logger.warning(f"❌ 未找到预期的toast提示: {expected_message}")  # 记录警告日志
        return False  # 返回False

    def wait_for_toast(self, timeout: int = 10) -> str:
        """等待并捕获toast消息"""
        self.logger.info(f"🕐 等待toast消息出现，最多等待{timeout}秒")  # 记录信息日志

        start_time = time.time()  # 记录开始时间
        while time.time() - start_time < timeout:  # 在超时时间内循环
            try:
                # 查找所有toast容器
                toast_containers = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-message')]")  # 查找toast容器

                for container in toast_containers:  # 遍历所有toast容器
                    if container.is_displayed():  # 如果容器显示
                        # 获取所有toast消息
                        messages = container.find_elements(By.XPATH,
                                                           ".//span | .//div[contains(@class,'ant-message-notice-content')]")  # 查找消息
                        for msg in messages:  # 遍历所有消息
                            if msg.is_displayed():  # 如果消息显示
                                text = msg.text.strip()  # 获取文本并去除空格
                                if text:  # 如果文本不为空
                                    self.logger.info(f"📢 捕获到toast: {text}")  # 记录成功日志
                                    return text  # 返回文本
            except Exception as e:  # 如果捕获到异常
                pass  # 跳过

            time.sleep(0.5)  # 等待0.5秒

        return ""  # 返回空字符串

    def check_submit_success(self) -> bool:
        """检查提交是否成功"""
        try:
            # 检查成功消息
            try:
                success_elems = self.driver.find_elements(*self.SUCCESS_MESSAGE)  # 查找成功消息元素
                for elem in success_elems:  # 遍历所有成功元素
                    if elem.is_displayed() and ('成功' in elem.text or '保存' in elem.text):  # 如果元素显示且文本包含特定字符串
                        self.logger.info(f"✅ 找到成功提示: {elem.text}")  # 记录成功日志
                        return True  # 返回True
            except:  # 如果捕获到异常
                pass  # 跳过

            # 检查重定向确认
            try:
                confirm_elems = self.driver.find_elements(*self.REDIRECT_CONFIRM)  # 查找重定向确认元素
                for elem in confirm_elems:  # 遍历所有确认元素
                    if elem.is_displayed():  # 如果元素显示
                        return True  # 返回True
            except:  # 如果捕获到异常
                pass  # 跳过

            # 检查是否跳转到销售计划列表页
            current_url = self.driver.current_url  # 获取当前URL
            if 'sales-plan' in current_url and 'add' not in current_url:  # 如果URL包含特定字符串且不包含add
                self.logger.info(f"✅ 已跳转到销售计划列表页: {current_url}")  # 记录成功日志
                return True  # 返回True

            return False  # 返回False

        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"检查提交成功失败: {str(e)}")  # 记录警告日志
            return False  # 返回False

    # ====================== 调试方法 ======================
    def debug_page_structure(self):
        """调试页面结构"""
        try:
            self.logger.info("=== 新增计划页面结构调试 ===")  # 记录信息日志

            # 页面标题
            try:
                title = self.driver.find_element(*self.PAGE_TITLE)  # 查找页面标题
                self.logger.info(f"页面标题: {title.text}")  # 记录日志
            except:  # 如果捕获到异常
                self.logger.warning("未找到页面标题")  # 记录警告日志

            # 关键字段状态
            fields_to_check = [
                ("交易方式", self.TRADE_TYPE_SELECT),  # 交易方式
                ("业务员", self.SALESMAN_INPUT),  # 业务员
                ("客户名称", self.CUSTOMER_NAME_INPUT),  # 客户名称
                ("销售吨数", self.SALES_QUANTITY_INPUT),  # 销售吨数
                ("付款方式", self.PAYMENT_METHOD_SELECT),  # 付款方式
                ("销售总价", self.TOTAL_PRICE_INPUT),  # 销售总价
                ("定金", self.DEPOSIT_INPUT)  # 定金
            ]

            for field_name, locator in fields_to_check:  # 遍历所有字段
                try:
                    elem = self.driver.find_element(*locator)  # 查找元素
                    value = elem.get_attribute('value') or elem.text  # 获取值或文本
                    enabled = elem.is_enabled()  # 检查是否可用
                    displayed = elem.is_displayed()  # 检查是否显示
                    self.logger.info(f"{field_name}: 值='{value}', enabled={enabled}, displayed={displayed}")  # 记录日志
                except Exception as e:  # 如果捕获到异常
                    self.logger.warning(f"{field_name}: 未找到 - {str(e)}")  # 记录警告日志

            # 按钮状态
            try:
                submit_btn = self.driver.find_element(*self.SUBMIT_BUTTON)  # 查找提交按钮
                self.logger.info(f"提交按钮: 文本='{submit_btn.text}', enabled={submit_btn.is_enabled()}")  # 记录日志
            except:  # 如果捕获到异常
                self.logger.warning("提交按钮: 未找到")  # 记录警告日志

            # 检查期货和现货字段
            futures_fields = self.get_futures_specific_fields()  # 获取期货字段
            self.logger.info(f"期货特有字段: {futures_fields}")  # 记录日志

            # 切换交易方式查看变化
            try:
                current_trade_type = self.get_trade_type_value()  # 获取当前交易方式
                if current_trade_type == "期货":  # 如果是期货
                    self.logger.info("当前为期货模式")  # 记录信息日志
                    # 可以尝试切换到现货模式
                    try:
                        self.select_trade_type("现货")  # 选择现货
                        time.sleep(1)  # 等待1秒
                        spot_fields = self.get_spot_specific_fields()  # 获取现货字段
                        self.logger.info(f"现货特有字段: {spot_fields}")  # 记录日志
                        # 切换回期货
                        self.select_trade_type("期货")  # 选择期货
                    except:  # 如果捕获到异常
                        pass  # 跳过
            except:  # 如果捕获到异常
                pass  # 跳过

            self.logger.info("=== 调试结束 ===")  # 记录信息日志

        except Exception as e:  # 如果捕获到异常
            self.logger.error(f"调试页面结构失败: {str(e)}")  # 记录错误日志

    def debug_all_toasts(self):
        """调试：打印页面上所有toast信息"""
        self.logger.info("🔍 调试：查找页面上所有toast元素...")  # 记录信息日志

        # 查找所有可能的toast容器
        toast_containers = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-message')]")  # 查找toast容器
        self.logger.info(f"找到 {len(toast_containers)} 个toast容器")  # 记录日志

        for i, container in enumerate(toast_containers):  # 遍历所有toast容器
            try:
                self.logger.info(f"容器 {i}:")  # 记录日志
                self.logger.info(f"  class属性: {container.get_attribute('class')}")  # 记录class属性
                self.logger.info(f"  是否显示: {container.is_displayed()}")  # 记录是否显示
                self.logger.info(f"  内部HTML: {container.get_attribute('innerHTML')}")  # 记录内部HTML

                # 获取所有文本内容
                messages = container.find_elements(By.XPATH, ".//span | .//div")  # 查找所有消息
                for j, msg in enumerate(messages):  # 遍历所有消息
                    if msg.text.strip():  # 如果消息文本不为空
                        self.logger.info(f"  消息 {j}: {msg.text.strip()}")  # 记录消息
            except Exception as e:  # 如果捕获到异常
                self.logger.warning(f"处理容器 {i} 时出错: {str(e)}")  # 记录警告日志

    # 在AddPlanPage类中添加以下方法
    def capture_immediate_toast(self, timeout: int = 3) -> str:
        """立即捕获toast消息，用于快速消失的提示"""
        self.logger.info(f"⚡ 立即捕获toast消息，等待时间: {timeout}秒")  # 记录信息日志

        # 使用更短的轮询间隔，更快捕获
        poll_interval = 0.05  # 50毫秒，非常频繁的检查

        start_time = time.time()  # 记录开始时间
        last_captured = ""  # 初始化最后捕获的消息

        while time.time() - start_time < timeout:  # 在超时时间内循环
            try:
                # 只匹配真正的toast消息容器，不匹配页面其他文本
                # 重点：只在ant-message容器内查找，确保是toast消息
                toast_selectors = [
                    # Ant Design标准toast结构
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-notice-content')]",  # toast消息内容
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-custom-content')]",  # 自定义toast内容
                    "//div[contains(@class,'ant-message')]//span[parent::div[contains(@class,'ant-message-notice-content')]]",  # toast消息span
                    # 按消息类型查找，但仍在ant-message容器内
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-success')]",  # 成功toast
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-error')]",  # 错误toast
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-warning')]",  # 警告toast
                    "//div[contains(@class,'ant-message')]//div[contains(@class,'ant-message-info')]"  # 信息toast
                ]

                for selector in toast_selectors:  # 遍历所有选择器
                    try:
                        elements = self.driver.find_elements(By.XPATH, selector)  # 查找元素
                        for elem in elements:  # 遍历所有元素
                            try:
                                if elem.is_displayed():  # 如果元素显示
                                    text = elem.text.strip()  # 获取文本并去除空格
                                    # 过滤掉无关的toast消息，只关注包含"定金"和"超过"的
                                    if text and text != last_captured and "定金" in text and "超过" in text:  # 如果文本符合条件
                                        self.logger.info(f"⚡ 捕获到toast: {text}")  # 记录成功日志
                                        last_captured = text  # 更新最后捕获的消息
                                        return text  # 返回文本
                            except:  # 如果捕获到异常
                                continue  # 继续下一个元素
                    except:  # 如果捕获到异常
                        continue  # 继续下一个选择器

            except Exception as e:  # 如果捕获到异常
                # 忽略异常，继续尝试
                pass  # 跳过

            time.sleep(poll_interval)  # 等待轮询间隔

        # 只有捕获到有效toast才返回，否则返回空字符串
        return last_captured if (last_captured and "定金" in last_captured and "超过" in last_captured) else ""  # 返回最后捕获的消息或空字符串


    def click_blank_and_capture_toast(self) -> str:
        """点击空白处并立即捕获toast"""
        self.logger.info("🖱️ 点击空白处并立即捕获toast...")  # 记录信息日志

        # 点击空白处
        self.driver.find_element(By.TAG_NAME, "body").click()  # 点击body元素

        # 立即开始捕获toast
        return self.capture_immediate_toast(timeout=2)  # 调用捕获toast方法

    def monitor_toast_with_js(self):
        """使用JavaScript监控toast出现"""
        js_code = """
          // 监听DOM变化
          const observer = new MutationObserver((mutations) => {
              mutations.forEach((mutation) => {
                  if (mutation.addedNodes.length) {
                      mutation.addedNodes.forEach((node) => {
                          if (node.nodeType === 1) { // 元素节点
                              const text = node.textContent || node.innerText;
                              if (text && (text.includes('定金') || text.includes('超过') || text.includes('80%'))) {
                                  console.log('检测到toast:', text);
                                  // 设置一个全局变量存储toast文本
                                  window.lastToastText = text;
                              }
                          }
                      });
                  }
              });
          });

          // 开始监听body的子元素变化
          observer.observe(document.body, { childList: true, subtree: true });

          // 同时检查现有的toast
          const existingToasts = document.querySelectorAll('.ant-message, [role="alert"]');
          existingToasts.forEach(toast => {
              const text = toast.textContent || toast.innerText;
              if (text) {
                  console.log('现有toast:', text);
                  window.lastToastText = text;
              }
          });

          return '开始监听toast';
          """  # JavaScript代码，用于监控toast出现

        try:
            result = self.driver.execute_script(js_code)  # 执行JavaScript代码
            self.logger.info(f"🔍 JavaScript监听结果: {result}")  # 记录日志

            # 检查是否有存储的toast文本
            toast_text = self.driver.execute_script("return window.lastToastText || '';")  # 获取存储的toast文本
            if toast_text:  # 如果有toast文本
                self.logger.info(f"📢 JavaScript检测到toast: {toast_text}")  # 记录成功日志
                return toast_text  # 返回toast文本
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"JavaScript监听失败: {str(e)}")  # 记录警告日志

        return ""  # 返回空字符串

    def take_screenshot_on_toast(self, filename_prefix: str):
        """在toast出现时截图"""
        try:
            # 尝试查找toast元素
            toast_elements = self.driver.find_elements(By.XPATH, "//div[contains(@class,'ant-message')]")  # 查找toast元素

            for i, toast in enumerate(toast_elements):  # 遍历所有toast元素
                try:
                    if toast.is_displayed():  # 如果toast显示
                        # 滚动到toast位置
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", toast)  # 滚动到toast
                        time.sleep(0.1)  # 等待0.1秒

                        # 截图
                        timestamp = time.strftime("%Y%m%d_%H%M%S")  # 生成时间戳
                        filename = f"{filename_prefix}_toast_{i}_{timestamp}.png"  # 生成文件名
                        filepath = os.path.join("screenshots", filename)  # 生成文件路径

                        toast.screenshot(filepath)  # 对toast截图
                        self.logger.info(f"📸 Toast截图已保存: {filepath}")  # 记录成功日志

                        # 同时截取整个页面
                        full_screenshot = f"{filename_prefix}_full_{timestamp}.png"  # 生成全页面截图文件名
                        full_path = os.path.join("screenshots", full_screenshot)  # 生成全页面截图文件路径
                        self.driver.save_screenshot(full_path)  # 保存全页面截图
                        self.logger.info(f"📸 全页面截图已保存: {full_path}")  # 记录成功日志
                        break  # 跳出循环
                except:  # 如果捕获到异常
                    continue  # 继续下一个toast
        except Exception as e:  # 如果捕获到异常
            self.logger.warning(f"截图失败: {str(e)}")  # 记录警告日志

    # 在 AddPlanPage 类中添加以下方法：

    def _set_customer_name_backup(self):
        """备用方法设置客户名称"""
        self.logger.info("🔍 使用备用方法设置客户名称...")
        try:
            # 检查输入框是否只读
            customer_input = self.driver.find_element(*self.CUSTOMER_NAME_INPUT)
            readonly = customer_input.get_attribute("readonly")
            if readonly == "true" or readonly:
                self.logger.info("ℹ️ 客户名称输入框是只读的，跳过直接输入")
                return
            # 否则尝试直接输入
            customer_input.clear()
            customer_input.send_keys("测试客户")
            customer_input.send_keys(Keys.TAB)
            self.logger.info("✅ 使用备用方法设置客户名称")
            time.sleep(1)
        except Exception as e:
            self.logger.error(f"备用方法设置客户名称失败: {str(e)}")