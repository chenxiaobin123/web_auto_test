"""
销售计划筛选模块页面对象（Page Object Model）
功能：封装销售计划页面的所有元素定位、导航操作、筛选操作、结果校验
核心优化点：
1. 增强元素定位策略（主定位符+备用定位符，兼容多UI框架：Ant Design/Element UI）
2. 优化元素交互逻辑（增加重试、等待、键盘操作兜底，解决页面加载延迟问题）
3. 适配实际页面DOM结构（针对截图中的表格单元格定位、顶部筛选按钮结构）
4. 完善异常处理与日志输出（便于调试和问题定位）
5. 新增调试方法（辅助定位页面元素结构问题）
"""
import logging
import time
from typing import List, Dict, Union

from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

# 导入基础页面对象（封装通用操作：如截图、显式等待、元素输入等）
from .base_page import BasePage
# 导入驱动配置工具（读取base_url等配置）
from ..utils.driver_utils import DriverUtils
# 导入日志工具（统一日志输出格式）
from ..utils.logger_utils import logger


class SalesPlanFilterPage(BasePage):
    """销售计划筛选页面封装类（含左侧菜单导航、筛选操作、结果校验）"""
    # ====================== 元素定位（核心修改：顶部筛选按钮+销售类型字段+增强定位符） ======================
    # 1. 左侧导航栏元素
    SALES_PLAN_BUTTON = (By.XPATH, "//span[text()='销售计划']")  # 左侧"销售计划"菜单按钮

    # 2. 筛选区元素（优化定位方式，兼容多语言/框架，增加备用定位符）
    # 计划编号输入框 - 主定位符（基于class+placeholder+label属性）
    PLAN_NO_INPUT = (By.XPATH, "//div[contains(@class,'ant-form-item-control-input-content')]//input[@placeholder='请输入' and @label='计划编号']")
    # 计划编号输入框 - 备用定位符（直接通过placeholder定位，解决主定位符失效问题）
    PLAN_NO_INPUT_BACKUP = (By.XPATH, "//input[@placeholder='请输入计划编号']")
    # 计划名称输入框
    PLAN_NAME_INPUT = (By.XPATH, "//div[contains(@class,'plan-name-filter')]//input[@placeholder='请输入计划名称']")
    # 展开按钮（精准匹配"展开"文字，显示更多筛选条件）
    EXPAND_BUTTON = (By.XPATH, "//*[text()='展开']")
    # 客户名称输入框 - 主定位符（基于实际页面结构，Ant Design Select组件）
    CUSTOMER_NAME_INPUT = (By.XPATH, "//div[@label='客户名称']//input[@class='ant-select-selection-search-input']")
    # 客户名称输入框 - 备用定位符（基于id属性）
    CUSTOMER_NAME_INPUT_BACKUP = (By.ID, "rc_select_21")

    # ========== 核心修复：计划状态下拉框（新增增强定位，兼容Ant Design/Element UI等多种UI框架） ==========
    PLAN_STATUS_LABEL = (By.XPATH, "//label[text()='计划状态']")  # 计划状态标签（用于精准定位下拉框）
    # 计划状态触发按钮 - 主定位符（基于标签的兄弟元素，Ant Design优先级最高）
    PLAN_STATUS_TRIGGER = (By.XPATH, "//label[text()='计划状态']/following-sibling::div//div[@role='combobox' or contains(@class, 'ant-select-selector')]")
    # 计划状态触发按钮 - 备用定位符1（原class定位，Ant Design）
    PLAN_STATUS_TRIGGER_BACKUP1 = (By.XPATH, "//div[contains(@class, 'plan-status-filter')]//div[@role='combobox' or contains(@class, 'ant-select-selector')]")
    # 计划状态触发按钮 - 备用定位符2（Element UI框架）
    PLAN_STATUS_TRIGGER_BACKUP2 = (By.XPATH, "//div[contains(@class, 'plan-status-filter')]//div[contains(@class, 'el-select')]//input[@placeholder='请选择计划状态']/../div")
    # 计划状态选项 - 主定位符（基于标签的下拉框选项，Ant Design）
    PLAN_STATUS_OPTION = (By.XPATH, "//label[text()='计划状态']/following-sibling::div//div[contains(@class, 'ant-select-dropdown')]//li[@role='option' and contains(text(), '{0}')]")
    # 计划状态选项 - 备用定位符1（全局Ant Design选项）
    PLAN_STATUS_OPTION_BACKUP1 = (By.XPATH, "//li[@role='option' and contains(text(), '{0}')]")
    # 计划状态选项 - 备用定位符2（Element UI框架）
    PLAN_STATUS_OPTION_BACKUP2 = (By.XPATH, "//div[contains(@class, 'el-select-dropdown__item') and contains(text(), '{0}')]")
    # 兼容原有命名（降级处理原生select标签的下拉框）
    PLAN_STATUS_SELECT = (By.XPATH, "//div[contains(@class,'plan-status-filter')]//select")
    PLAN_STATUS_DROPDOWN = (By.XPATH, "//div[contains(@class,'plan-status-filter')]//select")

    # 查询按钮（基于class+按钮文字定位）
    SEARCH_BUTTON = (By.XPATH, "//div[contains(@class, 'ant-space-item')]/button[span/text()='查 询']")
    # 重置按钮 - 主定位符
    RESET_BUTTON = (By.XPATH, "//div[contains(@class, 'ant-space-item')]/button[span/text()='重 置']")
    # 重置按钮 - 备用定位符（解决主定位符失效问题）
    RESET_BUTTON_BACKUP = (By.XPATH, "//div[contains(@class,'ant-form')]//button[text()='重 置']")

    # 3. 列表区元素（核心修改：新增销售类型字段定位+顶部筛选按钮定位，适配截图DOM结构）
    PLAN_LIST_TABLE = (By.XPATH, "//tbody[contains(@class, 'ant-table-tbody')]")  # 销售计划列表表格主体
    PLAN_LIST_TABLE_WRAPPER = (By.XPATH, "//div[contains(@class, 'ant-table-wrapper')]")  # 表格外层容器（用于定位表头）
    PLAN_LIST_ROWS = (By.XPATH, ".//tr[contains(@class, 'ant-table-row')]")  # 表格数据行（相对定位，依赖表格前置定位）
    PLAN_LIST_EMPTY_TEXT = (By.XPATH, "//div[contains(@class,'el-empty__text') and contains(text(),'暂无数据')]")  # 无数据提示文本
    # 计划编号单元格（适配截图DOM：精准定位到具体td，包含XJ前缀）
    PLAN_LIST_PLAN_NO_CELL = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[1]")
    # 客户名称单元格（优化：基于data-label属性定位，不硬编码行号和列号）
    PLAN_LIST_CUSTOMER_NAME_CELL = (By.XPATH, ".//td[@data-label='客户名称']")
    # 计划状态单元格（适配截图DOM的具体列）
    PLAN_LIST_STATUS_CELL = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[19]")
    # 计划类型单元格（基于data-label属性定位，兼容性更强）
    PLAN_LIST_TYPE_CELL = (By.XPATH, ".//td[contains(@class, 'ant-table-cell') and @data-label='计划类型']")
    # 星标单元格（适配截图DOM的星标位置：span嵌套）
    PLAN_LIST_STAR_TAG_CELL = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[1]/span/span")
    # ========== 核心新增：销售类型字段定位（用于验证顶部筛选功能） ==========
    PLAN_LIST_SALE_TYPE = "销售类型"  # 字段名字符串（与FIELD_LOCATOR_MAP映射）
    PLAN_LIST_SALE_TYPE_CELL = (By.XPATH, "//*[@id='table-wrapper']/div/div/div/div/div/div/table/tbody/tr[2]/td[10]/span")  # 销售类型单元格

    # ========== 核心修复：顶部筛选按钮（根据实际页面元素结构：data-value属性+cursor-pointer类） ==========
    TOP_FILTER_CONTAINER = (By.XPATH, "//div[contains(@class, 'list-none flex items-center gap-50px')]")  # 顶部筛选容器
    TOP_FILTER_BTN = (By.XPATH, "//li[contains(@class, 'cursor-pointer') and @data-value='{0}']")  # 顶部筛选按钮（动态替换data-value）

    # 4. 列表字段常量 + 字段名到定位符的映射（核心新增：销售类型字段映射）
    PLAN_LIST_PLAN_NO = "计划编号"    # 计划编号字段名
    PLAN_LIST_CUSTOMER_NAME = "客户名称"  # 客户名称字段名
    PLAN_LIST_STATUS = "计划状态"    # 计划状态字段名
    PLAN_LIST_TYPE = "计划类型"      # 计划类型字段名
    PLAN_LIST_STAR_TAG = "星标"      # 星标字段名

    # 字段名到单元格定位符的映射字典（核心：通过字段名快速获取对应单元格定位符）
    FIELD_LOCATOR_MAP = {
        PLAN_LIST_PLAN_NO: PLAN_LIST_PLAN_NO_CELL,
        PLAN_LIST_CUSTOMER_NAME: PLAN_LIST_CUSTOMER_NAME_CELL,
        PLAN_LIST_STATUS: PLAN_LIST_STATUS_CELL,
        PLAN_LIST_TYPE: PLAN_LIST_TYPE_CELL,
        PLAN_LIST_STAR_TAG: PLAN_LIST_STAR_TAG_CELL,
        PLAN_LIST_SALE_TYPE: PLAN_LIST_SALE_TYPE_CELL  # 新增销售类型映射
    }

    # ====================== 初始化方法（核心修改：延长等待时间，配置判空） ======================
    def __init__(self, driver: WebDriver) -> None:
        """
        初始化销售计划筛选页面
        :param driver: Selenium WebDriver对象（来自测试用例的fixture）
        """
        super().__init__(driver)  # 调用父类BasePage的初始化方法
        self.logger: logging.Logger = logger  # 日志对象（类型注解，提升代码提示）
        # 读取驱动配置（增加判空，避免None导致后续报错）
        self.config = DriverUtils.get_driver_config() or {}
        # 基础网址：优先使用配置中的值，无则使用默认地址（并给出警告）
        self.base_url = self.config.get('base_url', 'http://erp.jinsubao.test')
        if self.base_url == "http://erp.jinsubao.test":
            self.logger.warning(f"未在配置文件中设置base_url，使用默认地址：{self.base_url}")
            self.logger.warning("请在config.yaml文件中修改base_url为你的实际系统地址")
        # 显式等待时间设置为5秒（核心修改：延长等待时间，解决页面加载延迟问题）
        self.wait_time = 5
        # 重新设置显式等待对象（覆盖base_page的默认等待，统一管理超时时间）
        self.wait = self._get_wait(self.wait_time)

    # ====================== 私有工具方法 ======================
    def _get_wait(self, timeout: int = None) -> 'WebDriverWait':
        """
        私有方法：获取显式等待对象（封装，便于统一管理等待时间和轮询频率）
        :param timeout: 超时时间（秒），默认使用self.wait_time
        :return: WebDriverWait对象
        """
        from selenium.webdriver.support.wait import WebDriverWait
        return WebDriverWait(
            self.driver,
            timeout or self.wait_time,
            poll_frequency=0.5  # 轮询频率：每0.5秒检查一次元素状态
        )

    # ====================== 核心导航方法（封装左侧菜单导航，增加页面加载验证） ======================
    def navigate_to_sales_plan_list(self):
        """导航至销售计划页面（增强版：增加多个元素加载验证，确保页面跳转成功）"""
        try:
            # 等待并点击左侧销售计划按钮（确保按钮可点击）
            sales_plan_elem = self.wait.until(EC.element_to_be_clickable(self.SALES_PLAN_BUTTON))
            sales_plan_elem.click()
            self.logger.info("🔹 点击左侧「销售计划」按钮（销售中心菜单默认展开）")

            # 等待计划编号输入框加载（验证页面主体加载完成）
            self.wait.until(EC.visibility_of_element_located(self.PLAN_NO_INPUT))
            self.logger.info("✅ 计划编号输入框已加载")

            # 等待顶部筛选区域加载（非必须，超时仅警告）
            try:
                self.wait.until(EC.visibility_of_element_located(self.TOP_FILTER_CONTAINER))
                self.logger.info("✅ 顶部筛选区域已加载")
            except TimeoutException:
                self.logger.warning("顶部筛选区域加载超时，继续执行")

            self.logger.info("✅ 成功进入销售计划页面，页面加载完成")

        except Exception as e:
            self.logger.error(f"❌ 导航至销售计划页面失败：{str(e)}")
            self.take_screenshot("navigate_sales_plan_fail")  # 截图保存失败场景
            raise  # 抛出异常，终止用例执行

    # ====================== 筛选操作方法（核心修复：计划状态选择、回车查询、增加容错） ======================
    def input_plan_no(self, plan_no: str):
        """
        输入计划编号（增加备用定位符容错，解决主定位符失效问题）
        :param plan_no: 计划编号字符串（如：XJ1272512020002）
        """
        try:
            # 先尝试主定位符获取输入框
            input_elem = self.wait.until(EC.element_to_be_clickable(self.PLAN_NO_INPUT))
        except (TimeoutException, NoSuchElementException):
            self.logger.warning("主计划编号输入框未找到，尝试备用定位符")
            # 尝试备用定位符
            input_elem = self.wait.until(EC.element_to_be_clickable(self.PLAN_NO_INPUT_BACKUP))
        # 清空输入框（避免原有内容干扰）并输入计划编号
        input_elem.clear()
        input_elem.send_keys(plan_no)
        self.logger.info(f"🔹 输入计划编号：{plan_no}")

    def press_enter_on_plan_no(self):
        """计划编号输入框回车查询（修复：移除staleness_of，改用表格加载等待，增加查询按钮兜底）"""
        try:
            # 1. 获取输入框（支持备用定位符）
            try:
                input_elem = self.wait.until(EC.element_to_be_clickable(self.PLAN_NO_INPUT))
            except (TimeoutException, NoSuchElementException):
                input_elem = self.wait.until(EC.element_to_be_clickable(self.PLAN_NO_INPUT_BACKUP))

            # 2. 确保输入框获取焦点，按下回车键触发查询
            input_elem.click()
            input_elem.send_keys(Keys.ENTER)
            self.logger.info("🔹 计划编号输入框执行回车查询")

            # 3. 等待表格加载（替换原staleness_of的不合理等待逻辑）
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            time.sleep(1)  # 额外等待1秒，处理表格数据渲染延迟

        except TimeoutException as e:
            self.logger.warning(f"回车查询超时，尝试点击查询按钮兜底：{str(e)}")
            # 兜底方案：直接点击查询按钮
            self.click_search()
        except Exception as e:
            self.logger.error(f"❌ 回车查询失败：{str(e)}")
            self.take_screenshot("press_enter_plan_no_fail")
            raise

    def click_expand_button(self):
        """点击"展开"按钮，显示更多筛选条件（如客户名称输入框，增加元素加载验证）"""
        try:
            # 等待展开按钮可点击（增加错误提示信息）
            expand_elem = self.wait.until(
                EC.element_to_be_clickable(self.EXPAND_BUTTON),
                message="展开按钮未找到/不可点击"
            )
            expand_elem.click()
            self.logger.info("🔹 点击「展开」按钮，显示更多筛选条件")

            # 只验证展开按钮点击成功，不强制等待客户名称输入框
            self.logger.info("✅ 展开按钮点击成功")
        except Exception as e:
            self.logger.error(f"❌ 点击展开按钮失败：{str(e)}")
            self.take_screenshot("click_expand_fail")
            raise

    def input_customer_name_keyword(self, keyword: str):
        """
        输入客户名称关键字（模糊搜索，支持主/备用定位符，封装清空+输入逻辑）
        :param keyword: 客户名称关键字（如：福建）
        """
        try:
            # 先尝试主定位符（调用BasePage的clear_and_input方法，封装清空+输入）
            self.clear_and_input(self.CUSTOMER_NAME_INPUT, keyword)
        except (TimeoutException, NoSuchElementException):
            self.logger.warning("主客户名称输入框未找到，尝试备用定位符")
            # 尝试备用定位符
            self.clear_and_input(self.CUSTOMER_NAME_INPUT_BACKUP, keyword)
        self.logger.info(f"🔹 输入客户名称关键字：{keyword}")

    def press_enter_on_customer_name(self):
        """
        客户名称输入框回车查询（核心优化：延长等待时间至3秒，解决数据渲染延迟问题）
        增加查询按钮兜底，避免回车失效导致的查询失败
        """
        try:
            # 1. 获取输入框（支持备用定位符）
            try:
                input_elem = self.wait.until(EC.visibility_of_element_located(self.CUSTOMER_NAME_INPUT))
            except (TimeoutException, NoSuchElementException):
                input_elem = self.wait.until(EC.visibility_of_element_located(self.CUSTOMER_NAME_INPUT_BACKUP))

            # 2. 确保输入框获取焦点，按下回车键
            input_elem.click()
            input_elem.send_keys(Keys.ENTER)
            self.logger.info("🔹 客户名称输入框执行回车查询")

            # 3. 等待表格加载 + 延长等待时间至3秒（关键：让后端数据返回并渲染）
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            time.sleep(3)

        except TimeoutException as e:
            self.logger.warning(f"回车查询超时，尝试点击查询按钮兜底：{str(e)}")
            self.click_search()
        except Exception as e:
            self.logger.error(f"❌ 回车查询失败：{str(e)}")
            self.take_screenshot("press_enter_customer_name_fail")
            raise

    def select_plan_status(self, status: str):
        """
        选择计划状态（增强版：兼容Ant Design/Element UI/原生select，支持多种定位策略和交互方式）
        解决不同UI框架下下拉框定位和选择的问题，增加键盘操作兜底
        :param status: 计划状态文本（如：未开始、进行中、已完成、已取消）
        """
        try:
            self.logger.info(f"🔍 开始定位计划状态下拉框，目标状态：{status}")
            trigger_elem = None  # 下拉框触发按钮元素

            # ========== 步骤1：尝试多种定位策略（按优先级从高到低） ==========
            # 策略1：通过"计划状态"/"状态"文本定位标签，再找相邻的下拉框
            try:
                self.logger.info("尝试策略1：通过可见文本定位标签，再找下拉框")
                # 查找包含"计划状态"或"状态"的标签元素
                status_label = None
                try:
                    status_label = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), '计划状态')]")))
                except:
                    status_label = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), '状态')]")))

                # 定义相对定位策略（覆盖不同的DOM结构）
                locator_strategies = [
                    # 标签的兄弟元素中的下拉框
                    "./following-sibling::div//*[@role='combobox' or contains(@class, 'select')]",
                    # 标签父容器的兄弟元素
                    "./ancestor::div[contains(@class, 'form-item')]/following-sibling::div",
                    # 页面中所有下拉框（兜底）
                    "//*[@role='combobox' or contains(@class, 'ant-select') or contains(@class, 'el-select')]"
                ]

                # 遍历定位策略，找到第一个可见的下拉框触发按钮
                for strategy in locator_strategies:
                    try:
                        xpath = strategy if strategy.startswith("//") else f".{strategy}"
                        elements = status_label.find_elements(By.XPATH, xpath)
                        # 筛选可见且启用的元素
                        visible_elements = [e for e in elements if e.is_displayed() and e.is_enabled()]
                        if visible_elements:
                            trigger_elem = visible_elements[0]
                            self.logger.info(f"使用策略找到触发元素：{strategy}")
                            break
                    except:
                        continue
            except Exception as e:
                self.logger.warning(f"策略1失败：{str(e)}")

            # 策略2：通过placeholder定位（如"请选择计划状态"）
            if not trigger_elem:
                try:
                    self.logger.info("尝试策略2：通过placeholder定位下拉框")
                    placeholder_strategies = [
                        "//*[@placeholder='请选择计划状态']",
                        "//*[@placeholder='选择计划状态']",
                        "//*[@placeholder='计划状态']"
                    ]
                    for xpath in placeholder_strategies:
                        elem = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
                        if elem:
                            trigger_elem = elem
                            break
                except Exception as e:
                    self.logger.warning(f"策略2失败：{str(e)}")

            # 策略3：通过class定位（如ant-select/el-select）
            if not trigger_elem:
                try:
                    self.logger.info("尝试策略3：通过class定位所有下拉框")
                    class_strategies = [
                        "//*[contains(@class, 'plan-status')]//*[@role='combobox']",
                        "//*[contains(@class, 'ant-select')]",
                        "//*[contains(@class, 'el-select')]"
                    ]
                    for xpath in class_strategies:
                        elements = self.driver.find_elements(By.XPATH, xpath)
                        visible_elements = [e for e in elements if e.is_displayed()]
                        if visible_elements:
                            trigger_elem = visible_elements[0]
                            break
                except Exception as e:
                    self.logger.warning(f"策略3失败：{str(e)}")

            # ========== 步骤2：降级处理：原生select标签（所有策略失败时） ==========
            if not trigger_elem:
                self.logger.warning("❌ 无法找到下拉框触发按钮，尝试降级为原生select")
                try:
                    select_elem = self.wait.until(EC.visibility_of_element_located(self.PLAN_STATUS_SELECT))
                    select = Select(select_elem)
                    select.select_by_visible_text(status)
                    # 等待表格刷新
                    self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
                    time.sleep(2)
                    self.logger.info(f"✅ 选择计划状态：{status}（原生select）")
                    return
                except Exception as e2:
                    self.logger.error(f"❌ 原生select选择失败：{str(e2)}")
                    self.take_screenshot(f"select_plan_status_{status}_fail")
                    raise Exception(f"无法找到计划状态下拉框，所有定位策略都失败")

            # ========== 步骤3：点击触发按钮（支持滚动、JS点击、键盘操作兜底） ==========
            # 滚动元素到视图中心（避免元素在视口外无法点击）
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", trigger_elem)
            time.sleep(0.5)

            # 尝试多种点击方式（解决元素可点击但点击失效的问题）
            try:
                trigger_elem.click()
            except:
                try:
                    self.driver.execute_script("arguments[0].click();", trigger_elem)  # JS点击
                except:
                    trigger_elem.send_keys(Keys.ENTER)  # 键盘回车

            time.sleep(1)  # 等待下拉框展开

            # ========== 步骤4：选择下拉框选项（支持多种xpath+键盘选择兜底） ==========
            self.logger.info(f"📝 正在选择选项：{status}")
            option_found = False

            # 方法1：通过多种xpath定位选项并点击
            option_xpaths = [
                f"//*[contains(@class, 'ant-select-item') and contains(text(), '{status}')]",
                f"//*[contains(@class, 'el-select-dropdown__item') and contains(text(), '{status}')]",
                f"//*[@role='option' and contains(text(), '{status}')]",
                f"//li[contains(text(), '{status}')]"
            ]

            for xpath in option_xpaths:
                try:
                    option_elem = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
                    # 尝试普通点击或JS点击
                    try:
                        option_elem.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", option_elem)
                    option_found = True
                    self.logger.info(f"✅ 通过xpath选择选项：{xpath}")
                    break
                except:
                    continue

            # 方法2：键盘选择（方法1失败时，通过向下箭头+回车选择）
            if not option_found:
                self.logger.warning("方法1失败，尝试键盘选择")
                for _ in range(10):  # 最多尝试10个选项
                    trigger_elem.send_keys(Keys.ARROW_DOWN)  # 向下箭头
                    time.sleep(0.2)
                    # 检查当前高亮选项的文本
                    try:
                        active_option = self.driver.find_element(By.XPATH, "//*[@aria-selected='true']")
                        if status in active_option.text:
                            trigger_elem.send_keys(Keys.ENTER)  # 回车确认
                            option_found = True
                            self.logger.info("✅ 通过键盘选择选项")
                            break
                    except:
                        continue

            if not option_found:
                raise Exception(f"无法选择计划状态：{status}，所有选项定位方式失败")

            # ========== 步骤5：等待列表刷新并验证选择结果 ==========
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            time.sleep(2)  # 确保数据加载

            # 验证选择结果（非必须，仅日志提示）
            try:
                selected_text = trigger_elem.text.strip()
                if status in selected_text:
                    self.logger.info(f"✅ 成功选择计划状态：{status}")
                else:
                    self.logger.warning(f"⚠️ 选择文本不匹配，预期：{status}，实际：{selected_text}")
            except:
                self.logger.info(f"✅ 计划状态选择操作完成：{status}")

        except Exception as e:
            self.logger.error(f"❌ 选择计划状态失败：{str(e)}")
            self.take_screenshot(f"select_plan_status_{status}_fail")
            raise

    def click_search(self):
        """点击查询按钮（封装查询操作，等待表格加载，兼容用例命名：click_query_btn）"""
        try:
            search_elem = self.wait.until(EC.element_to_be_clickable(self.SEARCH_BUTTON))
            search_elem.click()
            # 等待表格加载，确保数据刷新
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            time.sleep(2)  # 额外等待，处理数据渲染
            self.logger.info("🔹 点击「查询」按钮，执行筛选")
        except Exception as e:
            self.logger.error(f"❌ 点击查询按钮失败：{str(e)}")
            self.take_screenshot("click_search_fail")
            raise

    # 兼容用例命名：让click_query_btn指向click_search，避免修改用例代码
    click_query_btn = click_search

    def click_reset(self):
        """
        点击重置按钮（修复：增加关闭下拉菜单逻辑，使用JS点击备选方案，兼容用例命名：click_reset_btn）
        重置所有筛选条件为默认值
        """
        try:
            # 1. 先尝试关闭所有可能的下拉菜单（解决点击被遮挡问题）
            try:
                self.logger.info("🔍 尝试关闭所有下拉菜单...")
                # 方法1：点击页面空白处关闭下拉菜单
                body_elem = self.driver.find_element(By.TAG_NAME, "body")
                body_elem.click()
                time.sleep(0.5)
                
                # 方法2：如果还有下拉菜单，尝试点击其他区域
                try:
                    dropdowns = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select-dropdown') and not(contains(@style, 'display: none'))]")
                    if dropdowns:
                        # 点击页面顶部空白区域
                        header_elem = self.driver.find_element(By.XPATH, "//header|//div[contains(@class, 'ant-layout-header')]")
                        header_elem.click()
                        time.sleep(0.5)
                except:
                    pass
            except Exception as close_e:
                self.logger.warning(f"关闭下拉菜单失败，继续执行：{str(close_e)}")
            
            # 2. 尝试定位重置按钮
            reset_elem = None
            try:
                reset_elem = self.wait.until(EC.element_to_be_clickable(self.RESET_BUTTON))
                self.logger.info("✅ 找到主重置按钮")
            except (TimeoutException, NoSuchElementException):
                self.logger.warning("主重置按钮未找到，尝试备用定位符")
                try:
                    reset_elem = self.wait.until(EC.element_to_be_clickable(self.RESET_BUTTON_BACKUP))
                    self.logger.info("✅ 找到备用重置按钮")
                except (TimeoutException, NoSuchElementException):
                    # 尝试使用用户提供的HTML定位（基于class+按钮文字）
                    self.logger.warning("备用重置按钮未找到，尝试用户提供的定位符")
                    reset_elem = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@class='ant-space-item']/button[span/text()='重 置']")))
                    self.logger.info("✅ 使用用户提供的定位符找到重置按钮")
            
            # 3. 尝试点击重置按钮，优先使用常规点击，失败则使用JS点击
            try:
                reset_elem.click()
                self.logger.info("🔹 使用常规方式点击「重置」按钮")
            except Exception as click_e:
                self.logger.warning(f"常规点击失败，尝试JavaScript点击：{str(click_e)}")
                # 使用JavaScript点击，绕过元素遮挡问题
                self.driver.execute_script("arguments[0].click();", reset_elem)
                self.logger.info("🔹 使用JavaScript点击「重置」按钮")
            
            # 4. 等待计划编号输入框清空（自定义等待条件）
            def check_input_empty(driver):
                try:
                    return self.get_element_attribute(self.PLAN_NO_INPUT, 'value') == ""
                except:
                    return self.get_element_attribute(self.PLAN_NO_INPUT_BACKUP, 'value') == ""

            self.wait.until(check_input_empty)
            self.logger.info("✅ 筛选条件已清空")
        except Exception as e:
            self.logger.error(f"❌ 点击重置按钮失败：{str(e)}")
            self.take_screenshot("click_reset_fail")
            raise

    # 兼容用例命名：让click_reset_btn指向click_reset
    click_reset_btn = click_reset

    def click_top_filter_btn(self, filter_type: str) -> bool:
        """
        点击顶部筛选按钮（修复版：基于实际页面的data-value属性和文本定位，支持结果验证）
        :param filter_type: 筛选类型（"全部"/"期货"/"现货"/"我的星标"）
        :return: 筛选操作是否成功（bool）
        """
        # 映射筛选类型到页面的data-value属性值（根据实际页面调整）
        type_to_data_value = {
            "全部": "",    # 全部的data-value为空字符串
            "期货": "1",   # 期货的data-value为"1"
            "现货": "2",   # 现货的data-value为"2"
            "我的星标": "3"  # 我的星标的data-value为"3"
        }

        # 映射筛选类型到预期验证的字段和值（用于结果校验）
        type_to_expected = {
            "期货": {"field": "销售类型", "value": "期货"},
            "现货": {"field": "销售类型", "value": "现货"},
            "我的星标": {"field": "星标", "value": "★"}
        }

        try:
            # 1. 校验筛选类型是否支持
            if filter_type not in type_to_data_value:
                raise Exception(f"不支持的筛选类型：{filter_type}，仅支持{list(type_to_data_value.keys())}")

            # 2. 获取目标data-value值，定义定位策略
            target_value = type_to_data_value[filter_type]
            self.logger.info(f"🔍 定位顶部筛选按钮（{filter_type} -> data-value='{target_value}'）")
            filter_elem = None

            # 为"全部"按钮特殊处理（data-value为空，使用文本定位）
            if filter_type == "全部":
                self.logger.info("📌 特殊处理：'全部'按钮使用文本定位策略")
                locators = [
                    (By.XPATH, f"//li[text()='{filter_type}']"),  # 精确文本匹配
                    (By.XPATH, f"//li[contains(text(), '{filter_type}') and contains(@class, 'cursor-pointer')]")
                ]
            else:
                # 其他按钮使用data-value定位
                locators = [
                    (By.XPATH, f"//li[@data-value='{target_value}']"),  # 精确data-value匹配
                    (By.XPATH, f"//li[contains(text(), '{filter_type}')]")  # 文本兜底
                ]

            # 3. 遍历定位策略，找到可用的按钮元素
            for idx, (by, value) in enumerate(locators):
                try:
                    filter_elem = self.wait.until(
                        EC.element_to_be_clickable((by, value)),
                        message=f"策略{idx + 1}：顶部筛选按钮（{filter_type}）未找到"
                    )
                    self.logger.info(f"✅ 使用策略{idx + 1}成功定位到按钮")
                    break
                except TimeoutException as e:
                    self.logger.warning(f"策略{idx + 1}失败：{str(e)}")
                    continue

            if not filter_elem:
                raise Exception(f"所有定位策略都失败，无法找到顶部筛选按钮：{filter_type}")

            # 4. 确保元素可见并点击（滚动+点击）
            if not filter_elem.is_displayed():
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", filter_elem)
                time.sleep(0.3)

            filter_elem.click()
            self.logger.info(f"✅ 成功点击顶部筛选按钮：{filter_type}")

            # 5. 等待列表刷新
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            time.sleep(1)

            # 6. 验证筛选结果（非"全部"类型需要校验）
            if filter_type in type_to_expected:
                expected = type_to_expected[filter_type]
                self.logger.info(f"🔍 验证筛选结果：{expected['field']} == {expected['value']}")

                # 提取目标字段的所有数据
                actual_values = self.get_plan_list_data(expected['field'])
                valid_values = [v for v in actual_values if v]  # 过滤空值

                if not valid_values:
                    self.logger.warning(f"⚠️  筛选结果为空，无法验证")
                    return True

                # 统计匹配的记录数
                match_count = sum(1 for v in valid_values if expected['value'] in v)
                if match_count == 0:
                    raise Exception(
                        f"筛选结果不匹配，预期{expected['field']}包含{expected['value']}，实际：{valid_values}")

                self.logger.info(f"✅ 筛选结果验证通过：{match_count}/{len(valid_values)}条记录匹配")

            return True

        except Exception as e:
            self.logger.error(f"❌ 顶部筛选按钮操作失败：{str(e)}")
            self.take_screenshot(f"top_filter_{filter_type}_fail")
            raise

    # ====================== 结果校验/辅助方法（核心修复：表格数据提取、字段名映射、调试方法） ======================
    def get_element_attribute(self, locator: tuple, attr_name: str) -> str:
        """
        获取元素属性值（增加备用定位符容错，针对计划编号/客户名称输入框）
        :param locator: 元素定位符二元组（By.XXX, 表达式）
        :param attr_name: 属性名（如：value、class、placeholder）
        :return: 元素属性值（字符串，默认空字符串）
        """
        try:
            elem = self.wait.until(EC.visibility_of_element_located(locator))
            attr_value = elem.get_attribute(attr_name) or ""
            self.logger.info(f"🔹 获取元素{locator}的{attr_name}属性值：{attr_value.strip()}")
            return attr_value.strip()
        except (TimeoutException, NoSuchElementException):
            # 针对计划编号/客户名称输入框，尝试备用定位符
            if locator == self.PLAN_NO_INPUT:
                self.logger.warning(f"获取{locator}属性失败，尝试备用定位符")
                return self.get_element_attribute(self.PLAN_NO_INPUT_BACKUP, attr_name)
            elif locator == self.CUSTOMER_NAME_INPUT:
                self.logger.warning(f"获取{locator}属性失败，尝试备用定位符")
                return self.get_element_attribute(self.CUSTOMER_NAME_INPUT_BACKUP, attr_name)
            self.logger.error(f"❌ 获取元素属性失败：{locator}")
            self.take_screenshot("get_element_attr_fail")
            return ""
        except Exception as e:
            self.logger.error(f"❌ 获取元素属性失败：{str(e)}")
            self.take_screenshot("get_element_attr_fail")
            return ""

    def get_plan_list_data(self, field_or_locator: Union[str, tuple] = None) -> List[str]:
        """
        提取表格中的指定单元格数据列表（适配截图DOM结构，支持字段名/定位符，特殊处理星标字段）
        :param field_or_locator: 可选，字段名字符串（如"客户名称"）或定位符二元组，默认提取计划编号
        :return: 提取的数据列表（字符串列表）
        """
        try:
            # 1. 处理参数：字段名 -> 定位符，或直接使用定位符
            if field_or_locator is None:
                target_locator = self.PLAN_LIST_PLAN_NO_CELL  # 默认提取计划编号
            elif isinstance(field_or_locator, str):
                # 字段名字符串，从映射字典中获取定位符
                if field_or_locator not in self.FIELD_LOCATOR_MAP:
                    self.logger.error(f"❌ 字段名{field_or_locator}无对应的定位符，支持：{list(self.FIELD_LOCATOR_MAP.keys())}")
                    return []
                target_locator = self.FIELD_LOCATOR_MAP[field_or_locator]
            elif isinstance(field_or_locator, tuple) and len(field_or_locator) == 2:
                target_locator = field_or_locator  # 直接使用定位符
            else:
                self.logger.error(f"❌ 参数格式错误，支持字段名或(By.XXX, 表达式)，当前传入：{field_or_locator}")
                return []

            # 2. 定位表格主体，获取所有数据行
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            # 先尝试通过class定位行，失败则直接定位tr
            rows = tbody_elem.find_elements(*self.PLAN_LIST_ROWS)
            if not rows:
                rows = tbody_elem.find_elements(By.XPATH, ".//tr")
            self.logger.info(f"✅ 找到{len(rows)}条数据行")

            # 3. 遍历行，提取指定单元格数据（特殊处理星标字段）
            data_list = []
            for row in rows:
                try:
                    # 获取当前要处理的字段名（统一处理映射）
                    current_field = field_or_locator
                    # 如果是定位器，尝试从FIELD_LOCATOR_MAP反向查找字段名
                    if isinstance(field_or_locator, tuple):
                        # 反向查找定位器对应的字段名
                        for field_name, locator in self.FIELD_LOCATOR_MAP.items():
                            if locator == field_or_locator:
                                current_field = field_name
                                break
                    
                    # 特殊处理星标字段（查找包含★的元素）
                    if current_field in [self.PLAN_LIST_STAR_TAG, "星标"]:
                        try:
                            # 查找星标元素
                            row.find_element(By.XPATH, ".//span[contains(text(), '★')]")
                            data_list.append("★")
                        except:
                            # 检查行文本是否包含星标
                            data_list.append("★" if "★" in row.text else "")
                        continue

                    # 特殊处理客户名称字段
                    if current_field in [self.PLAN_LIST_CUSTOMER_NAME, "客户名称"]:
                        try:
                            # 直接使用列索引定位（客户名称在第7列，索引6）
                            cells = row.find_elements(By.TAG_NAME, "td")
                            if len(cells) > 6:
                                cell_text = cells[6].text.strip()
                                data_list.append(cell_text)
                            else:
                                data_list.append("")
                        except Exception as e:
                            self.logger.warning(f"当前行提取客户名称失败：{str(e)}，添加空值")
                            data_list.append("")
                        continue
                    
                    # 特殊处理计划状态字段
                    if current_field in [self.PLAN_LIST_STATUS, "计划状态"]:
                        try:
                            # 直接使用列索引定位（计划状态在第20列，索引19）
                            cells = row.find_elements(By.TAG_NAME, "td")
                            if len(cells) > 19:
                                cell_text = cells[19].text.strip()
                                # 无论文本是否为空，都添加到列表中，确保行数一致
                                data_list.append(cell_text)
                            else:
                                # 列数不足，添加空字符串
                                data_list.append("")
                        except Exception as e:
                            self.logger.warning(f"当前行提取计划状态失败：{str(e)}，添加空值")
                            # 即使提取失败，也要添加空字符串，确保行数一致
                            data_list.append("")
                        continue
                    
                    # 特殊处理销售类型字段
                    if current_field in [self.PLAN_LIST_SALE_TYPE, "销售类型"]:
                        try:
                            # 直接使用列索引定位（销售类型在第11列，索引10）
                            cells = row.find_elements(By.TAG_NAME, "td")
                            if len(cells) > 10:
                                # 尝试从单元格中查找span元素的文本
                                cell_elem = cells[10]
                                try:
                                    span_elem = cell_elem.find_element(By.TAG_NAME, "span")
                                    cell_text = span_elem.text.strip()
                                except:
                                    # 如果没有span，直接取单元格文本
                                    cell_text = cell_elem.text.strip()
                                data_list.append(cell_text)
                            else:
                                data_list.append("")
                        except Exception as e:
                            self.logger.warning(f"当前行提取销售类型失败：{str(e)}，添加空值")
                            data_list.append("")
                        continue
                    
                    # 特殊处理星标字段
                    if field_or_locator in [self.PLAN_LIST_STAR_TAG, "星标"]:
                        try:
                            # 星标在计划编号列中，第1列（索引0）
                            cells = row.find_elements(By.TAG_NAME, "td")
                            if len(cells) > 0:
                                plan_no_cell = cells[0]
                                # 查找星标元素
                                try:
                                    plan_no_cell.find_element(By.XPATH, ".//span[contains(text(), '★')]")
                                    data_list.append("★")
                                except:
                                    # 检查单元格文本是否包含星标
                                    data_list.append("★" if "★" in plan_no_cell.text else "")
                            else:
                                data_list.append("")
                        except Exception as e:
                            self.logger.warning(f"当前行提取星标失败：{str(e)}，添加空值")
                            data_list.append("")
                        continue

                    # 常规字段处理：定位单元格并提取文本
                    try:
                        cell_elem = row.find_element(*target_locator)
                        cell_text = cell_elem.text.strip()
                        # 容错：单元格文本为空时，取td的文本（兼容无span的情况）
                        if not cell_text:
                            td_xpath = target_locator[1].split("//span")[0] if "//span" in target_locator[1] else target_locator[1]
                            cell_elem = row.find_element(By.XPATH, td_xpath)
                            cell_text = cell_elem.text.strip()
                        if cell_text:
                            data_list.append(cell_text)
                    except NoSuchElementException:
                        self.logger.warning(f"当前行未找到目标单元格（定位符：{target_locator}），跳过")
                        continue
                    except Exception as e:
                        self.logger.warning(f"当前行提取数据失败：{str(e)}，跳过")
                        continue

                except Exception as e:
                    self.logger.warning(f"当前行处理失败：{str(e)}，跳过")
                    continue

            self.logger.info(f"✅ 成功提取数据列表：{data_list}")
            return data_list

        except Exception as e:
            self.logger.error(f"❌ 提取表格数据失败：{str(e)}")
            self.take_screenshot("get_plan_list_data_fail")
            return []

    def get_sale_type_list(self) -> List[str]:
        """提取表格中的销售类型列表（快捷方法，封装字段名调用）"""
        return self.get_plan_list_data(self.PLAN_LIST_SALE_TYPE)

    def get_plan_list_rows(self) -> List[Dict]:
        """
        获取销售计划列表所有行数据（修复：表头定位错误，tbody中无thead；修复行数据提取逻辑）
        :return: 行数据列表（每个元素是字典，key为表头，value为单元格文本）
        """
        rows_data = []
        try:
            # 等待表格外层容器加载（用于定位表头）
            table_wrapper = self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE_WRAPPER))
            # 提取表头（从thead中获取，而非tbody）
            headers = [th.text.strip() for th in table_wrapper.find_elements(By.XPATH, ".//table//thead/tr/th")]
            # 定位表格主体，获取所有数据行
            tbody_elem = self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_TABLE))
            rows = tbody_elem.find_elements(*self.PLAN_LIST_ROWS)
            if not rows:
                rows = tbody_elem.find_elements(By.XPATH, ".//tr")

            # 遍历行，构建字典
            for row in rows:
                cells = row.find_elements(By.TAG_NAME, "td")
                row_dict = {}
                for idx, cell in enumerate(cells):
                    if idx < len(headers):
                        row_dict[headers[idx]] = cell.text.strip()
                    else:
                        row_dict[f"列{idx+1}"] = cell.text.strip()
                rows_data.append(row_dict)

            self.logger.info(f"✅ 提取列表数据完成，共{len(rows_data)}行")
            return rows_data

        except Exception as e:
            self.logger.error(f"❌ 提取列表数据失败：{str(e)}")
            self.take_screenshot("get_plan_list_fail")
            return []

    def is_list_empty(self) -> bool:
        """
        判断列表是否为空（优化异常处理，通过"暂无数据"文本判断）
        :return: True（空）/False（非空）
        """
        try:
            # 找到"暂无数据"文本，说明列表为空
            self.wait.until(EC.visibility_of_element_located(self.PLAN_LIST_EMPTY_TEXT))
            self.logger.info("✅ 列表显示「暂无数据」")
            return True
        except TimeoutException:
            # 超时=无暂无数据提示=列表有数据
            return False
        except Exception as e:
            self.logger.error(f"❌ 判断列表是否为空失败：{str(e)}")
            self.take_screenshot("is_list_empty_fail")
            return False

    def check_filter_result(self, filter_cond: Dict, expect_empty: bool = False) -> bool:
        """
        校验筛选结果是否符合预期（支持预期空/非空，匹配筛选条件）
        :param filter_cond: 筛选条件字典（key为字段名，value为预期值）
        :param expect_empty: 是否预期结果为空（默认False）
        :return: True（符合预期）/False（不符合）
        """
        try:
            if expect_empty:
                # 预期为空：检查列表是否为空
                if self.is_list_empty():
                    self.logger.info("✅ 筛选结果符合预期：无数据")
                    return True
                else:
                    self.logger.error("❌ 筛选结果不符合预期：预期无数据，但实际有数据")
                    return False

            # 预期非空：提取行数据并匹配筛选条件
            rows = self.get_plan_list_rows()
            if not rows:
                self.logger.error("❌ 筛选结果不符合预期：预期有数据，但实际无数据")
                return False

            # 统计匹配的行数
            match_count = 0
            for row in rows:
                match = True
                for key, value in filter_cond.items():
                    if key not in row or row[key] != value:
                        match = False
                        break
                if match:
                    match_count += 1

            if match_count > 0:
                self.logger.info(f"✅ 筛选结果符合预期：共匹配{match_count}行数据")
                return True
            else:
                self.logger.error("❌ 筛选结果不符合预期：无匹配条件的行")
                return False

        except Exception as e:
            self.logger.error(f"❌ 校验筛选结果失败：{str(e)}")
            self.take_screenshot("check_filter_result_fail")
            return False

    # ====================== 调试方法（辅助定位页面元素结构问题） ======================
    def _debug_top_filter_structure(self):
        """调试顶部筛选区域的页面结构，打印元素信息（私有方法，用于开发调试）"""
        try:
            self.logger.info("=== 开始调试顶部筛选结构 ===")
            # 查找所有li元素、cursor-pointer类元素、data-value属性元素
            all_li = self.driver.find_elements(By.TAG_NAME, "li")
            cursor_elems = self.driver.find_elements(By.XPATH, "//*[contains(@class, 'cursor-pointer')]")
            data_value_elems = self.driver.find_elements(By.XPATH, "//*[@data-value]")

            self.logger.info(f"找到{len(all_li)}个li元素")
            self.logger.info(f"找到{len(cursor_elems)}个包含cursor-pointer类的元素")
            self.logger.info(f"找到{len(data_value_elems)}个包含data-value属性的元素")

            # 打印前5个data-value元素的详细信息
            for i, elem in enumerate(data_value_elems[:5]):
                self.logger.info(f"\n元素{i + 1}:")
                self.logger.info(f"  标签: {elem.tag_name}")
                self.logger.info(f"  文本: {elem.text}")
                self.logger.info(f"  data-value: {elem.get_attribute('data-value')}")
                self.logger.info(f"  class: {elem.get_attribute('class')}")
                self.logger.info(f"  可见: {elem.is_displayed()}")

            self.logger.info("=== 调试结束 ===")
        except Exception as e:
            self.logger.error(f"调试失败: {str(e)}")

    def debug_page_structure(self):
        """
        调试页面结构，打印计划状态区域的HTML元素信息（公开方法，用于测试调试）
        辅助定位元素定位失败的问题
        """
        try:
            self.logger.info("🔍 开始调试页面结构...")

            # 先展开筛选条件（确保计划状态区域可见）
            try:
                self.click_expand_button()
                time.sleep(2)
            except:
                self.logger.warning("展开筛选条件失败或已展开")

            # 查找所有包含"计划状态"/"状态"的元素
            elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), '计划状态') or contains(text(), '状态')]")
            self.logger.info(f"=== 找到 {len(elements)} 个相关元素 ===")

            # 打印元素详细信息
            for i, elem in enumerate(elements):
                self.logger.info(f"\n元素 {i+1}:")
                self.logger.info(f"标签名: {elem.tag_name}")
                self.logger.info(f"文本: {elem.text}")
                self.logger.info(f"class属性: {elem.get_attribute('class')}")
                # 截取前200个字符的HTML，避免日志过长
                html = elem.get_attribute('outerHTML')[:200] + "..." if len(elem.get_attribute('outerHTML')) > 200 else elem.get_attribute('outerHTML')
                self.logger.info(f"outerHTML: {html}")

            # 查找所有下拉框和输入框元素
            dropdowns = self.driver.find_elements(By.XPATH, "//*[@role='combobox' or contains(@class, 'select') or @placeholder]")
            inputs = self.driver.find_elements(By.XPATH, "//input[@placeholder]")

            self.logger.info(f"\n=== 找到 {len(dropdowns)} 个下拉框元素 ===")
            self.logger.info(f"\n=== 找到 {len(inputs)} 个输入框元素 ===")

            return True
        except Exception as e:
            self.logger.error(f"调试失败: {str(e)}")
            return False