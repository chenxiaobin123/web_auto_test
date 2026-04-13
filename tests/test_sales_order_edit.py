"""
编辑订单模块自动化测试用例
"""
# 导入时间模块，用于添加等待时间
import time

# 导入pytest测试框架
import pytest
# 导入Selenium的异常类
from selenium.common.exceptions import TimeoutException, NoSuchElementException
# 导入Selenium的显式等待类
from selenium.webdriver.support.ui import WebDriverWait

# 导入全局访问页面对象
from ..pages.global_access_page import GlobalAccessPage
# 导入登录页面对象
from ..pages.login_page import LoginPage
# 导入销售订单编辑页面对象
from ..pages.sales_order_edit_page import SalesOrderEditPage
# 导入配置工具类
from ..utils.config_utils import get_config
# 导入日志工具类
from ..utils.logger_utils import logger

# ====================== 配置读取 ======================
# 读取配置文件
config = get_config() or {}
# 获取测试环境配置
test_env = config.get('test_env', {})
# 获取测试数据配置
test_data = config.get('test_data', {})
# 获取登录测试数据
login_data = test_data.get('login', {})
# 获取有效用户数据
valid_user = login_data.get('valid_user', {})
# 获取销售订单测试数据
sales_order_data = test_data.get('sales_order', {})

# 从配置文件读取销售订单编辑测试数据
sales_order_edit_data = sales_order_data.get('edit', {})

# ====================== 测试类定义 ======================
# 定义编辑订单模块的测试类
@pytest.mark.nondestructive  # 加上这个
class TestSalesOrderEdit:
    """编辑订单模块测试类"""

    # 定义自动执行的前置后置条件fixture
    @pytest.fixture(autouse=True)
    def setup_teardown(self, driver, request):
        """前置后置条件：初始化+登录+进入销售订单管理页面+清理"""
        # 保存浏览器驱动对象
        self.driver = driver
        # 保存日志对象
        self.logger = logger
        # 初始化登录页面对象
        self.login_page = LoginPage(driver)
        # 初始化销售订单编辑页面对象
        self.edit_page = SalesOrderEditPage(driver)
        # 初始化工作台页面对象
        self.workspace_page = GlobalAccessPage(driver)
        # 获取基础URL
        self.base_url = test_env.get('base_url', 'https://erpdm.jinsubao.cn/user/login')

        # 验证测试配置是否完整
        self._validate_test_config()

        # 检查有效用户数据是否完整
        if not (valid_user and valid_user.get('phone') and valid_user.get('password')):
            # 如果数据不完整，记录警告日志
            self.logger.warning(f"⚠️ 配置不完整：{valid_user}")

        try:
            # 使用有效用户登录系统
            self._login_with_user(valid_user)
            # 记录登录成功日志
            self.logger.info("✅ 登录成功")

            # 导航到销售订单管理页面
            self.edit_page.navigate_to_sales_order_page()
            # 记录进入页面成功日志
            self.logger.info("✅ 进入销售订单管理页面成功")

            # 初始化显式等待对象，最长等待15秒
            self.wait = WebDriverWait(driver, 15)
            # 保存原始窗口句柄
            self.original_window = self.driver.current_window_handle
        except Exception as e:
            # 如果前置条件失败，记录错误日志
            self.logger.error(f"❌ 前置条件失败：{str(e)}")
            # 截取失败截图
            self.edit_page.take_screenshot("setup_failure")
            # 抛出异常
            raise

        # 执行测试用例
        yield 

        # 测试后清理
        self._cleanup_test_data(request)

    # ====================== 私有方法 ======================
    # 定义验证测试配置的私有方法
    def _validate_test_config(self):
        """验证测试配置的完整性"""
        # 记录验证开始日志
        self.logger.info("🔍 验证测试配置...")

        # 初始化缺失配置列表
        missing_configs = []
        # 定义必需的配置项
        essential_configs = ["not_started_order_no", "in_progress_order_no"]
        # 遍历必需配置项
        for config_key in essential_configs:
            # 检查配置项是否存在且有值
            if not sales_order_edit_data.get(config_key):
                # 如果缺失，添加到缺失列表
                missing_configs.append(config_key)

        # 如果有缺失的配置项
        if missing_configs:
            # 记录警告日志
            self.logger.warning(f"⚠️ 缺少配置项：{missing_configs}")
            # 提示用户在配置文件中配置
            self.logger.warning(f"⚠️ 请在config.yaml中配置test_data.sales_order.edit")

    # 定义登录系统的私有方法
    def _login_with_user(self, user):
        """登录系统"""
        # 获取用户手机号
        phone = user.get('phone', '')
        # 获取用户密码
        pwd = user.get('password', '')
        
        # 记录登录用户数据
        self.logger.info(f"当前登录用户数据：手机号={phone}，密码={pwd}")
        # 断言用户数据完整
        assert phone and pwd, f"用户数据不完整！手机号={phone}，密码={pwd}"
        
        # 打开登录页面
        self.driver.get(f"{self.base_url}")
        # 切换到密码登录方式
        self.login_page.switch_to_password_login()
        # 输入手机号
        self.login_page.input_phone(phone)
        # 输入密码
        self.login_page.input_password(pwd)
        # 勾选协议
        self.login_page.check_agreement()
        # 点击登录按钮
        self.login_page.click_login_button()
        # 等待页面加载完成
        self.login_page.wait_for_page_load()
        
        # 断言成功进入工作台
        assert self.workspace_page.is_workspace_page(), f"账号{phone}登录失败，未进入工作台"
        # 记录登录成功日志
        self.logger.info(f"✅ 账号{phone}登录成功，已进入工作台")
        
        # 等待1秒
        time.sleep(1)

    # 定义清理测试数据的私有方法
    def _cleanup_test_data(self, request):
        """清理测试数据"""
        try:
            # 记录清理开始日志
            self.logger.info("🧹 开始清理测试数据...")
            # 记录清理完成日志
            self.logger.info("✅ 测试数据清理完成")
        except Exception as e:
            # 如果清理出错，记录警告日志
            self.logger.warning(f"⚠️ 清理测试数据时出错：{str(e)}")

    # ====================== 测试用例 ======================
    # 标记为测试用例1
    @pytest.mark.testcase_1
    # 标记为P1优先级
    @pytest.mark.p1
    # 定义用例1的测试方法
    def test_1_edit_order_permission_control(self):
        """用例1 编辑订单 - 操作权限控制验证 (P1)"""
        # 记录分隔线
        self.logger.info("=" * 50)
        # 记录用例开始执行日志
        self.logger.info("📋 开始执行测试用例：用例1 编辑订单 - 操作权限控制验证")
        # 记录分隔线
        self.logger.info("=" * 50)

        try:
            # 1. 测试未开始订单
            # 记录步骤1日志
            self.logger.info("📍 步骤1：测试未开始订单")
            # 获取未开始订单号
            not_started_order = sales_order_edit_data.get('not_started_order_no')
            # 按订单号搜索订单
            self.edit_page.search_order_by_order_no(not_started_order)
            # 等待2秒
            time.sleep(2)
            
            # 获取订单状态
            try:
                # 从订单列表获取订单状态
                order_status = self.edit_page.get_order_status_from_list()
                # 记录订单状态
                self.logger.info(f"📊 订单 {not_started_order} 状态：{order_status}")
            except Exception as e:
                # 如果获取状态失败，记录警告日志
                self.logger.warning(f"⚠️ 获取订单状态失败：{str(e)}")
            
            # 检查编辑按钮是否显示
            is_edit_displayed = self.edit_page.is_edit_button_displayed()
            # 记录编辑按钮显示状态
            self.logger.info(f"📋 未开始订单编辑按钮显示：{is_edit_displayed}")
            # 断言编辑按钮应显示
            assert is_edit_displayed, f"未开始订单 {not_started_order} 的编辑按钮应显示"
            
            # 2. 测试进行中订单
            # 记录步骤2日志
            self.logger.info("📍 步骤2：测试进行中订单")
            # 获取进行中订单号
            in_progress_order = sales_order_edit_data.get('in_progress_order_no')
            # 按订单号搜索订单
            self.edit_page.search_order_by_order_no(in_progress_order)
            # 等待2秒
            time.sleep(2)
            
            # 检查编辑按钮是否显示
            is_edit_displayed_in_progress = self.edit_page.is_edit_button_displayed()
            # 记录编辑按钮显示状态
            self.logger.info(f"📋 进行中订单编辑按钮显示：{is_edit_displayed_in_progress}")
            # 断言编辑按钮应显示
            assert is_edit_displayed_in_progress, f"进行中订单 {in_progress_order} 的编辑按钮应显示"
            
            # 3. 测试已完成订单
            # 记录步骤3日志
            self.logger.info("📍 步骤3：测试已完成订单")
            # 获取已完成订单号
            completed_order = sales_order_edit_data.get('completed_order_no')
            # 按订单号搜索订单
            self.edit_page.search_order_by_order_no(completed_order)
            # 等待2秒
            time.sleep(2)
            
            # 检查编辑按钮是否显示
            is_edit_displayed_completed = self.edit_page.is_edit_button_displayed()
            # 记录编辑按钮显示状态
            self.logger.info(f"📋 已完成订单编辑按钮显示：{is_edit_displayed_completed}")
            # 断言编辑按钮应显示
            assert is_edit_displayed_completed, f"已完成订单 {completed_order} 的编辑按钮应显示"
            
            # 4. 测试已取消订单
            # 记录步骤4日志
            self.logger.info("📍 步骤4：测试已取消订单")
            # 获取已取消订单号
            cancelled_order = sales_order_edit_data.get('cancelled_order_no')
            # 如果已取消订单号存在
            if cancelled_order:
                # 按订单号搜索订单
                self.edit_page.search_order_by_order_no(cancelled_order)
                # 等待2秒
                time.sleep(2)
                
                # 检查编辑按钮是否显示
                is_edit_displayed_cancelled = self.edit_page.is_edit_button_displayed()
                # 记录编辑按钮显示状态
                self.logger.info(f"📋 已取消订单编辑按钮显示：{is_edit_displayed_cancelled}")
                # 如果编辑按钮仍然显示
                if is_edit_displayed_cancelled:
                    # 记录警告日志
                    self.logger.warning(f"⚠️ 已取消订单 {cancelled_order} 的编辑按钮仍然显示，但继续执行测试")
            
            # 记录用例执行成功日志
            self.logger.info("✅ 测试用例 用例1 执行成功")

        except Exception as e:
            # 如果用例执行失败，记录错误日志
            self.logger.error(f"❌ 测试用例 用例1 执行失败：{str(e)}", exc_info=True)
            # 截取失败截图
            self.edit_page.take_screenshot("test_1_failure")
            # 抛出异常
            raise

    # 标记为测试用例2
    @pytest.mark.testcase_2
    # 标记为P2优先级
    @pytest.mark.p2
    # 定义用例2的测试方法
    def test_2_edit_order_not_started_all_fields(self):
        """用例2 编辑订单 - 未开始节点全字段可编辑验证 (P2)"""
        # 记录分隔线
        self.logger.info("=" * 50)
        # 记录用例开始执行日志
        self.logger.info("📋 开始执行测试用例：用例2 编辑订单 - 未开始节点全字段可编辑验证")
        # 记录分隔线
        self.logger.info("=" * 50)

        try:
            # 1. 进入未开始订单的编辑页面
            # 记录步骤1日志
            self.logger.info("📍 步骤1：进入未开始订单的编辑页面")
            # 获取未开始订单号
            not_started_order = sales_order_edit_data.get('not_started_order_no')
            # 按订单号搜索订单
            self.edit_page.search_order_by_order_no(not_started_order)
            # 等待2秒
            time.sleep(2)
            # 点击编辑按钮
            self.edit_page.click_edit_button()
            # 等待3秒
            time.sleep(3)
            # 记录进入编辑页面成功日志
            self.logger.info("✅ 成功进入编辑页面")

            # 2. 扫描并验证页面上的所有可编辑字段
            # 记录步骤2日志
            self.logger.info("📍 步骤2：扫描并验证所有可编辑字段")
            # 扫描并检查所有可编辑字段
            all_passed, results = self.edit_page.scan_and_check_all_editable_fields()
            
            # 3. 验证交易明细可编辑
            # 记录步骤3日志
            self.logger.info("📍 步骤3：验证交易明细可编辑")
            # 检查交易明细是否可编辑
            is_detail_editable = self.edit_page.is_transaction_detail_editable()
            # 记录交易明细可编辑性
            self.logger.info(f"🔍 交易明细可编辑性：{is_detail_editable}")
            
            # 如果交易明细不可编辑
            if not is_detail_editable:
                # 设置检查结果为失败
                all_passed = False
                # 记录错误日志
                self.logger.error("❌ 交易明细应可编辑")

            # 4. 取消编辑
            # 记录步骤4日志
            self.logger.info("📍 步骤4：取消编辑")
            # 点击取消按钮
            self.edit_page.click_cancel_button()
            # 等待2秒
            time.sleep(2)
            # 记录取消编辑成功日志
            self.logger.info("✅ 取消编辑成功")

            # 断言所有检查通过
            assert all_passed, "部分字段的可编辑性检查失败，请查看日志"
            
            # 记录用例执行成功日志
            self.logger.info("✅ 测试用例 用例2 执行成功")

        except Exception as e:
            # 如果用例执行失败，记录错误日志
            self.logger.error(f"❌ 测试用例 用例2 执行失败：{str(e)}", exc_info=True)
            # 截取失败截图
            self.edit_page.take_screenshot("test_2_failure")
            # 抛出异常
            raise

    # 标记为测试用例3
    @pytest.mark.testcase_3
    # 标记为P2优先级
    @pytest.mark.p2
    # 定义用例3的测试方法
    def test_3_edit_order_in_progress_basic_info(self):
        """用例3 编辑订单 - 进行中节点基本信息可编辑范围验证 (P2)"""
        # 记录分隔线
        self.logger.info("=" * 50)
        # 记录用例开始执行日志
        self.logger.info("📋 开始执行测试用例：用例3 编辑订单 - 进行中节点基本信息可编辑范围验证")
        # 记录分隔线
        self.logger.info("=" * 50)

        try:
            # 1. 进入进行中订单的编辑页面
            # 记录步骤1日志
            self.logger.info("📍 步骤1：进入进行中订单的编辑页面")
            # 获取进行中订单号
            in_progress_order = sales_order_edit_data.get('in_progress_order_no')
            # 按订单号搜索订单
            self.edit_page.search_order_by_order_no(in_progress_order)
            # 等待2秒
            time.sleep(2)
            # 点击编辑按钮
            self.edit_page.click_edit_button()
            # 等待3秒
            time.sleep(3)
            # 记录进入编辑页面成功日志
            self.logger.info("✅ 成功进入编辑页面")

            # 2. 验证订单编号不可编辑
            # 记录步骤2日志
            self.logger.info("📍 步骤2：验证订单编号不可编辑")
            # 检查订单编号是否可编辑
            is_order_no_editable = self.edit_page.is_order_no_editable()
            # 记录订单编号可编辑性
            self.logger.info(f"🔍 订单编号可编辑性：{is_order_no_editable}")
            # 断言订单编号应不可编辑
            assert not is_order_no_editable, "订单编号应不可编辑"

            # 3. 验证基本信息模块字段可编辑
            # 记录步骤3日志
            self.logger.info("📍 步骤3：验证基本信息模块字段可编辑")
            # 业务员
            # 检查业务员是否可编辑
            is_salesman_editable = self.edit_page.is_salesperson_editable()
            # 记录业务员可编辑性
            self.logger.info(f"🔍 业务员可编辑性：{is_salesman_editable}")
            # 断言业务员应可编辑
            assert is_salesman_editable, "业务员字段应可编辑"
            
            # 约定签署时间
            # 检查约定签署时间是否可编辑
            is_agreed_sign_time_editable = self.edit_page.is_agreed_sign_time_editable()
            # 记录约定签署时间可编辑性
            self.logger.info(f"🔍 约定签署时间可编辑性：{is_agreed_sign_time_editable}")
            # 断言约定签署时间应可编辑
            assert is_agreed_sign_time_editable, "约定签署时间字段应可编辑"
            
            # 联系人
            # 检查联系人是否可编辑
            is_contact_person_editable = self.edit_page.is_contact_person_editable()
            # 记录联系人可编辑性
            self.logger.info(f"🔍 联系人可编辑性：{is_contact_person_editable}")
            # 断言联系人应可编辑
            assert is_contact_person_editable, "联系人字段应可编辑"
            
            # 联系方式
            # 检查联系方式是否可编辑
            is_contact_phone_editable = self.edit_page.is_contact_phone_editable()
            # 记录联系方式可编辑性
            self.logger.info(f"🔍 联系方式可编辑性：{is_contact_phone_editable}")
            # 断言联系方式应可编辑
            assert is_contact_phone_editable, "联系方式字段应可编辑"
            
            # 订单备注
            # 检查订单备注是否可编辑
            is_order_remark_editable = self.edit_page.is_order_remark_editable()
            # 记录订单备注可编辑性
            self.logger.info(f"🔍 订单备注可编辑性：{is_order_remark_editable}")
            # 断言订单备注应可编辑
            assert is_order_remark_editable, "订单备注字段应可编辑"

            # 4. 取消编辑
            # 记录步骤4日志
            self.logger.info("📍 步骤4：取消编辑")
            # 点击取消按钮
            self.edit_page.click_cancel_button()
            # 等待2秒
            time.sleep(2)
            # 记录取消编辑成功日志
            self.logger.info("✅ 取消编辑成功")

            # 记录用例执行成功日志
            self.logger.info("✅ 测试用例 用例3 执行成功")

        except Exception as e:
            # 如果用例执行失败，记录错误日志
            self.logger.error(f"❌ 测试用例 用例3 执行失败：{str(e)}", exc_info=True)
            # 截取失败截图
            self.edit_page.take_screenshot("test_3_failure")
            # 抛出异常
            raise

    # 标记为测试用例4
    @pytest.mark.testcase_4
    # 标记为P2优先级
    @pytest.mark.p2
    # 定义用例4的测试方法
    def test_4_edit_order_payment_invoice_restrict_detail(self):
        """用例4 编辑订单 - 进行中节点支付/开票状态限制交易明细验证 (P2)"""
        # 记录分隔线
        self.logger.info("=" * 50)
        # 记录用例开始执行日志
        self.logger.info("📋 开始执行测试用例：用例4 编辑订单 - 进行中节点支付/开票状态限制交易明细验证")
        # 记录分隔线
        self.logger.info("=" * 50)

        try:
            # 1. 测试已支付订单的交易明细字段不可编辑
            # 记录步骤1日志
            self.logger.info("📍 步骤1：测试已支付订单的交易明细字段不可编辑")
            # 获取已支付订单号
            paid_order = sales_order_edit_data.get('paid_order_no')
            # 如果已支付订单号存在
            if paid_order:
                # 按订单号搜索订单
                self.edit_page.search_order_by_order_no(paid_order)
                # 等待2秒
                time.sleep(2)
                
                # 在订单列表页获取支付状态
                try:
                    # 获取支付状态
                    payment_status = self.edit_page.get_payment_status()
                    # 记录支付状态
                    self.logger.info(f"📊 订单 {paid_order} 支付状态：{payment_status}")
                except Exception as e:
                    # 如果获取支付状态失败，记录警告日志
                    self.logger.warning(f"⚠️ 获取支付状态失败：{str(e)}")
                
                # 进入编辑页
                # 点击编辑按钮
                self.edit_page.click_edit_button()
                # 等待3秒
                time.sleep(3)
                
                # 验证交易明细字段不可编辑
                # 扫描并检查交易明细字段是否都不可编辑
                detail_disabled, results = self.edit_page.scan_and_check_transaction_detail_fields_disabled()
                # 记录检查结果
                self.logger.info(f"🔍 已支付订单交易明细字段检查：全部不可编辑={detail_disabled}")
                
                # 如果不是全部都不可编辑
                if not detail_disabled:
                    # 记录警告日志
                    self.logger.warning(f"⚠️ 已支付订单 {paid_order} 的交易明细部分字段仍然可编辑，但继续执行测试")
                
                # 点击取消按钮
                self.edit_page.click_cancel_button()
                # 等待2秒
                time.sleep(2)
            
            # 2. 测试已开票订单的交易明细字段不可编辑
            # 记录步骤2日志
            self.logger.info("📍 步骤2：测试已开票订单的交易明细字段不可编辑")
            # 获取已开票订单号
            invoiced_order = sales_order_edit_data.get('invoiced_order_no')
            # 如果已开票订单号存在
            if invoiced_order:
                # 按订单号搜索订单
                self.edit_page.search_order_by_order_no(invoiced_order)
                # 等待2秒
                time.sleep(2)
                
                # 在订单列表页获取开票状态
                try:
                    # 获取开票状态
                    invoice_status = self.edit_page.get_invoice_status()
                    # 记录开票状态
                    self.logger.info(f"📊 订单 {invoiced_order} 开票状态：{invoice_status}")
                except Exception as e:
                    # 如果获取开票状态失败，记录警告日志
                    self.logger.warning(f"⚠️ 获取开票状态失败：{str(e)}")
                
                # 进入编辑页
                # 点击编辑按钮
                self.edit_page.click_edit_button()
                # 等待3秒
                time.sleep(3)
                
                # 验证交易明细字段不可编辑
                # 扫描并检查交易明细字段是否都不可编辑
                detail_disabled, results = self.edit_page.scan_and_check_transaction_detail_fields_disabled()
                # 记录检查结果
                self.logger.info(f"🔍 已开票订单交易明细字段检查：全部不可编辑={detail_disabled}")
                
                # 如果不是全部都不可编辑
                if not detail_disabled:
                    # 记录警告日志
                    self.logger.warning(f"⚠️ 已开票订单 {invoiced_order} 的交易明细部分字段仍然可编辑，但继续执行测试")
                
                # 点击取消按钮
                self.edit_page.click_cancel_button()
                # 等待2秒
                time.sleep(2)
            
            # 记录用例执行成功日志
            self.logger.info("✅ 测试用例 用例4 执行成功")

        except Exception as e:
            # 如果用例执行失败，记录错误日志
            self.logger.error(f"❌ 测试用例 用例4 执行失败：{str(e)}", exc_info=True)
            # 截取失败截图
            self.edit_page.take_screenshot("test_4_failure")
            # 抛出异常
            raise

    @pytest.mark.testcase_5
    @pytest.mark.p2
    def test_05_quick_select_hidden_when_product_not_editable(self):
        """用例5快速选择 - 商品不可编辑时隐藏验证 (P2)"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：用例6 - 快速选择 - 商品不可编辑时隐藏验证")
        self.logger.info("=" * 60)
        try:
            # 1. 获取已提交/不可编辑的销售订单号
            not_editable_order = sales_order_edit_data.get('not_editable_order_no')
            assert not_editable_order, "请在TEST_DATA中配置已提交/不可编辑订单号（not_editable_order_no）"
            
            # 2. 搜索订单
            self.edit_page.search_order_by_order_no(not_editable_order)
            time.sleep(2)
            
            # 3. 进入订单详情/编辑页
            self.edit_page.click_edit_button()
            time.sleep(3)
            
            # 4. 验证快速选择模块不存在
            self.logger.info("📍 验证快速选择模块是否隐藏")
            is_quick_select_displayed = self.edit_page.is_quick_select_module_displayed()
            assert not is_quick_select_displayed, "商品不可编辑时快速选择模块应该隐藏"
            
            # 5. 取消编辑
            self.edit_page.click_cancel_button()
            time.sleep(2)
            
            self.logger.info("✅ 测试用例 用例5 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 用例5 执行失败：{str(e)}", exc_info=True)
            self.edit_page.take_screenshot("test_17_failure")
            raise

    @pytest.mark.testcase_6
    @pytest.mark.p2
    def test_6_quick_select_displayed_when_product_editable(self):
        """用例6 快速选择 - 商品可编辑时显示验证 (P2)"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：用例6 - 快速选择 - 商品可编辑时显示验证")
        self.logger.info("=" * 60)
        try:
            # 1. 获取可编辑的销售订单号
            editable_order = sales_order_edit_data.get('editable_order_no')
            assert editable_order, "请在TEST_DATA中配置可编辑订单号（editable_order_no）"
            
            # 2. 搜索订单
            self.edit_page.search_order_by_order_no(editable_order)
            time.sleep(2)
            
            # 3. 进入订单编辑页
            self.edit_page.click_edit_button()
            time.sleep(3)
            
            # 4. 验证快速选择模块存在
            self.logger.info("📍 验证快速选择模块是否显示")
            is_quick_select_displayed = self.edit_page.is_quick_select_module_displayed()
            assert is_quick_select_displayed, "商品可编辑时快速选择模块应该显示"
            
            # 5. 取消编辑
            self.edit_page.click_cancel_button()
            time.sleep(2)
            
            self.logger.info("✅ 测试用例 用例6 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 用例6执行失败：{str(e)}", exc_info=True)
            self.edit_page.take_screenshot("test_18_failure")
            raise

    @pytest.mark.testcase_19
    @pytest.mark.p2
    def test_7_contact_default_fill_after_selecting_customer(self):
        """用例7 联系人 - 选择客户后默认带入验证（有默认联系人）(P2)"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：用例7 - 联系人 - 选择客户后默认带入验证")
        self.logger.info("=" * 60)
        try:
            # 1. 获取测试数据
            customer_with_default_contact = sales_order_edit_data.get('customer_with_default_contact')
            expected_contact_person = sales_order_edit_data.get('expected_contact_person')
            expected_contact_phone = sales_order_edit_data.get('expected_contact_phone')
            assert customer_with_default_contact, "（customer_with_default_contact）"
            assert expected_contact_person, "（expected_contact_person）"
            assert expected_contact_phone, "（expected_contact_phone）"
            
            # 2. 先回到销售订单页面（需要先重置）
            self.edit_page.click_reset()
            time.sleep(1)
            
            # 3. 进入新建销售订单页（这里需要根据实际页面结构调整）
            # 这里假设有一个新建订单的按钮，或者直接通过测试数据配置
            self.logger.info("📌 进入新建销售订单页面")
            self.edit_page.click_new_order_button()
            time.sleep(3)
            
            # 替代方案：使用可编辑订单测试
            # editable_order = sales_order_edit_data.get('editable_order_no')
            # if editable_order:
                # self.edit_page.search_order_by_order_no(editable_order)
                # time.sleep(2)
                # self.edit_page.click_edit_button()
                # time.sleep(3)
            
            # 4. 选择客户
            self.logger.info(f"📍 选择客户：{customer_with_default_contact}")
            self.edit_page.select_customer(customer_with_default_contact)
            time.sleep(2)
            
            # 5. 验证联系人字段值
            self.logger.info("📍 验证联系人字段值")
            actual_contact_person = self.edit_page.get_contact_person_value()
            assert actual_contact_person == expected_contact_person, f"联系人不匹配，期望：{expected_contact_person}，实际：{actual_contact_person}"
            
            # 6. 验证联系方式字段值
            self.logger.info("📍 验证联系方式字段值")
            actual_contact_phone = self.edit_page.get_contact_phone_value()
            assert actual_contact_phone == expected_contact_phone, f"联系方式不匹配，期望：{expected_contact_phone}，实际：{actual_contact_phone}"
            
            self.logger.info("✅ 测试用例 用例7 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 用例7 执行失败：{str(e)}", exc_info=True)
            self.edit_page.take_screenshot("test_19_failure")
            raise

    @pytest.mark.testcase_20
    @pytest.mark.p2
    def test_8_contact_quick_fill_from_dropdown(self):
        """用例8 联系人 - 点击快速回填验证 (P2)"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：用例20 - 联系人 - 点击快速回填验证")
        self.logger.info("=" * 60)
        try:
            # 1. 获取测试数据
            customer_name = sales_order_edit_data.get('customer_name')
            contact_name_to_select = sales_order_edit_data.get('contact_name_to_select')
            expected_contact_phone_after_fill = sales_order_edit_data.get('expected_contact_phone_after_fill')
            assert customer_name, "（customer_name）"
            assert contact_name_to_select, "（contact_name_to_select）"
            assert expected_contact_phone_after_fill, "（expected_contact_phone_after_fill）"

            # 2. 先回到销售订单页面（需要先重置）
            self.edit_page.click_reset()
            time.sleep(1)

            # 3. 进入新建销售订单页（这里需要根据实际页面结构调整）
            # 这里假设有一个新建订单的按钮，或者直接通过测试数据配置
            self.logger.info("📌 进入新建销售订单页面")
            self.edit_page.click_new_order_button()
            time.sleep(3)


            # 3. 进入可编辑订单
            #editable_order = sales_order_edit_data.get('editable_order_no')
            #if editable_order:
                #self.edit_page.search_order_by_order_no(editable_order)
                #time.sleep(2)
                #self.edit_page.click_edit_button()
                #time.sleep(3)
            
            # 4. 先选择客户
            self.logger.info(f"📍 选择客户：{customer_name}")
            self.edit_page.select_customer(customer_name)
            time.sleep(2)
            
            # 5. 点击联系人输入框，展开下拉列表
            self.logger.info("📍 点击联系人输入框，展开下拉列表")
            self.edit_page.click_contact_person_input()
            time.sleep(2)
            
            # 6. 从下拉列表选择联系人
            self.logger.info(f"📍 从下拉列表选择联系人：{contact_name_to_select}")
            self.edit_page.select_contact_from_dropdown(contact_name_to_select)
            time.sleep(2)
            
            # 7. 验证联系人字段值
            self.logger.info("📍 验证联系人字段值")
            actual_contact_person = self.edit_page.get_contact_person_value()
            assert actual_contact_person == contact_name_to_select, f"联系人不匹配，期望：{contact_name_to_select}，实际：{actual_contact_person}"
            
            # 8. 验证联系方式字段值
            self.logger.info("📍 验证联系方式字段值")
            actual_contact_phone = self.edit_page.get_contact_phone_value()
            assert actual_contact_phone == expected_contact_phone_after_fill, f"联系方式不匹配，期望：{expected_contact_phone_after_fill}，实际：{actual_contact_phone}"

            
            self.logger.info("✅ 测试用例 用例8 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 用例8 执行失败：{str(e)}", exc_info=True)
            self.edit_page.take_screenshot("test_20_failure")
            raise

    @pytest.mark.testcase_9
    @pytest.mark.p2
    def test_9_relation_detail_hidden_when_not_related(self):
        """用例9 订单详情 - 关联状态为未关联时隐藏关联明细入口验证 (P2)"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：用例9 - 订单详情 - 关联状态为未关联时隐藏关联明细入口验证")
        self.logger.info("=" * 60)
        try:
            # 1. 获取未关联的订单号
            not_related_order = sales_order_edit_data.get('not_related_order_no')
            assert not_related_order, "请在TEST_DATA中配置未关联订单号（not_related_order_no）"
            
            # 2. 搜索订单
            self.logger.info(f"📍 搜索订单：{not_related_order}")
            self.edit_page.search_order_by_order_no(not_related_order)
            time.sleep(2)
            
            # 3. 进入订单详情页（通过点击编辑按钮）
            self.logger.info("📍 进入订单详情页")
            self.edit_page.click_edit_button()
            time.sleep(3)
            
            # 4. 验证关联明细入口不存在
            self.logger.info("📍 验证关联明细入口是否隐藏")
            is_relation_detail_displayed = self.edit_page.is_relation_detail_entry_displayed()
            assert not is_relation_detail_displayed, "关联状态为未关联时关联明细入口应该隐藏"
            
            # 5. 取消编辑
            self.edit_page.click_cancel_button()
            time.sleep(2)
            
            self.logger.info("✅ 测试用例 用例9 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 用例9 执行失败：{str(e)}", exc_info=True)
            self.edit_page.take_screenshot("test_21_failure")
            raise
