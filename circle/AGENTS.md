# Circle (USDC 发行方) - 财务分析与 HTML 生成专项规则

## 1. 公司概况与代码
- **公司名称**：Circle Internet Financial (Circle)
- **业务属性**：全球第二大合规美元稳定币 USDC 发行与储备金管理 / Web3 支付基础设施
- **HTML 报告路径**：`circle/circle_financial_analysis.html`

---

## 2. 必须包含的稳定币特定财务指标

### A. 稳定币储备与利差指标
1. **Reserve Income (储备金利息收入)** [来源于高质量短期美国国债与现金储备生息]
2. **Distribution and Transaction Costs (分发与交易成本)** [付给生态合作方如 Coinbase 的分成]
3. **Revenue Less Distribution Costs (RLDC)** [收入减去分发成本，核心毛利差]
4. **RLDC Margin (RLDC 利差率)** [RLDC / 总收入]
5. **Adjusted EBITDA (调整后 EBITDA)** [EBITDA / RLDC 转化率]
6. **Reserve Return Rate (年化储备收益率)**

### B. 稳定币流通与平台留存
- **USDC in Circulation (期末流通 USDC 规模)**
- **Average USDC in Circulation (当期日均流通 USDC 规模)**
- **USDC on Platform (Circle 平台内 USDC 留存规模)**
- **USDC on Platform Daily Weighted % (平台内 USDC 日加权占比)**

### C. 资产负债表隔离与监管合规
- **Segregated Cash & Treasuries for Token Holders (为稳定币持有人隔离存放的储备资产)**
- **Deposits from Token Holders (对代币持有人的法定存款负债)**
