以下是专为新手整理的 **Selenium元素定位速查表**，包含8种定位方式的核心用法、示例和注意事项，可直接复制到项目中作为工具文档复用：


### Selenium元素定位速查表
#### 核心原则：优先用简单、稳定的定位方式（ID > NAME > CLASS > XPath/CSS）


| 定位方式               | 语法模板                          | 适用场景                                  | 示例（以登录页为例）                          | 注意事项                                  |
|------------------------|-----------------------------------|-------------------------------------------|-----------------------------------------------|-------------------------------------------|
| **1. By.ID**           | `(By.ID, "元素id属性值")`         | 元素有唯一`id`（最推荐，效率最高）        | `USERNAME_INPUT = (By.ID, "username")`        | `id`通常唯一，优先使用                     |
| **2. By.NAME**         | `(By.NAME, "元素name属性值")`     | 表单元素（输入框、复选框等）              | `PASSWORD_INPUT = (By.NAME, "password")`      | `name`可能重复，需确认唯一性              |
| **3. By.CLASS_NAME**   | `(By.CLASS_NAME, "元素class值")`  | 元素有单个`class`属性（无空格）           | `LOGIN_BTN = (By.CLASS_NAME, "login-btn")`    | `class`含空格时，只能用其中一个（如`btn`） |
| **4. By.TAG_NAME**     | `(By.TAG_NAME, "HTML标签名")`     | 批量定位同类元素（如所有图片、输入框）    | `ALL_INPUTS = (By.TAG_NAME, "input")`         | 标签名通常不唯一，适合统计数量            |
| **5. By.LINK_TEXT**    | `(By.LINK_TEXT, "链接完整文本")`  | `<a>`标签链接，文本完全匹配              | `FORGOT_LINK = (By.LINK_TEXT, "忘记密码")`    | 只用于链接，文本必须完全一致              |
| **6. By.PARTIAL_LINK_TEXT** | `(By.PARTIAL_LINK_TEXT, "链接部分文本")` | 链接文本较长，只需匹配部分内容          | `REGISTER_LINK = (By.PARTIAL_LINK_TEXT, "注册")` | 模糊匹配，注意避免匹配到多个元素          |
| **7. By.XPATH**        | 见下方详细示例                    | 复杂场景（无id/name、层级关系、文本定位） | 见下方详细示例                                | 灵活但效率较低，避免绝对路径（/div[1]/div[2]） |
| **8. By.CSS_SELECTOR** | 见下方详细示例                    | 复杂场景（效率高于XPath）                | 见下方详细示例                                | 语法简洁，适合前端开发者熟悉的场景        |


#### 7. By.XPATH 详细用法（最灵活）
| 场景                | 语法示例                                  | 说明                                  |
|---------------------|-------------------------------------------|---------------------------------------|
| 1. 属性定位         | `//标签名[@属性='值']`                    | `//button[@id='submit-btn']`          | 定位id为submit-btn的button             |
| 2. 文本定位         | `//标签名[text()='完整文本']`              | `//span[text()='确定']`               | 定位文本为“确定”的span                 |
| 3. 模糊属性         | `//标签名[contains(@属性, '部分值')]`      | `//input[contains(@placeholder, '手机号')]` | 定位placeholder含“手机号”的input       |
| 4. 层级定位         | `//父标签//子标签`                        | `//form//input[@name='username']`     | 定位form下name为username的input        |
| 5. 索引定位         | `//标签名[index]`（索引从1开始）           | `//ul//li[2]`                         | 定位ul下的第2个li                      |


#### 8. By.CSS_SELECTOR 详细用法（高效）
| 场景                | 语法示例                                  | 说明                                  |
|---------------------|-------------------------------------------|---------------------------------------|
| 1. id定位           | `#id值`                                   | `#username`                           | 等价于By.ID("username")                |
| 2. class定位        | `.class值`                                 | `.login-btn`                          | 等价于By.CLASS_NAME("login-btn")       |
| 3. 属性定位         | `标签名[属性='值']`                        | `input[name='password']`              | 定位name为password的input              |
| 4. 层级定位         | `父选择器 子选择器`（空格表示后代）        | `div .error-tips`                     | 定位div下class为error-tips的元素       |
| 5. 伪类定位         | `标签名:伪类`                             | `li:first-child`                      | 定位第一个li元素                       |

1. **避免绝对路径**：如`//div[1]/div[2]/button`，页面结构一变就失效，改用相对路径+属性（如`//button[text()='登录']`）。
2. **class含空格时**：不要直接用`By.CLASS_NAME`（如`class="btn primary"`），改用`By.CSS_SELECTOR(".btn.primary")`或XPath。
3. **动态id处理**：若id带随机数（如`id="user_12345"`），用`contains`模糊匹配：`//div[contains(@id, 'user_')]`。
4. **元素未加载**：定位前加等待（`WebDriverWait`），避免直接`find_element`导致超时。

！