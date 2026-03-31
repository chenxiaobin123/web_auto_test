"""
金塑E管家全局访问页面类
适配框架：继承BasePage，复用日志/截图能力（基类已封装元素操作、日志、截图等通用能力）
核心功能：处理宣传页、工作台的访问与状态判断，重点优化退出登录流程（解决悬浮窗自动关闭+元素定位日志）
"""
# 导入Selenium元素定位工具（By类用于声明定位方式）
from selenium.webdriver.common.by import By
# 导入Selenium显式等待工具（WebDriverWait用于等待元素，EC是预期条件集合）
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# 导入Selenium超时异常（处理元素等待超时场景）
from selenium.common.exceptions import TimeoutException
# 导入ActionChains用于模拟鼠标悬浮、点击链等交互操作
from selenium.webdriver.common.action_chains import ActionChains
# 导入时间模块（用于操作间短暂等待）
import time
# 导入自定义基类（复用通用能力）
from .base_page import BasePage
# 导入配置工具（读取环境配置）
from ..utils.config_utils import get_config

class GlobalAccessPage(BasePage):
    """全局访问页面类
    封装场景：未登录（宣传页）、已登录（工作台）的状态判断与核心操作，
    重点解决：退出登录时下拉悬浮窗自动关闭、元素未找到时的日志排查
    """

    # ==============================
    # 实际业务元素定位器
    # ==============================
    # 宣传页元素（用于未登录场景）
    PROMO_TITLE = (By.XPATH, "//h2[@class='text-26px fw-bold mb-0']")  # 宣传页标题（判断是否在宣传页）
    PROMO_LOGIN_BTN = (By.XPATH, "//*[@id='app']/div/div/div/div[1]/div/div/div[3]/button/span")  # 宣传页登录按钮

    # 工作台元素（用于已登录场景）
    WORKSPACE_TITLE = (By.XPATH, "//*[@id='rc-tabs-0-tab-/dashboard']/div")  # 工作台标题（判断是否在工作台）

    # 核心元素：用户头像（悬浮触发下拉菜单）
    WORKSPACE_AVATAR = (By.XPATH, "//span[contains(@class, 'ant-dropdown-trigger') and contains(@class, 'cursor-pointer') and not(contains(@class, 'hidden'))]")

    # 核心元素：退出登录按钮（下拉菜单中）
    WORKSPACE_LOGOUT_BTN = (By.XPATH, "//*[normalize-space(text())='退出登录']")

    # 退出确认按钮（弹窗中）
    WORKSPACE_LOGOUT_CONF = (By.XPATH,
        "/html/body/div[4]/div/div[2]/div/div[2]/div/div/div[2]/button[2]"
    )


    def __init__(self, driver: object) -> None:
        """页面类初始化方法
        作用：继承基类能力，初始化页面URL、等待对象
        参数：driver - 浏览器驱动实例
        """
        super().__init__(driver)  # 调用父类初始化，复用日志、截图等能力
        self.logger.info("初始化全局访问页面类")
        self.wait = WebDriverWait(driver, 15)  # 显式等待对象（最长15秒）

        # 从配置文件读取URL（避免硬编码，支持多环境切换）
        self.base_config = get_config().get('test_env', {})
        self.login_url = self.base_config.get('base_url', '')  # 登录页URL
        self.promo_url = self.login_url.replace('/user/login', '')  # 宣传页URL（从登录页URL推导）
        self.workspace_url = f"{self.promo_url}"  # 工作台URL


    def is_promo_page(self):
        """判断当前是否在宣传页（未登录场景标识）
        返回：True-在宣传页；False-不在宣传页
        """
        try:
            self.find_element(self.PROMO_TITLE, timeout=8)
            self.logger.info("✅ 当前处于宣传页")
            return True
        except TimeoutException:
            self.logger.warning("❌ 未处于宣传页")
            return False


    def is_workspace_page(self):
        """判断当前是否在工作台（已登录场景标识）
        返回：True-在工作台；False-不在工作台
        """
        try:
            self.find_element(self.WORKSPACE_TITLE, timeout=8)
            self.logger.info("✅ 当前处于工作台")
            return True
        except TimeoutException:
            self.logger.warning("❌ 未处于工作台")
            return False


    def click_promo_login(self):
        """点击宣传页登录按钮，跳转至登录页"""
        self.click_element(self.PROMO_LOGIN_BTN)
        self.logger.info("点击宣传页登录按钮，预期跳转登录页")
        return self


    def click_workspace_logout(self):
        """退出登录流程（核心优化：悬浮窗关闭+元素未找到日志）
        流程：定位头像→滚动可见→精准悬浮→极速点击退出→确认退出→验证结果
        """
        try:
            self.logger.info("开始退出登录流程（优化版：防悬浮窗关闭+元素日志）")

            # 步骤1：定位头像并滚动到可视区域
            try:
                avatar_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located(self.WORKSPACE_AVATAR)
                )
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", avatar_element)
                time.sleep(0.3)
                self.logger.info("✅ 已滚动到头像，确保可视")
            except TimeoutException:
                self.logger.error(f"❌ 未找到用户头像元素，定位器：{self.WORKSPACE_AVATAR}")
                raise

            # 步骤2：精准悬浮到头像中心
            ActionChains(self.driver).move_to_element_with_offset(
                avatar_element, 5, 5
            ).perform()
            self.logger.info("✅ 已悬浮到头像中心（锁定鼠标位置，防偏移）")

            # 步骤3：极速定位并点击退出按钮（新增日志：未找到时打印定位器）
            time.sleep(0.3)
            self.logger.info("开始定位退出登录按钮（极速模式）")
            try:
                logout_btn = WebDriverWait(self.driver, 5).until(
                    EC.visibility_of_element_located(self.WORKSPACE_LOGOUT_BTN)
                )
                self.driver.execute_script("arguments[0].click();", logout_btn)
                self.logger.info("✅ 用JS点击退出按钮（防焦点丢失）")
            except TimeoutException:
                self.logger.error(f"❌ 未找到退出登录按钮，定位器：{self.WORKSPACE_LOGOUT_BTN}")
                raise

            # 步骤4：点击确认退出按钮（新增日志：未找到时打印定位器）
            time.sleep(1)  # 新增：给模态框加载留时间
            self.logger.info("开始定位确认退出按钮")
            try:
                confirm_btn = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable(self.WORKSPACE_LOGOUT_CONF)
                )
                confirm_btn.click()
                self.logger.info("✅ 点击确认退出按钮")
            except TimeoutException:
                self.logger.error(f"❌ 未找到确认按钮，定位器：{self.WORKSPACE_LOGOUT_CONF}")
                raise

            # 步骤5：验证退出成功
            WebDriverWait(self.driver, 10).until(
                EC.url_contains("/user/login")
            )
            self.logger.info("✅ 退出登录流程完整完成（已跳转登录页）")

        except TimeoutException as e:
            self.logger.error(f"❌ 退出登录超时失败：{str(e)}")
            self.take_screenshot("workspace_logout_timeout")
            raise
        except Exception as e:
            self.logger.error(f"❌ 退出登录异常失败：{str(e)}")
            self.take_screenshot("workspace_logout_exception")
            raise


    def _get_element_xpath(self, element):
        """辅助方法：获取元素的XPath（用于排查定位问题）"""
        return self.driver.execute_script(
            "function getElementXPath(element) {"
            "  if (element.id) return '//*[@id=\"' + element.id + '\"]';"
            "  if (element.tagName === 'BODY') return '/html/body';"
            "  let ix = 0;"
            "  let siblings = element.parentNode.children;"
            "  for (let i = 0; i < siblings.length; i++) {"
            "    let sibling = siblings[i];"
            "    if (sibling === element) return getElementXPath(element.parentNode) + '/' + element.tagName + '[' + (ix + 1) + ']';"
            "    if (sibling.tagName === element.tagName) ix++;"
            "  }"
            "}",
            element
        )


    def open_promo_page(self):
        """打开宣传页（未登录访问入口）"""
        self.driver.get(self.promo_url)
        self.wait_for_page_load()
        self.logger.info(f"打开宣传页：{self.promo_url}")


    def open_workspace_page(self):
        """打开工作台（已登录访问入口）"""
        self.driver.get(self.workspace_url)
        self.wait_for_page_load()
        self.logger.info(f"打开工作台：{self.workspace_url}")
    
    def navigate_to_purchase_order_list(self):
        """导航到采购订单列表页面"""
        try:
            # 根据用户提供的HTML代码，使用正确的定位器
            # 采购订单管理按钮
            purchase_order_locators = [
                (By.XPATH, "//li[@data-menu-id='ProcurementOrderTable']"),
                (By.XPATH, "//span[contains(@class, 'menu-title') and text()='采购订单管理']"),
                (By.XPATH, "//span[text()='采购订单管理']")
            ]
            
            # 尝试找到并点击采购订单管理菜单
            purchase_order_found = False
            for locator in purchase_order_locators:
                try:
                    self.click_element(locator)
                    self.logger.info(f"✅ 点击采购订单管理菜单（定位器：{locator}")
                    purchase_order_found = True
                    break
                except:
                    continue
            
            if not purchase_order_found:
                raise Exception("未找到采购订单管理菜单")
            
            # 等待页面跳转和加载完成
            time.sleep(3)  # 等待页面跳转
            self.wait_for_page_load()
            
            # 验证页面是否成功跳转
            current_url = self.driver.current_url
            if 'dashboard' in current_url and 'ProcurementOrderTable' not in current_url:
                # 可能需要再次点击或页面没有正确跳转
                self.logger.warning("⚠️ 页面可能未成功跳转，再次尝试点击")
                # 再次尝试点击
                for locator in purchase_order_locators:
                    try:
                        self.click_element(locator)
                        self.logger.info(f"✅ 再次点击采购订单管理菜单（定位器：{locator}")
                        break
                    except:
                        continue
                time.sleep(3)
                self.wait_for_page_load()
            
            current_url = self.driver.current_url
            self.logger.info(f"当前页面URL：{current_url}")
            self.logger.info(f"当前页面标题：{self.driver.title}")
            
            self.logger.info("✅ 导航到采购订单列表页面成功")
            
        except Exception as e:
            self.logger.error(f"❌ 导航到采购订单列表页面失败：{str(e)}")
            self.take_screenshot("navigate_purchase_order_failure")
            raise