# Kioxia (铠侠) - 财务分析与 HTML 生成专项规则

## 1. 公司概况与代码
- **公司名称**：Kioxia Holdings Corporation (铠侠 / 前东芝存储)
- **股票代码**：`KXIAY` (ADR) / 东京证券交易所
- **所属行业**：半导体制造 / NAND Flash 闪存 / BiCS 3D 闪存
- **HTML 报告路径**：`KXIAY/kxiay_financial_analysis.html`

---

## 2. 币种与汇率规则
- **原始披露币种**：日元 (JPY / 億円 百亿日元)。
- **单位标准化**：所有金额统一转换为 **亿美元 (100 Million USD)**，EPS 为美元 ($)。
- **汇率标准**：采用季度平均汇率 (USD/JPY) 折算损益表，期末汇率折算资产负债表。

---

## 3. 必须包含的特定科目与指标
- **NAND Flash Bit Shipment Growth (QoQ)** (位出货量环比增幅)
- **NAND ASP Growth in JPY & USD (QoQ)** (以日元及美元计价的平均售价增幅)
- **SSD / Enterprise Storage vs Smart Devices / Retail Revenue Mix** (企业级存储与移动设备结构)
- **Free Cash Flow & Capital Expenditures (自由现金流与资本开支)**
