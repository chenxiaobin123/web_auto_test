"""
首页 - 封装首页相关的页面操作
"""
from selenium.webdriver.common.by import By
from ..pages.base_page import BasePage


class HomePage(BasePage):
    """首页类"""

    # 页面元素定位
    USER_INFO = (By.ID, "userInfo")
    LOGOUT_BUTTON = (By.ID, "logoutBtn")
    DASHBOARD_TITLE = (By.ID, "dashboardTitle")
    MENU_ITEMS = (By.CSS_SELECTOR, ".menu-item")

    def __init__(self, driver):
        """
        初始化首页
        :param driver: WebDriver实例
        """
        super().__init__(driver)
        self.logger.info("初始化首页")

    def get_username(self):
        """
        获取当前登录用户名
        :return: 用户名
        """
        return self.get_text(self.USER_INFO)

    def click_logout(self):
        """点击退出按钮"""
        self.click(self.LOGOUT_BUTTON)

    def get_dashboard_title(self):
        """
        获取仪表盘标题
        :return: 标题文本
        """
        return self.get_text(self.DASHBOARD_TITLE)

    def get_menu_items(self):
        """
        获取菜单列表
        :return: 菜单项文本列表
        """
        elements = self.find_elements(self.MENU_ITEMS)
        return [element.text for element in elements]

    def is_home_page_displayed(self):
        """
        判断首页是否显示
        :return: True if displayed, False otherwise
        """
        try:
            self.find_element(self.DASHBOARD_TITLE)
            return True
        except:
            return False

    def get_text(self, USER_INFO):
        pass