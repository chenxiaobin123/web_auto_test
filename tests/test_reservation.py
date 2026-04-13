
"""
金塑E管家预约演示页面类
功能：处理预约演示表单的打开、信息输入、提交及结果校验
核心优化：适配页面实际行为（空值红字提示、字数超限仅限制输入），提升定位器稳定性
"""
# 导入pytest测试框架，这是用来组织和运行测试用例的工具
import pytest
# 导入Selenium的超时异常（页面元素没找到时会触发）和驱动异常（浏览器驱动出问题时触发）
from selenium.common.exceptions import TimeoutException, WebDriverException
# 导入Selenium的显式等待工具，用来主动等页面元素加载完成
from selenium.webdriver.support.wait import WebDriverWait
# 导入Selenium的预期条件工具，用来判断元素是否可见、存在等状态
from selenium.webdriver.support import expected_conditions as EC

# 导入自定义的预约演示页面类，里面封装了页面上的按钮、输入框操作
from ..pages.reservation_page import ReservationPage
# 导入自定义的配置工具，用来读取配置文件
from ..utils.config_utils import get_config
# 导入自定义的日志工具，用来记录测试过程中的信息
from ..utils.logger_utils import logger


# ====================== 配置读取 ======================
config = get_config() or {}
test_data = config.get('test_data', {})

# ====================== 预约演示测试数据 ======================
# 从配置文件读取预约演示模块的测试数据
reservation_data = test_data.get('reservation', {})
RESERVATION_TEST_DATA = reservation_data.get('test_data', [
    # 用例1：企业名称为空，验证必填校验（页面会显示"请输入企业名称"的红字提示）
    ("", "测试联系人", "13800138000", "测试需求", "请输入企业名称", "企业名称为空校验"),
    # 用例2：需求描述输入501字，验证字数限制（页面不会提示，只会限制输入，实际长度≤500）
    ("金塑测试企业", "测试联系人", "13800138000", "a"*501, 500, "需求描述字数限制"),
    # 用例3：所有字段填完整，验证提交成功（页面会显示"提交成功"提示）
    ("金塑测试企业", "测试联系人", "13800138000", "演示订单管理功能", "提交成功", "预约演示提交成功"),
])


# 定义测试类，所有预约演示的测试用例都放在这个类里
@pytest.mark.nondestructive  # 加上这个标记，避免测试被跳过
class TestReservation:
    """预约演示模块的测试类，包含所有预约表单相关的测试用例"""

    # 前置条件方法，标记为auto use=True表示每个测试用例执行前都会自动运行它
    @pytest.fixture(autouse=True)
    def setup(self, driver):
        """测试前置操作：初始化页面、打开预约表单"""
        # 把contest.py里的浏览器驱动保存到当前类的属性中，方便后续使用
        self.driver = driver
        # 初始化预约演示页面类，传入浏览器驱动
        self.reservation_page = ReservationPage(driver)
        # 调用页面类的方法，打开预约表单页面
        self.reservation_page.open_reservation_form()
        # 初始化短时间等待对象（最多等15秒），用来等页面提示信息
        self.wait_short = WebDriverWait(driver, 15)
        # 把日志工具保存到当前类的属性中
        self.logger = logger
        # 输出日志，说明前置条件已经准备好
        self.logger.info("前置准备完成：表单已加载，可开始测试")

    # 标记为预约演示模块的测试用例，方便筛选执行；同时用参数化装饰器，把测试数据传给用例
    @pytest.mark.reservation
    @pytest.mark.parametrize("company,contact,phone,demand,expected,case_desc", RESERVATION_TEST_DATA)
    def test_reservation_form(self, company, contact, phone, demand, expected, case_desc):
        """测试预约表单的核心场景：必填校验、字数限制、提交成功"""
        # 输出日志，分隔测试用例，方便查看
        self.logger.info("="*60)
        # 输出日志，说明当前执行的是哪个用例
        self.logger.info(f"开始测试：{case_desc}")
        self.logger.info("="*60)

        try:
            # 调用页面类的方法，输入预约信息（企业名称、联系人等）
            self.reservation_page.input_reservation_info(company, contact, phone, demand)
            # 输出日志，记录输入的信息
            self.logger.info(f"输入信息：企业={company}，联系人={contact}，电话={phone}，原始需求长度={len(demand)}")

            # 处理“需求描述字数限制”的用例（这个场景页面没有提示，只需要检查输入长度）
            if case_desc == "需求描述字数限制":
                # 调用页面类的方法，获取需求描述的实际输入长度
                actual_length = self.reservation_page.get_demand_length()
                # 输出日志，记录实际长度
                self.logger.info(f"需求描述实际输入长度：{actual_length}")
                # 检查实际长度是否≤预期的500字
                assert actual_length <= expected, f"字数限制失败：预期≤{expected}字，实际{actual_length}字"
                # 输出日志，说明用例通过
                self.logger.info(f"✅ 测试通过：{case_desc}")
                # 这个用例不需要后续的提交操作，直接返回
                return

            # 其他用例（必填校验、提交成功）：点击提交按钮
            self.reservation_page.click_submit()
            # 输出日志，说明提交按钮已点击
            self.logger.info("提交按钮已点击，等待反馈提示")

            # 处理“必填校验”（有红字提示）和“提交成功”（有成功提示）的用例
            if "请输入" in str(expected):  # 判断是必填校验的用例
                # 主动等待错误提示元素可见（最多等15秒）
                self.wait_short.until(EC.visibility_of_element_located(self.reservation_page.TEXT_ERROR))
                # 调用页面类的方法，获取错误提示文本
                error_msg = self.reservation_page.get_error_msg()
                # 输出日志，记录获取到的错误提示
                self.logger.info(f"获取到的错误提示：{error_msg}")
                # 检查错误提示是否包含预期的文本
                assert expected in error_msg, f"校验失败：预期「{expected}」，实际「{error_msg}」"
            else:  # 判断是提交成功的用例
                # 主动等待成功提示元素存在（最多等15秒）
                self.wait_short.until(EC.presence_of_element_located(self.reservation_page.TEXT_SUCCESS))
                # 调用页面类的方法，获取成功提示文本
                success_msg = self.reservation_page.get_success_msg()
                # 检查成功提示是否包含预期的文本
                assert expected in success_msg, f"提交失败：预期「{expected}」，实际「{success_msg}」"

            # 输出日志，说明用例通过
            self.logger.info(f"✅ 测试通过：{case_desc}")

        # 捕获超时异常（页面元素没加载出来时触发）
        except TimeoutException:
            # 调用页面类的方法，截图保存（文件名包含用例描述）
            self.reservation_page.take_screenshot(f"reservation_{case_desc}_timeout")
            # 输出错误日志
            self.logger.error(f"❌ 超时：{case_desc}的提示信息未出现")
            # 抛出异常，让pytest标记用例为失败
            raise
        # 捕获浏览器驱动异常（比如浏览器没打开时触发）
        except WebDriverException as e:
            # 截图保存
            self.reservation_page.take_screenshot(f"reservation_{case_desc}_driver_err")
            # 输出错误日志
            self.logger.error(f"❌ 驱动异常：{str(e)}")
            # 抛出异常
            raise
        # 捕获断言失败异常（检查结果不符合预期时触发）
        except AssertionError as e:
            # 截图保存
            self.reservation_page.take_screenshot(f"reservation_{case_desc}_assert_fail")
            # 输出错误日志
            self.logger.error(f"❌ 断言失败：{str(e)}")
            # 抛出异常
            raise
        # 捕获其他未知异常
        except Exception as e:
            # 截图保存
            self.reservation_page.take_screenshot(f"reservation_{case_desc}_fail")
            # 输出错误日志
            self.logger.error(f"❌ 测试失败：{str(e)}")
            # 抛出异常
            raise