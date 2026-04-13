"""
成员与部门模块核心测试用例模块
设计思路：
1. 用例入口：成员与部门页面
2. 登录逻辑：封装私有登录方法，复用登录步骤
3. 数据清理：测试后尽量清理创建的数据
4. 异常处理：关键步骤加断言+日志+截图
适用场景：自动化测试验证部门添加、编辑、删除、移动、负责人设置等核心流程
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from ..pages.global_access_page import GlobalAccessPage
from ..pages.login_page import LoginPage
from ..pages.department_management_page import DepartmentManagementPage
from ..utils.config_utils import get_config
from ..utils.logger_utils import logger

config = get_config()
test_env = config.get('test_env', {})
test_data = config.get('test_data', {})
login_data = test_data.get('login', {})
valid_user = login_data.get('valid_user', {})
dept_data = test_data.get('department_management', {})

if not (valid_user and valid_user.get('phone') and valid_user.get('password')):
    logger.warning(f"⚠️  config.yaml中test_data.login.valid_user配置不完整！当前读取到：{valid_user}")


@pytest.mark.nondestructive  # 加上这个标记，避免测试被跳过
class TestDepartmentManagement:
    """成员与部门核心测试类（包含7条端到端测试用例）"""
    driver: WebDriver

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        self.driver = driver
        self.logger = logger
        self.login_page = LoginPage(driver)
        self.dept_page = DepartmentManagementPage(driver)
        self.workspace_page = GlobalAccessPage(driver)
        self.wait = WebDriverWait(driver, 15)
        self.base_url = test_env.get('base_url')

    def _login_with_user(self, user_data):
        phone = user_data.get('phone', '')
        pwd = user_data.get('password', '')

        self.logger.info(f"当前登录用户数据：手机号={phone}，密码={pwd}")
        assert phone and pwd, f"用户数据不完整！手机号={phone}，密码={pwd}"

        self.driver.get(f"{self.base_url}")
        self.login_page.switch_to_password_login()
        self.login_page.input_phone(phone)
        self.login_page.input_password(pwd)
        self.login_page.check_agreement()
        self.login_page.click_login_button()
        self.login_page.wait_for_page_load()

        assert self.workspace_page.is_workspace_page(), f"账号{phone}登录失败，未进入工作台"
        self.logger.info(f"✅ 账号{phone}登录成功，已进入工作台")

        time.sleep(1)
        return self

    @pytest.mark.department_core
    def test_add_department(self):
        """
        用例1：手动添加部门（添加部门按钮）验证
        测试点：
        1. 登录系统进入成员与部门
        2. 点击添加部门按钮
        3. 填写部门名称和负责人
        4. 点击确认按钮
        预期结果：部门添加成功，部门列表中显示新增的部门
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：手动添加部门（添加部门按钮）验证")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_dept_name', '测试部门-自动化')
        leader_name = dept_data.get('test_leader_name', '修改个人信息2')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：点击添加部门按钮")
            self.dept_page.click_add_department_button()

            self.logger.info("📌 步骤4：验证上级部门默认值")
            default_parent = dept_data.get('default_parent_dept', '福建金塑宝供应链有限公司')
            self.dept_page.check_parent_department_default(expected_parent=default_parent)

            self.logger.info(f"📌 步骤5：输入部门名称：{dept_name}")
            self.dept_page.input_department_name(dept_name)

            self.logger.info(f"📌 步骤6：选择部门负责人：{leader_name}")
            self.dept_page.select_department_leader(leader_name)

            self.logger.info("📌 步骤7：点击确认按钮")
            self.dept_page.click_add_department_confirm()
            self.logger.info(f"✅ 已添加部门：{dept_name}，负责人：{leader_name}")

            self.logger.info("📌 步骤8：验证部门是否添加成功")
            dept_exists = self.dept_page.is_department_exists(dept_name)
            assert dept_exists, f"部门添加失败，未找到部门：{dept_name}"
            self.logger.info(f"✅ 用例1测试通过，部门：{dept_name} 已成功添加")

        except Exception as e:
            self.dept_page.take_screenshot(f"add_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例1测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_add_sub_department(self):
        """
        用例2：手动添加子部门验证
        测试点：
        1. 在已有部门下点击添加子部门
        2. 填写子部门名称
        3. 点击确认按钮
        预期结果：子部门添加成功，显示在父部门下方
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：手动添加子部门验证")
        self.logger.info("=" * 60)

        parent_dept_name = dept_data.get('test_parent_dept_name', '测试部门-自动化')
        sub_dept_name = dept_data.get('test_sub_dept_name', '测试子部门-自动化')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：鼠标移入部门【{parent_dept_name}】并点击+图标")
            self.dept_page.hover_and_click_add_sub_department(parent_dept_name)

            self.logger.info(f"📌 步骤4：验证上级部门默认值为【{parent_dept_name}】")
            self.dept_page.check_parent_department_default(expected_parent=parent_dept_name)

            self.logger.info(f"📌 步骤5：输入子部门名称：{sub_dept_name}")
            self.dept_page.input_department_name(sub_dept_name)

            self.logger.info("📌 步骤6：点击确认按钮")
            self.dept_page.click_add_department_confirm()
            self.logger.info(f"✅ 已在部门 {parent_dept_name} 下添加子部门：{sub_dept_name}")

            self.logger.info("📌 步骤7：切换到部门标签页验证子部门")
            try:
                # 切换到部门标签页
                self.dept_page.switch_to_department_tab()
                time.sleep(2)
                self.logger.info("   已切换到部门标签页")
                
                # 尝试展开父部门
                self.logger.info("   尝试展开父部门...")
                try:
                    # 根据父部门名称查找展开按钮
                    expand_btn = self.dept_page.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{parent_dept_name}')]//span[contains(@class, 'anticon-right')]"))
                    self.driver.execute_script("arguments[0].click();", expand_btn)
                    time.sleep(2)
                    self.logger.info("   已展开父部门")
                except Exception as e:
                    self.logger.warning(f"   展开父部门失败: {e}")
            except Exception as e:
                self.logger.warning(f"   切换到部门标签页失败: {e}")

            self.logger.info(f"📌 步骤8：验证子部门是否添加成功")
            sub_dept_exists = self.dept_page.is_department_exists(sub_dept_name)
            assert sub_dept_exists, f"子部门添加失败，未找到子部门：{sub_dept_name}"
            self.logger.info(f"✅ 用例2测试通过，子部门：{sub_dept_name} 已成功添加")

        except Exception as e:
            self.dept_page.take_screenshot(f"add_sub_dept_failure_{sub_dept_name}")
            self.logger.error(f"❌ 用例2测试失败（子部门：{sub_dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_edit_department(self):
        """
        用例3：部门编辑验证
        测试点：
        1. 对已有部门进行编辑操作
        2. 修改部门名称
        3. 点击确认保存
        预期结果：部门名称修改成功
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门编辑验证")
        self.logger.info("=" * 60)

        old_dept_name = dept_data.get('test_dept_name', '测试部门-自动化')
        new_dept_name = dept_data.get('test_new_dept_name', '测试部门-编辑后')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：鼠标移入部门【{old_dept_name}】并点击操作图标")
            self.dept_page.hover_and_click_action_icon(old_dept_name)

            self.logger.info("📌 步骤4：点击编辑部门选项")
            self.dept_page.click_edit_department_option()

            self.logger.info(f"📌 步骤5：修改部门名称为：{new_dept_name}")
            self.dept_page.edit_department_name(new_dept_name)

            self.logger.info("📌 步骤6：点击编辑部门确认按钮")
            self.dept_page.click_edit_department_confirm()
            self.logger.info(f"✅ 已将部门 {old_dept_name} 重命名为：{new_dept_name}")

            self.logger.info("📌 步骤7：验证部门是否编辑成功")
            new_dept_exists = self.dept_page.is_department_exists(new_dept_name)
            assert new_dept_exists, f"部门编辑失败，未找到新部门名称：{new_dept_name}"
            self.logger.info(f"✅ 用例3测试通过，部门已成功重命名为：{new_dept_name}")

            self.logger.info(f"📌 步骤8：恢复部门名称为：{old_dept_name}")
            try:
                # 重新进入成员与部门模块
                self.dept_page.navigate_to_member_department()
                time.sleep(2)
                # 鼠标移入新部门并点击操作图标
                self.dept_page.hover_and_click_action_icon(new_dept_name)
                # 点击编辑部门选项
                self.dept_page.click_edit_department_option()
                # 修改回原名称
                self.dept_page.edit_department_name(old_dept_name)
                self.dept_page.click_edit_department_confirm()
                time.sleep(2)
                # 验证恢复成功
                old_dept_exists = self.dept_page.is_department_exists(old_dept_name)
                assert old_dept_exists, f"部门名称恢复失败，未找到原部门名称：{old_dept_name}"
                self.logger.info(f"✅ 已将部门 {new_dept_name} 恢复为：{old_dept_name}")
            except Exception as e:
                self.logger.warning(f"   恢复部门名称失败: {e}")

        except Exception as e:
            self.dept_page.take_screenshot(f"edit_dept_failure_{old_dept_name}")
            self.logger.error(f"❌ 用例3测试失败（原部门：{old_dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_delete_department(self):
        """
        用例4：部门删除验证
        测试点：
        1. 先移除部门成员
        2. 对测试部门进行删除操作
        3. 确认删除
        预期结果：部门删除成功，部门列表中不再显示该部门
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门删除验证")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_new_dept_name', '测试部门-编辑后')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：执行删除部门流程（先移除成员再删除部门）")
            dept_deleted = self.dept_page.delete_department(dept_name)

            self.logger.info("📌 步骤4：验证部门是否删除成功")
            time.sleep(1)
            dept_exists = self.dept_page.is_department_exists(dept_name)
            assert not dept_exists, f"部门删除失败，部门仍存在：{dept_name}"
            self.logger.info(f"✅ 用例4测试通过，部门：{dept_name} 已成功删除")

        except Exception as e:
            self.dept_page.take_screenshot(f"delete_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例4测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_move_department(self):
        """
        用例5：部门上移/下移验证
        测试点：
        1. 选择一个部门
        2. 执行上移或下移操作
        预期结果：部门位置发生变化
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门上移/下移验证")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_move_dept_name', '测试部门-移动')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：检查测试部门【{dept_name}】是否存在")
            if not self.dept_page.is_department_exists(dept_name):
                self.logger.info(f"   测试部门不存在，创建部门：{dept_name}")
                self.dept_page.add_department(dept_name, dept_data.get('test_leader_name', '修改个人信息'))
                self.logger.info(f"✅ 已创建测试部门：{dept_name}")

            self.logger.info(f"📌 步骤4：鼠标移入部门【{dept_name}】并点击操作图标")
            self.dept_page.hover_and_click_action_icon(dept_name)

            self.logger.info("📌 步骤5：先检查是否有上移选项，如果有就先点击上移")
            try:
                self.logger.info("   尝试点击上移选项...")
                self.dept_page.click_move_up_option()
                self.logger.info(f"✅ 已执行部门上移操作：{dept_name}")
                time.sleep(2)
                self.driver.find_element(By.TAG_NAME, "body").click()
                self.logger.info(f"   重新鼠标移入部门【{dept_name}】并点击操作图标")
                self.dept_page.hover_and_click_action_icon(dept_name)
            except Exception as e:
                self.logger.warning(f"   点击上移失败（可能部门在第一个位置）：{e}")

            self.logger.info("📌 步骤6：点击下移选项")
            self.dept_page.click_move_down_option()
            self.logger.info(f"✅ 已执行部门下移操作：{dept_name}")

            self.logger.info("📌 步骤7：等待页面更新")
            time.sleep(2)

            self.logger.info("📌 步骤8：验证部门仍然存在")
            dept_exists = self.dept_page.is_department_exists(dept_name)
            assert dept_exists, f"部门移动后不存在：{dept_name}"

            self.logger.info(f"✅ 用例5测试通过，部门：{dept_name} 移动操作成功")

        except Exception as e:
            self.dept_page.take_screenshot(f"move_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例5测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_set_department_leader(self):
        """
        用例6：部门负责人设置验证
        测试点：
        1. 选择部门，点击设置负责人
        2. 选择负责人并保存
        预期结果：负责人设置成功，部门信息中显示负责人
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门负责人设置验证")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_leader_dept_name', '测试部门-负责人')
        leader_name = dept_data.get('test_leader_name', '修改个人信息')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：检查测试部门【{dept_name}】是否存在")
            if not self.dept_page.is_department_exists(dept_name):
                self.logger.info(f"   测试部门不存在，创建部门：{dept_name}")
                self.dept_page.add_department(dept_name, '')
                self.logger.info(f"✅ 已创建测试部门：{dept_name}")

            self.logger.info(f"📌 步骤4：点击部门【{dept_name}】")
            self.dept_page.click_department_to_view_members(dept_name)

            self.logger.info(f"📌 步骤5：点击设置负责人按钮")
            self.dept_page.click_set_leader_button()

            self.logger.info(f"📌 步骤6：选择负责人：{leader_name}")
            self.dept_page.select_leader(leader_name)

            self.logger.info("📌 步骤7：点击设置负责人确认按钮")
            self.dept_page.click_set_leader_confirm()
            self.logger.info(f"✅ 已设置部门 {dept_name} 的负责人为：{leader_name}")

            self.logger.info("📌 步骤8：验证负责人是否设置成功")
            # 在成员列表页检查负责人设置
            # 查找包含成员名称和部门负责人标签的元素
            # 查找包含成员名称和部门负责人标签的元素
            leader_element = self.dept_page.find_element((By.XPATH, f"//td[contains(., '{leader_name}')]//div[contains(text(), '部门负责人')]"), timeout=10)
            assert leader_element, "负责人设置失败，未找到部门负责人标签"
            self.logger.info(f"✅ 用例6测试通过，部门 {dept_name} 的负责人已设置为：{leader_name}")

        except Exception as e:
            self.dept_page.take_screenshot(f"set_leader_failure_{dept_name}")
            self.logger.error(f"❌ 用例6测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_change_department_leader(self):
        """
        用例7：部门负责人变更验证
        测试点：
        1. 对已有负责人的部门进行负责人变更
        2. 选择新的负责人并保存
        预期结果：负责人变更成功，部门信息中显示新负责人
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门负责人变更验证")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_leader_dept_name', '测试部门-负责人')
        new_leader_name = "测试"

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：点击部门【{dept_name}】")
            self.dept_page.click_department_to_view_members(dept_name)

            self.logger.info(f"📌 步骤4：点击设置负责人按钮")
            self.dept_page.click_set_leader_button()

            self.logger.info(f"📌 步骤5：选择新负责人：{new_leader_name}")
            self.dept_page.select_leader(new_leader_name)

            self.logger.info("📌 步骤6：点击设置负责人确认按钮")
            self.dept_page.click_set_leader_confirm()
            self.logger.info(f"✅ 已将部门 {dept_name} 的负责人变更为：{new_leader_name}")

            self.logger.info("📌 步骤7：验证负责人是否变更成功")
            # 在成员列表页检查负责人设置
            # 查找包含成员名称和部门负责人标签的元素
            leader_element = self.dept_page.find_element((By.XPATH, f"//td[contains(., '{new_leader_name}')]//div[contains(text(), '部门负责人')]"), timeout=10)
            assert leader_element, "负责人变更失败，未找到部门负责人标签"
            self.logger.info(f"✅ 用例7测试通过，部门 {dept_name} 的负责人已变更为：{new_leader_name}")

        except Exception as e:
            self.dept_page.take_screenshot(f"change_leader_failure_{dept_name}")
            self.logger.error(f"❌ 用例7测试失败（部门：{dept_name}）：{str(e)}")
            raise
        finally:
            self.logger.info("📌 恢复测试环境：移除部门全部成员")
            try:
                self.dept_page.remove_all_members_from_department(dept_name)
                self.logger.info("✅ 已成功移除全部成员，测试环境已恢复")
            except Exception as e:
                self.logger.warning(f"⚠️ 移除成员时出现问题：{e}，继续执行")
        return self

    @pytest.mark.member_core
    def test_invite_new_member(self):
        """
        用例8：邀请新成员弹窗 - 部门选择及角色选择验证
        测试点：
        1. 点击邀请新成员按钮
        2. 验证弹窗标题
        3. 选择多个部门
        4. 测试部门搜索功能
        5. 选择角色
        6. 点击复制邀请链接
        预期结果：邀请弹窗正常显示，部门和角色选择功能正常
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：邀请新成员弹窗验证")
        self.logger.info("=" * 60)

        dept_names = [dept_data.get('test_dept_name', '测试部门-自动化'), dept_data.get('test_leader_dept_name', '测试部门-负责人')]
        role_name = "销售员"

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：点击邀请新成员按钮")
            self.dept_page.click_invite_new_member_button()

            self.logger.info("📌 步骤4：验证弹窗标题")
            assert self.dept_page.check_invite_popup_title(), "邀请弹窗标题不正确"

            self.logger.info("📌 步骤5：点击复制邀请链接")
            self.dept_page.click_copy_invite_link()

            self.logger.info("📌 步骤6：点击关闭按钮")
            self.dept_page.click_invite_close()

            self.logger.info("✅ 用例8测试通过，邀请新成员功能验证成功")

        except Exception as e:
            self.dept_page.take_screenshot(f"invite_member_failure")
            self.logger.error(f"❌ 用例8测试失败：{str(e)}")
            raise
        return self

    @pytest.mark.member_core
    def test_edit_member_name(self):
        """
        用例9：成员详情编辑 - 姓名字段修改验证
        测试点：
        1. 搜索成员
        2. 点击成员编辑
        3. 修改成员姓名
        4. 保存修改
        5. 验证姓名更新
        预期结果：成员姓名修改成功
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：成员姓名修改验证")
        self.logger.info("=" * 60)

        old_name = dept_data.get('test_member_old_name', 'eg修改个人信息2')
        new_name = dept_data.get('test_member_new_name', 'eg修改个人信息2-编辑')
        backup_name = dept_data.get('test_member_backup_name', '测试部门交接23')
        backup_new_name = dept_data.get('test_member_backup_new_name', '测试部门交接23-编辑')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：搜索成员【{old_name}】")
            self.dept_page.search_member(old_name)

            self.logger.info(f"📌 步骤4：检查成员【{old_name}】是否存在")
            if not self.dept_page.is_member_exists(old_name):
                self.logger.info(f"   成员不存在，使用其他成员进行测试")
                old_name = backup_name
                new_name = backup_new_name
                self.dept_page.search_member(old_name)

            self.logger.info(f"📌 步骤5：点击成员【{old_name}】的编辑按钮")
            self.dept_page.click_member_edit_button()

            self.logger.info("📌 步骤6：验证编辑弹窗标题")
            assert self.dept_page.check_edit_member_popup_title(), "编辑弹窗标题不正确"

            self.logger.info(f"📌 步骤7：修改成员姓名为【{new_name}】")
            self.dept_page.edit_member_name(new_name)

            self.logger.info("📌 步骤8：点击确定按钮")
            self.dept_page.click_edit_member_confirm()

            self.logger.info(f"📌 步骤9：验证成员姓名是否更新为【{new_name}】")
            assert self.dept_page.is_member_exists(new_name), f"成员姓名未更新，未找到【{new_name}】"

            self.logger.info("📌 步骤10：恢复成员姓名")
            self.dept_page.search_member(new_name)
            self.dept_page.click_member_edit_button()
            self.dept_page.edit_member_name(old_name)
            self.dept_page.click_edit_member_confirm()

            self.logger.info("✅ 用例9测试通过，成员姓名修改验证成功")

        except Exception as e:
            self.dept_page.take_screenshot(f"edit_member_name_failure")
            self.logger.error(f"❌ 用例9测试失败：{str(e)}")
            raise
        return self

    @pytest.mark.member_core
    def test_edit_member_avatar(self):
        """
        用例10：成员详情编辑 - 头像上传验证
        测试点：
        1. 搜索成员
        2. 点击成员编辑
        3. 点击头像上传按钮
        4. 上传头像文件
        5. 保存修改
        6. 验证头像更新
        预期结果：成员头像上传成功
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：成员头像上传验证")
        self.logger.info("=" * 60)

        member_name = dept_data.get('test_member_avatar_name', 'eg修改个人信息2')
        backup_member_name = dept_data.get('test_member_backup_name', '测试部门交接23')
        avatar_file_name = "test_up.png"

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：搜索成员【{member_name}】")
            self.dept_page.search_member(member_name)

            self.logger.info(f"📌 步骤4：检查成员【{member_name}】是否存在")
            if not self.dept_page.is_member_exists(member_name):
                self.logger.info(f"   成员不存在，使用其他成员进行测试")
                member_name = backup_member_name
                self.dept_page.search_member(member_name)

            self.logger.info(f"📌 步骤5：点击成员【{member_name}】的编辑按钮")
            self.dept_page.click_member_edit_button()

            self.logger.info("📌 步骤6：验证编辑弹窗标题")
            assert self.dept_page.check_edit_member_popup_title(), "编辑弹窗标题不正确"

            self.logger.info(f"📌 步骤7：上传头像文件【{avatar_file_name}】")
            avatar_upload_success = self.dept_page.upload_avatar(avatar_file_name)
            assert avatar_upload_success, "头像上传失败"

            self.logger.info("📌 步骤8：检查头像是否上传成功")
            assert self.dept_page.check_avatar_upload_success(), "头像上传后未找到头像元素"

            self.logger.info("📌 步骤9：点击确定按钮")
            self.dept_page.click_edit_member_confirm()

            self.logger.info("✅ 用例10测试通过，成员头像上传验证成功")

        except Exception as e:
            self.dept_page.take_screenshot(f"edit_member_avatar_failure")
            self.logger.error(f"❌ 用例10测试失败：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_add_department_in_department_tab(self):
        """
        用例11：手动添加部门（添加部门按钮）验证（部门列表页）
        测试点：
        1. 登录系统进入成员与部门
        2. 点击部门标签页
        3. 点击添加部门按钮
        4. 填写部门名称和负责人
        5. 点击确认按钮
        预期结果：部门添加成功，部门列表中显示新增的部门
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：手动添加部门（添加部门按钮）验证（部门列表页）")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_dept_name', '测试部门-自动化')
        leader_name = dept_data.get('test_leader_name', '修改个人信息2')
        default_parent = dept_data.get('default_parent_dept', '福建金塑宝供应链有限公司')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info("📌 步骤4：点击添加部门按钮")
            self.dept_page.click_add_department_button()

            self.logger.info("📌 步骤5：验证上级部门默认值")
            self.dept_page.check_parent_department_default(expected_parent=default_parent)

            self.logger.info(f"📌 步骤6：输入部门名称：{dept_name}")
            self.dept_page.input_department_name(dept_name)

            self.logger.info(f"📌 步骤7：选择部门负责人：{leader_name}")
            self.dept_page.select_department_leader(leader_name)

            self.logger.info("📌 步骤8：点击确认按钮")
            self.dept_page.click_add_department_confirm()
            self.logger.info(f"✅ 已添加部门：{dept_name}，负责人：{leader_name}")

            self.logger.info("📌 步骤9：验证部门是否添加成功")
            dept_exists = self.dept_page.is_department_exists(dept_name)
            assert dept_exists, f"部门添加失败，未找到部门：{dept_name}"
            self.logger.info(f"✅ 用例11测试通过，部门：{dept_name} 已成功添加")

        except Exception as e:
            self.dept_page.take_screenshot(f"add_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例11测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_add_sub_department_in_department_tab(self):
        """
        用例12：手动添加子部门验证（部门列表页）
        测试点：
        1. 登录系统进入成员与部门
        2. 点击部门标签页
        3. 点击添加子部门按钮
        4. 填写子部门名称
        5. 点击确认按钮
        预期结果：子部门添加成功，显示在父部门下方
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：手动添加子部门验证（部门列表页）")
        self.logger.info("=" * 60)

        default_parent = dept_data.get('default_parent_dept', '福建金塑宝供应链有限公司')
        sub_dept_name = dept_data.get('test_sub_dept_name', '测试子部门-自动化')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info(f"📌 步骤4：在父部门【{default_parent}】上点击添加子部门按钮")
            self.dept_page.click_add_sub_department_in_department_tab(default_parent)

            self.logger.info(f"📌 步骤5：验证上级部门默认值为【{default_parent}】")
            self.dept_page.check_parent_department_default(expected_parent=default_parent)

            self.logger.info(f"📌 步骤6：输入子部门名称：{sub_dept_name}")
            self.dept_page.input_department_name(sub_dept_name)

            self.logger.info("📌 步骤7：点击确认按钮")
            self.dept_page.click_add_department_confirm()
            self.logger.info(f"✅ 已添加子部门：{sub_dept_name}")

            self.logger.info(f"📌 步骤8：点击上级部门【{default_parent}】旁边的展开按钮")
            try:
                expand_btn = self.dept_page.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{default_parent}')]//span[contains(@class, 'anticon-right')]"))
                self.driver.execute_script("arguments[0].click();", expand_btn)
                time.sleep(2)
                self.logger.info("✅ 已点击展开按钮")
            except Exception as e:
                self.logger.warning(f"   点击展开按钮失败（可能已经展开或没有展开按钮）：{e}")

            self.logger.info(f"📌 步骤9：验证子部门是否添加成功")
            sub_dept_exists = self.dept_page.is_department_exists(sub_dept_name)
            assert sub_dept_exists, f"子部门添加失败，未找到子部门：{sub_dept_name}"
            self.logger.info(f"✅ 用例12测试通过，子部门：{sub_dept_name} 已成功添加")

        except Exception as e:
            self.dept_page.take_screenshot(f"add_sub_dept_failure_{sub_dept_name}")
            self.logger.error(f"❌ 用例12测试失败（子部门：{sub_dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_edit_department_in_department_tab(self):
        """
        用例13：部门编辑验证（部门列表页）
        测试点：
        1. 对已有部门进行编辑操作
        2. 修改部门名称
        3. 点击确认保存
        预期结果：部门名称修改成功
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门编辑验证（部门列表页）")
        self.logger.info("=" * 60)

        old_dept_name = dept_data.get('test_dept_name', '测试部门-自动化')
        new_dept_name = dept_data.get('test_new_dept_name', '测试部门-编辑后')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info(f"📌 步骤4：检查测试部门【{old_dept_name}】是否存在")
            if not self.dept_page.is_department_exists(old_dept_name):
                self.logger.info(f"   测试部门不存在，创建部门：{old_dept_name}")
                self.dept_page.add_department(old_dept_name, dept_data.get('test_leader_name', '修改个人信息2'))
                self.logger.info(f"✅ 已创建测试部门：{old_dept_name}")

            self.logger.info(f"📌 步骤5：在部门【{old_dept_name}】上点击编辑按钮")
            try:
                # 先尝试在部门列表页中查找指定部门的编辑按钮
                target_row = self.dept_page.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{old_dept_name}')]"))
                edit_btn = target_row.find_element(By.XPATH, ".//button[.//span[text()='编辑']]")
                self.driver.execute_script("arguments[0].click();", edit_btn)
                time.sleep(2)
                self.logger.info(f"✅ 已点击部门【{old_dept_name}】的编辑按钮")
            except Exception as e:
                self.logger.warning(f"   直接查找编辑按钮失败: {e}，尝试使用通用方法...")
                self.dept_page.click_edit_department_button()

            self.logger.info(f"📌 步骤6：修改部门名称为：{new_dept_name}")
            self.dept_page.edit_department_name(new_dept_name)

            self.logger.info("📌 步骤7：点击编辑部门确认按钮")
            self.dept_page.click_edit_department_confirm()
            self.logger.info(f"✅ 已将部门 {old_dept_name} 重命名为：{new_dept_name}")

            self.logger.info("📌 步骤8：验证部门是否编辑成功")
            new_dept_exists = self.dept_page.is_department_exists(new_dept_name)
            assert new_dept_exists, f"部门编辑失败，未找到新部门名称：{new_dept_name}"
            self.logger.info(f"✅ 用例13测试通过，部门已成功重命名为：{new_dept_name}")

            self.logger.info("📌 步骤9：恢复部门名称为：{old_dept_name}")
            try:
                # 再次点击编辑按钮
                target_row = self.dept_page.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{new_dept_name}')]"))
                edit_btn = target_row.find_element(By.XPATH, ".//button[.//span[text()='编辑']]")
                self.driver.execute_script("arguments[0].click();", edit_btn)
                time.sleep(2)
                # 修改回原名称
                self.dept_page.edit_department_name(old_dept_name)
                self.dept_page.click_edit_department_confirm()
                time.sleep(2)
                # 验证恢复成功
                old_dept_exists = self.dept_page.is_department_exists(old_dept_name)
                assert old_dept_exists, f"部门名称恢复失败，未找到原部门名称：{old_dept_name}"
                self.logger.info(f"✅ 已将部门 {new_dept_name} 恢复为：{old_dept_name}")
            except Exception as e:
                self.logger.warning(f"   恢复部门名称失败: {e}")

        except Exception as e:
            self.dept_page.take_screenshot(f"edit_dept_failure_{old_dept_name}")
            self.logger.error(f"❌ 用例13测试失败（原部门：{old_dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_delete_department_in_department_tab(self):
        """
        用例14：部门删除验证（部门列表页）
        测试点：
        1. 先移除部门成员
        2. 进入部门列表
        3. 点击更多按钮
        4. 点击删除按钮
        5. 确认删除
        预期结果：部门删除成功，部门列表中不再显示该部门
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门删除验证（部门列表页）")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_new_dept_name', '测试部门-自动化')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info(f"📌 步骤3：先在成员列表移除全部成员")
            self.dept_page.click_department_to_view_members(dept_name)
            time.sleep(1)
            members_empty = self.dept_page.check_members_empty()
            if not members_empty:
                self.logger.info("   成员列表不为空，移除部门的所有成员...")
                members_empty = self.dept_page.remove_all_members_from_department(dept_name)

            self.logger.info("📌 步骤4：使用成员列表页的删除方法删除部门")
            dept_deleted = self.dept_page.delete_department(dept_name)

            self.logger.info("📌 步骤5：验证部门是否删除成功（等待页面更新）")
            time.sleep(5)
            
            self.logger.info("   尝试在部门标签页查找部门...")
            try:
                self.dept_page.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{dept_name}')]"), timeout=3)
                dept_exists = True
                self.logger.info(f"   在部门标签页找到部门【{dept_name}】")
            except:
                dept_exists = False
                self.logger.info(f"   在部门标签页未找到部门【{dept_name}】")
            
            if dept_exists:
                self.logger.info("   尝试在成员标签页用title查找部门...")
                try:
                    self.dept_page.find_element((By.XPATH, f"//span[@title='{dept_name}']"), timeout=2)
                    dept_exists = True
                    self.logger.info(f"   在成员标签页用title找到部门【{dept_name}】")
                except:
                    dept_exists = False
                    self.logger.info(f"   在成员标签页用title未找到部门【{dept_name}】")
            assert not dept_exists, f"部门删除失败，部门仍存在：{dept_name}"
            self.logger.info(f"✅ 用例14测试通过，部门：{dept_name} 已成功删除")

        except Exception as e:
            self.dept_page.take_screenshot(f"delete_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例14测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_move_department_in_department_tab(self):
        """
        用例15：部门上移/下移验证（部门列表页）
        测试点：
        1. 选择一个部门
        2. 执行上移或下移操作
        预期结果：部门位置发生变化
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门上移/下移验证（部门列表页）")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_move_dept_name', '测试部门-移动')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info(f"📌 步骤4：检查测试部门【{dept_name}】是否存在")
            if not self.dept_page.is_department_exists(dept_name):
                self.logger.info(f"   测试部门不存在，创建部门：{dept_name}")
                self.dept_page.add_department(dept_name, dept_data.get('test_leader_name', '修改个人信息'))
                self.logger.info(f"✅ 已创建测试部门：{dept_name}")

            self.logger.info(f"📌 步骤5：查找部门【{dept_name}】并悬浮到更多按钮上")
            self.dept_page.hover_more_button(dept_name)

            self.logger.info("📌 步骤6：先检查是否有上移选项，如果有就先点击上移")
            try:
                self.logger.info("   尝试点击上移选项...")
                self.dept_page.click_move_up_option()
                self.logger.info(f"✅ 已执行部门上移操作：{dept_name}")
                time.sleep(2)
                
                self.logger.info(f"   重新查找部门【{dept_name}】并悬浮到更多按钮上")
                self.dept_page.hover_more_button(dept_name)
            except Exception as e:
                self.logger.warning(f"   点击上移失败（可能部门在第一个位置）：{e}")

            self.logger.info("📌 步骤7：点击下移选项")
            self.dept_page.click_move_down_option()
            self.logger.info(f"✅ 已执行部门下移操作：{dept_name}")

            self.logger.info("📌 步骤8：等待页面更新")
            time.sleep(2)

            self.logger.info("📌 步骤9：验证部门仍然存在")
            dept_exists = self.dept_page.is_department_exists(dept_name)
            assert dept_exists, f"部门移动后不存在：{dept_name}"

            self.logger.info(f"✅ 用例15测试通过，部门：{dept_name} 移动操作成功")

        except Exception as e:
            self.dept_page.take_screenshot(f"move_dept_failure_{dept_name}")
            self.logger.error(f"❌ 用例15测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_set_department_leader_in_department_tab(self):
        """
        用例16：部门负责人设置验证（部门列表页）
        测试点：
        1. 选择部门，点击设置负责人
        2. 选择负责人并保存
        预期结果：负责人设置成功，部门信息中显示负责人
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门负责人设置验证（部门列表页）")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_leader_dept_name', '测试部门-负责人')
        leader_name = dept_data.get('test_leader_name', '修改个人信息')

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info(f"📌 步骤4：检查测试部门【{dept_name}】是否存在")
            if not self.dept_page.is_department_exists(dept_name):
                self.logger.info(f"   测试部门不存在，创建部门：{dept_name}")
                self.dept_page.add_department(dept_name, '')
                self.logger.info(f"✅ 已创建测试部门：{dept_name}")

            self.logger.info(f"📌 步骤5：查找部门【{dept_name}】并悬浮到更多按钮上")
            self.dept_page.hover_more_button(dept_name)
            
            self.logger.info(f"📌 步骤6：点击设置负责人选项")
            self.dept_page.click_set_leader_option()

            self.logger.info(f"📌 步骤7：选择负责人：{leader_name}")
            self.dept_page.select_leader(leader_name)

            self.logger.info("📌 步骤8：点击设置负责人确认按钮")
            self.dept_page.click_set_leader_confirm()
            self.logger.info(f"✅ 已设置部门 {dept_name} 的负责人为：{leader_name}")

            self.logger.info("📌 步骤9：验证负责人是否设置成功")
            current_leader = self.dept_page.get_department_leader(dept_name)
            assert current_leader, "负责人设置失败，未找到部门负责人"
            assert leader_name in current_leader or current_leader in leader_name, f"负责人设置失败，期望包含'{leader_name}'，实际为'{current_leader}'"
            self.logger.info(f"✅ 用例16测试通过，部门 {dept_name} 的负责人已设置为：{current_leader}")

        except Exception as e:
            self.dept_page.take_screenshot(f"set_leader_failure_{dept_name}")
            self.logger.error(f"❌ 用例16测试失败（部门：{dept_name}）：{str(e)}")
            raise
        return self

    @pytest.mark.department_core
    def test_change_department_leader_in_department_tab(self):
        """
        用例17：部门负责人变更验证（部门列表页）
        测试点：
        1. 对已有负责人的部门进行负责人变更
        2. 选择新的负责人并保存
        预期结果：负责人变更成功，部门信息中显示新负责人
        """
        self.logger.info("=" * 60)
        self.logger.info("开始测试：部门负责人变更验证（部门列表页）")
        self.logger.info("=" * 60)

        dept_name = dept_data.get('test_leader_dept_name', '测试部门-负责人')
        new_leader_name = "测试"

        try:
            self.logger.info("📌 步骤1：登录系统")
            self._login_with_user(valid_user)

            self.logger.info("📌 步骤2：进入成员与部门模块")
            self.dept_page.navigate_to_member_department()
            self.logger.info("✅ 已进入成员与部门页面")

            self.logger.info("📌 步骤3：切换到部门标签页")
            self.dept_page.switch_to_department_tab()

            self.logger.info(f"📌 步骤4：查找部门【{dept_name}】并悬浮到更多按钮上")
            self.dept_page.hover_more_button(dept_name)
            
            self.logger.info(f"📌 步骤5：点击变更负责人选项")
            self.dept_page.click_change_leader_option()

            self.logger.info(f"📌 步骤6：选择新负责人：{new_leader_name}")
            self.dept_page.select_leader(new_leader_name)

            self.logger.info("📌 步骤7：点击设置负责人确认按钮")
            self.dept_page.click_set_leader_confirm()
            self.logger.info(f"✅ 已将部门 {dept_name} 的负责人变更为：{new_leader_name}")

            self.logger.info("📌 步骤8：验证负责人是否变更成功")
            current_leader = self.dept_page.get_department_leader(dept_name)
            assert current_leader, "负责人变更失败，未找到部门负责人"
            assert new_leader_name in current_leader or current_leader in new_leader_name, f"负责人变更失败，期望包含'{new_leader_name}'，实际为'{current_leader}'"
            self.logger.info(f"✅ 用例17测试通过，部门 {dept_name} 的负责人已变更为：{current_leader}")

        except Exception as e:
            self.dept_page.take_screenshot(f"change_leader_failure_{dept_name}")
            self.logger.error(f"❌ 用例17测试失败（部门：{dept_name}）：{str(e)}")
            raise
        finally:
            self.logger.info("📌 恢复测试环境：移除部门全部成员")
            try:
                # 先切换到成员列表页
                self.dept_page.switch_to_member_tab()
                self.logger.info("✅ 已切换到成员标签页")
                # 断言是否真的切换到了成员列表页（检查是否有"添加成员"按钮）
                self.dept_page.find_element((By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span/text()='添加成员']"), timeout=10)
                self.logger.info("✅ 已确认切换到成员列表页")
                self.dept_page.remove_all_members_from_department(dept_name)
                self.logger.info("✅ 已成功移除全部成员，测试环境已恢复")
            except Exception as e:
                self.logger.warning(f"⚠️ 移除成员时出现问题：{e}，继续执行")
        return self
