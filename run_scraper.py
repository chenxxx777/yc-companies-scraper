#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Y Combinator 爬虫启动脚本
"""

import os
import sys
import subprocess

def main():
    """主启动函数"""
    print("🚀 Y Combinator 公司招聘信息爬虫")
    print("=" * 50)
    print()
    
    # 检查虚拟环境
    if not os.path.exists("venv"):
        print("❌ 虚拟环境不存在，正在创建...")
        try:
            subprocess.run(["python3", "-m", "venv", "venv"], check=True)
            print("✅ 虚拟环境创建成功")
        except Exception as e:
            print(f"❌ 创建虚拟环境失败: {e}")
            return
    else:
        print("✅ 虚拟环境已存在")
    
    # 激活虚拟环境并安装依赖
    print("\n📦 正在安装/更新依赖...")
    try:
        if os.name == 'nt':  # Windows
            subprocess.run(["venv\\Scripts\\pip", "install", "-r", "requirements.txt"], check=True)
        else:  # macOS/Linux
            subprocess.run(["venv/bin/pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ 依赖安装完成")
    except Exception as e:
        print(f"❌ 依赖安装失败: {e}")
        return
    
    print("\n🎯 请选择运行模式:")
    print("1. 🚀 全量爬取 (推荐) - 爬取所有1000+个公司")
    print("2. 🔄 并发爬取 - 可配置线程数")
    print("3. 📊 检查Excel文件")
    print("4. 📋 生成详细报告")
    print("5. ❌ 退出")
    
    while True:
        try:
            choice = input("\n请输入选择 (1-5): ").strip()
            
            if choice == "1":
                print("\n🚀 启动全量爬取...")
                if os.name == 'nt':  # Windows
                    subprocess.run(["venv\\Scripts\\python", "ycombinator_scraper_full.py"])
                else:  # macOS/Linux
                    subprocess.run(["venv/bin/python", "ycombinator_scraper_full.py"])
                break
                
            elif choice == "2":
                print("\n🔄 启动并发爬取...")
                if os.name == 'nt':  # Windows
                    subprocess.run(["venv\\Scripts\\python", "ycombinator_scraper_concurrent.py"])
                else:  # macOS/Linux
                    subprocess.run(["venv/bin/python", "ycombinator_scraper_concurrent.py"])
                break
                
            elif choice == "3":
                print("\n📊 检查Excel文件...")
                if os.name == 'nt':  # Windows
                    subprocess.run(["venv\\Scripts\\python", "check_excel.py"])
                else:  # macOS/Linux
                    subprocess.run(["venv/bin/python", "check_excel.py"])
                break
                
            elif choice == "4":
                print("\n📋 生成详细报告...")
                if os.name == 'nt':  # Windows
                    subprocess.run(["venv\\Scripts\\python", "generate_report.py"])
                else:  # macOS/Linux
                    subprocess.run(["venv/bin/python", "generate_report.py"])
                break
                
            elif choice == "5":
                print("\n👋 再见！")
                return
                
            else:
                print("❌ 无效选择，请输入1-5")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，再见！")
            return
        except Exception as e:
            print(f"❌ 运行出错: {e}")
            break
    
    print("\n✅ 任务完成！")
    print("📁 生成的文件:")
    
    # 显示生成的Excel文件
    excel_files = [f for f in os.listdir(".") if f.endswith(".xlsx")]
    if excel_files:
        for file in excel_files:
            size = os.path.getsize(file) / 1024  # KB
            print(f"  • {file} ({size:.1f} KB)")
    else:
        print("  • 未找到Excel文件")
    
    print("\n💡 提示:")
    print("  • 使用 'python run_scraper.py' 重新运行")
    print("  • 查看 CLAUDE.md 了解详细使用方法")
    print("  • 生成的Excel文件包含完整的公司信息和招聘数据")

if __name__ == "__main__":
    main()
