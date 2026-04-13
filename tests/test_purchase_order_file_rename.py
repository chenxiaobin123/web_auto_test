import time
import pytest
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from ..pages.global_access_page import GlobalAccessPage
from ..pages.login_page import LoginPage
from ..pages.purchase_order_detail_page import PurchaseOrderDetailPage
from ..utils.config_utils import get_config
from ..utils.logger_utils import logger

# ====================== 配置读取 ======================
config = get_config() or {}
test_env = config.get('test_env', {})
test_data = config.get('test_data', {})
login_data = test_data.get('login', {})
valid_user = login_data.get('valid_user', {})

# ====================== 文件重命名测试数据 ======================
# 从配置文件读取采购订单文件重命名测试数据
config_rename_data = test_data.get('purchase_order_file_rename', {})

FILE_RENAME_TEST_DATA = {
    "order_number": config_rename_data.get('order_number'),
    "long_filename": config_rename_data.get('long_filename'),
    "valid_filename": config_rename_data.get('valid_filename'),
    "test_filename": config_rename_data.get('test_filename')
}

# ====================== 测试类定义 ======================
@pytest.mark.nondestructive  # 加上这个
class TestPurchaseOrderFileRename:
    """采购订单文件重命名测试"""

    @pytest.fixture(autouse=True)
    def setup_teardown(self, driver, request):
        """前置后置条件：初始化+登录+打开采购订单页面"""
        try:
            self.driver = driver
            self.logger = logger
            self.login_page = LoginPage(driver)
            self.purchase_page = PurchaseOrderDetailPage(driver)
            self.workspace_page = GlobalAccessPage(driver)
            self.base_url = test_env.get('base_url', 'http://erp.jinsubao.test')

            # 测试数据
            self.test_data = FILE_RENAME_TEST_DATA

            if not (valid_user and valid_user.get('phone') and valid_user.get('password')):
                self.logger.warning(f"⚠️ 登录配置不完整：{valid_user}")
                raise Exception("登录配置不完整，请检查config.yaml中的login配置")

            try:
                self._login_with_user(valid_user)
                self.logger.info("✅ 登录成功")
                
                # 打印当前页面标题和URL
                self.logger.info(f"当前页面标题: {self.driver.title}")
                self.logger.info(f"当前页面URL: {self.driver.current_url}")

                # 导航到采购订单列表页面
                self.logger.info("🔄 导航到采购订单列表页面...")
                # 调用导航方法
                self.workspace_page.navigate_to_purchase_order_list()
                # 再次打印页面信息
                self.logger.info(f"打开后页面标题: {self.driver.title}")
                self.logger.info(f"打开后页面URL: {self.driver.current_url}")
                
                # 再次打印页面信息
                self.logger.info(f"打开后页面标题: {self.driver.title}")
                self.logger.info(f"打开后页面URL: {self.driver.current_url}")
                
            except Exception as e:
                self.logger.error(f"❌ 前置条件失败：{str(e)}")
                try:
                    self.purchase_page.take_screenshot("setup_failure")
                except:
                    self.logger.warning("⚠️ 截图失败")
                raise

            yield  # 执行测试用例

        finally:
            # 测试后清理
            try:
                self._cleanup_test_data(request)
            except Exception as e:
                self.logger.warning(f"⚠️ 清理过程中发生错误：{str(e)}")

    # ====================== 私有方法 ======================
    def _login_with_user(self, user_data):
        """私有登录方法"""
        phone = user_data.get('phone', '')
        pwd = user_data.get('password', '')

        self.logger.info(f"登录用户：手机号={phone}")
        assert phone and pwd, f"用户数据不完整！手机号={phone}"

        login_url = f"{self.base_url}/user/login" if not self.base_url.endswith('/user/login') else self.base_url
        self.driver.get(login_url)
        self.logger.info(f"✅ 打开登录页：{login_url}")

        try:
            self.login_page.switch_to_password_login()
            self.logger.info("✅ 切换到密码登录模式")
        except TimeoutException:
            self.logger.warning("⚠️ 可能已是密码登录模式，跳过切换")

        self.login_page.input_phone(phone)
        self.login_page.input_password(pwd)
        self.login_page.check_agreement()
        self.login_page.click_login_button()

        self.login_page.wait_for_page_load()
        assert self.workspace_page.is_workspace_page(), f"账号{phone}登录失败"

        time.sleep(1)
        return self

    def _cleanup_test_data(self, request):
        """清理测试数据"""
        test_name = request.node.name
        self.logger.info(f"🧹 清理测试数据：{test_name}")
        # 这里可以添加清理逻辑

    # ====================== 测试用例 ======================
    def test_file_rename_input_limit(self):
        """2.1 文件重命名 - 输入字数限制（50字）验证"""
        self.logger.info("📋 测试文件重命名输入字数限制")
        
        try:
            # 操作步骤
            # 1.进入采购订单列表
            # 2.输入指定订单编号进行查询
            order_number = self.test_data.get("order_number")
            self.logger.info(f"查询订单编号：{order_number}")
            self.purchase_page.search_order_by_number(order_number)
            
            # 3.点击订单详情按钮
            self.purchase_page.open_order_detail()
            
            # 4.点击合同档案中文件更多按钮
            self.purchase_page.switch_to_contract_archive_tab()
            
            # 5.点击悬浮窗中重命名按钮
            self.purchase_page.open_rename_dialog()
            
            # 6.尝试输入超过50字的文件名
            long_filename = self.test_data.get("long_filename")
            self.logger.info(f"输入长文件名：{long_filename[:20]}...（共{len(long_filename)}字符）")
            self.purchase_page.input_new_filename(long_filename)
            
            # 预期结果：超出50字的部分无法输入，输入框最多保留50字
            actual_filename = self.purchase_page.get_input_filename()
            self.logger.info(f"实际输入的文件名：{actual_filename[:20]}...（共{len(actual_filename)}字符）")
            
            assert len(actual_filename) <= 50, f"文件名长度超过50字限制，实际长度：{len(actual_filename)}"
            assert actual_filename == "a" * 50, f"文件名未正确截断，实际值：{actual_filename}"
            self.logger.info("✅ 文件重命名输入字数限制测试通过")
            
        except Exception as e:
            self.logger.error(f"❌ 文件重命名输入字数限制测试失败：{str(e)}")
            self.purchase_page.take_screenshot("file_rename_input_limit_failure")
            raise

    def test_file_rename_valid_filename(self):
        """2.2 文件重命名 - 输入有效文件名保存验证"""
        self.logger.info("📋 测试文件重命名有效文件名保存")
        
        try:
            # 操作步骤
            # 1.进入采购订单列表
            # 2.输入指定订单编号进行查询
            order_number = self.test_data.get("order_number")
            self.logger.info(f"查询订单编号：{order_number}")
            self.purchase_page.search_order_by_number(order_number)
            
            # 3.点击订单详情按钮
            self.purchase_page.open_order_detail()
            
            # 4.点击合同档案中文件更多按钮
            self.purchase_page.switch_to_contract_archive_tab()
            
            # 5.点击悬浮窗中重命名按钮
            self.purchase_page.open_rename_dialog()
            
            # 6.输入不超过50字的新文件名；点击【确认】按钮
            new_filename = self.test_data.get("valid_filename")
            self.logger.info(f"输入新文件名：{new_filename}")
            self.purchase_page.input_new_filename(new_filename)
            self.purchase_page.click_confirm_rename()
            
            # 等待页面刷新
            time.sleep(2)
            
            # 预期结果：文件名成功更新为输入的新名称，原文件名被覆盖，页面文件列表同步刷新
            updated_filename = self.purchase_page.get_file_name_in_list()
            self.logger.info(f"更新后的文件名：{updated_filename}")
            
            # 考虑系统可能会自动添加扩展名的情况
            expected_filename = new_filename
            if not updated_filename.startswith(new_filename):
                assert False, f"文件名未成功更新，预期：{expected_filename}，实际：{updated_filename}"
            self.logger.info("✅ 文件名更新成功")
            self.logger.info("✅ 文件重命名有效文件名保存测试通过")
            
        except Exception as e:
            self.logger.error(f"❌ 文件重命名有效文件名保存测试失败：{str(e)}")
            self.purchase_page.take_screenshot("file_rename_valid_filename_failure")
            raise

    def test_file_rename_cancel(self):
        """2.3 文件重命名 - 取消重命名验证"""
        self.logger.info("📋 测试文件重命名取消功能")
        
        try:
            # 操作步骤
            # 1.进入采购订单列表
            # 2.输入指定订单编号进行查询
            order_number = self.test_data.get("order_number")
            self.logger.info(f"查询订单编号：{order_number}")
            self.purchase_page.search_order_by_number(order_number)
            
            # 3.点击订单详情按钮
            self.purchase_page.open_order_detail()
            
            # 4.点击合同档案中文件更多按钮
            self.purchase_page.switch_to_contract_archive_tab()
            
            # 获取原文件名
            original_filename = self.purchase_page.get_file_name_in_list()
            self.logger.info(f"原文件名：{original_filename}")
            
            # 5.点击悬浮窗中重命名按钮
            self.purchase_page.open_rename_dialog()
            
            # 6.点击【取消】按钮
            test_filename = self.test_data.get("test_filename")
            self.logger.info(f"输入测试文件名：{test_filename}")
            self.purchase_page.input_new_filename(test_filename)
            self.purchase_page.click_cancel_rename()
            
            # 预期结果：弹窗关闭，文件名未发生变化，保持原名称
            assert not self.purchase_page.is_rename_dialog_displayed(), "重命名弹窗未关闭"
            current_filename = self.purchase_page.get_file_name_in_list()
            self.logger.info(f"当前文件名：{current_filename}")
            
            assert current_filename == original_filename, f"文件名不应发生变化，原文件名：{original_filename}，当前文件名：{current_filename}"
            self.logger.info("✅ 文件重命名取消功能测试通过")
            
        except Exception as e:
            self.logger.error(f"❌ 文件重命名取消功能测试失败：{str(e)}")
            self.purchase_page.take_screenshot("file_rename_cancel_failure")
            raise

    def test_file_rename_close_button(self):
        """2.4 文件重命名 - 弹窗关闭按钮验证"""
        self.logger.info("📋 测试文件重命名弹窗关闭按钮")
        
        try:
            # 操作步骤
            # 1.进入采购订单列表
            # 2.输入指定订单编号进行查询
            order_number = self.test_data.get("order_number")
            self.logger.info(f"查询订单编号：{order_number}")
            self.purchase_page.search_order_by_number(order_number)
            
            # 3.点击订单详情按钮
            self.purchase_page.open_order_detail()
            
            # 4.点击合同档案中文件更多按钮
            self.purchase_page.switch_to_contract_archive_tab()
            
            # 获取原文件名
            original_filename = self.purchase_page.get_file_name_in_list()
            self.logger.info(f"原文件名：{original_filename}")
            
            # 5.点击悬浮窗中重命名按钮
            self.purchase_page.open_rename_dialog()
            
            # 6.点击弹窗右上角的关闭按钮（×）
            self.purchase_page.click_close_rename()
            
            # 预期结果：弹窗关闭，文件名未发生变化
            assert not self.purchase_page.is_rename_dialog_displayed(), "重命名弹窗未关闭"
            current_filename = self.purchase_page.get_file_name_in_list()
            self.logger.info(f"当前文件名：{current_filename}")
            
            assert current_filename == original_filename, f"文件名不应发生变化，原文件名：{original_filename}，当前文件名：{current_filename}"
            self.logger.info("✅ 文件重命名弹窗关闭按钮测试通过")
            
        except Exception as e:
            self.logger.error(f"❌ 文件重命名弹窗关闭按钮测试失败：{str(e)}")
            self.purchase_page.take_screenshot("file_rename_close_button_failure")
            raise