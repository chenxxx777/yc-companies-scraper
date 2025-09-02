#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Y Combinator 公司爬虫 - 全量版本
使用10个线程爬取所有1000+个公司
"""

import pandas as pd
import time
import json
import re
from datetime import datetime
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class YCombinatorFullScraper:
    def __init__(self, max_workers=10, headless=True):
        self.base_url = "https://www.ycombinator.com"
        self.companies_url = "https://www.ycombinator.com/companies"
        self.companies_data = []
        self.max_workers = max_workers
        self.headless = headless
        self.lock = Lock()
        
        # 为主线程创建一个driver用于获取公司列表
        self.main_driver = self._create_driver()
        
    def _create_driver(self):
        """创建Chrome WebDriver实例"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)
        
    def __del__(self):
        """析构函数，确保关闭浏览器"""
        if hasattr(self, 'main_driver'):
            self.main_driver.quit()
    
    def get_all_companies_list(self):
        """获取所有公司列表 - 完整版本"""
        logger.info("开始获取所有Y Combinator公司列表...")
        
        try:
            self.main_driver.get(self.companies_url)
            time.sleep(5)
            
            wait = WebDriverWait(self.main_driver, 15)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            print("📜 滚动页面加载所有公司...")
            
            # 更彻底的滚动以加载所有内容
            last_height = self.main_driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            max_scrolls = 60  # 增加滚动次数
            no_change_count = 0
            
            while scroll_count < max_scrolls and no_change_count < 5:
                # 滚动到底部
                self.main_driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # 等待新内容加载
                time.sleep(2)
                
                # 计算新的页面高度
                new_height = self.main_driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    no_change_count += 1
                else:
                    no_change_count = 0
                    
                last_height = new_height
                scroll_count += 1
                
                # 每10次滚动显示进度
                if scroll_count % 10 == 0:
                    temp_links = self.main_driver.find_elements(By.TAG_NAME, "a")
                    temp_company_links = []
                    for link in temp_links:
                        try:
                            href = link.get_attribute('href')
                            if href and '/companies/' in href and href != self.companies_url:
                                if not any(x in href for x in ['?', '#', 'batch', 'industry', 'region']):
                                    company_name = href.split('/companies/')[-1]
                                    if company_name and '/' not in company_name:
                                        temp_company_links.append(href)
                        except:
                            continue
                    temp_unique = list(set(temp_company_links))
                    print(f"   滚动进度: {scroll_count}/60, 当前找到 {len(temp_unique)} 个公司")
            
            # 查找所有公司链接
            company_links = []
            all_links = self.main_driver.find_elements(By.TAG_NAME, "a")
            
            for link in all_links:
                try:
                    href = link.get_attribute('href')
                    if href and '/companies/' in href and href != self.companies_url:
                        # 过滤掉非公司页面的链接
                        if not any(x in href for x in ['?', '#', 'batch', 'industry', 'region']):
                            # 确保是单个公司页面
                            company_name = href.split('/companies/')[-1]
                            if company_name and '/' not in company_name:
                                company_links.append(href)
                except:
                    continue
            
            # 去重并排序
            company_links = sorted(list(set(company_links)))
            logger.info(f"找到 {len(company_links)} 个公司链接")
            
            return company_links
            
        except Exception as e:
            logger.error(f"获取公司列表失败: {e}")
            return []
    
    def process_single_company(self, company_url):
        """处理单个公司 - 用于多线程执行"""
        thread_id = threading.current_thread().ident
        
        # 为每个线程创建独立的driver
        driver = self._create_driver()
        
        try:
            company_info = self.get_company_info(driver, company_url)
            if company_info:
                # 线程安全地添加到结果列表
                with self.lock:
                    self.companies_data.append(company_info)
                
                return company_info
            else:
                return None
                
        except Exception as e:
            logger.error(f"[线程{thread_id}] 处理公司时出错 {company_url}: {e}")
            return None
        finally:
            # 确保每个线程的driver都被关闭
            driver.quit()
    
    def get_company_info(self, driver, company_url):
        """获取单个公司信息"""
        try:
            driver.get(company_url)
            time.sleep(2)
            
            company_info = {
                'company_url': company_url,
                'company_name': '',
                'description': '',
                'industry': '',
                'location': '',
                'founded_year': '',
                'team_size': '',
                'batch': '',
                'website': '',
                'jobs_url': '',
                'jobs_count': 0,
                'job_listings': []
            }
            
            # 提取公司名称
            try:
                title = driver.title
                if title and '|' in title:
                    company_name = title.split('|')[0].strip()
                    # 移除描述部分，只保留公司名
                    if ':' in company_name:
                        company_name = company_name.split(':')[0].strip()
                    company_info['company_name'] = company_name
                elif title:
                    company_info['company_name'] = title.strip()
            except:
                pass
            
            # 提取描述
            try:
                desc_elem = driver.find_element(By.CSS_SELECTOR, "meta[name='description']")
                if desc_elem:
                    company_info['description'] = desc_elem.get_attribute('content') or ''
            except:
                pass
            
            # 提取公司详细信息
            try:
                page_text = driver.page_source
                
                # 提取批次信息
                batch_match = re.search(r'(Summer|Winter|Spring|Fall)\s+(\d{4})', page_text)
                if batch_match:
                    company_info['batch'] = f"{batch_match.group(1)} {batch_match.group(2)}"
                
                # 提取位置信息
                location_patterns = [
                    r'<div[^>]*>([^<]*(?:San Francisco|New York|London|Berlin|Toronto|Austin|Seattle|Remote)[^<]*)</div>',
                    r'>([^<]*(?:San Francisco|New York|London|Berlin|Toronto|Austin|Seattle|Remote)[^<]*)<'
                ]
                
                for pattern in location_patterns:
                    match = re.search(pattern, page_text, re.I)
                    if match:
                        location = match.group(1).strip()
                        if location and len(location) < 100:
                            company_info['location'] = location
                            break
            except:
                pass
            
            # 查找招聘信息
            jobs = self.extract_jobs_from_yc_page(driver)
            company_info['job_listings'] = jobs
            company_info['jobs_count'] = len(jobs)
            
            # 如果找到招聘信息，设置招聘页面URL
            if jobs:
                company_info['jobs_url'] = company_url + '/jobs'
            
            return company_info
            
        except Exception as e:
            logger.error(f"获取公司信息失败 {company_url}: {e}")
            return None
    
    def extract_jobs_from_yc_page(self, driver):
        """从YC公司页面直接提取招聘信息"""
        jobs = []
        
        try:
            # 查找 "Jobs at [Company]" 部分
            jobs_sections = driver.find_elements(By.XPATH, "//*[contains(text(), 'Jobs at')]")
            
            if not jobs_sections:
                jobs_sections = driver.find_elements(By.XPATH, "//*[text()='Jobs']")
            
            if jobs_sections:
                # 查找职位信息
                job_title_elements = driver.find_elements(By.CSS_SELECTOR, "h3, h4, h5")
                
                for elem in job_title_elements:
                    try:
                        title_text = elem.text.strip()
                        
                        # 跳过明显不是职位的标题
                        if any(skip in title_text.lower() for skip in [
                            'predictive analytics', 'programs', 'company', 'resources', 
                            'make something people want', 'about', 'what happens'
                        ]):
                            continue
                        
                        # 检查是否是职位标题
                        if any(keyword in title_text.lower() for keyword in [
                            'analyst', 'engineer', 'developer', 'manager', 'designer',
                            'sales', 'marketing', 'coordinator', 'specialist', 'director'
                        ]):
                            job_info = self.extract_job_details_around_element(driver, elem, title_text)
                            if job_info:
                                jobs.append(job_info)
                    except:
                        continue
                
                # 查找包含薪资的元素
                salary_elements = driver.find_elements(By.XPATH, "//*[contains(text(), '$')]")
                
                for elem in salary_elements:
                    try:
                        salary_text = elem.text.strip()
                        
                        if re.match(r'\$[\d,]+\s*-\s*\$[\d,]+', salary_text):
                            job_info = self.extract_job_details_around_element(driver, elem, None, salary_text)
                            if job_info:
                                jobs.append(job_info)
                    except:
                        continue
                
                # 查找"Apply Now"按钮
                apply_buttons = driver.find_elements(By.XPATH, "//*[contains(text(), 'Apply Now')]")
                
                for button in apply_buttons:
                    try:
                        job_info = self.extract_job_details_around_element(driver, button, None)
                        if job_info:
                            jobs.append(job_info)
                    except:
                        continue
            
            # 去重
            unique_jobs = []
            seen_titles = set()
            
            for job in jobs:
                title = job.get('job_title', '').strip()
                if title and title not in seen_titles:
                    seen_titles.add(title)
                    unique_jobs.append(job)
            
            return unique_jobs
            
        except Exception as e:
            logger.warning(f"从YC页面提取招聘信息时出错: {e}")
            return []
    
    def extract_job_details_around_element(self, driver, element, title_text=None, salary_text=None):
        """从元素周围提取职位详细信息"""
        try:
            company_name = driver.title.split('|')[0].strip() if '|' in driver.title else "Unknown"
            if ':' in company_name:
                company_name = company_name.split(':')[0].strip()
            
            job_info = {
                'company_name': company_name,
                'job_title': title_text or '',
                'location': '',
                'job_type': '',
                'department': '',
                'description': '',
                'requirements': '',
                'salary_range': salary_text or '',
                'posted_date': ''
            }
            
            # 获取元素周围的文本内容
            try:
                parent = element.find_element(By.XPATH, "./..")
                parent_text = parent.text
                
                grandparent = parent.find_element(By.XPATH, "./..")
                context_text = grandparent.text
                
            except:
                parent_text = element.text
                context_text = element.text
            
            # 如果没有职位标题，尝试从上下文中提取
            if not job_info['job_title']:
                job_keywords = [
                    r'([A-Za-z\s]+(?:Analyst|Engineer|Developer|Manager|Designer|Sales|Marketing|Coordinator|Specialist|Director))',
                    r'((?:Senior|Junior|Lead|Principal)\s+[A-Za-z\s]+)',
                    r'([A-Za-z\s]+(?:Intern|Associate))'
                ]
                
                for pattern in job_keywords:
                    match = re.search(pattern, context_text, re.I)
                    if match:
                        potential_title = match.group(1).strip()
                        if len(potential_title) < 50:
                            job_info['job_title'] = potential_title
                            break
            
            # 提取位置信息
            location_patterns = [
                r'(Remote|San Francisco|New York|London|Berlin|Toronto|Austin|Seattle)',
                r'US\s*/\s*(Remote)',
                r'(Remote\s*\([^)]+\))'
            ]
            
            for pattern in location_patterns:
                match = re.search(pattern, context_text, re.I)
                if match:
                    job_info['location'] = match.group(1)
                    break
            
            # 提取薪资信息
            if not job_info['salary_range']:
                salary_patterns = [
                    r'\$[\d,]+\s*-\s*\$[\d,]+',
                    r'\$[\d,]+K?\s*-\s*\$?[\d,]+K?'
                ]
                
                for pattern in salary_patterns:
                    match = re.search(pattern, context_text)
                    if match:
                        job_info['salary_range'] = match.group(0)
                        break
            
            # 提取股权信息
            equity_match = re.search(r'([\d.]+%\s*-\s*[\d.]+%)', context_text)
            if equity_match:
                if job_info['salary_range']:
                    job_info['salary_range'] += f" + {equity_match.group(1)} equity"
                else:
                    job_info['salary_range'] = f"{equity_match.group(1)} equity"
            
            # 提取经验要求
            experience_match = re.search(r'(\d+\+?\s*years?)', context_text, re.I)
            if experience_match:
                job_info['requirements'] = f"{experience_match.group(1)} experience"
            
            # 设置描述
            if len(context_text) > 100:
                job_info['description'] = context_text[:200] + "..."
            else:
                job_info['description'] = context_text
            
            # 验证职位信息是否有效
            if job_info['job_title'] and len(job_info['job_title']) > 3:
                return job_info
            
        except Exception as e:
            logger.warning(f"提取职位详细信息时出错: {e}")
        
        return None
    
    def scrape_all(self):
        """并发爬取所有公司信息"""
        logger.info(f"开始全量并发爬取 Y Combinator 公司信息（{self.max_workers} 个线程）...")
        
        try:
            # 获取所有公司列表
            company_links = self.get_all_companies_list()
            
            print(f"\n🚀 开始全量并发爬取 {len(company_links)} 个公司")
            print(f"🔧 使用 {self.max_workers} 个线程并发处理")
            print(f"⏰ 开始时间: {datetime.now().strftime('%H:%M:%S')}")
            print(f"⏱️ 预计用时: {len(company_links) * 3 / self.max_workers / 60:.1f} 分钟")
            print("=" * 70)
            
            start_time = time.time()
            
            # 使用ThreadPoolExecutor进行并发处理
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # 提交所有任务
                future_to_company = {
                    executor.submit(self.process_single_company, company_url): company_url 
                    for company_url in company_links
                }
                
                completed_count = 0
                total_count = len(company_links)
                
                # 处理完成的任务
                for future in as_completed(future_to_company):
                    company_url = future_to_company[future]
                    completed_count += 1
                    
                    try:
                        result = future.result()
                        if result:
                            print(f"\n✅ [{completed_count}/{total_count}] 完成: {result['company_name']}")
                            print(f"   网址: {result['company_url']}")
                            print(f"   招聘职位: {result['jobs_count']} 个")
                            
                            if result['job_listings']:
                                print("   职位详情:")
                                for job in result['job_listings']:
                                    salary_info = f" | 💰 {job['salary_range']}" if job['salary_range'] else ""
                                    location_info = f" | 📍 {job['location']}" if job['location'] else ""
                                    print(f"     • {job['job_title']}{salary_info}{location_info}")
                            
                            # 实时统计
                            current_total_jobs = sum(c['jobs_count'] for c in self.companies_data)
                            companies_with_jobs = len([c for c in self.companies_data if c['jobs_count'] > 0])
                            elapsed_time = time.time() - start_time
                            remaining_time = (elapsed_time / completed_count) * (total_count - completed_count) / 60
                            
                            print(f"   📊 当前统计: {companies_with_jobs} 家公司有招聘, 总计 {current_total_jobs} 个职位")
                            print(f"   ⏱️ 剩余时间: 约 {remaining_time:.1f} 分钟")
                            
                        else:
                            print(f"\n⏭️  [{completed_count}/{total_count}] 跳过: {company_url.split('/')[-1]}")
                            
                    except Exception as e:
                        print(f"\n❌ [{completed_count}/{total_count}] 错误: {company_url.split('/')[-1]} - {str(e)[:50]}...")
            
            # 最终统计
            total_jobs = sum(c['jobs_count'] for c in self.companies_data)
            companies_with_jobs = len([c for c in self.companies_data if c['jobs_count'] > 0])
            total_time = (time.time() - start_time) / 60
            
            print("\n" + "=" * 70)
            print("🎉 全量并发爬取完成！")
            print(f"⏰ 完成时间: {datetime.now().strftime('%H:%M:%S')}")
            print(f"⏱️ 总用时: {total_time:.1f} 分钟")
            print(f"📊 最终统计:")
            print(f"   • 总公司数量: {len(self.companies_data)}")
            print(f"   • 有招聘信息的公司: {companies_with_jobs} 家")
            print(f"   • 总招聘职位数量: {total_jobs} 个")
            print(f"   • 平均每家公司职位数: {total_jobs/len(self.companies_data):.1f} 个")
            print(f"   • 招聘率: {companies_with_jobs/len(self.companies_data)*100:.1f}%")
            print("=" * 70)
            
            logger.info(f"全量并发爬取完成，共获取 {len(self.companies_data)} 个公司信息")
            logger.info(f"总招聘职位数量: {total_jobs}")
            logger.info(f"有招聘信息的公司数量: {companies_with_jobs}")
            
            return self.companies_data
            
        finally:
            # 确保关闭主driver
            self.main_driver.quit()
    
    def export_to_excel(self, filename=None):
        """导出数据到Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ycombinator_companies_full_{timestamp}.xlsx"
        
        logger.info(f"正在导出数据到 {filename}...")
        
        # 创建Excel写入器
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # 公司基本信息
            companies_df = pd.DataFrame([
                {
                    '公司名称': company['company_name'],
                    '公司网址': company['company_url'],
                    '描述': company['description'],
                    '行业': company['industry'],
                    '位置': company['location'],
                    '批次': company.get('batch', ''),
                    '成立年份': company['founded_year'],
                    '团队规模': company['team_size'],
                    '官方网站': company.get('website', ''),
                    '招聘页面': company['jobs_url'],
                    '招聘职位数量': company['jobs_count']
                }
                for company in self.companies_data
            ])
            companies_df.to_excel(writer, sheet_name='公司信息', index=False)
            
            # 招聘信息
            all_jobs = []
            for company in self.companies_data:
                for job in company['job_listings']:
                    all_jobs.append(job)
            
            if all_jobs:
                jobs_df = pd.DataFrame(all_jobs)
                # 确保order_id等字段保存为字符串格式 [[memory:7484869]]
                for col in jobs_df.columns:
                    if 'id' in col.lower():
                        jobs_df[col] = jobs_df[col].astype(str)
                jobs_df.to_excel(writer, sheet_name='招聘信息', index=False)
            
            # 统计信息
            stats_data = {
                '统计项目': [
                    '总公司数量',
                    '有招聘信息的公司数量',
                    '总招聘职位数量',
                    '平均每个公司职位数量',
                    '招聘率(%)',
                    '爬取时间'
                ],
                '数值': [
                    len(self.companies_data),
                    len([c for c in self.companies_data if c['jobs_count'] > 0]),
                    sum(c['jobs_count'] for c in self.companies_data),
                    round(sum(c['jobs_count'] for c in self.companies_data) / len(self.companies_data), 2) if self.companies_data else 0,
                    round(len([c for c in self.companies_data if c['jobs_count'] > 0]) / len(self.companies_data) * 100, 2) if self.companies_data else 0,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ]
            }
            stats_df = pd.DataFrame(stats_data)
            stats_df.to_excel(writer, sheet_name='统计信息', index=False)
        
        logger.info(f"数据已成功导出到 {filename}")
        return filename

def main():
    """主函数"""
    # 创建全量并发爬虫实例（10个线程）
    scraper = YCombinatorFullScraper(max_workers=10, headless=True)
    
    # 爬取所有公司数据
    companies_data = scraper.scrape_all()
    
    if companies_data:
        # 导出到Excel
        filename = scraper.export_to_excel()
        print(f"\n🎉 全量爬取完成！数据已保存到: {filename}")
        print(f"📊 共爬取了 {len(companies_data)} 个公司信息")
        print(f"💼 总招聘职位数量: {sum(c['jobs_count'] for c in companies_data)}")
        
        # 显示有招聘信息的公司
        companies_with_jobs = [c for c in companies_data if c['jobs_count'] > 0]
        print(f"🏢 有招聘信息的公司数量: {len(companies_with_jobs)}")
        
        if companies_with_jobs:
            print(f"\n📋 招聘最多的前10家公司:")
            sorted_companies = sorted(companies_with_jobs, key=lambda x: x['jobs_count'], reverse=True)
            for i, company in enumerate(sorted_companies[:10], 1):
                print(f"  {i:2d}. {company['company_name']}: {company['jobs_count']} 个职位")
    else:
        print("❌ 爬取失败，未获取到数据")

if __name__ == "__main__":
    main()
