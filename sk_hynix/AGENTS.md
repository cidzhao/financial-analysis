# SK Hynix (SK 海力士) - 财务分析与 HTML 生成专项规则

## 1. 公司概况与代码
- **公司名称**：SK hynix Inc. (SK 海力士)
- **股票代码**：`000660.KS` (KRX)
- **所属行业**：半导体制造 / 存储芯片 (HBM, DRAM, NAND Flash, eSSD)
- **HTML 报告路径**：`sk_hynix/sk_hynix_financial_analysis.html`

---

## 2. 币种与汇率折算规则
- **原始披露币种**：韩元 (KRW / 십억원 十亿韩元)。
- **单位标准化**：所有金额在 HTML 中统一转换为 **亿美元 (100 Million USD)**，EPS 为美元 ($)。
- **悬停提示 (data-tip)**：所有数值单元格必须包含 `data-tip` 属性，展示原始韩元金额（如 `79,319 십억원` 或 `132,735 KRW`）。
- **汇率标准**：
  - 利润表科目：采用季度平均汇率 (USD/KRW)。
  - 资产负债表科目：采用季度期末汇率 (USD/KRW)。
  - 附注中必须注明当期各季度的具体折算汇率。

---

## 3. 必须包含的特定科目与指标

### A. 利润表与非营业损益桥接 (Income Statement & Bridge)
1. **Revenue (营业收入)**
2. **Cost of Goods Sold (营业成本)**
3. **Gross Profit (毛利润)**
4. **SG&A Expenses (销售与管理费用)** [注明含研发费用]
5. **Operating Profit (营业利润)**
6. **Depreciation & Amortization (折旧与摊销)**
7. **EBITDA (息税折旧摊销前利润)** [= 营业利润 + 折旧与摊销]
8. **Net Financial Profit/Loss (净金融损益)**
9. **Net F/X Transaction & Translation P/L (净外汇交易与折算损益)**
10. **Jointly Controlled Entities & Associates (联营及合营企业损益)**
11. **Others Non-Operating (其他非营业损益)** [★必须重点标注：包含战略持股铠侠 Kioxia 股权的公允价值变动估值收益，以及可交换债 (EB) 衍生品评估损益]
12. **Income Before Tax (税前利润)**
13. **Tax Expense / Benefit (所得税费用)**
14. **Net Profit (净利润)**

### B. 资产负债表细项与杠杆 (Balance Sheet & Leverage)
1. **Cash & Cash Equivalents (现金及等价物)** [含短期金融资产]
2. **Accounts Receivables (应收账款)**
3. **Inventories (存货)**
4. **Current Assets (流动资产总额)**
5. **Property, Plant & Equipment (固定资产)** [厂房与先进设备]
6. **Intangible Assets (无形资产)**
7. **Non-Current Assets (非流动资产总额)**
8. **Total Assets (总资产)**
9. **Short-term Borrowings (短期借款)**
10. **Current Portion of Long-term Borrowings (一年内到期长期借款)**
11. **Bonds (应付公司债券)**
12. **Long-term Borrowings (长期借款)**
13. **Interest-bearing Debt (有息负债总计)** [短期借款 + 一年内到期借款 + 债券 + 长期借款]
14. **Total Liabilities (总负债)**
15. **Total Shareholders' Equity (股东权益总额)**
16. **Debt-to-Equity Ratio (有息负债率)**
17. **Net Debt-to-Equity Ratio (净有息负债率)**

### C. 行业核心驱动指标 (Industry Drivers)
- **DRAM Bit Growth (QoQ)** (DRAM 位出货量环比增幅)
- **DRAM ASP (QoQ)** (DRAM 平均售价环比增幅)
- **NAND Bit Growth (QoQ)** (NAND 位出货量环比增幅)
- **NAND ASP (QoQ)** (NAND 平均售价环比增幅)
- **HBM / eSSD 业务亮点与产品结构**

---

## 4. 关键分析注意事项
- **Net Profit 与 EBITDA 偏离解释**：当净利润由于铠侠（Kioxia）估值收益大幅超过 EBITDA 时，必须在脚注和讨论中详细阐明其非现金会计重估属性。
