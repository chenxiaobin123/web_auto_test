#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Allure报告打包测试脚本
用于测试新的打包逻辑是否包含启动脚本
"""

import os
import sys
import zipfile

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from run_tests import TestRunner

def test_zip_allure_report():
    """测试Allure报告打包测试"""
    print("=" * 60)
    print("  Allure报告打包测试")
    print("=" * 60)
    print()

    # 创建测试runner
    runner = TestRunner(env="staging")

    # 检查allure-report目录是否存在
    if not os.path.exists(runner.allure_report_dir) or not os.listdir(runner.allure_report_dir):
        print("[警告] allure-report目录为空或不存在")
        print("需要先运行测试生成报告")
        print("现在直接测试打包逻辑...")
        print()

    # 执行打包
    print("[测试] 执行打包Allure报告...")
    zip_path = runner.zip_allure_report()

    if zip_path and os.path.exists(zip_path):
        print(f"[成功] 报告已打包到: {zip_path}")
        print()

        # 检查ZIP文件内容
        print("[检查] 验证ZIP文件内容...")
        with zipfile.ZipFile(zip_path, 'r') as zipf:
            file_list = zipf.namelist()

            print(f"ZIP文件包含 {len(file_list)} 个文件:")

            # 检查关键文件
            required_files = ["start_allure.py", "start_allure.bat", "README.md", "index.html"]
            for req_file in required_files:
                if req_file in file_list:
                    print(f"  ✓ {req_file}")
                else:
                    print(f"  ✗ {req_file} (缺失!)")

            print()
            print("[前10个文件列表]:")
            for f in file_list[:10]:
                print(f"  - {f}")

            print()
            print("=" * 60)
            print("  测试完成！")
            print("=" * 60)
            print()
            print("收件人解压后使用方法:")
            print("1. 解压ZIP文件")
            print("2. 双击运行 start_allure.py 或 start_allure.bat")
            print("3. 浏览器会自动打开报告")
            print()

            return True
    else:
        print("[失败] 打包失败！")
        return False

if __name__ == "__main__":
    success = test_zip_allure_report()
    sys.exit(0 if success else 1)
