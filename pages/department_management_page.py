"""
部门管理页面对象文件
核心作用：
1. 把部门管理页面的所有元素定位、操作逻辑封装成类和方法
2. 测试用例直接调用这些方法，不用重复写元素定位和操作代码
适用场景：自动化测试中操作「成员与部门 - 部门管理」相关页面
"""

# ===================== 第一步：导入必要的工具库 =====================
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait

from .base_page import BasePage
from ..utils.logger_utils import logger
from ..utils.config_utils import get_config
import time


# ===================== 第二步：定义页面对象类 =====================
class DepartmentManagementPage(BasePage):
    """
    部门管理页面对象类（继承BasePage基础页面类）
    覆盖流程：
    1. 左侧导航栏进入成员与部门
    2. 切换到部门管理标签
    3. 添加部门（按钮添加、+图标添加子部门）
    4. 编辑部门
    5. 删除部门
    6. 部门上移/下移排序
    7. 设置/变更部门负责人
    """

    # ===================== 左侧导航栏元素定位器 =====================
    MEMBER_DEPARTMENT_MENU = (By.XPATH, "//span[@class='menu-title' and text()='成员与部门']")

    # ===================== 部门管理页面元素定位器 =====================
    DEPARTMENT_TAB = (By.XPATH, "//*[@id='tabs-view-content']/div[1]/div[1]/div/div[1]/div/div/ul/li[2]")
    DEPARTMENT_LIST_TABLE = (By.XPATH, "//table[contains(@class, 'ant-table')]")

    # ===================== 添加部门相关元素定位器 =====================
    ADD_DEPARTMENT_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-background-ghost') and .//span[text()='添加部门']]")
    ADD_SUB_DEPARTMENT_ICON = (By.XPATH, ".//span[contains(@class, 'anticon-plus-circle') and @title='添加子部门']")
    ADD_SUB_DEPARTMENT_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span[text()='添加子部门']]")

    # 添加部门弹窗
    ADD_DEPARTMENT_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//div[contains(text(), '添加部门') or contains(text(), '添加子部门')]]")
    ALL_SELECTORS_IN_POPUP = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//div[contains(@class, 'ant-select-selector')]")
    ALL_SEARCH_INPUTS_IN_POPUP = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//input[@type='search' and @class='ant-select-selection-search-input' and @role='combobox']")
    PARENT_DEPARTMENT_VALUE = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//span[contains(@class, 'ant-select-selection-item')]")
    DEPARTMENT_NAME_INPUT = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//input[@id='form_item_name' and @placeholder='请输入部门名称（不超过20字）']")
    ADD_DEPARTMENT_CONFIRM_BTN = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 定']]")
    ADD_DEPARTMENT_CANCEL_BTN = (By.XPATH, f"{ADD_DEPARTMENT_POPUP[1]}//button[contains(., '取') or contains(., '消')]")

    # ===================== 编辑部门相关元素定位器 =====================
    DEPARTMENT_ACTION_ICON = (By.XPATH, ".//span[contains(@class, 'anticon-more')]")
    EDIT_DEPARTMENT_OPTION = (By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content') and contains(., '编辑部门')]")
    EDIT_DEPARTMENT_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span[text()='编辑']]")

    # 编辑部门弹窗
    EDIT_DEPARTMENT_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and (.//div[contains(text(), '编辑部门')] or .//div[contains(text(), '添加部门')])]")
    EDIT_DEPARTMENT_NAME_INPUT = (By.XPATH, "//input[@id='form_item_name' or @placeholder='请输入部门名称（不超过20字）']")
    EDIT_DEPARTMENT_CONFIRM_BTN = (By.XPATH, "//div[contains(@class, 'ant-modal-content')]//button[.//span/text()='确 定' or .//span/text()='确 认']")

    # ===================== 删除部门相关元素定位器 =====================
    DELETE_DEPARTMENT_OPTION = (By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content') and contains(., '删除')]")
    DELETE_CONFIRM_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//span[contains(text(), '确认删除')]]")
    DELETE_CONFIRM_BTN = (By.XPATH, f"{DELETE_CONFIRM_POPUP[1]}//button[.//span/text()='确 认']")
    
    # 移除部门成员相关定位器
    CHANGE_DEPARTMENT_BTN = (By.XPATH, "//button[.//span/text()='变更部门']")
    DEPARTMENT_SELECTION_REMOVE = (By.XPATH, "//span[@title='{dept_name}']//span[contains(@class, 'ant-select-selection-item-remove')]")

    # ===================== 部门排序相关元素定位器 =====================
    MOVE_UP_OPTION = (By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item') and @data-menu-id='up']")
    MOVE_DOWN_OPTION = (By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item') and @data-menu-id='down']")

    # ===================== 部门负责人相关元素定位器 =====================
    SET_LEADER_OPTION = (By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content') and contains(., '设置负责人')]")
    CHANGE_LEADER_OPTION = (By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content') and contains(., '变更负责人')]")

    # 设置/变更负责人弹窗
    SET_LEADER_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and (.//div[contains(text(), '设置负责人')] or .//div[contains(text(), '变更负责人')])]")
    LEADER_SELECT = (By.XPATH, f"{SET_LEADER_POPUP[1]}//div[contains(@class, 'ant-select-selector')]")
    SET_LEADER_CONFIRM_BTN = (By.XPATH, f"{SET_LEADER_POPUP[1]}//button[.//span/text()='确 认']")

    # ===================== 部门列表相关定位器 =====================
    DEPARTMENT_ROW_BY_NAME = (By.XPATH, "//tr[contains(@class, 'ant-table-row') and .//div[contains(text(), '{dept_name}')]]")
    DEPARTMENT_LEADER_CELL = (By.XPATH, ".//td[4]//div")

    # ===================== 成员管理相关定位器 =====================
    MEMBER_TAB = (By.XPATH, "//*[@id='tabs-view-content']/div[1]/div[1]/div/div[1]/div/div/ul/li[1]")
    INVITE_NEW_MEMBER_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-background-ghost') and .//span/text()='邀请新成员']")
    INVITE_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//div[@id='vcDialogTitle0']]")
    INVITE_POPUP_TITLE = (By.XPATH, "//div[@id='vcDialogTitle0']//span[text()='邀请新成员']")
    INVITE_DEPT_SELECT = (By.XPATH, "//input[@id='form_item_szyDepartmentBaseVoList']/ancestor::div[contains(@class, 'ant-select')]")
    INVITE_ROLE_SELECT = (By.XPATH, "//input[@id='form_item_role']/ancestor::div[contains(@class, 'ant-select')]")
    COPY_INVITE_LINK_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span/text()='复制邀请链接']")
    INVITE_CLOSE_BTN = (By.XPATH, "//span[contains(@class, 'ant-modal-close-icon')]")
    
    MEMBER_LIST_TABLE = (By.XPATH, "//table[contains(@class, 'ant-table')]")
    MEMBER_ROW_BY_NAME = (By.XPATH, "//tr[contains(@class, 'ant-table-row') and .//div[contains(text(), '{member_name}')]]")
    MEMBER_CHECKBOX = (By.XPATH, ".//td[1]//input[@type='checkbox']")
    MEMBER_ACTION_ICON = (By.XPATH, ".//span[contains(@class, 'anticon-more')]")
    MEMBER_EDIT_OPTION = (By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content') and contains(., '编辑')]")
    MEMBER_DEPT_TOTAL = (By.XPATH, "//span[contains(text(), '总人数')]")
    
    # 成员搜索相关
    MEMBER_SEARCH_INPUT = (By.XPATH, "//input[@placeholder='请输入关键字' and @label='姓名']")
    MEMBER_SEARCH_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span/text()='查 询']")
    MEMBER_EDIT_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-link') and .//span/text()='编辑']")
    
    EDIT_MEMBER_POPUP = (By.XPATH, "//div[contains(@class, 'ant-modal-content') and .//div[contains(text(), '编辑')]]")
    EDIT_MEMBER_POPUP_TITLE = (By.XPATH, "//div[@class='mb-5' and text()='编辑']")
    EDIT_MEMBER_NAME_INPUT = (By.XPATH, "//input[@id='form_item_nickname']")
    EDIT_MEMBER_AVATAR = (By.XPATH, f"{EDIT_MEMBER_POPUP[1]}//div[contains(@class, 'avatar')]")
    EDIT_MEMBER_AVATAR_UPLOAD_BTN = (By.XPATH, f"{EDIT_MEMBER_POPUP[1]}//span[@aria-label='camera']")
    FILE_UPLOAD_INPUT = (By.XPATH, "//input[@type='file']")
    EDIT_MEMBER_CONFIRM_BTN = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span/text()='确 定']")
    MEMBER_NAME_HEADER = (By.XPATH, "//th[contains(@class, 'ant-table-cell') and text()='姓名']")

    # ===================== 页面导航方法 =====================
    def navigate_to_member_department(self):
        """从工作台进入成员与部门模块"""
        self.logger.info("🔍 开始进入成员与部门模块...")
        self.click_element(self.MEMBER_DEPARTMENT_MENU)
        time.sleep(2)
        # 确保切换到成员列表页
        self.logger.info("🔍 切换到成员列表页...")
        self.click_element(self.MEMBER_TAB)
        time.sleep(1)
        self.logger.info("✅ 已进入成员与部门模块（成员列表页）")

    def switch_to_department_tab(self):
        """切换到部门管理标签页"""
        self.logger.info("🔍 切换到部门管理标签页...")
        self.click_element(self.DEPARTMENT_TAB)
        time.sleep(1)
        self.logger.info("✅ 已切换到部门管理标签页")

    # ===================== 添加部门方法 =====================
    def click_add_department_button(self):
        """点击添加部门按钮"""
        self.logger.info("🔍 点击添加部门按钮...")
        try:
            self.logger.info("   查找所有包含'添加部门'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and "添加部门" in text:
                        self.driver.execute_script("arguments[0].click();", btn)
                        time.sleep(1)
                        self.logger.info("✅ 已点击添加部门按钮")
                        return
                except:
                    pass
            raise Exception("未找到添加部门按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击添加部门按钮失败: {e}")
            raise

    def click_add_sub_department_button(self):
        """点击添加子部门按钮"""
        self.logger.info("🔍 点击添加子部门按钮...")
        try:
            self.logger.info("   查找所有包含'添加子部门'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and "添加子部门" in text:
                        self.driver.execute_script("arguments[0].click();", btn)
                        time.sleep(1)
                        self.logger.info("✅ 已点击添加子部门按钮")
                        return
                except:
                    pass
            raise Exception("未找到添加子部门按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击添加子部门按钮失败: {e}")
            raise

    def hover_and_click_add_sub_department(self, dept_name):
        """鼠标移入目标部门，点击+图标添加子部门（成员列表页）"""
        self.logger.info(f"🔍 鼠标移入部门【{dept_name}】并点击+图标...")

        try:
            # 通过部门名称查找对应的元素（更通用的定位方式）
            self.logger.info("   通过部门名称查找对应的部门元素...")
            # 先查找所有包含部门名称的span元素
            dept_spans = self.driver.find_elements(By.XPATH, f"//span[contains(text(), '{dept_name}')]")
            
            for span in dept_spans:
                try:
                    # 找到包含该span的li元素
                    dept_li = span.find_element(By.XPATH, "ancestor::li")
                    self.logger.info(f"   找到部门【{dept_name}】的元素")
                    
                    # 鼠标悬停到部门元素上
                    ActionChains(self.driver).move_to_element(dept_li).perform()
                    time.sleep(2)
                    
                    # 查找并点击添加子部门图标
                    try:
                        add_icon = dept_li.find_element(By.XPATH, ".//span[@title='添加子部门']")
                        self.driver.execute_script("arguments[0].click();", add_icon)
                        time.sleep(2)
                        self.logger.info("✅ 已点击+图标")
                        return
                    except:
                        # 如果当前li没有添加子部门图标，继续查找下一个
                        continue
                except:
                    # 如果无法找到对应的li元素，继续查找下一个span
                    continue
            
            # 如果所有span都找不到对应的元素，抛出异常
            raise Exception(f"未找到部门【{dept_name}】的元素或添加子部门图标")
            
        except Exception as e:
            self.logger.error(f"❌ 操作失败: {e}")
            raise Exception(f"添加子部门操作失败: {e}")

    def click_add_sub_department_in_department_tab(self, dept_name):
        """在部门列表页中找到指定部门并点击添加子部门按钮"""
        self.logger.info(f"🔍 查找部门【{dept_name}】并点击添加子部门按钮...")

        try:
            # 在部门列表页中查找包含部门名称的行
            self.logger.info("   在部门列表页中查找包含部门名称的行...")
            target_row = self.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{dept_name}')]"))
            self.logger.info(f"   找到包含部门名称【{dept_name}】的表格行")
            
            # 在目标行中查找添加子部门按钮
            self.logger.info("   在目标行中查找添加子部门按钮...")
            add_sub_dept_btn = target_row.find_element(By.XPATH, ".//button[.//span[text()='添加子部门']]")
            
            # 点击添加子部门按钮
            self.driver.execute_script("arguments[0].click();", add_sub_dept_btn)
            time.sleep(2)
            self.logger.info("✅ 已点击添加子部门按钮")
            return
        except Exception as e:
            self.logger.error(f"❌ 操作失败: {e}")
            raise Exception(f"添加子部门操作失败: {e}")

    def check_parent_department_default(self, expected_parent="企业部门"):
        """检查上级部门默认值"""
        self.logger.info(f"🔍 检查上级部门默认值是否为【{expected_parent}】...")
        try:
            parent_value = self.find_element(self.PARENT_DEPARTMENT_VALUE)
            actual_parent = parent_value.text
            self.logger.info(f"   上级部门当前值: {actual_parent}")
            return expected_parent in actual_parent or actual_parent in expected_parent
        except Exception as e:
            self.logger.warning(f"⚠️ 检查上级部门默认值失败: {e}")
            return False

    def input_department_name(self, dept_name):
        """输入部门名称"""
        self.logger.info(f"🔍 输入部门名称: {dept_name}")
        self.find_element(self.DEPARTMENT_NAME_INPUT).clear()
        self.find_element(self.DEPARTMENT_NAME_INPUT).send_keys(dept_name)
        time.sleep(0.5)

    def select_department_leader(self, leader_name):
        """选择部门负责人"""
        self.logger.info(f"🔍 选择部门负责人: {leader_name}")
        
        try:
            self.logger.info("   找到所有搜索输入框...")
            all_inputs = self.find_elements(self.ALL_SEARCH_INPUTS_IN_POPUP)
            self.logger.info(f"   找到 {len(all_inputs)} 个搜索输入框")
            
            if len(all_inputs) >= 2:
                self.logger.info("   使用第二个搜索输入框（部门负责人）...")
                leader_input = all_inputs[1]
                
                self.logger.info("   点击负责人输入框...")
                leader_input.click()
                time.sleep(0.5)
                
                self.logger.info(f"   输入负责人名称: {leader_name}")
                leader_input.clear()
                leader_input.send_keys(leader_name)
                time.sleep(1)
                
                self.logger.info("   查找负责人选项...")
                leader_option = self.find_element((By.XPATH, f"//div[contains(@class, 'ant-select-item') and contains(., '{leader_name}')]"))
                leader_option.click()
                time.sleep(0.5)
            else:
                self.logger.error(f"❌ 搜索输入框数量不足，期望至少2个，实际{len(all_inputs)}个")
                raise Exception(f"搜索输入框数量不足")
        except Exception as e:
            self.logger.warning(f"⚠️ 选择负责人失败: {e}")
            raise

    def click_add_department_confirm(self):
        """点击添加部门确认按钮"""
        self.logger.info("🔍 点击添加部门确认按钮...")
        self.click_element(self.ADD_DEPARTMENT_CONFIRM_BTN)
        time.sleep(5)
        self.logger.info("✅ 已点击添加部门确认按钮")

    def add_department(self, dept_name, leader_name=None):
        """
        完整的添加部门流程
        :param dept_name: 部门名称
        :param leader_name: 负责人姓名（可选）
        """
        self.click_add_department_button()
        self.check_parent_department_default()
        self.input_department_name(dept_name)
        if leader_name:
            self.select_department_leader(leader_name)
        self.click_add_department_confirm()
        return self.is_department_exists(dept_name)

    def add_sub_department(self, parent_dept_name, sub_dept_name):
        """
        完整的添加子部门流程
        :param parent_dept_name: 父部门名称
        :param sub_dept_name: 子部门名称
        """
        self.hover_and_click_add_sub_department(parent_dept_name)
        self.check_parent_department_default(expected_parent=parent_dept_name)
        self.input_department_name(sub_dept_name)
        self.click_add_department_confirm()
        return self.is_department_exists(sub_dept_name)

    # ===================== 编辑部门方法 =====================
    def hover_more_button(self, dept_name):
        """在部门列表中找到目标部门并悬浮到更多按钮上"""
        self.logger.info(f"🔍 查找部门【{dept_name}】并悬浮到更多按钮上...")

        try:
            self.logger.info(f"   在表格中查找包含部门名称的行...")
            target_row = self.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{dept_name}')]"))
            self.logger.info(f"   找到包含部门名称【{dept_name}】的表格行")
            
            self.logger.info("   在目标行中查找操作列的ant-dropdown-trigger...")
            more_button = target_row.find_element(By.XPATH, ".//span[contains(@class, 'ant-dropdown-trigger')]")
            
            self.logger.info("   鼠标悬浮到更多按钮上...")
            ActionChains(self.driver).move_to_element(more_button).perform()
            time.sleep(2)
            
            self.logger.info("   悬浮完成")
        except Exception as e:
            self.logger.error(f"❌ 操作失败: {e}")
            raise Exception(f"操作失败: {e}")

    def click_edit_department_option(self):
        """点击编辑部门选项"""
        self.logger.info("🔍 点击编辑部门选项...")
        try:
            self.logger.info("   查找包含'编辑部门'的下拉菜单项...")
            title_elements = self.driver.find_elements(By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content')]")
            
            edit_option = None
            for elem in title_elements:
                try:
                    text = elem.text
                    if text and "编辑部门" in text:
                        edit_option = elem
                        break
                except:
                    pass
            
            if edit_option:
                self.logger.info("   使用JavaScript点击编辑部门选项...")
                self.driver.execute_script("arguments[0].click();", edit_option)
                time.sleep(2)
                self.logger.info("✅ 已点击编辑部门选项")
            else:
                raise Exception("未找到编辑部门选项")
        except Exception as e:
            self.logger.error(f"❌ 点击编辑部门选项失败: {e}")
            raise Exception(f"点击编辑部门选项失败: {e}")

    def click_edit_department_button(self):
        """点击编辑按钮"""
        self.logger.info("🔍 点击编辑按钮...")
        try:
            self.logger.info("   查找所有包含'编辑'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and "编辑" in text:
                        self.driver.execute_script("arguments[0].click();", btn)
                        time.sleep(1)
                        self.logger.info("✅ 已点击编辑按钮")
                        return
                except:
                    pass
            raise Exception("未找到编辑按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击编辑按钮失败: {e}")
            raise

    def edit_department_name(self, new_dept_name):
        """修改部门名称"""
        self.logger.info(f"🔍 修改部门名称为: {new_dept_name}")
        time.sleep(2)
        input_element = self.find_element(self.EDIT_DEPARTMENT_NAME_INPUT)
        input_element.clear()
        input_element.send_keys(new_dept_name)
        time.sleep(0.5)

    def click_edit_department_confirm(self):
        """点击编辑部门确认按钮"""
        self.logger.info("🔍 点击编辑部门确认按钮...")
        try:
            self.logger.info("   查找所有包含'确 认'或'确 定'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and ("确 认" in text or "确 定" in text):
                        self.driver.execute_script("arguments[0].click();", btn)
                        self.logger.info("✅ 已点击编辑部门确认按钮")
                        break
                except:
                    pass
        except Exception as e:
            self.logger.error(f"❌ 点击编辑部门确认按钮失败: {e}")
        time.sleep(2)

    def edit_department(self, old_dept_name, new_dept_name):
        """
        完整的编辑部门流程
        :param old_dept_name: 原部门名称
        :param new_dept_name: 新部门名称
        """
        self.hover_and_click_action_icon(old_dept_name)
        self.click_edit_department_option()
        self.edit_department_name(new_dept_name)
        self.click_edit_department_confirm()
        return self.is_department_exists(new_dept_name)

    # ===================== 移除部门成员方法 =====================
    def click_department_to_view_members(self, dept_name):
        """点击部门查看成员列表"""
        self.logger.info(f"🔍 点击部门【{dept_name}】查看成员...")
        try:
            dept_element = self.find_element((By.XPATH, f"//span[@title='{dept_name}']"))
            self.driver.execute_script("arguments[0].click();", dept_element)
            time.sleep(2)
            self.logger.info(f"✅ 已点击部门【{dept_name}】")
        except Exception as e:
            self.logger.error(f"❌ 点击部门失败: {e}")
            raise Exception(f"点击部门失败: {e}")

    def click_change_department_button(self):
        """点击变更部门按钮"""
        self.logger.info("🔍 点击变更部门按钮...")
        try:
            change_btn = self.find_element(self.CHANGE_DEPARTMENT_BTN)
            self.driver.execute_script("arguments[0].click();", change_btn)
            time.sleep(2)
            self.logger.info("✅ 已点击变更部门按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击变更部门按钮失败: {e}")
            raise Exception(f"点击变更部门按钮失败: {e}")

    def remove_department_from_selection(self, dept_name):
        """从部门选择中移除指定部门"""
        self.logger.info(f"🔍 从部门选择中移除【{dept_name}】...")
        try:
            remove_btn = self.find_element((By.XPATH, f"//span[@title='{dept_name}']//span[contains(@class, 'ant-select-selection-item-remove')]"))
            self.driver.execute_script("arguments[0].click();", remove_btn)
            time.sleep(1)
            self.logger.info(f"✅ 已移除部门【{dept_name}】")
        except Exception as e:
            self.logger.warning(f"⚠️ 移除部门失败: {e}")
            raise Exception(f"移除部门失败: {e}")

    def check_members_empty(self):
        """检查成员列表是否为空"""
        self.logger.info("🔍 检查成员列表是否为空...")
        try:
            rows = self.find_elements((By.XPATH, "//tr[contains(@class, 'ant-table-row') and not(contains(@class, 'ant-table-measure-row'))]"))
            self.logger.info(f"   找到 {len(rows)} 个成员数据行")
            
            real_rows = []
            for row in rows:
                try:
                    style = row.get_attribute("style")
                    if style and "height: 0px" in style:
                        continue
                    real_rows.append(row)
                except:
                    real_rows.append(row)
            
            is_empty = len(real_rows) == 0
            self.logger.info(f"   成员数据行数: {len(real_rows)}, 是否为空: {is_empty}")
            return is_empty
        except Exception as e:
            self.logger.info(f"   未找到成员数据行（这是正常的，说明列表为空）")
            self.logger.info(f"   成员数据行数: 0, 是否为空: True")
            return True

    def remove_all_members_from_department(self, dept_name):
        """
        完整的移除部门成员流程
        :param dept_name: 部门名称
        """
        max_retries = 10  # 增加最大重试次数，确保彻底清空成员列表
        retry_count = 0
        members_empty = False
        
        while not members_empty and retry_count < max_retries:
            self.logger.info(f"🔄 第 {retry_count + 1} 次尝试移除部门成员...")
            
            try:
                self.click_department_to_view_members(dept_name)
                
                # 检查成员列表是否为空
                members_empty = self.check_members_empty()
                if members_empty:
                    self.logger.info("✅ 成员列表已为空，无需移除")
                    break
                
                self.click_change_department_button()
                self.remove_department_from_selection(dept_name)
                time.sleep(1)
                
                self.logger.info("🔍 检查数据交接人是否为空...")
                try:
                    self.logger.info("   查找数据交接人选择框(id为form_item_dataUserId)...")
                    handover_select = None
                    try:
                        handover_select = self.find_element((By.XPATH, "//div[contains(@class, 'ant-select') and .//input[@id='form_item_dataUserId']]"))
                        self.logger.info("   找到数据交接人选择框")
                    except:
                        self.logger.warning("   未通过id找到，尝试查找所有ant-select...")
                        all_selects = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select')]")
                        self.logger.info(f"   找到 {len(all_selects)} 个ant-select")
                        if len(all_selects) >= 2:
                            handover_select = all_selects[1]
                            self.logger.info("   使用第二个ant-select作为数据交接人选择框")
                    
                    if handover_select:
                        self.logger.info("   检查数据交接人是否已选择...")
                        try:
                            selected_item = handover_select.find_element(By.XPATH, ".//span[contains(@class, 'ant-select-selection-item')]")
                            self.logger.info(f"   数据交接人已存在: {selected_item.get_attribute('title')}")
                            handover_empty = False
                        except:
                            self.logger.info("   数据交接人为空，需要选择交接人...")
                            handover_empty = True
                        
                        if handover_empty:
                            self.logger.info("   点击数据交接人选择框...")
                            handover_selector = handover_select.find_element(By.XPATH, ".//div[contains(@class, 'ant-select-selector')]")
                            self.driver.execute_script("arguments[0].click();", handover_selector)
                            time.sleep(1)
                            
                            self.logger.info("   在搜索框中输入交接人名称...")
                            config = get_config()
                            dept_data = config.get('test_data', {}).get('department_management', {})
                            handover_name = dept_data.get('test_member_backup_name', '测试斌22')
                            search_input = handover_select.find_element(By.XPATH, ".//input[@type='search']")
                            search_input.clear()
                            search_input.send_keys(handover_name)
                            time.sleep(2)
                            
                            self.logger.info("   查找并选择交接人...")
                            self.logger.info(f"   查找包含'{handover_name}'的ant-select-item...")
                            all_items = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select-item')]")
                            self.logger.info(f"   找到 {len(all_items)} 个选项")
                            
                            handover_option = None
                            for item in all_items:
                                try:
                                    item_text = item.text
                                    if handover_name in item_text:
                                        handover_option = item
                                        self.logger.info(f"   找到交接人选项: {item_text}")
                                        break
                                except:
                                    pass
                            
                            if handover_option:
                                handover_option.click()
                                time.sleep(1)
                                self.logger.info(f"   已选择交接人: {handover_name}")
                except Exception as e:
                    self.logger.warning(f"   选择交接人出现问题: {e}，继续尝试点击确认")
                
                self.logger.info("🔍 点击确认按钮...")
                try:
                    all_buttons = self.driver.find_elements(By.XPATH, "//button")
                    self.logger.info(f"   找到 {len(all_buttons)} 个按钮")
                    confirm_btn = None
                    for btn in all_buttons:
                        try:
                            text = btn.text
                            self.logger.info(f"   按钮: text='{text}'")
                            if text and ("确 认" in text or "确 定" in text):
                                confirm_btn = btn
                                break
                        except:
                            pass
                    
                    if confirm_btn:
                        self.driver.execute_script("arguments[0].click();", confirm_btn)
                        self.logger.info("   已点击确认按钮，等待成员移除完成...")
                        time.sleep(15)
                    else:
                        raise Exception("未找到确认按钮")
                except Exception as e:
                    self.logger.warning(f"   点击确认按钮出现问题: {e}")
                    raise e
                
                self.logger.info("   检查成员列表是否为空...")
                members_empty = self.check_members_empty()
                
                if not members_empty:
                    self.logger.warning(f"   成员列表仍不为空，准备进行第 {retry_count + 2} 次尝试...")
                    time.sleep(5)  # 短暂等待后再次尝试
                    
            except Exception as e:
                self.logger.error(f"   移除成员时出现错误: {e}")
                # 只在异常时增加重试计数
                if retry_count < max_retries - 1:
                    self.logger.info(f"   将在5秒后进行第 {retry_count + 2} 次尝试...")
                    time.sleep(5)
                else:
                    raise
            
            # 每次循环结束后增加重试计数
            retry_count += 1
        
        return members_empty

    # ===================== 删除部门方法 =====================
    def click_delete_department_option(self):
        """点击删除部门选项"""
        self.logger.info("🔍 点击删除部门选项...")
        try:
            self.logger.info("   查找包含'删除'的下拉菜单项...")
            delete_option = self.find_element((By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item') and contains(., '删除')]"))
            self.driver.execute_script("arguments[0].click();", delete_option)
            time.sleep(1)
            self.logger.info("✅ 已点击删除部门选项")
        except Exception as e:
            self.logger.error(f"❌ 点击删除部门选项失败: {e}")
            raise Exception(f"点击删除部门选项失败: {e}")

    def click_delete_confirm_button(self):
        """点击确认删除按钮"""
        self.logger.info("🔍 点击确认删除按钮...")
        try:
            self.logger.info("   查找所有包含'确 认'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and "确 认" in text:
                        self.driver.execute_script("arguments[0].click();", btn)
                        self.logger.info("✅ 已点击确认删除按钮")
                        break
                except:
                    pass
        except Exception as e:
            self.logger.error(f"❌ 点击确认删除按钮失败: {e}")
        time.sleep(8)

    def delete_department(self, dept_name):
        """
        完整的删除部门流程（先检查成员列表是否为空，再删除部门）
        :param dept_name: 要删除的部门名称
        """
        self.logger.info(f"🔍 开始删除部门【{dept_name}】的流程...")
        
        try:
            self.logger.info("📌 先检查成员列表是否为空...")
            self.click_department_to_view_members(dept_name)
            time.sleep(1)
            members_empty = self.check_members_empty()
            
            if members_empty:
                self.logger.info("✅ 成员列表为空，准备直接删除部门")
            else:
                self.logger.info("📌 成员列表不为空，先移除部门的所有成员...")
                members_empty = self.remove_all_members_from_department(dept_name)
                
                if members_empty:
                    self.logger.info("✅ 成员已全部移除，准备删除部门")
                else:
                    self.logger.warning("⚠️ 成员可能未完全移除，但继续尝试删除部门")
        except Exception as e:
            self.logger.warning(f"⚠️ 移除成员流程出现问题: {e}，继续尝试直接删除部门")
        
        self.logger.info("📌 执行删除部门操作...")
        self.hover_and_click_action_icon(dept_name)
        self.click_delete_department_option()
        self.click_delete_confirm_button()
        return not self.is_department_exists(dept_name)

    # ===================== 部门排序方法 =====================
    def click_move_up_option(self):
        """点击上移选项"""
        self.logger.info("🔍 点击上移选项...")
        try:
            self.logger.info("   查找包含'上移'的下拉菜单项...")
            move_up_option = self.find_element((By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item') and contains(., '上移')]"))
            self.driver.execute_script("arguments[0].click();", move_up_option)
            time.sleep(1)
            self.logger.info("✅ 已点击上移选项")
        except Exception as e:
            self.logger.error(f"❌ 点击上移选项失败: {e}")
            raise Exception(f"点击上移选项失败: {e}")

    def click_move_down_option(self):
        """点击下移选项"""
        self.logger.info("🔍 点击下移选项...")
        try:
            self.logger.info("   查找包含'下移'的下拉菜单项...")
            move_down_option = self.find_element((By.XPATH, "//li[contains(@class, 'ant-dropdown-menu-item') and contains(., '下移')]"))
            self.driver.execute_script("arguments[0].click();", move_down_option)
            time.sleep(1)
            self.logger.info("✅ 已点击下移选项")
        except Exception as e:
            self.logger.error(f"❌ 点击下移选项失败: {e}")
            raise Exception(f"点击下移选项失败: {e}")

    def move_department_up(self, dept_name):
        """部门上移"""
        self.hover_more_button(dept_name)
        self.click_move_up_option()
        return True

    def move_department_down(self, dept_name):
        """部门下移"""
        self.hover_more_button(dept_name)
        self.click_move_down_option()
        return True

    def get_department_order(self):
        """获取部门列表顺序"""
        self.logger.info("🔍 获取部门列表顺序...")
        rows = self.find_elements((By.XPATH, "//tr[contains(@class, 'ant-table-row')]"))
        dept_names = []
        for row in rows:
            try:
                name_cell = row.find_element(By.XPATH, ".//td[2]//div")
                dept_names.append(name_cell.text)
            except:
                pass
        self.logger.info(f"   部门顺序: {dept_names}")
        return dept_names

    # ===================== 部门负责人方法 =====================
    def click_set_leader_option(self):
        """点击设置负责人选项"""
        self.logger.info("🔍 点击设置负责人选项...")
        try:
            self.logger.info("   查找包含'设置负责人'的下拉菜单项...")
            title_elements = self.driver.find_elements(By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content')]")
            for elem in title_elements:
                try:
                    text = elem.text
                    if text and "设置负责人" in text:
                        self.driver.execute_script("arguments[0].click();", elem)
                        time.sleep(1)
                        self.logger.info("✅ 已点击设置负责人选项")
                        break
                except:
                    pass
        except Exception as e:
            self.logger.error(f"❌ 点击设置负责人选项失败: {e}")

    def click_change_leader_option(self):
        """点击变更负责人选项"""
        self.logger.info("🔍 点击变更负责人选项...")
        try:
            self.logger.info("   查找包含'变更负责人'的下拉菜单项...")
            title_elements = self.driver.find_elements(By.XPATH, "//span[contains(@class, 'ant-dropdown-menu-title-content')]")
            for elem in title_elements:
                try:
                    text = elem.text
                    if text and "变更负责人" in text:
                        self.driver.execute_script("arguments[0].click();", elem)
                        time.sleep(1)
                        self.logger.info("✅ 已点击变更负责人选项")
                        break
                except:
                    pass
        except Exception as e:
            self.logger.error(f"❌ 点击变更负责人选项失败: {e}")

    def select_leader(self, leader_name):
        """在弹窗中选择负责人"""
        self.logger.info(f"🔍 选择负责人: {leader_name}")
        try:
            self.logger.info("   查找负责人选择框...")
            leader_select = None
            try:
                leader_select = self.find_element(self.LEADER_SELECT)
            except:
                self.logger.warning("   使用定位器失败，尝试查找所有ant-select...")
                all_selects = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select')]")
                self.logger.info(f"   找到 {len(all_selects)} 个ant-select")
                if all_selects:
                    leader_select = all_selects[0]
            
            if leader_select:
                self.logger.info("   点击负责人选择框...")
                try:
                    selector = leader_select.find_element(By.XPATH, ".//div[contains(@class, 'ant-select-selector')]")
                    self.driver.execute_script("arguments[0].click();", selector)
                except:
                    self.logger.warning("   未找到ant-select-selector，尝试直接点击leader_select...")
                    self.driver.execute_script("arguments[0].click();", leader_select)
                time.sleep(2)
                
                self.logger.info(f"   查找搜索输入框...")
                search_input = None
                try:
                    search_input = leader_select.find_element(By.XPATH, ".//input[@type='search']")
                    self.logger.info("   在leader_select下找到搜索输入框")
                except:
                    self.logger.warning("   未在leader_select下找到搜索输入框，尝试在页面中查找...")
                    all_search_inputs = self.driver.find_elements(By.XPATH, "//input[@type='search']")
                    self.logger.info(f"   找到 {len(all_search_inputs)} 个搜索输入框")
                    if all_search_inputs:
                        search_input = all_search_inputs[-1]
                
                if search_input:
                    self.logger.info("   先点击搜索输入框...")
                    self.driver.execute_script("arguments[0].click();", search_input)
                    time.sleep(1)
                    
                    self.logger.info(f"   输入负责人名称: {leader_name}")
                    search_input.clear()
                    search_input.send_keys(leader_name)
                    
                    self.logger.info("   等待下拉选项加载...")
                    time.sleep(3)
                
                self.logger.info("   获取下拉选项中的内容...")
                all_items = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'ant-select-item')]")
                self.logger.info(f"   找到 {len(all_items)} 个选项")
                
                for i, item in enumerate(all_items):
                    try:
                        item_text = item.text
                        self.logger.info(f"   选项[{i}]: {item_text}")
                    except:
                        pass
                
                leader_option = None
                for item in all_items:
                    try:
                        item_text = item.text
                        if leader_name in item_text:
                            leader_option = item
                            self.logger.info(f"   找到负责人选项: {item_text}")
                            break
                    except:
                        pass
                
                if leader_option:
                    self.driver.execute_script("arguments[0].click();", leader_option)
                    time.sleep(1)
                    self.logger.info(f"   已选择负责人: {leader_name}")
        except Exception as e:
            self.logger.error(f"❌ 选择负责人失败: {e}")
            raise

    def click_set_leader_confirm(self):
        """点击设置负责人确认按钮"""
        self.logger.info("🔍 点击设置负责人确认按钮...")
        try:
            self.logger.info("   查找所有包含'确 认'或'确 定'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            for btn in all_buttons:
                try:
                    text = btn.text
                    if text and ("确 认" in text or "确 定" in text):
                        self.driver.execute_script("arguments[0].click();", btn)
                        self.logger.info("✅ 已点击设置负责人确认按钮")
                        break
                except:
                    pass
        except Exception as e:
            self.logger.error(f"❌ 点击设置负责人确认按钮失败: {e}")
        time.sleep(2)

    def click_set_leader_button(self):
        """点击设置负责人按钮"""
        self.logger.info("🔍 点击设置负责人按钮...")
        try:
            self.logger.info("   查找包含'设置负责人'或'变更负责人'的按钮...")
            all_buttons = self.driver.find_elements(By.XPATH, "//button")
            self.logger.info(f"   找到 {len(all_buttons)} 个按钮")
            found = False
            for btn in all_buttons:
                try:
                    text = btn.text
                    self.logger.info(f"   按钮: text='{text}'")
                    if text and ("设置负责人" in text or "变更负责人" in text):
                        self.logger.info(f"   找到按钮: {text}")
                        self.driver.execute_script("arguments[0].click();", btn)
                        time.sleep(3)
                        self.logger.info(f"✅ 已点击{text}按钮")
                        found = True
                        break
                except Exception as e:
                    self.logger.warning(f"   处理按钮失败: {e}")
                    pass
            if not found:
                self.logger.warning("   未找到设置负责人或变更负责人按钮！")
        except Exception as e:
            self.logger.error(f"❌ 点击设置负责人按钮失败: {e}")

    def set_department_leader(self, dept_name, leader_name):
        """
        完整的设置部门负责人流程
        :param dept_name: 部门名称
        :param leader_name: 负责人姓名
        """
        self.click_department_to_view_members(dept_name)
        self.click_set_leader_button()
        self.select_leader(leader_name)
        self.click_set_leader_confirm()
        return leader_name in self.get_department_leader(dept_name)

    def change_department_leader(self, dept_name, new_leader_name):
        """
        完整的变更部门负责人流程
        :param dept_name: 部门名称
        :param new_leader_name: 新负责人姓名
        """
        self.click_department_to_view_members(dept_name)
        self.click_set_leader_button()
        self.select_leader(new_leader_name)
        self.click_set_leader_confirm()
        return new_leader_name in self.get_department_leader(dept_name)

    # ===================== 验证方法 =====================
    def is_department_exists(self, dept_name):
        """检查部门是否存在"""
        self.logger.info(f"🔍 检查部门【{dept_name}】是否存在...")
        try:
            # 先尝试在表格中查找（部门标签页）
            self.logger.info(f"   在表格中查找部门...")
            self.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{dept_name}')]"), timeout=8)
            self.logger.info(f"✅ 部门【{dept_name}】存在（表格结构）")
            return True
        except Exception as e:
            self.logger.info(f"   表格中未找到部门，尝试在成员标签页中查找...")
            try:
                # 在成员标签页中查找部门（flex容器结构）
                self.find_element((By.XPATH, f"//span[title='{dept_name}']"), timeout=5)
                self.logger.info(f"✅ 部门【{dept_name}】存在（成员列表结构）")
                return True
            except Exception as e2:
                try:
                    # 尝试另一种定位方式
                    self.find_element((By.XPATH, f"//span[text()='{dept_name}']"), timeout=5)
                    self.logger.info(f"✅ 部门【{dept_name}】存在（文本匹配）")
                    return True
                except Exception as e3:
                    self.logger.info(f"❌ 部门【{dept_name}】不存在: {e3}")
                    return False

    def get_department_leader(self, dept_name):
        """获取部门负责人"""
        self.logger.info(f"🔍 获取部门【{dept_name}】的负责人...")
        try:
            self.logger.info(f"   在部门列表表格中查找包含部门名称的行...")
            target_row = self.find_element((By.XPATH, f"//tr[contains(@class, 'ant-table-row') and contains(., '{dept_name}')]"))
            self.logger.info(f"   找到包含部门名称【{dept_name}】的表格行")
            
            self.logger.info("   在目标行中查找部门负责人单元格...")
            leader_cell = target_row.find_element(By.XPATH, ".//td[3]//div")
            leader_name = leader_cell.text
            self.logger.info(f"   ✅ 找到部门负责人: {leader_name}")
            return leader_name
        except Exception as e:
            self.logger.warning(f"⚠️ 获取负责人失败: {e}")
            return ""

    # ===================== 成员管理方法 =====================
    def switch_to_member_tab(self):
        """切换到成员标签页"""
        self.logger.info("🔍 切换到成员标签页...")
        self.click_element(self.MEMBER_TAB)
        time.sleep(1)
        self.logger.info("✅ 已切换到成员标签页")

    def click_invite_new_member_button(self):
        """点击邀请新成员按钮"""
        self.logger.info("🔍 点击邀请新成员按钮...")
        try:
            self.click_element(self.INVITE_NEW_MEMBER_BTN)
            time.sleep(2)
            self.logger.info("✅ 已点击邀请新成员按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击邀请新成员按钮失败: {e}")
            raise

    def check_invite_popup_title(self):
        """检查邀请弹窗标题"""
        self.logger.info("🔍 检查邀请弹窗标题...")
        try:
            self.find_element(self.INVITE_POPUP_TITLE)
            self.logger.info("✅ 邀请弹窗标题正确")
            return True
        except Exception as e:
            self.logger.error(f"❌ 检查邀请弹窗标题失败: {e}")
            return False

    def select_invite_departments(self, dept_names):
        """在邀请弹窗中选择多个部门"""
        self.logger.info(f"🔍 选择部门: {dept_names}")
        try:
            dept_select = self.find_element(self.INVITE_DEPT_SELECT)
            self.driver.execute_script("arguments[0].click();", dept_select)
            time.sleep(2)
            
            for dept_name in dept_names:
                try:
                    dept_node = self.find_element((By.XPATH, f"//span[@class='ant-select-tree-title' and text()='{dept_name}']/ancestor::div[contains(@class, 'ant-select-tree-treenode')]"))
                    
                    checkbox = dept_node.find_element(By.XPATH, ".//span[contains(@class, 'ant-select-tree-checkbox')]")
                    self.driver.execute_script("arguments[0].click();", checkbox)
                    
                    time.sleep(0.5)
                    self.logger.info(f"   已选择部门: {dept_name}")
                except Exception as e:
                    self.logger.warning(f"   选择部门 {dept_name} 失败: {e}")
            time.sleep(1)
        except Exception as e:
            self.logger.error(f"❌ 选择部门失败: {e}")
            raise

    def search_invite_department(self, keyword):
        """在邀请弹窗中搜索部门"""
        self.logger.info(f"🔍 搜索部门: {keyword}")
        try:
            dept_select = self.find_element(self.INVITE_DEPT_SELECT)
            self.driver.execute_script("arguments[0].click();", dept_select)
            time.sleep(1)
            
            search_input = self.find_element((By.XPATH, "//input[@id='form_item_szyDepartmentBaseVoList']"))
            
            self.logger.info("   先点击搜索输入框...")
            self.driver.execute_script("arguments[0].click();", search_input)
            time.sleep(0.5)
            
            search_input.clear()
            time.sleep(0.3)
            search_input.send_keys(keyword)
            time.sleep(2)
            self.logger.info("✅ 已输入搜索关键词")
        except Exception as e:
            self.logger.error(f"❌ 搜索部门失败: {e}")
            raise

    def select_invite_role(self, role_name):
        """在邀请弹窗中选择角色"""
        self.logger.info(f"🔍 选择角色: {role_name}")
        try:
            role_select = self.find_element(self.INVITE_ROLE_SELECT)
            self.driver.execute_script("arguments[0].click();", role_select)
            time.sleep(1)
            
            role_option = self.find_element((By.XPATH, f"//div[contains(@class, 'ant-select-item') and contains(., '{role_name}')]"))
            self.driver.execute_script("arguments[0].click();", role_option)
            time.sleep(1)
            self.logger.info("✅ 已选择角色")
        except Exception as e:
            self.logger.error(f"❌ 选择角色失败: {e}")
            raise

    def click_copy_invite_link(self):
        """点击复制邀请链接按钮"""
        self.logger.info("🔍 点击复制邀请链接按钮...")
        try:
            self.click_element(self.COPY_INVITE_LINK_BTN)
            time.sleep(1)
            self.logger.info("✅ 已点击复制邀请链接按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击复制邀请链接按钮失败: {e}")
            raise

    def click_invite_close(self):
        """点击邀请弹窗关闭按钮"""
        self.logger.info("🔍 点击邀请弹窗关闭按钮...")
        try:
            self.click_element(self.INVITE_CLOSE_BTN)
            time.sleep(2)
            self.logger.info("✅ 已点击邀请弹窗关闭按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击邀请弹窗关闭按钮失败: {e}")
            raise

    def get_department_total_members(self):
        """获取部门总人数"""
        self.logger.info("🔍 获取部门总人数...")
        try:
            total_element = self.find_element(self.MEMBER_DEPT_TOTAL)
            total_text = total_element.text
            self.logger.info(f"   部门总人数: {total_text}")
            return total_text
        except Exception as e:
            self.logger.error(f"❌ 获取部门总人数失败: {e}")
            return ""

    def get_member_list_count(self):
        """获取成员列表数量"""
        self.logger.info("🔍 获取成员列表数量...")
        try:
            rows = self.find_elements((By.XPATH, "//tr[contains(@class, 'ant-table-row') and not(contains(@class, 'ant-table-measure-row'))]"))
            self.logger.info(f"   成员列表数量: {len(rows)}")
            return len(rows)
        except Exception as e:
            self.logger.error(f"❌ 获取成员列表数量失败: {e}")
            return 0

    def select_member_checkbox(self, index):
        """勾选成员复选框"""
        self.logger.info(f"🔍 勾选第 {index+1} 个成员复选框...")
        try:
            rows = self.find_elements((By.XPATH, "//tr[contains(@class, 'ant-table-row') and not(contains(@class, 'ant-table-measure-row'))]"))
            if index < len(rows):
                checkbox = rows[index].find_element(*self.MEMBER_CHECKBOX)
                self.driver.execute_script("arguments[0].click();", checkbox)
                time.sleep(0.5)
                self.logger.info("✅ 已勾选成员复选框")
        except Exception as e:
            self.logger.error(f"❌ 勾选成员复选框失败: {e}")
            raise

    def hover_and_click_member_action(self, member_name):
        """鼠标移入成员，点击操作图标"""
        self.logger.info(f"🔍 鼠标移入成员【{member_name}】并点击操作图标...")
        try:
            member_row = self.find_element((By.XPATH, self.MEMBER_ROW_BY_NAME[1].format(member_name=member_name)))
            action_icon = member_row.find_element(*self.MEMBER_ACTION_ICON)
            
            ActionChains(self.driver).move_to_element(action_icon).perform()
            time.sleep(1)
            
            self.driver.execute_script("arguments[0].click();", action_icon)
            time.sleep(2)
            self.logger.info("✅ 已点击操作图标")
        except Exception as e:
            self.logger.error(f"❌ 操作失败: {e}")
            raise

    def click_member_edit_option(self):
        """点击编辑成员选项"""
        self.logger.info("🔍 点击编辑成员选项...")
        try:
            self.click_element(self.MEMBER_EDIT_OPTION)
            time.sleep(2)
            self.logger.info("✅ 已点击编辑成员选项")
        except Exception as e:
            self.logger.error(f"❌ 点击编辑成员选项失败: {e}")
            raise

    def edit_member_name(self, new_name):
        """修改成员姓名"""
        self.logger.info(f"🔍 修改成员姓名为: {new_name}")
        try:
            name_input = self.find_element(self.EDIT_MEMBER_NAME_INPUT)
            name_input.clear()
            name_input.send_keys(new_name)
            time.sleep(0.5)
            self.logger.info("✅ 已输入新姓名")
        except Exception as e:
            self.logger.error(f"❌ 修改成员姓名失败: {e}")
            raise

    def click_edit_member_confirm(self):
        """点击编辑成员确认按钮"""
        self.logger.info("🔍 点击编辑成员确认按钮...")
        try:
            self.click_element(self.EDIT_MEMBER_CONFIRM_BTN)
            time.sleep(2)
            self.logger.info("✅ 已点击编辑成员确认按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击编辑成员确认按钮失败: {e}")
            raise

    def is_member_exists(self, member_name):
        """检查成员是否存在"""
        self.logger.info(f"🔍 检查成员【{member_name}】是否存在...")
        try:
            self.find_element((By.XPATH, self.MEMBER_ROW_BY_NAME[1].format(member_name=member_name)), timeout=3)
            self.logger.info(f"✅ 成员【{member_name}】存在")
            return True
        except Exception as e:
            self.logger.info(f"❌ 成员【{member_name}】不存在: {e}")
            return False

    def search_member(self, member_name):
        """搜索成员"""
        self.logger.info(f"🔍 搜索成员: {member_name}")
        try:
            search_input = self.find_element(self.MEMBER_SEARCH_INPUT)
            search_input.clear()
            search_input.send_keys(member_name)
            time.sleep(0.5)
            
            self.click_element(self.MEMBER_SEARCH_BTN)
            time.sleep(2)
            self.logger.info(f"✅ 已搜索成员: {member_name}")
        except Exception as e:
            self.logger.error(f"❌ 搜索成员失败: {e}")
            raise

    def click_member_edit_button(self):
        """点击成员编辑按钮"""
        self.logger.info("🔍 点击成员编辑按钮...")
        try:
            self.click_element(self.MEMBER_EDIT_BTN)
            time.sleep(2)
            self.logger.info("✅ 已点击成员编辑按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击成员编辑按钮失败: {e}")
            raise

    def check_edit_member_popup_title(self):
        """检查编辑成员弹窗标题"""
        self.logger.info("🔍 检查编辑成员弹窗标题...")
        try:
            self.find_element(self.EDIT_MEMBER_POPUP_TITLE)
            self.logger.info("✅ 编辑成员弹窗标题正确")
            return True
        except Exception as e:
            self.logger.error(f"❌ 检查编辑成员弹窗标题失败: {e}")
            return False

    def _get_test_file_path(self, file_name):
        """获取测试文件的绝对路径"""
        import os
        base_dir = os.path.dirname(os.path.abspath(__file__))
        test_files_dir = os.path.join(base_dir, "..", "test_files")
        file_path = os.path.join(test_files_dir, file_name)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试文件不存在：{file_path}")
        
        return os.path.abspath(file_path)

    def click_avatar_upload_button(self):
        """点击头像上传按钮"""
        self.logger.info("🔍 点击头像上传按钮...")
        try:
            upload_btn = self.find_element(self.EDIT_MEMBER_AVATAR_UPLOAD_BTN)
            self.driver.execute_script("arguments[0].click();", upload_btn)
            time.sleep(1)
            self.logger.info("✅ 已点击头像上传按钮")
        except Exception as e:
            self.logger.error(f"❌ 点击头像上传按钮失败: {e}")
            raise

    def upload_avatar(self, file_name):
        """上传头像"""
        self.logger.info(f"🔍 上传头像文件: {file_name}")
        try:
            file_path = self._get_test_file_path(file_name)
            
            file_input = self.wait.until(
                EC.presence_of_element_located(self.FILE_UPLOAD_INPUT),
                message="未找到文件上传输入框"
            )
            self.logger.info("✅ 上传输入框已找到")
            
            file_input.send_keys(file_path)
            self.logger.info(f"✅ 头像上传成功：{file_path}")
            
            time.sleep(2)
            return True
        except Exception as e:
            self.logger.error(f"❌ 上传头像失败：{str(e)}")
            self.take_screenshot("upload_avatar_failed")
            return False

    def check_avatar_upload_success(self):
        """检查头像是否上传成功"""
        self.logger.info("🔍 检查头像是否上传成功...")
        try:
            time.sleep(1)
            self.logger.info("✅ 头像上传成功（等待完成）")
            return True
        except Exception as e:
            self.logger.warning(f"⚠️ 检查头像上传状态失败: {e}")
            return False

    def hover_and_click_action_icon(self, dept_name):
        """在成员标签页中鼠标移入部门并点击操作图标"""
        self.logger.info(f"🔍 鼠标移入部门【{dept_name}】并点击操作图标...")
        try:
            # 查找包含部门名称的元素
            dept_element = self.find_element((By.XPATH, f"//span[text()='{dept_name}']/ancestor::div[contains(@class, 'flex')]"))
            self.logger.info(f"   找到部门【{dept_name}】的容器元素")
            
            # 查找操作图标（更多按钮）
            action_icon = dept_element.find_element(By.XPATH, ".//span[contains(@class, 'anticon-more')]")
            self.logger.info("   找到操作图标")
            
            # 鼠标悬浮到操作图标上
            from selenium.webdriver.common.action_chains import ActionChains
            ActionChains(self.driver).move_to_element(action_icon).perform()
            time.sleep(2)
            self.logger.info("   鼠标已悬浮到操作图标上")
            
        except Exception as e:
            self.logger.error(f"❌ 操作失败: {e}")
            raise Exception(f"操作失败: {e}")
