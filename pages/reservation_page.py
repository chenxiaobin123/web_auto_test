"""
金塑E管家预约演示页面类
功能：处理预约演示表单的打开、信息输入、提交及结果校验
核心优化：适配页面实际行为（空值红字提示、字数超限仅限制输入），提升定位器稳定性
"""
# 导入Selenium的By类，用于指定元素定位策略（如ID、XPATH等）
from selenium.webdriver.common.by import By
# 导入Selenium的显式等待工具，用于主动等待元素加载完成
from selenium.webdriver.support.ui import WebDriverWait
# 导入Selenium的预期条件工具，用于判断元素状态（如可见、可点击等）
from selenium.webdriver.support import expected_conditions as EC
# 导入自定义的基础页面类，封装通用的页面操作（如点击、输入等）
from .base_page import BasePage
# 导入配置工具，用于读取测试环境的URL等配置
from ..utils.config_utils import get_config


class ReservationPage(BasePage):
    """预约演示页面类（处理表单提交、必填校验、字数限制等核心场景）"""

    # 元素定位器（基于页面实际DOM优化，确保定位稳定）
    INPUT_COMPANY = (By.ID, "basic_orgName")  # 企业名称输入框，用ID定位（页面中唯一且稳定）
    INPUT_CONTACT = (By.ID, "basic_contactPerson")  # 联系人输入框，用ID定位
    INPUT_PHONE = (By.ID, "basic_contactPhone")  # 联系电话输入框，用ID定位
    TEXTAREA_DEMAND = (By.ID, "basic_content")  # 需求描述文本框，用ID定位
    BTN_SUBMIT = (By.XPATH, "//*[@id='publicity-form']/div/div/div[2]/form/div/div[6]/button")  # 提交按钮，用精确XPath定位确保唯一
    TEXT_ERROR = (By.CSS_SELECTOR, "div.ant-form-item-explain-error")  # 红字错误提示，匹配Ant Design表单错误的标准样式
    TEXT_SUCCESS = (By.XPATH, "//div[contains(text(),'提交成功') or contains(text(),'预约成功')]")  # 成功提示，包含两种可能的文本
    LINK_RESERVATION = (By.XPATH, "//a[contains(normalize-space(text()),'预约演示')]")  # 预约演示链接，忽略文本空格确保匹配

    def __init__(self, driver):
        """初始化页面：传入浏览器驱动，设置等待时间和基础URL"""
        super().__init__(driver)  # 调用父类BasePage的初始化方法，继承通用操作
        self.logger.info("初始化预约演示页面")  # 记录日志，标记页面初始化开始
        self.wait = WebDriverWait(driver, 15)  # 初始化显式等待对象，最长等待15秒（适配页面响应延迟）
        # 从配置中获取宣传页URL，移除登录路径部分以确保正确跳转
        self.base_url = get_config().get('test_env', {}).get('base_url', '').replace('/user/login', '')
        self.logger.info(f"宣传页URL：{self.base_url}")  # 记录日志，输出宣传页URL

    def open_reservation_form(self):
        """打开宣传页并导航到预约表单：点击预约链接→滚动到表单区域→确认加载完成"""
        self.driver.get(self.base_url)  # 打开宣传页基础URL
        self.wait_for_page_load()  # 等待页面完全加载（调用BasePage的通用等待方法）
        self.logger.info("已打开宣传页，准备点击预约演示链接")

        # 等待"预约演示"链接可点击（确保点击时元素状态正常）
        reservation_link = self.wait.until(EC.element_to_be_clickable(self.LINK_RESERVATION))
        self.click_element(self.LINK_RESERVATION)  # 点击预约演示链接（调用BasePage的通用点击方法）
        self.logger.info("已点击预约演示链接，导航至表单区域")

        # 等待企业名称输入框出现（作为表单加载完成的标志）
        company_input = self.wait.until(EC.presence_of_element_located(self.INPUT_COMPANY))
        # 执行JS脚本将企业名称输入框滚动到视图底部（确保表单区域完全可见）
        self.driver.execute_script("arguments[0].scrollIntoView(false);", company_input)
        self.driver.implicitly_wait(1)  # 短暂等待滚动效果完成
        self.logger.info("表单区域滚动到位")

        # 等待企业名称输入框可点击（确认表单可交互）
        self.wait.until(EC.element_to_be_clickable(self.INPUT_COMPANY))
        self.logger.info("表单准备完成，可输入信息")

    def input_reservation_info(self, company="", contact="", phone="", demand=""):
        """输入预约表单信息：按字段依次输入，为空则不输入（适配空值校验场景）"""
        if company:  # 若企业名称不为空，清空后输入
            self.clear_and_input(self.INPUT_COMPANY, company)
        if contact:  # 若联系人不为空，清空后输入
            self.clear_and_input(self.INPUT_CONTACT, contact)
        if phone:  # 若联系电话不为空，清空后输入
            self.clear_and_input(self.INPUT_PHONE, phone)
        if demand:  # 若需求描述不为空，清空后输入
            self.clear_and_input(self.TEXTAREA_DEMAND, demand)
        self.logger.info("已完成预约演示表单信息输入")

    def click_submit(self):
        """点击提交按钮：优先正常点击，失败则用JS强制点击（避免元素遮挡导致失败）"""
        try:
            # 等待提交按钮出现
            submit_btn = self.wait.until(EC.presence_of_element_located(self.BTN_SUBMIT))
            # 执行JS脚本将提交按钮滚动到视图中心（确保完全可见）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
            self.driver.implicitly_wait(1)  # 短暂等待滚动效果完成

            # 等待提交按钮可点击后，进行正常点击
            submit_btn = self.wait.until(EC.element_to_be_clickable(self.BTN_SUBMIT))
            submit_btn.click()
            self.logger.info("正常点击提交按钮成功")
        except Exception as e:
            # 若正常点击失败，记录警告日志并尝试JS强制点击
            self.logger.warning(f"正常点击提交按钮失败，尝试JS强制点击：{str(e)}")
            submit_btn = self.find_element(self.BTN_SUBMIT)  # 找到提交按钮元素
            self.driver.execute_script("arguments[0].click();", submit_btn)  # JS强制点击
            self.logger.info("JS强制点击提交按钮成功")

    def get_error_msg(self):
        """获取错误提示信息：等待红字提示可见，返回去重后的文本（适配空值校验场景）"""
        # 等待至少一个错误提示元素可见（确保能获取到文本）
        self.wait.until(EC.visibility_of_any_elements_located(self.TEXT_ERROR))
        error_elements = self.find_elements(self.TEXT_ERROR)  # 找到所有错误提示元素
        # 提取每个错误提示的文本，去重并过滤空文本
        error_texts = list(set([e.text.strip() for e in error_elements if e.text.strip()]))
        self.logger.info(f"获取到错误提示列表：{error_texts}")
        return " | ".join(error_texts)  # 多个错误用"|"拼接返回

    def get_success_msg(self):
        """获取成功提示信息：等待成功提示出现并返回文本（适配提交成功场景）"""
        # 等待成功提示元素出现
        success_element = self.wait.until(EC.presence_of_element_located(self.TEXT_SUCCESS))
        success_msg = success_element.text.strip()  # 获取并清理成功提示文本
        self.logger.info(f"获取到成功提示：{success_msg}")
        return success_msg

    def get_demand_length(self):
        """获取需求描述实际输入长度（适配字数限制场景：页面仅限制输入不提示）"""
        # 获取需求描述文本框的实际输入值，为空时返回空字符串
        demand_text = self.find_element(self.TEXTAREA_DEMAND).get_attribute("value") or ""
        actual_length = len(demand_text)  # 计算输入文本的长度
        self.logger.info(f"需求描述实际输入长度：{actual_length}字")
        return actual_length

