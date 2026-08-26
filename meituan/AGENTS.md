# Meituan (美团) - 财务分析与 HTML 生成专项规则

## 1. 公司概况与代码
- **公司名称**：Meituan (美团)
- **股票代码**：`3690.HK` (HKEX)
- **所属行业**：本地生活服务 / 即时零售 (外卖/闪购) / 到店酒旅 / 社区电商
- **HTML 报告路径**：`meituan/meituan_financial_analysis.html`

---

## 2. 币种与汇率规则
- **原始披露币种**：人民币 (RMB / 亿元)。
- **单位标准化**：所有金额统一转换为 **亿美元 (100 Million USD)**，EPS 为美元 ($)。
- **汇率标准**：采用季度平均汇率 (USD/RMB) 折算损益表。

---

## 3. 必须包含的特定科目与两大分部

### A. 核心本地商业 vs 新业务 (Segments)
1. **Core Local Commerce (核心本地商业)**：
   - *餐饮外卖 (Food Delivery)*
   - *美团闪购 (Meituan Instashopping)*
   - *到店、酒店及旅游 (In-store, hotel & travel)*
   - *核心本地商业营业利润与营业利润率 (Operating Margin)*
2. **New Initiatives (新业务)**：
   - *美团优选 (Meituan Select)*, 快驴, 小象超市, 共享单车等。
   - *新业务营业亏损 (Operating Loss) 及减亏进展*

### B. 核心运营与现金流
- **即时配送交易笔数与客单价变动**
- **经营活动产生的现金流量净额**
