#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查Excel文件内容的工具脚本
"""

import pandas as pd
import os
import glob
from datetime import datetime

def check_excel_file(filename=None):
    """检查Excel文件内容"""
    if not filename:
        # 自动查找最新的Excel文件
        excel_files = glob.glob("ycombinator_companies_*.xlsx")
        if not excel_files:
            print("❌ 未找到任何Excel文件")
            return
        
        # 按修改时间排序，选择最新的
        excel_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        filename = excel_files[0]
        print(f"📁 自动选择最新文件: {filename}")
    
    try:
        # 读取Excel文件
        excel_file = pd.ExcelFile(filename)
        print(f"Excel文件: {filename}")
        print(f"工作表: {excel_file.sheet_names}")
        print("=" * 50)
        
        # 检查公司信息表
        if '公司信息' in excel_file.sheet_names:
            companies_df = pd.read_excel(filename, sheet_name='公司信息')
            print(f"公司信息表: {len(companies_df)} 行")
            print(f"列名: {list(companies_df.columns)}")
            print()
            
            # 显示前5个公司
            if len(companies_df) > 0:
                print("前5个公司:")
                display_cols = ['公司名称', '招聘职位数量']
                available_cols = [col for col in display_cols if col in companies_df.columns]
                if available_cols:
                    print(companies_df[available_cols].head())
                print()
        
        # 检查招聘信息表
        if '招聘信息' in excel_file.sheet_names:
            jobs_df = pd.read_excel(filename, sheet_name='招聘信息')
            print(f"招聘信息表: {len(jobs_df)} 行")
            print(f"列名: {list(jobs_df.columns)}")
            print()
            
            # 显示前5个职位
            if len(jobs_df) > 0:
                print("前5个职位:")
                display_cols = ['company_name', 'job_title', 'location']
                available_cols = [col for col in display_cols if col in jobs_df.columns]
                if available_cols:
                    print(jobs_df[available_cols].head())
                print()
        
        # 检查统计信息表
        if '统计信息' in excel_file.sheet_names:
            stats_df = pd.read_excel(filename, sheet_name='统计信息')
            print("统计信息:")
            if len(stats_df) > 0:
                for _, row in stats_df.iterrows():
                    if len(row) >= 2:
                        print(f"  {row.iloc[0]}: {row.iloc[1]}")
            print()
        
    except Exception as e:
        print(f"❌ 检查文件时出错: {e}")

if __name__ == "__main__":
    # 自动查找最新文件
    check_excel_file()
