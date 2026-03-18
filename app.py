"""
🔍 SupplyLens — AI-Powered Supply Chain Risk Intelligence Platform
供应链风险智能分析平台

An end-to-end data analytics + LLM application that analyzes supply chain data,
computes risk scores, visualizes patterns, and generates AI-powered insights
using Claude API.

Author: Joshua Chen (Junzhou Chen)
Tech Stack: Python, Streamlit, Pandas, Plotly, Anthropic Claude API
"""
import streamlit as st
import pandas as pd
from pathlib import Path

from data_processor import (
    load_and_clean, compute_risk_scores, get_supplier_summary,
    get_route_summary, get_risk_event_analysis, get_monthly_trend,
    generate_data_summary,
)
from llm_analyzer import analyze_risks, analyze_whatif, get_demo_response
from visualizations import (
    risk_distribution_chart, supplier_risk_bar, delay_by_risk_event,
    monthly_trend_chart, country_risk_map, risk_score_histogram,
    value_at_risk_treemap,
)

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="SupplyLens | Supply Chain Risk Intelligence",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #1B4F72, #2E86C1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-top: -8px;
        margin-bottom: 24px;
    }
    .metric-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 16px 20px;
        border-left: 4px solid #2E86C1;
    }
    .risk-critical { border-left-color: #C0392B; }
    .risk-high { border-left-color: #E67E22; }
    .risk-medium { border-left-color: #F39C12; }
    .risk-low { border-left-color: #27AE60; }
    div[data-testid="stMetric"] {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 12px 16px;
        border-left: 4px solid #2E86C1;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://em-content.zobj.net/source/twitter/376/magnifying-glass-tilted-left_1f50d.png", width=60)
    st.markdown("## SupplyLens")
    st.markdown("*AI-Powered Risk Intelligence*")
    st.markdown("---")
    
    # API Key input
    api_key = st.text_input(
        "🔑 Anthropic API Key",
        type="password",
        help="Enter your Anthropic API key to enable AI analysis. Get one at console.anthropic.com",
        placeholder="sk-ant-api03-..."
    )
    
    if not api_key:
        st.info("💡 No API key? The app works with demo AI responses. Add a key for real-time Claude analysis.")
    
    st.markdown("---")
    
    # Language selector
    language = st.selectbox(
        "🌐 AI Report Language / 报告语言",
        options=["bilingual", "english", "chinese"],
        format_func=lambda x: {"bilingual": "Bilingual / 双语", "english": "English", "chinese": "中文"}[x],
    )
    
    st.markdown("---")
    
    # Data upload
    st.markdown("### 📂 Data Source / 数据源")
    data_source = st.radio(
        "Choose data source:",
        options=["sample", "upload"],
        format_func=lambda x: {"sample": "📦 Sample Data (500 records)", "upload": "📤 Upload Your CSV"}[x],
    )
    
    uploaded_file = None
    if data_source == "upload":
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel",
            type=["csv", "xlsx"],
            help="Upload your supply chain data. Required columns: supplier_name, delay_days, order_value_usd",
        )
    
    st.markdown("---")
    st.markdown(
        "Built with ❤️ by **Joshua Chen**  \n"
        "Powered by [Anthropic Claude](https://anthropic.com) + Streamlit  \n"
        "[GitHub](https://github.com/joshuachen) · [LinkedIn](#)"
    )


# ─────────────────────────────────────────────
# Load Data
# ─────────────────────────────────────────────
@st.cache_data
def load_sample_data():
    path = Path(__file__).parent / "sample_data" / "supply_chain_data.csv"
    df = pd.read_csv(path)
    df['order_date'] = pd.to_datetime(df['order_date'])
    return df

try:
    if data_source == "upload" and uploaded_file is not None:
        df_raw = load_and_clean(uploaded_file)
        st.sidebar.success(f"✅ Loaded {len(df_raw)} records")
    else:
        df_raw = load_sample_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Process data
df = compute_risk_scores(df_raw)


# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
st.markdown('<p class="main-header">🔍 SupplyLens</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-Powered Supply Chain Risk Intelligence Platform / 供应链风险智能分析平台</p>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# KPI Row
# ─────────────────────────────────────────────
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("📦 Total Orders / 总订单", f"{len(df):,}")
with col2:
    otd = df['on_time_delivery'].mean() * 100 if 'on_time_delivery' in df.columns else 0
    st.metric("🕐 On-Time Rate / 准时率", f"{otd:.1f}%",
              delta=f"{otd - 85:.1f}% vs benchmark" if otd < 85 else f"+{otd - 85:.1f}%")
with col3:
    avg_risk = df['risk_score'].mean() if 'risk_score' in df.columns else 0
    st.metric("⚠️ Avg Risk Score / 平均风险", f"{avg_risk:.1f}/100")
with col4:
    avg_delay = df['delay_days'].mean() if 'delay_days' in df.columns else 0
    st.metric("📅 Avg Delay / 平均延迟", f"{avg_delay:.1f} days")
with col5:
    total_val = df['order_value_usd'].sum() if 'order_value_usd' in df.columns else 0
    st.metric("💰 Total Value / 总金额", f"${total_val:,.0f}")


# ─────────────────────────────────────────────
# Tab Layout
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Risk Dashboard / 风险仪表盘",
    "🏢 Supplier Analysis / 供应商分析",
    "🤖 AI Insights / AI智能分析",
    "🔮 What-If Scenarios / 情景模拟",
])


# ─── Tab 1: Risk Dashboard ───────────────────
with tab1:
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.plotly_chart(risk_distribution_chart(df), use_container_width=True)
    with row1_col2:
        st.plotly_chart(risk_score_histogram(df), use_container_width=True)
    
    row2_col1, row2_col2 = st.columns(2)
    
    with row2_col1:
        monthly = get_monthly_trend(df)
        st.plotly_chart(monthly_trend_chart(monthly), use_container_width=True)
    with row2_col2:
        st.plotly_chart(delay_by_risk_event(df), use_container_width=True)
    
    # World map
    st.plotly_chart(country_risk_map(df), use_container_width=True)


# ─── Tab 2: Supplier Analysis ────────────────
with tab2:
    st.plotly_chart(supplier_risk_bar(df), use_container_width=True)
    
    col_left, col_right = st.columns([1.2, 1])
    
    with col_left:
        st.markdown("### 📋 Supplier Summary Table / 供应商汇总表")
        supplier_df = get_supplier_summary(df)
        
        # Highlight high-risk suppliers
        st.dataframe(
            supplier_df.style.background_gradient(
                subset=['avg_risk_score'], cmap='YlOrRd'
            ).format({
                'avg_delay': '{:.1f}',
                'avg_risk_score': '{:.1f}',
                'total_value': '${:,.0f}',
                'on_time_rate': '{:.1f}%',
                'avg_defect_rate': '{:.2f}%',
            }),
            use_container_width=True,
            height=420,
        )
    
    with col_right:
        st.plotly_chart(value_at_risk_treemap(df), use_container_width=True)
    
    # Route analysis
    route_df = get_route_summary(df)
    if not route_df.empty:
        st.markdown("### 🚢 Shipping Route Risk / 航线风险分析")
        st.dataframe(
            route_df.style.background_gradient(
                subset=['avg_risk_score'], cmap='YlOrRd'
            ).format({
                'avg_delay': '{:.1f}',
                'avg_risk_score': '{:.1f}',
                'total_freight': '${:,.0f}',
            }),
            use_container_width=True,
        )


# ─── Tab 3: AI Insights ──────────────────────
with tab3:
    st.markdown("### 🤖 AI-Powered Risk Analysis Report / AI风险分析报告")
    st.markdown("*Powered by Anthropic Claude — Generates actionable insights from your data*")
    
    if st.button("🚀 Generate AI Report / 生成AI报告", type="primary", use_container_width=True):
        data_summary = generate_data_summary(df)
        
        with st.spinner("🧠 Claude is analyzing your supply chain data... / Claude正在分析您的供应链数据..."):
            if api_key:
                report = analyze_risks(data_summary, api_key, language)
            else:
                report = get_demo_response()
        
        st.markdown("---")
        st.markdown(report)
        
        # Download button
        st.download_button(
            label="📥 Download Report / 下载报告",
            data=report,
            file_name="supplylens_risk_report.md",
            mime="text/markdown",
        )
    
    # Risk event deep dive
    st.markdown("---")
    st.markdown("### 📈 Risk Event Impact Analysis / 风险事件影响分析")
    risk_events_df = get_risk_event_analysis(df)
    if not risk_events_df.empty:
        st.dataframe(
            risk_events_df.style.background_gradient(
                subset=['total_value_at_risk'], cmap='Reds'
            ).format({
                'avg_delay_impact': '{:.1f} days',
                'avg_risk_score': '{:.1f}',
                'total_value_at_risk': '${:,.0f}',
            }),
            use_container_width=True,
        )


# ─── Tab 4: What-If Scenarios ────────────────
with tab4:
    st.markdown("### 🔮 What-If Scenario Analysis / 假设情景分析")
    st.markdown("*Ask Claude to simulate supply chain disruption scenarios / 让Claude模拟供应链中断情景*")
    
    # Pre-built scenarios
    scenario_options = {
        "Custom / 自定义": "",
        "🚢 Suez Canal blockage for 2 weeks / 苏伊士运河封堵2周": "The Suez Canal is blocked for 2 weeks. How does this affect our supply chain?",
        "🏭 Top supplier goes bankrupt / 最大供应商破产": "Our highest-volume supplier suddenly goes bankrupt and stops all deliveries.",
        "📈 50% demand surge / 需求激增50%": "We experience an unexpected 50% surge in demand across all product categories.",
        "🌊 Typhoon disrupts East Asian ports / 台风导致东亚港口停运": "A major typhoon shuts down ports in China, Japan, and South Korea for 10 days.",
        "💹 USD weakens 15% / 美元贬值15%": "The US dollar weakens by 15% against major Asian currencies, affecting procurement costs.",
    }
    
    selected_scenario = st.selectbox("Select a scenario / 选择情景:", options=list(scenario_options.keys()))
    
    if selected_scenario == "Custom / 自定义":
        scenario_text = st.text_area(
            "Describe your scenario / 描述你的情景:",
            placeholder="e.g., What if we switch all China suppliers to Vietnam? / 如果我们把所有中国供应商换成越南的会怎样？",
            height=100,
        )
    else:
        scenario_text = scenario_options[selected_scenario]
        st.info(f"**Scenario / 情景:** {scenario_text}")
    
    if st.button("🔮 Run Analysis / 运行分析", type="primary", disabled=not scenario_text):
        data_summary = generate_data_summary(df)
        
        with st.spinner("🧠 Claude is simulating this scenario... / Claude正在模拟此情景..."):
            if api_key:
                result = analyze_whatif(data_summary, scenario_text, api_key)
            else:
                result = f"""## 🔮 Scenario Analysis / 情景分析

**Scenario:** {scenario_text}

> ⚠️ *This is a demo. Add your Anthropic API key in the sidebar for real AI-powered scenario analysis.*
> ⚠️ *这是演示模式。请在侧边栏添加API密钥以获取真实AI分析。*

### Estimated Impact / 预计影响
- **Delay increase:** +5-12 days average across affected routes
- **Cost impact:** +8-15% freight cost increase
- **Suppliers affected:** 3-5 major suppliers

### Recommended Actions / 建议措施
1. Activate backup suppliers immediately
2. Re-route through alternative corridors
3. Increase safety stock for critical components
"""
        
        st.markdown("---")
        st.markdown(result)


# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#999; font-size:0.85rem;'>"
    "SupplyLens v1.0 | Built by Joshua Chen | "
    "Powered by Anthropic Claude + Streamlit + Plotly<br>"
    "供应链风险智能分析平台 © 2026"
    "</div>",
    unsafe_allow_html=True,
)
