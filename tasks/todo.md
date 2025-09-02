# Y Combinator 公司爬虫项目

## 任务描述
爬取 https://www.ycombinator.com/companies 上面的所有公司名单，并且获取他们正在招聘的岗位信息，整理成excel发给我。

## 已完成的工作

### ✅ 创建了三个版本的爬虫程序

1. **基础版本** (`ycombinator_scraper.py`)
   - 使用 requests + BeautifulSoup
   - 适合静态网页内容
   - 速度较快，资源占用少

2. **高级版本** (`ycombinator_scraper_advanced.py`)
   - 使用 Selenium WebDriver
   - 适合动态加载的内容
   - 需要手动安装 Chrome 驱动

3. **简化版本** (`ycombinator_scraper_simple.py`) ⭐推荐
   - 使用 Selenium + webdriver-manager
   - 自动管理 Chrome 驱动
   - 最适合大多数用户使用

### ✅ 功能特点

- 爬取 Y Combinator 公司列表
- 获取每个公司的基本信息（名称、描述、行业、位置等）
- 自动查找招聘页面链接
- 爬取招聘职位信息
- 导出到 Excel 文件，包含多个工作表：
  - 公司信息
  - 招聘信息
  - 统计信息

### ✅ 项目文件

- `requirements.txt` - 依赖包列表
- `README.md` - 详细使用说明
- 三个爬虫程序文件

## 使用方法

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行爬虫（推荐使用简化版本）：
```bash
python ycombinator_scraper_simple.py
```

3. 程序会自动生成 Excel 文件，文件名格式：`ycombinator_companies_simple_YYYYMMDD_HHMMSS.xlsx`

## 注意事项

- 程序设置了适当的延迟以避免被网站封禁
- 可以修改 `max_companies` 参数来控制爬取的公司数量
- 需要稳定的网络连接和 Chrome 浏览器
- 建议先爬取少量公司进行测试

## 下一步

- [ ] 测试爬虫程序
- [ ] 根据实际运行结果优化代码
- [ ] 如果需要，可以增加更多数据字段
- [ ] 考虑添加数据清洗和验证功能
