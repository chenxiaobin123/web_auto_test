import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from .ai_intelligent_add_page import BasePage


class PurchaseOrderDetailPage(BasePage):
    """采购订单详情页面类"""
    
    # 订单列表页面元素
    INPUT_ORDER_NUMBER = (By.XPATH, "//input[contains(@placeholder, '订单编号')]")
    BTN_SEARCH = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='查 询']]")
    BTN_ORDER_DETAIL = (By.XPATH, "//*[contains(text(), '详情')]")
    
    # 详情页面元素
    TAB_CONTRACT_ARCHIVE = (By.XPATH, "//*[contains(text(), '合同档案')]")
    FILE_MORE_BUTTON = (By.XPATH, "//div[contains(@class, 'ant-table-cell')]//button[contains(@class, 'ant-btn-icon-only')]")
    MENU_RENAME = (By.XPATH, "//div[contains(@class, 'ant-dropdown-menu')]//div[text()='重命名']")
    
    # 重命名弹窗元素
    INPUT_NEW_FILENAME = (By.ID, "form_item_name")
    BTN_CONFIRM_RENAME = (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and .//span[text()='确 认']]")
    BTN_CANCEL_RENAME = (By.XPATH, "//button[contains(@class, 'ant-btn-default') and .//span[text()='取 消']]")
    BTN_CLOSE_RENAME = (By.XPATH, "//svg[@data-icon='close']")
    FILE_NAME_DISPLAY = (By.XPATH, "//span[contains(@class, 'line-clamp-1') and contains(@class, 'break-all')]")
    
    def search_order_by_number(self, order_number):
        """根据订单编号搜索订单"""
        try:
            # 打印当前页面信息
            print(f"当前页面URL：{self.driver.current_url}")
            print(f"当前页面标题：{self.driver.title}")
            
            # 输入订单编号
            print(f"开始输入订单编号：{order_number}")
            input_element = self.find_element(self.INPUT_ORDER_NUMBER)
            input_element.clear()
            input_element.send_keys(order_number)
            print("✅ 订单编号输入成功")
            
            # 点击查询按钮
            print("点击查询按钮")
            search_button = self.find_element(self.BTN_SEARCH)
            search_button.click()
            print("✅ 查询按钮点击成功")
            
            # 等待搜索结果加载
            time.sleep(3)
            print("✅ 搜索完成，等待结果加载")
            
        except Exception as e:
            print(f"❌ 搜索订单失败：{str(e)}")
            self.take_screenshot("search_order_failure")
            raise
    
    def open_order_detail(self):
        """打开订单详情"""
        self.click_element(self.BTN_ORDER_DETAIL)
        # 等待详情页面加载
        self.wait_for_page_load()
    
    def switch_to_contract_archive_tab(self):
        """切换到合同档案标签页"""
        self.click_element(self.TAB_CONTRACT_ARCHIVE)
        # 等待标签页内容加载
        time.sleep(2)
    
    def open_rename_dialog(self):
        """打开重命名弹窗"""
        try:
            # 等待页面加载完成
            self.wait_for_page_load()
            time.sleep(3)
            
            # 打印当前页面信息
            print(f"当前页面URL：{self.driver.current_url}")
            print(f"当前页面标题：{self.driver.title}")
            
            # 尝试不同的文件更多按钮定位器，优先选择合同档案区域的按钮
            file_more_locators = [
                (By.XPATH, "//div[contains(text(), '合同档案')]/following::span[contains(@class, 'anticon')]"),
                (By.XPATH, "//div[contains(text(), '合同档案')]/following::button[contains(@class, 'ant-btn-icon-only')]"),
                (By.XPATH, "//div[contains(@class, 'ant-table-cell')]//span[contains(@class, 'anticon')]"),
                (By.XPATH, "//div[contains(@class, 'ant-table-cell')]//button[contains(@class, 'ant-btn-icon-only')]"),
                (By.XPATH, "//span[contains(@class, 'anticon')]"),
                (By.XPATH, "//button[contains(@class, 'ant-btn-icon-only')]"),
                (By.XPATH, "//*[contains(@class, 'ant-btn') and contains(@class, 'icon')]"),
                (By.XPATH, "//button[contains(@title, '更多')]"),
                (By.XPATH, "//*[contains(text(), '更多')]")
            ]
            
            # 尝试找到并点击文件更多按钮
            more_button_found = False
            for locator in file_more_locators:
                try:
                    more_buttons = self.find_elements(locator)
                    if more_buttons:
                        print(f"找到文件更多按钮（定位器：{locator}")
                        print(f"找到{len(more_buttons)}个按钮")
                        # 鼠标悬停并点击更多按钮
                        action = ActionChains(self.driver)
                        # 尝试点击每个找到的按钮，直到找到正确的那个
                        for i, button in enumerate(more_buttons):
                            try:
                                print(f"尝试点击第{i+1}个按钮")
                                # 滚动到按钮位置
                                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                                time.sleep(1)
                                
                                # 鼠标悬停在更多按钮上（根据用户提供的HTML，重命名按钮是悬停显示的）
                                print("鼠标悬停在更多按钮上")
                                action.move_to_element(button).perform()
                                time.sleep(2)
                                
                                # 尝试不同的重命名选项定位器（根据用户提供的HTML结构）
                                rename_locators = [
                                    (By.XPATH, "//div[contains(@class, 'ant-popover-inner-content')]//div[text()='重命名']"),
                                    (By.XPATH, "//div[contains(@class, 'hover:text-#ff8500') and text()='重命名']"),
                                    (By.XPATH, "//div[text()='重命名']"),
                                    (By.XPATH, "//*[text()='重命名']")
                                ]
                                
                                # 尝试找到并点击重命名选项
                                for rename_locator in rename_locators:
                                    try:
                                        print(f"尝试定位重命名选项（定位器：{rename_locator}")
                                        # 再次鼠标悬停确保popover显示
                                        action.move_to_element(button).perform()
                                        time.sleep(1)
                                        
                                        rename_element = self.find_element(rename_locator)
                                        print(f"找到重命名选项")
                                        # 点击重命名选项
                                        rename_element.click()
                                        print(f"✅ 点击重命名选项（定位器：{rename_locator}")
                                        # 等待重命名弹窗出现
                                        time.sleep(3)
                                        
                                        # 验证弹窗是否打开
                                        try:
                                            # 尝试找到弹窗中的元素
                                            modal_element = self.find_element((By.XPATH, "//div[contains(@class, 'ant-modal-content')]"))
                                            if modal_element:
                                                print("✅ 重命名弹窗打开成功")
                                                # 等待弹窗完全加载
                                                time.sleep(2)
                                                return
                                        except:
                                            print("⚠️ 弹窗未打开，继续尝试")
                                            continue
                                    except:
                                        print(f"⚠️ 未找到重命名选项（定位器：{rename_locator}")
                                        continue
                            except Exception as e:
                                print(f"⚠️ 操作按钮失败：{str(e)}")
                                continue
                except Exception as e:
                    print(f"⚠️ 定位文件更多按钮失败：{str(e)}")
                    continue
            
            print("❌ 未找到文件更多按钮或重命名选项")
            self.take_screenshot("rename_dialog_not_found")
            
        except Exception as e:
            print(f"❌ 打开重命名弹窗失败：{str(e)}")
            self.take_screenshot("open_rename_dialog_failure")
            raise
    
    def input_new_filename(self, filename):
        """输入新文件名"""
        try:
            # 等待弹窗加载完成
            time.sleep(3)
            
            # 打印当前页面信息
            print(f"当前页面URL：{self.driver.current_url}")
            print(f"当前页面标题：{self.driver.title}")
            
            # 尝试不同的输入框定位器
            input_locators = [
                self.INPUT_NEW_FILENAME,  # 使用ID定位器
                (By.XPATH, "//input[@placeholder='不超过50字']"),  # 使用placeholder定位
                (By.XPATH, "//input[contains(@class, 'ant-input')]"),  # 使用class定位
                (By.XPATH, "//input[@id='form_item_name']")  # 再次使用ID定位确保准确性
            ]
            
            # 尝试找到输入框
            input_element = None
            for locator in input_locators:
                try:
                    input_element = self.find_element(locator)
                    print(f"找到输入框（定位器：{locator}")
                    # 滚动到输入框位置
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", input_element)
                    time.sleep(1)
                    break
                except Exception as e:
                    print(f"⚠️ 未找到输入框（定位器：{locator}）：{str(e)}")
                    continue
            
            if not input_element:
                # 尝试获取页面源代码以了解结构
                print("⚠️ 尝试获取页面源代码以分析重命名弹窗结构")
                page_source = self.driver.page_source[:2000]  # 只获取前2000字符
                print(f"页面源代码片段：{page_source}")
                print("❌ 未找到重命名输入框")
                self.take_screenshot("rename_input_not_found")
                raise Exception("未找到重命名输入框")
            
            # 清空并输入新文件名
            input_element.clear()
            input_element.send_keys(filename)
            print(f"✅ 输入新文件名：{filename[:20]}...")
            
        except Exception as e:
            print(f"❌ 输入新文件名失败：{str(e)}")
            self.take_screenshot("input_filename_failure")
            raise
    
    def get_input_filename(self):
        """获取输入框中的文件名"""
        return self.find_element(self.INPUT_NEW_FILENAME).get_attribute('value')
    
    def click_confirm_rename(self):
        """点击确认重命名按钮"""
        try:
            # 尝试不同的确认按钮定位器
            confirm_locators = [
                self.BTN_CONFIRM_RENAME,  # 使用类中定义的定位器
                (By.XPATH, "//button[contains(@class, 'ant-btn-primary') and contains(.//span/text(), '确认')]"),  # 包含确认文本
                (By.XPATH, "//button[contains(@class, 'ant-btn-primary')]"),  # 只根据class定位
                (By.XPATH, "//span[text()='确 认']/parent::button")  # 从文本找到按钮
            ]
            
            for locator in confirm_locators:
                try:
                    button = self.find_element(locator)
                    print(f"找到确认按钮（定位器：{locator}")
                    button.click()
                    print("✅ 点击确认按钮成功")
                    # 等待页面刷新
                    time.sleep(2)
                    return
                except Exception as e:
                    print(f"⚠️ 未找到确认按钮（定位器：{locator}）：{str(e)}")
                    continue
            
            print("❌ 未找到确认按钮")
            self.take_screenshot("confirm_button_not_found")
            raise Exception("未找到确认按钮")
        except Exception as e:
            print(f"❌ 点击确认按钮失败：{str(e)}")
            self.take_screenshot("click_confirm_failure")
            raise
    
    def click_cancel_rename(self):
        """点击取消重命名按钮"""
        try:
            # 尝试不同的取消按钮定位器
            cancel_locators = [
                self.BTN_CANCEL_RENAME,  # 使用类中定义的定位器
                (By.XPATH, "//button[contains(@class, 'ant-btn-default') and contains(.//span/text(), '取消')]"),  # 包含取消文本
                (By.XPATH, "//button[contains(@class, 'ant-btn-default')]"),  # 只根据class定位
                (By.XPATH, "//span[text()='取 消']/parent::button"),  # 从文本找到按钮
                (By.XPATH, "//button[.//span[text()='取 消']]")  # 另一种定位方式
            ]
            
            for locator in cancel_locators:
                try:
                    button = self.find_element(locator)
                    print(f"找到取消按钮（定位器：{locator}")
                    # 滚动到按钮位置
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                    time.sleep(1)
                    # 点击按钮
                    button.click()
                    print("✅ 点击取消按钮成功")
                    # 等待弹窗关闭
                    time.sleep(3)
                    # 尝试点击空白区域，确保弹窗关闭
                    try:
                        self.driver.execute_script("document.body.click();")
                        time.sleep(1)
                    except:
                        pass
                    return
                except Exception as e:
                    print(f"⚠️ 未找到取消按钮（定位器：{locator}）：{str(e)}")
                    continue
            
            print("❌ 未找到取消按钮")
            self.take_screenshot("cancel_button_not_found")
            raise Exception("未找到取消按钮")
        except Exception as e:
            print(f"❌ 点击取消按钮失败：{str(e)}")
            self.take_screenshot("click_cancel_failure")
            raise
    
    def click_close_rename(self):
        """点击关闭重命名弹窗按钮"""
        try:
            # 尝试不同的关闭按钮定位器
            close_locators = [
                self.BTN_CLOSE_RENAME,  # 使用类中定义的定位器
                (By.XPATH, "//button[contains(@class, 'ant-modal-close')]"),  # 标准关闭按钮
                (By.XPATH, "//div[contains(@class, 'ant-modal-header')]//button"),  # 弹窗头部的按钮
                (By.XPATH, "//*[name()='svg' and @data-icon='close']/parent::button"),  # svg的父级按钮
                (By.XPATH, "//button[@aria-label='Close']"),  # 带有aria-label的关闭按钮
                (By.XPATH, "//*[name()='svg' and @data-icon='close']")  # 直接定位svg图标
            ]
            
            for locator in close_locators:
                try:
                    button = self.find_element(locator)
                    print(f"找到关闭按钮（定位器：{locator}")
                    # 滚动到按钮位置
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                    time.sleep(1)
                    # 点击按钮
                    button.click()
                    print("✅ 点击关闭按钮成功")
                    # 等待弹窗关闭
                    time.sleep(3)
                    # 尝试点击空白区域，确保弹窗关闭
                    try:
                        self.driver.execute_script("document.body.click();")
                        time.sleep(1)
                    except:
                        pass
                    return
                except Exception as e:
                    print(f"⚠️ 未找到关闭按钮（定位器：{locator}）：{str(e)}")
                    continue
            
            print("❌ 未找到关闭按钮")
            self.take_screenshot("close_button_not_found")
            raise Exception("未找到关闭按钮")
        except Exception as e:
            print(f"❌ 点击关闭按钮失败：{str(e)}")
            self.take_screenshot("click_close_failure")
            raise
    
    def is_rename_dialog_displayed(self):
        """验证重命名弹窗是否显示"""
        try:
            # 尝试找到输入框，并检查它是否可见
            input_element = self.find_element(self.INPUT_NEW_FILENAME, timeout=2)
            # 检查元素是否可见
            if input_element.is_displayed():
                return True
            else:
                return False
        except:
            return False
    
    def get_file_name_in_list(self):
        """获取文件列表中的文件名"""
        try:
            # 使用新的定位器获取文件名
            file_name_element = self.find_element(self.FILE_NAME_DISPLAY)
            return file_name_element.text
        except Exception as e:
            print(f"⚠️ 获取文件名失败：{str(e)}")
            # 尝试其他定位器
            try:
                file_name_elements = self.find_elements((By.XPATH, "//div[contains(@class, 'ant-table-cell')]//span[contains(@class, 'file-name')]"))
                if file_name_elements:
                    return file_name_elements[0].text
            except:
                pass
            return None