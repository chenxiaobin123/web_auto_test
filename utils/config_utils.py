"""
配置工具类
读取和管理配置文件，支持多环境配置
"""
import yaml
import os

class ConfigUtils:
    """配置工具类"""

    @staticmethod
    def get_config(config_file="config.yaml", env=None):
        """
        读取配置文件并选择指定环境
        :param config_file: 配置文件名
        :param env: 环境名称（staging/production），如果为None则使用默认环境
        :return: 配置字典
        """
        config_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            '../config',
            config_file
        )

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                full_config = yaml.safe_load(f)

            # 如果没有指定环境，尝试从环境变量获取，否则使用默认环境
            if env is None:
                env = os.environ.get('TEST_ENV', full_config.get('default_env', 'staging'))

            # 检查是否有多环境配置
            if 'environments' in full_config and env in full_config['environments']:
                env_config = full_config['environments'][env]
                
                # 将环境配置合并到顶层配置，保持向后兼容
                merged_config = full_config.copy()
                merged_config['test_env'] = {
                    'base_url': env_config.get('base_url'),
                    'browser': env_config.get('browser'),
                    'headless': env_config.get('headless'),
                    'implicit_wait': env_config.get('implicit_wait')
                }
                merged_config['test_data'] = env_config.get('test_data', {})
                merged_config['current_env'] = env
                
                return merged_config
            
            # 如果没有多环境配置，直接返回完整配置
            return full_config

        except FileNotFoundError:
            raise FileNotFoundError(f"配置文件 {config_path} 未找到")
        except Exception as e:
            raise Exception(f"读取配置文件失败: {str(e)}")

# 全局配置实例（初始化为None，通过pytest fixture或手动设置后才会加载）
_config = None

def get_config(env=None):
    """
    获取配置的快捷方法
    :param env: 环境名称（可选）
    :return: 配置字典
    """
    global _config
    if _config is None or env is not None:
        _config = ConfigUtils.get_config(env=env)
    return _config

def set_config_env(env):
    """
    设置当前环境
    :param env: 环境名称（staging/production）
    """
    global _config
    _config = ConfigUtils.get_config(env=env)