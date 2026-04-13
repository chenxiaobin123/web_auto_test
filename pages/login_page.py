"""
金塑E管家登录页面类
说明：基于页面对象模型（POM）封装登录页的所有元素操作和业务流程，继承BasePage复用日志、截图、元素操作等能力
"""
import time
# 导入Selenium元素定位工具（By类用于声明定位方式）
from selenium.webdriver.common.by import By
# 导入Selenium显式等待工具（WebDriverWait用于等待元素，EC是预期条件集合）
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# 导入Selenium常见异常（处理元素超时、点击拦截等场景）
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
# 导入自定义基类（BasePage封装了通用的元素查找、点击、日志、截图等方法）
from .base_page import BasePage
# 导入配置工具（用于读取config.yaml中的测试环境、URL等配置）
from ..utils.config_utils import get_config


class LoginPage(BasePage):
    """金塑E管家登录页面类：封装登录页的所有元素操作（切换登录方式、输入账号密码、勾选协议、登录等）"""

    # 页面元素定位器（与登录页UI 1:1对应，每个定位器明确指向一个页面元素）
    PASSWORD_LOGIN_TAB = (By.XPATH, "//div[text()='密码登录']")  # 密码登录选项卡（切换登录方式的入口）
    PHONE_INPUT = (By.XPATH, "//input[@placeholder='请输入手机号']")  # 手机号输入框
    PASSWORD_INPUT = (By.XPATH, "//input[@placeholder='请输入密码']")  # 密码输入框
    # 同意协议复选框的多维度定位（应对不同场景的兼容性处理）
    AGREEMENT_CHECKBOX_INPUT = (By.ID, "basic_deal")  # 复选框的input标签（原生表单元素）
    AGREEMENT_CHECKBOX_WRAPPER = (By.XPATH, "//label[contains(@class, 'ant-checkbox-wrapper') and contains(., '我已阅读并同意')]")  # 复选框的外层包裹元素
    AGREEMENT_CHECKBOX_SPAN = (By.XPATH, "//label[contains(@class, 'ant-checkbox-wrapper')]//span[contains(@class, 'ant-checkbox')]")  # 复选框的视觉展示span
    LOGIN_BUTTON = (By.XPATH, "//*[@id='app']/div/div/div/div[1]/div[2]/div[1]/div[2]/div/div/div/div[3]/form/div[2]/div/button")  # 登录按钮
    ERROR_MESSAGE = (By.XPATH, "//div[@class='error-message']")  # 登录错误提示信息
    # 多企业选择弹窗相关定位器
    MULTI_ORG_POPUP_TITLE = (By.XPATH, "//span[text()='你可进入以下企业']")  # 多企业弹窗标题，用于判断是否弹出
    FIRST_ORG_ITEM = (By.XPATH, "//div[contains(@class, 'org-item')][1]")  # 第一个企业选项

    def __init__(self, driver):
        """页面类初始化方法：继承基类能力，初始化页面URL、等待对象"""
        super().__init__(driver)  # 调用BasePage的初始化方法，复用日志、截图等通用能力
        self.logger.info("初始化金塑E管家登录页面类")
        self.wait = WebDriverWait(driver, 15)  # 初始化显式等待对象，最长等待15秒
        # 从config.yaml读取测试环境配置（避免代码硬编码登录页URL）
        self.base_config = get_config().get('test_env', {})
        # 登录页URL（优先从配置读取，无配置时使用默认测试URL）
        self.login_url = self.base_config.get('base_url', 'http://erp.jinsubao.test/user/login')
        self.logger.info(f"登录页URL已加载：{self.login_url}")

    def is_already_logged_in(self):
        """判断是否已经登录（通过检查是否有工作台元素）"""
        try:
            # 找一个只有登录后才有的元素（比如工作台标签）
            self.find_element(("xpath", "//*[@id='rc-tabs-0-tab-/dashboard']/div"), timeout=3)
            return True
        except:
            return False

    def check_agreement(self):
        """
        勾选“我已阅读并同意”协议 - 健壮性设计：尝试多种定位和点击方式（应对不同前端实现或加载异常）
        说明：复选框是登录的必选步骤，且前端实现可能有多种封装方式，因此做了多分支兼容
        """
        self.logger.info("开始执行勾选同意条款流程")

        try:
            # 第一步：等待复选框区域可见（确保元素加载完成后再操作）
            self.wait.until(
                EC.visibility_of_element_located(self.AGREEMENT_CHECKBOX_WRAPPER)
            )
            self.logger.info("同意条款区域已成功显示")

            # 尝试多种勾选方式，只要一种成功就返回（按优先级执行）
            if self._try_check_by_input():
                return
            elif self._try_check_by_span():
                return
            elif self._try_check_by_wrapper():
                return
            elif self._try_check_by_javascript():
                return
            else:
                raise Exception("所有勾选方式均执行失败，需排查前端元素结构")

        except TimeoutException:
            self.logger.error("同意条款复选框区域未找到，元素加载超时")
            self.take_screenshot("agreement_checkbox_not_found")  # 失败时截图留存
            raise
        except Exception as e:
            self.logger.error(f"勾选同意条款流程执行失败：{str(e)}")
            self.take_screenshot("agreement_check_failure")  # 截图记录失败场景
            raise

    def _try_check_by_input(self):
        """尝试通过input原生元素勾选（最底层表单元素，优先级最高）"""
        try:
            checkbox = self.find_element(self.AGREEMENT_CHECKBOX_INPUT)
            if not checkbox.is_selected():  # 判断是否已勾选
                checkbox.click()
                self.logger.info("通过input元素勾选同意条款成功")
                return True
            else:
                self.logger.info("同意条款已勾选（通过input元素校验）")
                return True
        except Exception as e:
            self.logger.warning(f"通过input元素勾选失败，进入下一种尝试：{str(e)}")
            return False

    def _try_check_by_span(self):
        """尝试通过视觉展示的span元素勾选（前端组件常通过span做样式渲染）"""
        try:
            span = self.find_element(self.AGREEMENT_CHECKBOX_SPAN)
            # 通过class属性判断是否已勾选
            if "checked" not in span.get_attribute("class"):
                span.click()
                self.logger.info("通过span元素勾选同意条款成功")
                return True
            else:
                self.logger.info("同意条款已勾选（通过span元素校验）")
                return True
        except Exception as e:
            self.logger.warning(f"通过span元素勾选失败，进入下一种尝试：{str(e)}")
            return False

    def _try_check_by_wrapper(self):
        """尝试通过外层包裹元素勾选（点击整个复选框区域）"""
        try:
            wrapper = self.find_element(self.AGREEMENT_CHECKBOX_WRAPPER)
            # 通过class属性判断是否已勾选
            if "checked" not in wrapper.get_attribute("class"):
                wrapper.click()
                self.logger.info("通过wrapper元素勾选同意条款成功")
                return True
            else:
                self.logger.info("同意条款已勾选（通过wrapper元素校验）")
                return True
        except Exception as e:
            self.logger.warning(f"通过wrapper元素勾选失败，进入下一种尝试：{str(e)}")
            return False

    def _try_check_by_javascript(self):
        """尝试通过JavaScript强制勾选（应对前端点击事件拦截等极端场景）"""
        try:
            checkbox = self.find_element(self.AGREEMENT_CHECKBOX_INPUT)
            # 通过JS获取当前勾选状态
            is_checked = self.driver.execute_script("return arguments[0].checked;", checkbox)

            if not is_checked:
                # 通过JS直接设置checked属性并触发change事件（确保前端逻辑感知勾选）
                self.driver.execute_script("arguments[0].checked = true;", checkbox)
                self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", checkbox)
                self.logger.info("通过JavaScript强制勾选同意条款成功")
                return True
            else:
                self.logger.info("同意条款已勾选（通过JavaScript校验）")
                return True
        except Exception as e:
            self.logger.warning(f"通过JavaScript勾选失败，所有尝试结束：{str(e)}")
            return False

    def is_agreement_checked(self):
        """验证"同意条款"是否已成功勾选（用于断言或前置检查）"""
        try:
            # 优先检查input元素的selected状态
            checkbox = self.find_element(self.AGREEMENT_CHECKBOX_INPUT)
            return checkbox.is_selected()
        except Exception:
            try:
                # 若input检查失败，检查span的class属性
                span = self.find_element(self.AGREEMENT_CHECKBOX_SPAN)
                return "checked" in span.get_attribute("class")
            except Exception:
                # 所有检查失败，返回未勾选
                return False

    def switch_to_password_login(self):
        """切换到“密码登录”选项卡（登录页可能有“验证码登录”和“密码登录”两种模式）"""
        # ========== 新增：先判断是否已经登录 ==========
        if self.is_already_logged_in():
            self.logger.info("检测到已登录状态，跳过切换登录选项卡")
            return  # 直接返回，不执行后面的代码
        # ========== 新增结束 ==========

        try:
            # 等待“密码登录”选项卡可点击
            password_tab = self.wait.until(
                EC.element_to_be_clickable(self.PASSWORD_LOGIN_TAB)
            )
            password_tab.click()
            self.logger.info("已成功切换到密码登录选项卡")

            # 切换后等待密码输入框显示（确认切换成功）
            self.wait.until(EC.visibility_of_element_located(self.PASSWORD_INPUT))

        except TimeoutException:
            self.logger.error("切换到密码登录选项卡超时或失败")
            self.take_screenshot("switch_to_password_login_failure")  # 截图记录失败
            raise

    def input_phone(self, phone):
        """在手机号输入框中输入手机号"""
        self.input_text(self.PHONE_INPUT, phone)  # 调用BasePage的input_text方法
        self.logger.info(f"✅ 输入手机号: {phone}")
        return self  # 返回self，支持链式调用

    def input_password(self, password):
        """在密码输入框中输入密码"""
        self.input_text(self.PASSWORD_INPUT, password)  # 调用BasePage的input_text方法
        self.logger.info(f"✅ 输入密码: {'*' * len(password)}")
        return self  # 返回self，支持链式调用

    def handle_multi_org_selection(self):
        """
        处理多企业选择弹窗
        先判断是否弹出了多企业选择弹窗，有的话再去默认选择第一个企业
        """
        try:
            # 等待一段时间，看是否会弹出多企业选择弹窗
            self.logger.info("🔍 检查是否有多企业选择弹窗...")
            WebDriverWait(self.driver, 5).until(
                EC.visibility_of_element_located(self.MULTI_ORG_POPUP_TITLE)
            )
            self.logger.info("✅ 检测到多企业选择弹窗")
            
            # 选择第一个企业
            first_org = self.wait.until(
                EC.element_to_be_clickable(self.FIRST_ORG_ITEM),
                message="第一个企业选项不可点击"
            )
            first_org.click()
            self.logger.info("✅ 已选择第一个企业")
            
            # 等待页面跳转
            time.sleep(2)
            
        except TimeoutException:
            # 5秒内没有找到多企业选择弹窗，说明不需要选择企业
            self.logger.info("ℹ️  未检测到多企业选择弹窗，跳过企业选择")
        except Exception as e:
            self.logger.warning(f"⚠️  处理多企业选择时发生异常: {str(e)}")
    
    def click_login_button(self):
        """点击登录按钮"""
        try:
            # 优先尝试普通点击，失败则用JS强制点击
            login_btn = self.wait.until(
                EC.element_to_be_clickable(self.LOGIN_BUTTON),
                message="登录按钮不可点击"
            )
            login_btn.click()
        except Exception:
            # 用JS点击绕过遮挡
            self.driver.execute_script("arguments[0].click();", self.find_element(self.LOGIN_BUTTON))
        self.logger.info("✅ 登录按钮点击成功")
        
        # 登录成功后，处理多企业选择
        time.sleep(2)  # 等待页面响应
        self.handle_multi_org_selection()
        
        return self  # 返回self，支持链式调用

    def get_error_message(self):
        """获取登录错误提示信息"""
        try:
            error_msg = self.get_element_text(self.ERROR_MESSAGE)
            self.logger.info(f"获取到错误信息: {error_msg}")
            return error_msg
        except Exception as e:
            self.logger.warning(f"获取错误信息失败: {str(e)}")
            return ""

    def is_login_button_enabled(self):
        """检查登录按钮是否可点击"""
        try:
            login_btn = self.find_element(self.LOGIN_BUTTON)
            return login_btn.is_enabled()
        except Exception as e:
            self.logger.warning(f"检查登录按钮状态失败: {str(e)}")
            return False

    def is_login_success(self):
        """检查是否登录成功（通过URL或特定元素判断）"""
        try:
            # 检查是否跳转到首页或其他成功页面
            current_url = self.driver.current_url
            success_indicators = [
                "/home", "/dashboard", "/index",  # 常见成功页面URL关键词
                "welcome", "main"  # 其他可能的关键词
            ]
            return any(indicator in current_url.lower() for indicator in success_indicators)
        except Exception as e:
            self.logger.warning(f"检查登录状态失败: {str(e)}")
            return False