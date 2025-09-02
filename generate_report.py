#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成Y Combinator公司招聘信息详细报告
"""

import pandas as pd
import os
import glob
from datetime import datetime

def generate_detailed_report(filename=None):
    """生成详细的招聘信息报告"""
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
        print("=" * 60)
        print("Y COMBINATOR 公司招聘信息报告")
        print("=" * 60)
        
        # 读取Excel文件
        excel_file = pd.ExcelFile(filename)
        
        # 读取公司信息
        if '公司信息' in excel_file.sheet_names:
            companies_df = pd.read_excel(filename, sheet_name='公司信息')
            
            # 基本统计
            total_companies = len(companies_df)
            companies_with_jobs = len(companies_df[companies_df['招聘职位数量'] > 0])
            total_jobs = companies_df['招聘职位数量'].sum()
            avg_jobs = total_jobs / total_companies if total_companies > 0 else 0
            
            print(f"📊 基本统计:")
            print(f"  • 总公司数量: {total_companies}")
            print(f"  • 有招聘信息的公司数量: {companies_with_jobs}")
            print(f"  • 总招聘职位数量: {total_jobs}")
            print(f"  • 平均每个公司职位数量: {avg_jobs:.2f}")
            print(f"  • 爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print()
            
            # 正在招聘的公司
            companies_with_jobs_df = companies_df[companies_df['招聘职位数量'] > 0].copy()
            companies_with_jobs_df = companies_with_jobs_df.sort_values('招聘职位数量', ascending=False)
            
            print(f"🏢 正在招聘的公司 ({companies_with_jobs} 家):")
            print("-" * 50)
            print()
            
            # 显示前20家有招聘信息的公司
            for idx, company in companies_with_jobs_df.head(20).iterrows():
                print(f"📋 {company['公司名称']}")
                print(f"   网址: {company['公司网址']}")
                
                # 描述信息
                if '描述' in company and pd.notna(company['描述']):
                    desc = str(company['描述'])
                    if len(desc) > 100:
                        desc = desc[:100] + "..."
                    print(f"   描述: {desc}")
                
                # 位置信息
                if '位置' in company and pd.notna(company['位置']):
                    print(f"   位置: {company['位置']}")
                
                # 批次信息
                if '批次' in company and pd.notna(company['批次']):
                    print(f"   批次: {company['批次']}")
                
                print(f"   💼 招聘职位 ({company['招聘职位数量']} 个):")
                
                # 读取招聘信息表获取具体职位
                if '招聘信息' in excel_file.sheet_names:
                    jobs_df = pd.read_excel(filename, sheet_name='招聘信息')
                    company_jobs = jobs_df[jobs_df['company_name'] == company['公司名称']]
                    
                    if len(company_jobs) > 0:
                        for _, job in company_jobs.iterrows():
                            job_info = f"     • {job['job_title']}"
                            
                            # 添加薪资信息
                            if 'salary_range' in job and pd.notna(job['salary_range']):
                                job_info += f" | 💰 {job['salary_range']}"
                            
                            # 添加地点信息
                            if 'location' in job and pd.notna(job['location']):
                                job_info += f" | 📍 {job['location']}"
                            
                            print(job_info)
                    else:
                        print("     • 职位详情未找到")
                
                print()
            
            # 如果公司数量超过20家，显示更多统计
            if companies_with_jobs > 20:
                print(f"... 还有 {companies_with_jobs - 20} 家公司正在招聘")
                print()
            
            # 薪资分析
            if '招聘信息' in excel_file.sheet_names:
                jobs_df = pd.read_excel(filename, sheet_name='招聘信息')
                
                # 有薪资信息的职位
                jobs_with_salary = jobs_df[jobs_df['salary_range'].notna() & (jobs_df['salary_range'] != '')]
                
                print("💰 薪资分析:")
                print("-" * 30)
                print(f"  • 有薪资信息的职位: {len(jobs_with_salary)} 个")
                print()
                
                if len(jobs_with_salary) > 0:
                    print("  薪资范围示例:")
                    for _, job in jobs_with_salary.head(10).iterrows():
                        print(f"    - {job['job_title']}: {job['salary_range']}")
                    print()
                
                # 工作地点分析
                jobs_with_location = jobs_df[jobs_df['location'].notna() & (jobs_df['location'] != '')]
                
                print("📍 工作地点分析:")
                print("-" * 30)
                print(f"  • 有地点信息的职位: {len(jobs_with_location)} 个")
                print()
                
                if len(jobs_with_location) > 0:
                    location_counts = jobs_with_location['location'].value_counts()
                    print("  热门工作地点:")
                    for location, count in location_counts.head(10).items():
                        print(f"    - {location}: {count} 个职位")
                    print()
                
                # 职位类型分析
                print("💼 职位类型分析:")
                print("-" * 30)
                
                # 简单的职位类型分类
                engineer_keywords = ['engineer', 'developer', 'programmer', 'coder']
                manager_keywords = ['manager', 'director', 'lead', 'head']
                sales_keywords = ['sales', 'account', 'business']
                product_keywords = ['product', 'pm', 'designer']
                data_keywords = ['data', 'analyst', 'scientist']
                design_keywords = ['designer', 'ui', 'ux', 'creative']
                marketing_keywords = ['marketing', 'growth', 'brand']
                ops_keywords = ['operations', 'ops', 'coordinator']
                
                job_types = {
                    '工程师': 0,
                    '经理': 0,
                    '销售': 0,
                    '产品': 0,
                    '数据': 0,
                    '设计': 0,
                    '营销': 0,
                    '运营': 0
                }
                
                for _, job in jobs_df.iterrows():
                    title = str(job['job_title']).lower()
                    
                    if any(keyword in title for keyword in engineer_keywords):
                        job_types['工程师'] += 1
                    elif any(keyword in title for keyword in manager_keywords):
                        job_types['经理'] += 1
                    elif any(keyword in title for keyword in sales_keywords):
                        job_types['销售'] += 1
                    elif any(keyword in title for keyword in product_keywords):
                        job_types['产品'] += 1
                    elif any(keyword in title for keyword in data_keywords):
                        job_types['数据'] += 1
                    elif any(keyword in title for keyword in design_keywords):
                        job_types['设计'] += 1
                    elif any(keyword in title for keyword in marketing_keywords):
                        job_types['营销'] += 1
                    elif any(keyword in title for keyword in ops_keywords):
                        job_types['运营'] += 1
                
                print("  职位类型分布:")
                for job_type, count in job_types.items():
                    if count > 0:
                        print(f"    - {job_type}: {count} 个职位")
                print()
        
        print(f"📅 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ 生成报告时出错: {e}")

if __name__ == "__main__":
    # 自动查找最新文件
    generate_detailed_report()
