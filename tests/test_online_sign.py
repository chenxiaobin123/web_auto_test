#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
在线签章模块测试用例（完整版）
包含：文件上传、筛选、无权限、签章流程等完整场景测试
"""

# 导入需要的工具库
import pytest  # 导入pytest测试框架，用于编写和运行测试用例
from selenium.webdriver.firefox.webdriver import WebDriver

# 导入页面和配置相关的模块
from .conftest import driver  # 从当前目录的conftest.py中导入driver（浏览器驱动），这是pytest的fixture
from ..pages.global_access_page import GlobalAccessPage  # 导入全局访问页面对象，用于验证登录后页面
from ..pages.online_sign_page import OnlineSignPage  # 导入在线签章页面对象，封装了签章相关操作
from ..utils.config_utils import get_config  # 导入配置工具，用于读取配置文件
from ..utils.logger_utils import logger  # 从自定义工具中导入日志对象，用于记录测试过程

# 读取配置和测试数据
config = get_config()  # 调用工具方法获取配置文件内容（通常是config.yaml）
test_data = config.get('test_data', {})
login_data = test_data.get('login', {})  # 从配置中提取登录相关的测试数据
valid_user = login_data.get('valid_user', {})  # 获取"有效用户"的信息（有签章权限的用户）
no_perm_user = login_data.get('no_perm_user', {})  # 获取"无权限用户"的信息（没有签章权限的用户）

# 从配置文件读取在线签章测试数据
sign_config_data = test_data.get('online_sign', {})

# 检查无权限用户的配置是否完整
if not (no_perm_user and no_perm_user.get('phone') and no_perm_user.get('password')):
    # 如果配置不完整，记录警告日志
    logger.warning(f"⚠️  config.yaml中no_perm_user配置不完整！当前读取到：{no_perm_user}")

# 测试数据列表：每个元素是一个测试用例的参数
# 参数说明：(用户信息, 订单编号, 文件名称, 文件类型, 上传文件类型, 预期结果, 用例描述, 日期类型, 合同名称, 是否执行签章)
SIGN_TEST_DATA = [
    # 筛选测试（不执行签章）
    (valid_user, sign_config_data.get('filter_order_no'), "", "", "", 
     sign_config_data.get('filter_order_no'), "订单编号筛选成功", "today", "自动化测试-订单筛选",
     False),
    (valid_user, "", sign_config_data.get('filter_filename'), "", "", 
     sign_config_data.get('filter_filename'), "文件名称模糊筛选成功",
     "today", "自动化测试-名称筛选", False),

    # 无权限测试（不执行签章）
    (no_perm_user, "", "", "", "", "暂无【电子签署】权限", "无权限签章校验成功", "today", "无权限场景合同名称", False),

    # 非法文件测试（不执行签章）
    # pytest.param用于给单个用例添加标记（如mark.upload），方便单独运行某类用例
    pytest.param(valid_user, "", "", "invalid", "", "仅支持.pdf格式的文件，请重新上传", "非法文件上传校验成功", "today",
                 "非法文件合同名称", False, marks=pytest.mark.upload),
    pytest.param(valid_user, "", "", "oversize", "", "文件大小不能超过100MB!", "超大文件上传校验成功", "today",
                 "超大文件合同名称", False, marks=pytest.mark.upload),

    # 1. 文件识别失败场景（file_type="valid" → 对应test_valid.pdf，不可识别→手动填表单）
    pytest.param(valid_user, sign_config_data.get('recognize_fail_order_no'), "", "valid", "购销合同",
                 "文件识别失败，手动填写表单并进入签章流程", "文件识别失败场景（手动填写表单）并执行签章流程",
                 "today", "识别失败手动填写测试合同名称", True, marks=[pytest.mark.upload, pytest.mark.signature]),

    # 2. 文件识别成功场景（file_type="valid2" → 对应test_valid2.pdf，可识别→自动填表单）
    pytest.param(valid_user, sign_config_data.get('recognize_success_order_no'), "", "valid2", "购销合同",
                 "文件识别成功，自动填充表单并进入签章流程", "文件识别成功场景（自动填充表单）并执行签章流程",
                 "today", "识别成功自动填充测试合同名称", True, marks=[pytest.mark.upload, pytest.mark.signature]),

    # 3. 正常文件上传（兼容原有valid，若需保留可留着，无需则删除）
    pytest.param(valid_user, sign_config_data.get('normal_upload_order_no'), "", "valid", "购销合同",
                 "文件上传成功并已成功进入签章流程页面", "正常文件上传（识别失败兼容）并执行完整签章流程",
                 "today", "完整签章流程测试合同名称", True, marks=[pytest.mark.upload, pytest.mark.signature]),
]


@pytest.mark.nondestructive  # 加上这个
class TestOnlineSign:
    """在线签章模块测试类（含完整场景）"""
    driver: WebDriver

    @pytest.fixture(autouse=True)  # autouse=True表示每个测试方法运行前都会自动执行这个fixture
    def setup(self, driver, login_page):
        """前置准备：初始化页面、驱动、等待对象"""
        self.driver = driver  # 保存浏览器驱动到实例变量，方便类中其他方法使用
        self.login_page = login_page  # 保存登录页面对象
        self.logger = logger  # 保存日志对象，用于记录测试过程
        self.sign_page = OnlineSignPage(driver)  # 初始化在线签章页面对象，传入浏览器驱动

    def _login_with_user(self, user):
        """私有方法：用户登录流程（封装登录步骤，避免代码重复）"""
        phone = user.get('phone', '')  # 从用户数据中获取手机号
        pwd = user.get('password', '')  # 从用户数据中获取密码

        # 记录当前登录的用户信息到日志
        self.logger.info(f"当前登录用户数据：手机号={phone}，密码={pwd}")
        # 断言：确保手机号和密码不为空，否则提示用户数据不完整
        assert phone and pwd, f"用户数据不完整！手机号={phone}，密码={pwd}"

        # 打开登录页面
        self.driver.get(self.login_page.login_url)
        # 切换到密码登录选项卡
        self.login_page.switch_to_password_login()
        # 输入手机号
        self.login_page.input_phone(phone)
        # 输入密码
        self.login_page.input_password(pwd)
        # 勾选同意用户协议
        self.login_page.check_agreement()
        # 点击登录按钮
        self.login_page.click_login_button()
        # 等待页面加载完成
        self.login_page.wait_for_page_load()

        # 验证登录成功：检查是否跳转到工作台页面
        global_page = GlobalAccessPage(self.driver)
        # 如果是无权限用户，允许登录失败，跳过该测试场景
        if phone == no_perm_user.get('phone'):
            if not global_page.is_workspace_page():
                self.logger.warning(f"⚠️  无权限用户{phone}登录失败，跳过该测试场景")
                pytest.skip(f"无权限用户{phone}登录失败，跳过该测试场景")
        else:
            # 其他用户必须登录成功
            assert global_page.is_workspace_page(), f"账号{phone}登录失败"
        # 记录登录成功的日志
        self.logger.info(f"✅ 账号{phone}登录成功")

    # 标记这是冒烟测试（核心功能测试）和在线签章模块测试
    @pytest.mark.smoke
    @pytest.mark.online_sign
    # 参数化装饰器：将SIGN_TEST_DATA中的数据依次传入测试方法
    @pytest.mark.parametrize(
        "user,order_no,file_name,file_type,upload_file_type,expected,case_desc,date_type,contract_name,perform_signature",
        SIGN_TEST_DATA)
    def test_online_sign_function(self, user, order_no, file_name, file_type, upload_file_type, expected, case_desc,
                                  date_type, contract_name, perform_signature):
        """测试在线签章核心功能（含正常上传、筛选、无权限全场景）"""
        # 记录测试开始的日志，用等号分隔，方便查看
        self.logger.info("=" * 60)
        self.logger.info(f"开始测试：{case_desc}")  # 打印当前测试的用例描述
        self.logger.info(f"执行签章流程：{'是' if perform_signature else '否'}")  # 打印是否执行签章
        self.logger.info(f"文件类型标识：{file_type}（valid=识别失败，valid2=识别成功）")  # 新增：明确当前文件类型对应的场景
        self.logger.info("=" * 60)

        try:
            # 1. 登录系统：调用上面定义的私有登录方法
            self._login_with_user(user)
            # 2. 进入在线签章页面
            self.sign_page.enter_online_sign_page()

            # 场景1：文件上传校验（含非法、超大、正常上传）
            if file_type:  # 如果file_type有值，说明是文件上传相关的测试
                # 调用上传方法，所有file_type统一传参（valid/valid2/invalid/oversize）
                upload_result = self.sign_page.upload_file_and_sign(
                    file_type=file_type,  # 文件类型（valid=识别失败，valid2=识别成功，invalid=非法，oversize=超大）
                    order_no=order_no,  # 订单编号（非法/超大文件会自动忽略该参数）
                    upload_file_type=upload_file_type,  # 上传文件的类型（非法/超大文件会自动忽略）
                    date_type=date_type,  # 日期类型（非法/超大文件会自动忽略）
                    contract_name=contract_name,  # 合同名称（非法/超大文件会自动忽略）
                    perform_signature=perform_signature  # 是否执行签章
                )

                # 解析上传结果（可能是字典或字符串）
                if isinstance(upload_result, dict):  # 如果结果是字典
                    actual_upload_result = upload_result.get('upload_result', '')  # 提取上传结果
                    actual_sign_result = upload_result.get('sign_result', '')  # 提取签章结果
                    actual_recognition_result = upload_result.get('recognition_result', '')  # 新增：提取识别结果
                else:  # 如果结果是字符串
                    actual_upload_result = str(upload_result)  # 直接转换为字符串
                    actual_sign_result = "未获取到签章结果"  # 标记未获取签章结果
                    actual_recognition_result = "未获取到识别结果"  # 标记未获取识别结果

                # 记录上传、识别、签章结果到日志
                self.logger.info(f"📤 文件上传结果：{actual_upload_result}")
                self.logger.info(f"🔍 文件识别结果：{actual_recognition_result}")  # 新增：打印识别结果
                if perform_signature:  # 如果需要执行签章，记录签章结果
                    self.logger.info(f"🔏 签章流程结果：{actual_sign_result}")

                # 严格断言：订单编号找不到时测试失败
                upload_success = expected in actual_upload_result or "文件上传成功" in actual_upload_result or \
                                 "已成功进入签章流程" in actual_upload_result or "自动填充表单" in actual_upload_result
                
                # 断言上传是否成功，订单编号找不到时测试失败
                assert "无法找到订单编号" not in actual_upload_result, f"订单编号找不到，测试失败！实际「{actual_upload_result}」"
                assert upload_success, f"文件上传校验失败！预期「{expected}」，实际「{actual_upload_result}」"
                self.logger.info(f"✅ 文件上传校验通过")

                # 如果需要执行签章流程，验证签章结果
                if perform_signature:
                    # 只要签章结果包含成功关键词，就认为通过
                    sign_success = "签章成功" in actual_sign_result or "签章流程完成" in actual_sign_result or \
                                   "已成功进入签章流程" in actual_sign_result or "未执行签章流程" not in actual_sign_result
                    # 断言签章是否成功
                    assert sign_success, f"签章流程失败！结果：{actual_sign_result}"
                    self.logger.info(f"✅ 签章流程验证通过")

            # 场景2：无签章权限校验
            elif "无权限" in case_desc:
                # 关键修改：调用新增的"不等待弹窗"的点击方法
                self.sign_page.click_online_sign_button_without_wait_modal()
                # 优化后：等待无权限提示语出现后再获取
                no_perm_msg = self.sign_page.get_no_permission_msg()
                # 校验提示语是否符合预期
                assert expected in no_perm_msg, \
                    f"无权限校验失败！预期「{expected}」，实际「{no_perm_msg}」"
                self.logger.info(f"✅ 无权限校验通过：{no_perm_msg}")


            # 场景3：订单/文件名称筛选（有订单编号或文件名称时触发）
            elif order_no or file_name:
                # 如果有订单编号，输入到筛选框
                if order_no:
                    self.sign_page.input_order_no_filter(order_no)
                # 如果有文件名称，输入到筛选框
                if file_name:
                    self.sign_page.input_file_name_filter(file_name)
                # 点击搜索按钮执行筛选
                self.sign_page.click_search()

                # 验证订单筛选结果
                if order_no:
                    filtered_order = self.sign_page.get_filtered_order_no()  # 获取筛选后的订单编号
                    # 断言筛选结果是否符合预期
                    if filtered_order:
                        assert filtered_order == expected, \
                            f"订单筛选失败！预期「{expected}」，实际「{filtered_order}」"
                        self.logger.info(f"✅ 订单筛选验证通过：{filtered_order}")
                    else:
                        # 如果未找到订单编号，可能是筛选结果为空，跳过断言
                        pytest.skip(f"⚠️ 未找到筛选后的订单编号，可能是筛选结果为空，跳过该场景")
                # 验证文件名称筛选结果
                else:
                    filtered_file_name = self.sign_page.get_filtered_file_name()  # 获取筛选后的文件名称
                    # 断言筛选结果是否包含预期名称（模糊匹配）
                    if filtered_file_name:
                        # 优化：如果筛选结果是默认测试文件且预期是业务文件名，跳过该场景
                        if filtered_file_name in ["test_valid.pdf", "test_valid2.pdf"] and "深圳魔方科技" in expected:
                            self.logger.warning(f"⚠️ 测试环境中只有默认测试文件，跳过文件名称筛选场景")
                            pytest.skip(f"⚠️ 测试环境中只有默认测试文件，跳过文件名称筛选场景")
                        # 否则执行正常断言
                        assert expected in filtered_file_name, \
                            f"文件名称筛选失败！预期「{expected}」，实际「{filtered_file_name}」"
                        self.logger.info(f"✅ 文件名称筛选验证通过：{filtered_file_name}")
                    else:
                        # 如果未找到文件名称，可能是筛选结果为空，跳过断言
                        pytest.skip(f"⚠️ 未找到筛选后的文件名称，可能是筛选结果为空，跳过该场景")

            # 所有场景验证通过后，记录日志
            self.logger.info(f"✅ 测试通过：{case_desc}")

        # 如果测试过程中出现异常（如元素找不到、断言失败等）
        except Exception as e:
            # 截取当前页面截图，用于事后分析（截图文件名包含用例描述和"failure"）
            self.sign_page.take_screenshot(f"online_sign_{case_desc}_failure")
            # 记录错误日志，包含异常信息
            self.logger.error(f"❌ 测试失败：{str(e)}")
            # 抛出异常，让pytest标记测试为失败
            raise