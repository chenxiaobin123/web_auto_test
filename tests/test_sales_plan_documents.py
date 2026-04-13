#!/usr/bin/env python3  # 这一行告诉操作系统这个脚本要用Python 3来执行
# -*- coding: utf-8 -*-  # 这一行告诉Python这个文件使用UTF-8编码，可以显示中文

"""
销售计划详情页 - 资金回执单/档案管理测试用例
====================================
包含销售计划详情页的资金回执单和档案管理相关测试
"""
import datetime
import random
# 导入时间模块，用于添加等待时间，让页面有时间加载
import time
# 导入pytest测试框架，用于组织和运行测试用例
import pytest
# 导入Selenium的超时异常，当元素找不到时会抛出这个异常
from selenium.common.exceptions import TimeoutException
# 导入By类，用于指定元素定位方式（比如用XPATH、ID等）
from selenium.webdriver.common.by import By

# 导入销售计划详情页面对象
from ..pages.SalesPlanDetailPage import SalesPlanDetailPage
# 导入销售计划文档管理页面对象
from ..pages.SalesPlanDocumentsPage import SalesPlanDocumentsPage
# 导入销售计划操作页面对象
from ..pages.sales_plan_operation_page import SalesPlanOperationPage
# 导入登录页面对象
from ..pages.login_page import LoginPage
# 导入全局访问页面对象
from ..pages.global_access_page import GlobalAccessPage
# 导入配置工具，用于读取配置文件
from ..utils.config_utils import get_config
# 导入日志工具，用于记录操作日志
from ..utils.logger_utils import logger

# ====================== 配置读取 ======================
# 读取配置文件，如果读取失败就用空字典
config = get_config() or {}
# 获取测试环境配置
test_env = config.get('test_env', {})
# 获取测试数据配置
test_data = config.get('test_data', {})
# 获取登录数据配置
login_data = test_data.get('login', {})
# 获取有效用户数据
valid_user = login_data.get('valid_user', {})

# 获取销售计划详情文档管理的测试数据配置
config_documents_data = test_data.get('sales_plan_detail_documents', {})

# 定义测试数据字典，把配置文件中的数据整理出来方便使用
TEST_DATA = {
    "plan_no": config_documents_data.get('plan_no', ''),  # 计划编号
    "receipt_name": config_documents_data.get('receipt_name', ''),  # 回单名称
    "file_name": config_documents_data.get('file_name', 'test_customer2'),  # 文件名
    "new_file_name": config_documents_data.get('new_file_name', '新文件名'),  # 新文件名
    "valid_file_path": config_documents_data.get('valid_file_path', ''),  # 有效文件路径
    "invalid_file_path": config_documents_data.get('invalid_file_path', ''),  # 无效文件路径
}


@pytest.mark.nondestructive  # 标记这个测试类是非破坏性测试，不会修改重要数据
class TestSalesPlanDocuments:
    """销售计划详情页 - 资金回执单/档案管理测试类"""

    @pytest.fixture(autouse=True)  # 定义一个测试夹具，每个测试用例执行前后都会自动运行
    def setup_teardown(self, driver, request):
        # 保存WebDriver对象，用于控制浏览器
        self.driver = driver
        # 保存日志工具对象
        self.logger = logger
        # 初始化登录页面对象
        self.login_page = LoginPage(driver)
        # 初始化销售计划操作页面对象
        self.operation_page = SalesPlanOperationPage(driver)
        # 初始化销售计划详情页面对象
        self.detail_page = SalesPlanDetailPage(driver)
        # 初始化销售计划文档管理页面对象
        self.documents_page = SalesPlanDocumentsPage(driver)
        # 初始化全局访问页面对象
        self.workspace_page = GlobalAccessPage(driver)
        # 获取测试环境的基础URL，如果没有就用默认值
        self.base_url = test_env.get('base_url', 'http://erp.jinsubao.test')
        # 保存测试数据
        self.test_data = TEST_DATA

        # 检查登录配置是否完整，必须要有手机号和密码
        if not (valid_user and valid_user.get('phone') and valid_user.get('password')):
            # 如果配置不完整，记录警告日志
            self.logger.warning(f"⚠️ 登录配置不完整：{valid_user}")
            # 抛出异常，停止测试
            raise Exception("登录配置不完整，请检查config.yaml中的login配置")

        try:
            # 用有效用户登录系统
            self._login_with_user(valid_user)
            # 记录日志：登录成功
            self.logger.info("✅ 登录成功")
            # 导航到销售计划列表页
            self.operation_page.navigate_to_sales_plan_list()
            # 断言：销售计划列表不能为空，不然没法测试
            assert not self._is_list_empty(), "销售计划列表为空，无法执行测试"
            # 记录日志：进入列表页成功
            self.logger.info("✅ 进入销售计划列表页成功")
            # 保存当前窗口句柄，后面可能需要切换回来
            self.original_window = self.driver.current_window_handle
            # 初始化创建的计划列表，用于后面清理
            self.created_plans = []
        except Exception as e:
            # 如果前置条件执行失败，记录错误日志
            self.logger.error(f"❌ 前置条件执行失败：{str(e)}")
            # 截图保存，方便排查问题
            self.operation_page.take_screenshot("setup_failure")
            # 重新抛出异常
            raise

        # yield之前的代码是测试用例执行前的准备工作（setup）
        yield
        # yield之后的代码是测试用例执行后的清理工作（teardown）

        # 测试用例执行完后，清理测试数据
        self._cleanup_test_data(request)

    # ====================== 私有方法 ======================
    def _login_with_user(self, user_data):
        """
        用指定的用户登录系统
        
        参数:
            user_data: 用户数据，包含手机号和密码
        """
        # 从用户数据中获取手机号
        phone = user_data.get('phone', '')
        # 从用户数据中获取密码
        pwd = user_data.get('password', '')
        # 记录日志：开始登录
        self.logger.info(f"📱 开始登录，用户手机号：{phone}")
        # 断言：手机号和密码都不能为空
        assert phone and pwd, f"用户数据不完整！手机号={phone}, 密码={pwd}"

        # 构造登录页面的URL
        login_url = f"{self.base_url}/user/login" if not self.base_url.endswith('/user/login') else self.base_url
        # 让浏览器访问登录页面
        self.driver.get(login_url)
        # 记录日志：打开登录页面成功
        self.logger.info(f"✅ 打开登录页面：{login_url}")

        try:
            # 尝试切换到密码登录模式
            self.login_page.switch_to_password_login()
            # 记录日志：切换成功
            self.logger.info("✅ 切换到密码登录模式")
        except TimeoutException:
            # 如果已经是密码登录模式，就跳过切换
            self.logger.warning("⚠️ 已是密码登录模式，跳过切换")

        # 输入手机号
        self.login_page.input_phone(phone)
        # 输入密码
        self.login_page.input_password(pwd)
        # 勾选用户协议
        self.login_page.check_agreement()
        # 点击登录按钮
        self.login_page.click_login_button()

        # 等待页面加载完成
        self.login_page.wait_for_page_load()
        # 断言：必须跳转到工作台页面，不然说明登录失败了
        assert self.workspace_page.is_workspace_page(), f"账号{phone}登录失败（未跳转到工作台）"
        # 等待1秒，让页面稳定一下
        time.sleep(1)
        # 返回self，方便链式调用
        return self

    def _is_list_empty(self, max_retries: int = 2) -> bool:
        """
        判断销售计划列表是否为空
        
        参数:
            max_retries: 最大重试次数，默认重试2次
            
        返回:
            bool: 列表为空返回True，不为空返回False
        """
        # 循环重试，最多重试max_retries次
        for retry in range(max_retries):
            try:
                # 查找表格中的所有行
                rows = self.driver.find_elements(By.XPATH, "//table/tbody/tr")
                # 判断是否为空：没有行，或者只有一行且包含"暂无数据"
                empty = len(rows) == 0 or (len(rows) == 1 and "暂无数据" in rows[0].text)
                # 返回判断结果
                return empty
            except Exception as e:
                # 如果失败了，检查是否还有重试次数
                if retry < max_retries - 1:
                    # 还有重试次数，记录警告日志
                    self.logger.warning(f"⚠️ 判断列表是否为空失败，重试 {retry + 1}/{max_retries}: {str(e)}")
                    # 等待2秒后重试
                    time.sleep(2)
                else:
                    # 没有重试次数了，返回True（认为列表为空）
                    return True
        # 如果都重试完了还没结果，返回True
        return True

    def _get_plan_row_by_no(self, plan_no, max_retries=5):
        """
        根据计划编号在列表中找到对应的行
        
        参数:
            plan_no: 计划编号
            max_retries: 最大重试次数
            
        返回:
            找到的计划行元素
        """
        # 调用操作页面的方法来查找
        return self.operation_page.get_plan_row_by_plan_no(plan_no, max_retries)

    def _navigate_to_plan_detail(self, plan_no):
        """
        导航到指定计划的详情页
        
        参数:
            plan_no: 计划编号
            
        返回:
            bool: 导航成功返回True
        """
        # 记录日志：开始导航
        self.logger.info(f"📋 导航到计划 {plan_no} 的详情页")
        # 根据计划编号找到对应的行
        plan_row = self._get_plan_row_by_no(plan_no)
        # 断言：必须找到计划行
        assert plan_row, f"未找到计划编号为 {plan_no} 的计划行"
        # 记录日志：点击详情按钮
        self.logger.info(f"🖱️ 点击计划 {plan_no} 的详情按钮")
        # 点击详情按钮
        self.operation_page.click_detail_button(plan_row)
        # 断言：必须成功进入详情页
        assert self.detail_page.is_detail_page(expected_plan_no=plan_no), f"未成功进入计划 {plan_no} 的详情页"
        # 记录日志：进入详情页成功
        self.logger.info(f"✅ 成功进入计划 {plan_no} 的详情页")
        # 等待3秒，让页面完全加载
        time.sleep(3)
        # 记录日志：等待页面元素加载完成
        self.logger.info("⌛ 等待页面元素完全加载完成")
        # 返回True表示成功
        return True

    def _safe_switch_to_original_window(self, close_current_window=False):
        """
        安全地切换回原始窗口
        
        参数:
            close_current_window: 是否关闭当前窗口
            
        返回:
            bool: 切换成功返回True
        """
        try:
            try:
                # 尝试获取当前URL，检查WebDriver会话是否有效
                _ = self.driver.current_url
                # 如果能获取到，说明会话有效
                session_valid = True
            except:
                # 如果获取失败，说明会话失效了
                session_valid = False
                # 记录警告日志
                self.logger.warning("⚠️ WebDriver会话已失效")
                # 返回False
                return False
            # 如果会话无效，直接返回False
            if not session_valid:
                return False
            # 获取当前所有打开的窗口
            current_windows = self.driver.window_handles
            # 如果只有一个窗口
            if len(current_windows) == 1:
                # 记录日志：只有一个窗口，导航回列表页
                self.logger.info("ℹ️ 只有一个窗口，导航回列表页")
                try:
                    # 尝试导航到销售计划列表页
                    self.operation_page.navigate_to_sales_plan_list()
                    # 返回True
                    return True
                except:
                    # 如果导航失败，刷新页面
                    self.driver.refresh()
                    # 返回True
                    return True
            # 如果需要关闭当前窗口
            if close_current_window:
                # 关闭当前窗口
                self.driver.close()
            # 如果原始窗口还在
            if self.original_window in current_windows:
                # 切换回原始窗口
                self.driver.switch_to.window(self.original_window)
                # 记录日志：切换成功
                self.logger.info("✅ 成功切换回原始窗口")
                # 返回True
                return True
            # 如果原始窗口不存在，记录警告
            self.logger.warning("⚠️ 原始窗口不存在，切换到最后一个窗口")
            # 如果还有其他窗口
            if current_windows:
                # 切换到最后一个窗口
                self.driver.switch_to.window(current_windows[-1])
                # 返回True
                return True
            # 如果没有窗口了，返回False
            return False
        except Exception as e:
            # 如果出现异常，记录错误日志
            self.logger.error(f"❌ 切换回原始窗口失败: {str(e)}")
            # 返回False
            return False

    def _cleanup_test_data(self, request):
        """
        清理测试数据
        
        参数:
            request: pytest的request对象
        """
        try:
            # 记录日志：开始清理
            self.logger.info("🧹 开始清理测试数据...")
            # 尝试关闭可能残留的删除确认弹窗
            try:
                # 检查删除确认弹窗是否显示
                if self.documents_page.is_delete_confirm_modal_displayed():
                    # 如果显示了，点击再想想按钮关闭
                    self.documents_page.click_think_again_button()
                    # 等待1秒
                    time.sleep(1)
            except:
                # 如果失败了，忽略，继续执行
                pass
            # 记录日志：清理完成
            self.logger.info("✅ 测试数据清理完成")
        except Exception as e:
            # 如果清理过程中出错，记录警告日志
            self.logger.warning(f"⚠️ 清理测试数据时出错：{str(e)}")

    # ====================== 核心测试用例 ======================
    @pytest.mark.sales_plan_documents  # 标记这个测试用例属于销售计划文档管理模块
    @pytest.mark.p2  # 标记这个测试用例的优先级是P2
    def test_receipt_delete_cancel_and_confirm(self):
        """合并用例：资金回执单 - 取消删除 + 确认删除并验证状态回退"""
        # 调用增强的错误处理执行器来执行测试逻辑
        return self._execute_with_enhanced_error_handling(
            lambda: self._test_receipt_delete_cancel_and_confirm(),
            "receipt_delete_cancel_and_confirm"
        )

    def _test_receipt_delete_cancel_and_confirm(self):
        """合并用例的实际执行逻辑"""
        # 记录日志：测试开始，用分隔线让日志更清晰
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：资金回执单 - 取消删除后确认删除并验证状态")
        self.logger.info("=" * 60)

        try:
            # 从测试数据中获取计划编号
            plan_no = self.test_data['plan_no']
            # 从测试数据中获取有效文件路径
            valid_file_path = self.test_data.get('valid_file_path', '')

            # 第一步：导航到计划详情页
            self._navigate_to_plan_detail(plan_no)

            # ---- 第二步：上传资金回执单 ----
            self.logger.info("📤 开始上传资金回执单")
            # 断言：上传资金回执单按钮必须显示
            assert self.documents_page.is_upload_receipt_button_displayed(), "上传资金回执单按钮未显示"
            # 点击上传资金回执单按钮
            self.documents_page.click_upload_receipt_button()
            # 等待3秒，让下拉菜单显示
            time.sleep(3)
            # 断言：上传回执单浮窗必须显示
            assert self.documents_page.is_receipt_upload_popup_displayed(), "上传回执单浮窗未显示"
            # 点击回单正常上传按钮
            self.documents_page.click_normal_upload_button()
            # 等待1秒
            time.sleep(1)

            # 如果配置了有效文件路径，就上传文件
            if valid_file_path:
                # 记录日志：使用文件路径上传
                self.logger.info(f"📂 使用文件路径上传：{valid_file_path}")
                # 上传资金回执单文件
                upload_success = self.documents_page.upload_receipt_file(valid_file_path)
                # 断言：文件上传必须成功
                assert upload_success, "上传资金回执单文件失败"
                # 记录日志：上传成功
                self.logger.info("✅ 资金回执单上传成功")
                self.driver.refresh()
                # 等待2秒，等待页面重新加载
                time.sleep(2)
                
                # 获取计划状态
                plan_status = self.documents_page.get_plan_status()
                # 断言：计划状态必须为"进行中"
                assert plan_status == "进行中", f"计划状态不是进行中，当前状态：{plan_status}"
                # 记录日志：计划状态正确
                self.logger.info(f"✅ 计划状态为：{plan_status}")
            else:
                # 如果没配置文件路径，记录警告，跳过上传
                self.logger.warning("⚠️ 未配置文件路径，跳过实际文件上传")

            # 点击资金回执单tab
            self.documents_page.click_receipt_tab()

            # ---- 第三步：第一次点击删除，测试取消功能 ----
            self.logger.info("🗑️ 第一次点击删除，测试取消功能")
            # 点击删除当前回单按钮
            self.documents_page.click_delete_receipt_button()
            # 等待2秒，让弹窗显示
            time.sleep(2)
            # 断言：删除确认弹窗必须显示
            assert self.documents_page.is_delete_confirm_modal_displayed(), "删除确认弹窗未显示"

            # 获取删除确认弹窗的内容
            modal_content = self.documents_page.get_delete_modal_content()
            # 定义期望的弹窗内容
            expected_content = "删除后,回单状态将回退，所有文件数据将同步删除且不可恢复，请谨慎操作"
            # 断言：弹窗内容必须包含期望的文本
            assert expected_content in modal_content, f"弹窗内容不匹配，实际：{modal_content}"

            # 点击再想想按钮（取消删除）
            self.documents_page.click_think_again_button()
            # 等待1秒，让弹窗关闭
            time.sleep(1)
            # 断言：删除确认弹窗必须关闭
            assert not self.documents_page.is_delete_confirm_modal_displayed(), "取消删除后弹窗未关闭"

            # ---- 第四步：第二次点击删除，真正执行删除 ----
            self.logger.info("🗑️ 第二次点击删除，确认删除")
            # 再次点击删除当前回单按钮
            self.documents_page.click_delete_receipt_button()
            # 等待2秒，让弹窗显示
            time.sleep(2)
            # 断言：删除确认弹窗必须显示
            assert self.documents_page.is_delete_confirm_modal_displayed(), "删除确认弹窗未显示"

            # 点击确认删除按钮
            self.documents_page.click_confirm_delete_button()
            # 等待3秒，让删除操作完成
            time.sleep(3)
            # 断言：删除确认弹窗必须关闭
            assert not self.documents_page.is_delete_confirm_modal_displayed(), "确认删除后弹窗未关闭"

            # ---- 第五步：验证删除结果 ----
            # 断言：删除后必须显示暂无数据提示
            assert self.documents_page.is_empty_data_displayed(), "删除后回执单列表未显示为空"

            # 获取计划状态
            plan_status = self.documents_page.get_plan_status()
            # 断言：计划状态必须回退到"未开始"
            assert plan_status == "未开始", f"计划状态未回退，当前状态：{plan_status}"

            # 记录日志：整个测试用例执行成功
            self.logger.info("✅ 合并测试用例执行成功：取消功能正常 + 删除后状态回退正确")

        except Exception as e:
            # 如果测试失败，记录错误日志，包含详细的堆栈信息
            self.logger.error(f"❌ 合并测试用例执行失败：{str(e)}", exc_info=True)
            # 截图保存，方便排查问题
            self.documents_page.take_screenshot("test_receipt_delete_cancel_and_confirm_failure")
            # 重新抛出异常
            raise

    @pytest.mark.sales_plan_documents  # 标记这个测试用例属于销售计划文档管理模块
    @pytest.mark.p2  # 标记这个测试用例的优先级是P2
    def test_other_documents_file_upload_restriction(self):
        """其他档案 - 文件上传限制验证"""
        # 调用增强的错误处理执行器来执行测试逻辑
        return self._execute_with_enhanced_error_handling(
            lambda: self._test_other_documents_file_upload_restriction(),
            "other_documents_file_upload_restriction"
        )

    def _test_other_documents_file_upload_restriction(self):
        """其他档案文件上传限制验证的实际执行逻辑"""
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：其他档案 - 文件上传限制验证")
        self.logger.info("=" * 60)

        try:
            plan_no = self.test_data['plan_no']
            valid_file_path = self.test_data.get('valid_file_path')
            invalid_file_path = self.test_data.get('invalid_file_path')
            self._navigate_to_plan_detail(plan_no)

            # 点击其他档案tab
            self.documents_page.click_other_documents_tab()

            # 断言：其他档案模块必须显示
            assert self.documents_page.is_other_documents_module_displayed(), "其他档案模块未显示"

            # 如果配置了无效文件路径，测试上传错误文件
            if invalid_file_path:
                self.documents_page.upload_file(invalid_file_path)
                # 使用显式等待获取 Toast 提示（最多等待10秒）
                toast_message = self.documents_page.get_toast_message(timeout=10)
                assert "错误" in toast_message or "格式" in toast_message or "大小" in toast_message, \
                    f"上传错误文件未提示，Toast信息：{toast_message}"
                self.logger.info(f"✅ 上传错误文件提示：{toast_message}")

            # 如果配置了有效文件路径，测试上传正确文件
            if valid_file_path:
                upload_success = self.documents_page.upload_file(valid_file_path)
                assert upload_success, "上传符合要求的文件失败"

            self.logger.info("✅ 测试用例 测试用例3 执行成功")
        except Exception as e:
            self.logger.error(f"❌ 测试用例 测试用例3 执行失败：{str(e)}", exc_info=True)
            self.documents_page.take_screenshot("test_other_documents_file_upload_restriction_failure")
            raise

    @pytest.mark.sales_plan_documents  # 标记这个测试用例属于销售计划文档管理模块
    @pytest.mark.p2  # 标记这个测试用例的优先级是P2
    def test_other_documents_file_rename_modal(self):
        """其他档案 - 文件重命名弹窗验证"""
        # 调用增强的错误处理执行器来执行测试逻辑
        return self._execute_with_enhanced_error_handling(
            lambda: self._test_other_documents_file_rename_modal(),
            "other_documents_file_rename_modal"
        )

    def _test_other_documents_file_rename_modal(self):
        """其他档案文件重命名弹窗验证的实际执行逻辑"""
        # 记录日志：测试开始
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：其他档案 - 文件重命名弹窗验证")
        self.logger.info("=" * 60)

        try:
            # 从测试数据中获取计划编号
            plan_no = self.test_data['plan_no']
            # 从测试数据中获取新文件名
            new_file_name = self.test_data['new_file_name']
            #从测试数据中获取旧文件名
            file_name=self.test_data['file_name']
            # 导航到计划详情页
            self._navigate_to_plan_detail(plan_no)

            # 点击其他档案tab
            self.documents_page.click_other_documents_tab()

            # ---- 第一步：获取原始文件名 ----
            # 获取原始文件名
            original_file_name = self.documents_page.get_file_name()
            # 记录日志：原始文件名
            self.logger.info(f"📝 原始文件名：{original_file_name}")

            # ---- 第二步：第一次重命名：测试取消功能 ----
            # 鼠标悬浮到文件的更多图标上
            self.documents_page.hover_file_more_icon()
            # 点击悬浮后出现的重命名按钮
            self.documents_page.click_hover_rename_button()
            # 等待2秒，让弹窗显示
            time.sleep(2)
            # 断言：重命名弹窗必须显示
            assert self.documents_page.is_rename_modal_displayed(), "重命名弹窗未显示"
            # 输入新文件名
            self.documents_page.input_rename_text(new_file_name)
            # 点击取消按钮
            self.documents_page.click_rename_cancel_button()
            # 等待1秒，让弹窗关闭
            time.sleep(1)
            # 获取当前文件名，确认没变
            current_file_name = self.documents_page.get_file_name()
            # 断言：文件名必须没变
            assert current_file_name == original_file_name, f"文件名被修改了，当前：{current_file_name}，原始：{original_file_name}"
            # 记录日志：取消后文件名没变
            self.logger.info(f"✅ 取消后文件名没变：{current_file_name}")

            # ---- 第三步：第二次重命名：真正执行重命名 ----
            # 鼠标悬浮到文件的更多图标上
            self.documents_page.hover_file_more_icon()
            # 点击悬浮后出现的重命名按钮
            self.documents_page.click_hover_rename_button()
            # 等待2秒，让弹窗显示
            time.sleep(2)
            # 输入新文件名
            self.documents_page.input_rename_text(new_file_name)
            # 点击确认按钮
            self.documents_page.click_rename_confirm_button()
            # 等待2秒，让重命名操作完成
            time.sleep(2)
            # 断言：重命名弹窗必须关闭
            assert not self.documents_page.is_rename_modal_displayed(), "重命名弹窗未关闭"
            # 获取新文件名
            renamed_file_name = self.documents_page.get_file_name()
            # 断言：文件名必须变成新文件名
            assert renamed_file_name == '新文件名.png', f"文件名未修改，当前：{renamed_file_name}，期望：{new_file_name}"
            # 记录日志：重命名成功
            self.logger.info(f"✅ 重命名成功，新文件名：{renamed_file_name}")
            # ---- 第四步：还原文件名 ----
            # 鼠标悬浮到文件的更多图标上
            self.documents_page.hover_file_more_icon()
            # 点击悬浮后出现的重命名按钮
            self.documents_page.click_hover_rename_button()
            # 等待2秒，让弹窗显示
            time.sleep(2)

            # 提取原始文件名（不含扩展名）
            import os
            original_base_name = os.path.splitext(original_file_name)[0]  # 例如 "test_customer2"
            self.logger.info(f"📝 还原文件名（不含扩展名）：{original_base_name}")

            # 输入原始文件名（不含扩展名）
            self.documents_page.input_rename_text(original_base_name)

            # 点击确认按钮
            self.documents_page.click_rename_confirm_button()
            # 等待2秒，让重命名操作完成
            time.sleep(2)

            # 获取还原后的文件名
            restored_file_name = self.documents_page.get_file_name()
            # 断言：文件名必须还原为原始完整文件名
            assert restored_file_name == original_file_name, f"文件名未还原，当前：{restored_file_name}，期望：{original_file_name}"
            self.logger.info(f"✅ 文件名已还原：{restored_file_name}")

            # 记录日志：测试用例执行成功
            self.logger.info("✅ 测试用例 测试用例4 执行成功")
        except Exception as e:
            # 如果测试失败，记录错误日志
            self.logger.error(f"❌ 测试用例 测试用例4 执行失败：{str(e)}", exc_info=True)
            # 截图保存
            self.documents_page.take_screenshot("test_other_documents_file_rename_modal_failure")
            # 重新抛出异常
            raise

    @pytest.mark.sales_plan_documents
    @pytest.mark.p2
    def test_contract_upload_and_delete_v2(self):
        """合同 - 上传和删除验证（独立按钮版本）"""
        return self._execute_with_enhanced_error_handling(
            lambda: self._test_contract_upload_and_delete_v2(),
            "contract_upload_and_delete_v2"
        )

    def _test_contract_upload_and_delete_v2(self):
        global contract_status
        self.logger.info("=" * 60)
        self.logger.info("📝 开始测试：合同 - 上传和删除验证（独立按钮版本）")
        self.logger.info("=" * 60)

        plan_no = self.test_data['plan_no']
        contract_file = self.test_data.get('contract_valid_file_path') or self.test_data.get('valid_file_path', '')
        if not contract_file:
            self.logger.warning("⚠️ 未配置合同上传文件路径，跳过测试")
            pytest.skip("未配置合同上传文件路径")

        self._navigate_to_plan_detail(plan_no)

        assert self.documents_page.click_upload_contract_attach_button(), "点击上传合同及附件按钮失败"
        assert self.documents_page.is_upload_contract_attach_modal_displayed(), "上传合同及附件弹窗未显示"
        assert self.documents_page.upload_contract_file(contract_file), "上传购销合同文件失败"

        self.logger.info("⏳ 等待识别完成...")
        time.sleep(3)

        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        random_num = random.randint(100, 999)
        contract_number = f"HT{timestamp}{random_num}"
        contract_name = f"自动化测试合同_{timestamp}"

        assert self.documents_page.input_contract_number(contract_number), "输入合同编号失败"
        assert self.documents_page.input_contract_name(contract_name), "输入合同名称失败"
        assert self.documents_page.input_contract_sign_time(), "选择合同签署时间失败"

        # 点击确定并等待弹窗关闭
        assert self.documents_page.click_contract_modal_confirm_button(), "点击确定按钮失败"
        time.sleep(2)

        # 等待状态更新为“已上传”
        max_retries = 10
        for i in range(max_retries):
            contract_status = self.documents_page.get_contract_status()
            if contract_status == "已上传":
                self.logger.info("✅ 合同上传成功，状态已更新为【已上传】")
                break
            self.logger.info(f"⏳ 等待状态更新，当前状态：{contract_status}，重试 {i + 1}/{max_retries}")
            time.sleep(2)
        else:
            raise AssertionError(f"合同状态未更新为已上传，当前状态：{contract_status}")

        # 删除合同
        assert self.documents_page.click_delete_contract_button(), "点击删除合同按钮失败"
        assert self.documents_page.is_delete_contract_confirm_modal_displayed(), "删除确认弹窗未显示"
        assert self.documents_page.click_delete_contract_confirm_button(), "点击确认删除按钮失败"

        time.sleep(2)
        assert self.documents_page.is_contract_empty_displayed(), "删除后合同列表仍不为空"
        contract_status_after = self.documents_page.get_contract_status()
        assert contract_status_after == "待上传", f"删除后合同状态未回退，当前：{contract_status_after}"
        self.logger.info("✅ 合同删除成功，状态已回退为【待上传】")

    def _execute_with_enhanced_error_handling(self, test_logic_func, test_name):
        """
        增强的错误处理执行器

        参数:
            test_logic_func: 测试逻辑函数
            test_name: 测试名称

        返回:
            测试逻辑函数的返回值
        """
        try:
            # 执行测试逻辑函数
            return test_logic_func()
        except Exception as e:
            # 如果执行失败，记录错误日志
            self.logger.error(f"❌ 测试 {test_name} 执行失败: {str(e)}")
            try:
                # 尝试截图保存
                self.documents_page.take_screenshot(f"{test_name}_failure")
            except:
                # 如果截图失败，忽略
                pass
            try:
                # 尝试安全切换回原始窗口
                self._safe_switch_to_original_window()
            except:
                # 如果切换失败，忽略
                pass
            # 重新抛出异常
            raise
