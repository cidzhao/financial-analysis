# McDonald's 季度财报与分析

- 报告入口：`mcdonald_financial_analysis.html`。页面独立运行，不依赖外部字体或脚本。
- 覆盖：2023 Q3—2026 Q3，最近 13 个已披露季度；编制日 2026-12-25。
- `reports/`：13 份 McDonald's 官方季度业绩公告 HTML，10 份完整 10-Q 和 3 份全年 10-K；每份申报文件同时保留 HTML、PDF。共 39 份原始文件。
- `sources_manifest.json`：各文件的原始来源、实际下载地址、申报日期、accession、大小和 SHA-256。
- `financial_data.json`：全部季度数据、单位、逐项来源和计算公式、36 项收益桥接核对。
- `extracted_tables.json`：业绩公告表格的机器可读抽取。

## 来源及边界

原始业绩公告优先从 McDonald's 官方 MediaRoom 下载。2026 Q3 时 MediaRoom 返回 HTTP 403，该季公告改从 SEC Exhibit 99.1 归档。SEC 和公司 PDF 域名对直接下载返回 HTTP 403，因此完整申报文件从公开 EDGAR 镜像取回；来源清单保留 SEC 标准链接、真实下载地址和 SHA-256，没有把镜像冒充原始主机。2026 Q3 10-Q 同时列示单季与九个月累计现金流，抽取脚本沿用既有方法取单季列。

Q4 没有独立 10-Q，使用全年 10-K 补足资产负债表与现金流。Q4 利润、稀释 EPS 来自 Q4 公告；Q4 现金流及总折旧摊销为全年减前三季度累计。Q4 基本 EPS 和基本股数未获得独立季度披露值，显示缺失，不由全年 EPS 相减反推。

以可见财务报表数值为主，inline XBRL 用于辅助定位与核对。部分年度文件的租赁负债 XBRL 标签包含维度或与可见报表不一致，因此资产负债项目从财务报表主表的当期列提取。数据保持各期当时披露口径；百万美元四舍五入允许收益桥接差异不超过约 100 万美元。

金额内部为百万美元，页面转为亿美元；EPS 为美元，股数为百万股。同店销售指标为同比百分比，变动以百分点展示。经营租赁负债与借款分列；负净资产时负债权益比为 N/M。没有单列的数据保留 null。

## 重新生成

在工作区根目录运行（Python 3 需要 BeautifulSoup，PDF 校验需要 pypdf）：

```sh
python3 McDonald/fetch_reports.py
python3 McDonald/fetch_filings.py
python3 McDonald/extract_financials.py
python3 McDonald/generate_html_report.py
python3 McDonald/validate_report.py
```

数据截至日期和季度清单为本次快照。增加未来季度时，先核实官方披露与 SEC accession，更新下载范围和页面日期，不把尚未披露的季度写成实际业绩。
