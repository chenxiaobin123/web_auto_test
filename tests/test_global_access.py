# 金塑E管家全局访问模块测试用例

# ==============================
# 导入模块（按照框架标准顺序导入）
# ==============================
# 导入pytest测试框架（必须）
import pytest
# 导入selenium的超时异常（处理元素等待超时的情况）
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.firefox.webdriver import WebDriver
# 导入selenium的预期条件工具（用于判断元素是否出现/可点击等）
from selenium.webdriver.support import expected_conditions as EC
# 导入selenium的显式等待工具（用于等待页面元素加载）
from selenium.webdriver.support.ui import WebDriverWait

from ..pages.global_access_page import GlobalAccessPage  # 全局访问页面操作类
# 导入项目中的页面类（封装了页面操作）
from ..pages.login_page import LoginPage  # 登录页面操作类
# 导入项目中的配置工具（用于读取配置文件）
from ..utils.config_utils import get_config
# 关键补充：导入日志工具（解决logger属性缺失问题）
from ..utils.logger_utils import logger

# ==============================
# 读取配置（复用项目的config.yaml配置文件）
# ==============================
# 调用工具方法获取配置文件内容（配置文件里有测试环境、账号等信息）
config = get_config()
# 从配置中提取测试环境信息（如测试网址）
test_env = config.get('test_env', {})
# 从配置中提取登录相关的测试数据
login_data = config.get('test_data', {}).get('login', {})
# 从登录数据中提取有效用户信息（复用已有的正确账号，避免重复配置）
valid_user = login_data.get('valid_user', {})


# ==============================
# 测试类（框架要求：类名必须以Test开头）
# ==============================
@pytest.mark.nondestructive  # 加上这个
class TestGlobalAccess:
    """全局访问模块测试类：包含未登录/已登录/登录后/登出后的访问验证"""
    driver: WebDriver
    login_page: LoginPage

    # ==============================
    # 前置处理（和test_login.py保持一致，设置autouse=True自动执行）
    # ==============================
    @pytest.fixture(autouse=True)  # autouse=True表示每个测试用例执行前都会运行这个方法
    def setup(self, driver, login_page):
        """测试前置操作：初始化页面对象、验证配置是否正确"""
        try:
            # 关键补充：将全局logger赋值给类属性（解决self.logger不存在问题）
            self.logger = logger
            # 保存浏览器驱动实例（用于控制浏览器）
            self.driver = driver
            # 保存登录页面对象（已通过conftest.py传入，直接使用）
            self.login_page = login_page
            # 初始化全局访问页面对象（传入浏览器驱动，用于操作页面）
            self.logger.info("开始初始化GlobalAccessPage页面对象")
            self.global_page = GlobalAccessPage(driver)
            self.logger.info("GlobalAccessPage页面对象初始化完成")

            # 验证配置文件是否完整（避免因配置缺失导致测试失败）
            self.logger.info("开始验证配置完整性")
            self._validate_config()
            self.logger.info("配置完整性验证完成")

            # 初始化显式等待对象：最长等待15秒（用于等待页面加载完成等耗时操作）
            self.wait = WebDriverWait(driver, 15)
            # 初始化短时间等待对象：最长等待8秒（用于等待快速加载的元素）
            self.wait_short = WebDriverWait(driver, 8)
            self.logger.info("setup前置流程全部完成")

        except Exception as e:
            # 捕获前置流程异常，打印详细日志并截图
            logger.error(f"setup前置流程初始化失败：{str(e)}", exc_info=True)
            # 若页面对象已初始化，执行截图；未初始化则直接抛出
            if 'self' in locals() and hasattr(self, 'global_page') and self.global_page:
                self.global_page.take_screenshot("setup_failure")
            raise  # 重新抛出异常，终止用例执行

    def _validate_config(self):
        """验证配置文件是否完整（私有方法，框架规范命名：下划线开头）"""
        # 验证宣传页URL是否有效（没有URL测试无法进行）
        if not self.global_page.promo_url or self.global_page.promo_url == "https://eom.jinsubao.cn":
            self.logger.warning(f"当前宣传页URL：{self.global_page.promo_url}，建议在config.yaml中配置真实地址")
        # 从有效用户信息中提取手机号和密码（用于登录操作）
        self.valid_phone = valid_user.get('phone', '')  # 测试用的手机号
        self.valid_pwd = valid_user.get('password', '')  # 测试用的密码
        # 验证账号密码是否配置（没有账号密码无法完成登录测试）
        assert self.valid_phone and self.valid_pwd, "config.yaml中没有配置有效的登录账号（test_data.login.valid_user）"
        # 输出日志：显示当前使用的测试账号（方便调试时确认账号是否正确）
        self.logger.info(f"当前使用的测试账号：{self.valid_phone}（密码已隐藏）")

    # ==============================
    # 核心测试用例（标记和test_login.py保持一致，方便筛选执行）
    # ==============================
    @pytest.mark.smoke  # 标记为冒烟测试（核心场景，必须通过）
    @pytest.mark.global_access  # 标记为全局访问模块的用例（方便单独执行该模块用例）
    def test_unlogin_access(self):
        """用例1：未登录状态下访问全局地址 → 预期跳转到宣传页"""
        # 输出日志：用例开始标记（方便查看日志时区分不同用例）
        self.logger.info("="*60)
        self.logger.info("开始测试：未登录状态下的访问验证")
        self.logger.info("="*60)

        try:
            # 执行操作：未登录状态下打开宣传页（此时用户还没登录）
            self.logger.info(f"准备打开宣传页：{self.global_page.promo_url}")
            self.global_page.open_promo_page()

            # 核心断言（决定用例是否通过）：判断是否成功跳转到宣传页
            self.logger.info("核心验证：未登录访问是否跳转到宣传页")
            assert self.global_page.is_promo_page(), "未登录时访问全局地址，没有跳转到宣传页（核心失败）"

            # 辅助断言（不决定用例成败，仅辅助验证页面完整性）：检查宣传页的登录按钮是否显示
            self.logger.info("辅助验证：宣传页上的登录按钮是否正常显示")
            try:
                # 调用页面方法判断登录按钮是否显示（直接传入元组）
                assert self.global_page.is_element_displayed(self.global_page.PROMO_LOGIN_BTN), \
                    "宣传页上的登录按钮没有显示"
                self.logger.info("✅ 辅助验证通过：登录按钮正常显示")
            except (AssertionError, NoSuchElementException) as e:
                # 辅助断言失败只记录警告，不影响用例结果
                self.logger.warning(f"⚠️ 辅助验证警告：{str(e)}")

            # 用例通过日志
            self.logger.info("✅ 测试通过：未登录访问验证成功")

        except Exception as e:
            # 测试失败时：调用页面方法截图（保存失败时的页面状态）
            self.global_page.take_screenshot("unlogin_access_failure")
            # 记录错误日志（方便定位问题）
            self.logger.error(f"❌ 测试失败：{str(e)}", exc_info=True)
            # 抛出异常（让pytest识别为用例失败）
            raise

    @pytest.mark.smoke  # 冒烟测试：核心场景
    @pytest.mark.global_access  # 全局访问模块
    def test_login_access(self):
        """用例2：已登录状态下访问全局地址 → 预期跳转到工作台"""
        # 输出用例开始日志
        self.logger.info("="*60)
        self.logger.info("开始测试：已登录状态下的访问验证")
        self.logger.info("="*60)

        try:
            # 前置操作：先完成登录（复用登录页面已封装的方法）
            self.logger.info(f"开始执行登录操作（使用账号：{self.valid_phone}）")
            # 1. 打开登录页面
            self.driver.get(self.login_page.login_url)
            self.logger.info(f"已打开登录页面：{self.login_page.login_url}")
            # 2. 切换到密码登录模式（有些登录页默认是验证码登录）
            self.login_page.switch_to_password_login()
            self.logger.info("已切换到密码登录模式")
            # 3. 输入手机号
            self.login_page.input_phone(self.valid_phone)
            self.logger.info("已输入手机号")
            # 4. 输入密码
            self.login_page.input_password(self.valid_pwd)
            self.logger.info("已输入密码")
            # 5. 勾选同意协议（登录必要步骤）
            self.login_page.check_agreement()
            self.logger.info("已勾选同意协议")
            # 6. 点击登录按钮（去掉多余参数）
            self.login_page.click_login_button()
            self.logger.info("已点击登录按钮，等待登录完成并跳转")
            # 新增：手动等待URL跳转到dashboard（替代参数等待）
            self.wait.until(
                EC.url_contains("/dashboard")
            )

            # 关键修改：删除多余的open_workspace_page()调用，直接验证当前页面
            self.logger.info(f"登录后当前URL：{self.driver.current_url}")
            self.logger.info("核心验证：已登录是否自动跳转到工作台")
            assert self.global_page.is_workspace_page(), "已登录时未自动跳转到工作台（核心失败）"

            # 用例通过日志
            self.logger.info("✅ 测试通过：已登录访问验证成功")

        except Exception as e:
            # 失败时截图并记录日志
            self.global_page.take_screenshot("login_access_failure")
            self.logger.error(f"❌ 测试失败：{str(e)}", exc_info=True)
            raise

    @pytest.mark.global_access  # 全局访问模块
    def test_login_switch(self):
        """用例3：登录后状态切换 → 未登录时在宣传页，登录后再访问同一地址应跳转到工作台"""
        # 输出用例开始日志
        self.logger.info("="*60)
        self.logger.info("开始测试：登录后的状态切换验证")
        self.logger.info("="*60)

        try:
            # 步骤1：未登录状态下先访问宣传页（确认初始状态）
            self.logger.info(f"步骤1：打开宣传页（初始未登录状态）：{self.global_page.promo_url}")
            self.global_page.open_promo_page()
            # 断言：确认当前在宣传页
            assert self.global_page.is_promo_page(), "初始状态下没有进入宣传页（前置条件失败）"
            self.logger.info("步骤1完成：初始状态已确认在宣传页")

            # 步骤2：在宣传页上点击登录，并完成登录操作
            self.logger.info("步骤2：点击宣传页登录按钮，开始登录")
            self.global_page.click_promo_login()  # 点击宣传页的登录按钮
            self.logger.info("已跳转到登录页，准备执行登录")
            self.login_page.switch_to_password_login()  # 切换密码登录
            self.login_page.input_phone(self.valid_phone)  # 输入手机号
            self.login_page.input_password(self.valid_pwd)  # 输入密码
            self.login_page.check_agreement()  # 勾选协议
            # 点击登录按钮（去掉多余参数）
            self.login_page.click_login_button()
            self.logger.info("已点击登录按钮，等待跳转")
            # 新增：等待URL跳转到dashboard
            self.wait.until(
                EC.url_contains("/dashboard")
            )
            self.logger.info("步骤2完成：登录操作执行成功")

            # 步骤3：登录后再次访问宣传页地址 → 预期会自动跳转到工作台
            self.logger.info(f"步骤3：登录后再次访问宣传页地址：{self.global_page.promo_url}")
            self.global_page.open_promo_page()  # 访问之前的宣传页URL
            # 核心断言：验证是否跳转到工作台（状态切换是否生效）
            self.logger.info("核心验证：登录后访问宣传页地址是否自动跳转到工作台")
            assert self.global_page.is_workspace_page(), "登录后状态切换失败，没有跳转到工作台（核心失败）"

            # 用例通过日志
            self.logger.info("✅ 测试通过：登录后状态切换成功")

        except Exception as e:
            # 失败时截图并记录日志
            self.global_page.take_screenshot("login_switch_failure")
            self.logger.error(f"❌ 测试失败：{str(e)}", exc_info=True)
            raise

    @pytest.mark.global_access  # 全局访问模块
    def test_logout_switch(self):
        """用例4：登出后状态切换 → 已登录时在工作台，登出后再访问同一地址应跳转到宣传页"""
        # 输出用例开始日志
        self.logger.info("="*60)
        self.logger.info("开始测试：登出后的状态切换验证")
        self.logger.info("="*60)

        try:
            # 前置操作：先登录并进入工作台（确认初始状态）
            self.logger.info("前置操作：登录并进入工作台")
            self.driver.get(self.login_page.login_url)  # 打开登录页
            self.login_page.switch_to_password_login()  # 切换密码登录
            self.login_page.input_phone(self.valid_phone)  # 输入手机号
            self.login_page.input_password(self.valid_pwd)  # 输入密码
            self.login_page.check_agreement()  # 勾选协议
            # 点击登录按钮（去掉多余参数）
            self.login_page.click_login_button()
            self.logger.info("已点击登录按钮，等待跳转")
            # 新增：等待URL跳转到dashboard
            self.wait.until(
                EC.url_contains("/dashboard")
            )
            self.logger.info("登录完成，已自动进入工作台")
            # 断言：确认当前在工作台
            assert self.global_page.is_workspace_page(), "初始状态下没有进入工作台（前置条件失败）"
            self.logger.info("前置操作完成：已确认在工作台（已登录状态）")

            # 步骤1：执行登出操作
            self.logger.info("步骤1：执行登出操作")
            self.global_page.click_workspace_logout()  # 点击工作台的登出按钮
            self.login_page.wait_for_page_load()  # 等待登出完成
            self.logger.info("步骤1完成：登出操作执行成功")

            # 步骤2：登出后再次访问工作台地址 → 预期会自动跳转到宣传页
            self.logger.info(f"步骤2：登出后访问工作台地址：{self.global_page.workspace_url}")
            self.global_page.open_workspace_page()  # 访问之前的工作台URL
            # 核心断言：验证是否跳转到宣传页（状态切换是否生效）
            self.logger.info("核心验证：登出后访问工作台地址是否自动跳转到宣传页")
            assert self.global_page.is_promo_page(), "登出后状态切换失败，没有跳转到宣传页（核心失败）"

            # 用例通过日志
            self.logger.info("✅ 测试通过：登出后状态切换成功")

        except Exception as e:
            # 失败时截图并记录日志
            self.global_page.take_screenshot("logout_switch_failure")
            self.logger.error(f"❌ 测试失败：{str(e)}", exc_info=True)
            raise


# 以下是执行测试的命令说明（帮助新手运行测试）

# 基础命令：单独执行当前测试文件，显示详细日志和打开浏览器
# pytest tests/test_global_access.py -v -s --browser=chrome
# 说明：
# -v：显示每个用例的执行结果（通过/失败）
# -s：显示代码中logger输出的日志（方便查看测试步骤）
# --browser=chrome：指定用Chrome浏览器运行（可以看到实际操作过程）

# 进阶命令：只执行某个具体用例（比如调试时只跑未登录的用例）
# pytest tests/test_global_access.py::TestGlobalAccess::test_unlogin_access -v -s --browser=chrome
# 说明：通过"文件名::类名::方法名"精准指定要执行的用例

# 带日志级别输出（失败时能快速找到截图路径）
# pytest tests/test_global_access.py -v -s --browser=chrome --log-cli-level=INFO
# 说明：--log-cli-level=INFO 表示在控制台输出INFO及以上级别的日志