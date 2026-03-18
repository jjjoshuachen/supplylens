# 🔍 SupplyLens — AI-Powered Supply Chain Risk Intelligence

**供应链风险智能分析平台**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://supplylens.streamlit.app)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> An end-to-end data analytics platform that combines traditional supply chain analysis with LLM-powered risk intelligence. Upload your supply chain data → get automated risk scoring, interactive visualizations, and AI-generated strategic recommendations powered by Claude.
>
> 一个端到端的数据分析平台，将传统供应链分析与大模型驱动的风险智能相结合。上传供应链数据 → 获得自动风险评分、交互式可视化和Claude AI生成的战略建议。

---

## ✨ Features / 功能特点

| Feature | Description |
|---------|------------|
| 📊 **Risk Scoring Engine** | Composite risk score (0-100) computed from delay, quality, and cost metrics / 基于延迟、质量、成本的综合风险评分引擎 |
| 🗺️ **Interactive Dashboard** | 7+ chart types including world map, treemap, trend lines, and box plots / 7+种交互式图表，包括世界地图、树状图、趋势线 |
| 🤖 **AI Risk Analysis** | Claude API generates executive-level risk reports with quantified recommendations / Claude API生成高管级风险报告和量化建议 |
| 🔮 **What-If Scenarios** | Simulate disruptions (Suez Canal blockage, supplier bankruptcy, demand surge) / 模拟供应链中断情景 |
| 📤 **Custom Data Upload** | Analyze your own CSV/Excel supply chain data / 支持上传自定义数据分析 |
| 🌐 **Bilingual Output** | Full English + Chinese support for reports and UI / 中英双语界面和报告 |

---

## 🛠️ Tech Stack / 技术栈

- **Backend / Data Processing**: Python, Pandas, NumPy
- **Visualization**: Plotly (interactive charts & maps)
- **Frontend**: Streamlit (web application framework)
- **AI/LLM**: Anthropic Claude API (risk analysis & scenario simulation)
- **Deployment**: Streamlit Community Cloud

---

## 🚀 Quick Start / 快速开始

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/supplylens.git
cd supplylens
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run app.py
```

### 4. (Optional) Add your Anthropic API key

Enter your API key in the sidebar to enable real-time Claude AI analysis. Without a key, the app runs with demo AI responses.

获取API密钥：[console.anthropic.com](https://console.anthropic.com/)

---

## 📁 Project Structure / 项目结构

```
supplylens/
├── app.py                  # Main Streamlit application / 主应用程序
├── data_processor.py       # Data cleaning, risk scoring, aggregation / 数据处理与风险评分
├── llm_analyzer.py         # Claude API integration for AI insights / Claude API集成
├── visualizations.py       # Plotly chart generation / 可视化图表生成
├── sample_data/
│   ├── supply_chain_data.csv   # 500-record sample dataset / 示例数据集
│   └── generate_data.py        # Data generation script / 数据生成脚本
├── requirements.txt        # Python dependencies / 依赖包
├── .streamlit/
│   └── config.toml         # Streamlit theme config / 主题配置
└── README.md
```

---

## 📊 Risk Scoring Methodology / 风险评分方法

The composite risk score (0-100) is calculated from three dimensions:

| Dimension | Weight | Metric |
|-----------|--------|--------|
| ⏱️ Delivery Risk | 40% | Delay days vs. 95th percentile baseline |
| 🔍 Quality Risk | 30% | Defect rate vs. 95th percentile baseline |
| 💰 Cost Risk | 30% | Freight-to-order-value ratio |

**Risk Levels:**
- 🟢 **Low** (0-25): On track, no action needed
- 🟡 **Medium** (26-50): Monitor closely
- 🟠 **High** (51-75): Requires mitigation plan
- 🔴 **Critical** (76-100): Immediate action required

---

## 🤖 AI Analysis Architecture / AI分析架构

```
User uploads CSV
       ↓
Data Processing Pipeline
  ├── Clean & validate
  ├── Feature engineering
  └── Compute risk scores
       ↓
Generate structured data summary (JSON)
       ↓
Claude API call with domain-specific system prompt
       ↓
AI-generated risk report with:
  ├── Executive Summary
  ├── Critical Risk Findings (data-backed)
  ├── Supplier Risk Ranking
  ├── Root Cause Analysis
  ├── Actionable Recommendations
  └── Quantified Impact Estimates
```

---

## 🔮 What-If Scenarios / 情景模拟

Built-in scenarios include:
- 🚢 Suez Canal blockage / 苏伊士运河封堵
- 🏭 Key supplier bankruptcy / 关键供应商破产
- 📈 50% demand surge / 需求激增50%
- 🌊 Typhoon disrupts East Asian ports / 台风导致东亚港口停运
- 💹 USD depreciation / 美元贬值

Users can also write custom scenarios in natural language.

---

## 🎯 Use Cases / 应用场景

- **Procurement teams**: Identify high-risk suppliers before contract renewal
- **Supply chain managers**: Monitor delivery performance trends
- **Risk analysts**: Quantify value-at-risk across the supplier network
- **C-suite executives**: Get AI-generated strategic briefings on supply chain health

---

## 📝 About / 关于

This project was built as a demonstration of combining traditional data analytics with modern LLM capabilities for business intelligence applications.

**Author**: Joshua Chen (Junzhou Chen / 陈俊州)
- 🎓 M.Sc. Information Processing Science (Business Analytics), University of Oulu, Finland
- 💼 Former Supply Chain Analyst at COSCO Shipping, Guangzhou
- 📧 [Your Email]
- 🔗 [LinkedIn](#) · [GitHub](#)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
