"""
SupplyLens - Visualization Module
供应链数据可视化模块

All chart generation functions using Plotly for interactive visualizations.
"""
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np


# Color palette - professional supply chain theme
COLORS = {
    "primary": "#1B4F72",
    "secondary": "#2E86C1",
    "accent": "#E74C3C",
    "success": "#27AE60",
    "warning": "#F39C12",
    "danger": "#C0392B",
    "bg": "#F8F9FA",
    "text": "#2C3E50",
}

RISK_COLORS = {
    "Low": "#27AE60",
    "Medium": "#F39C12",
    "High": "#E67E22",
    "Critical": "#C0392B",
}

PLOTLY_TEMPLATE = "plotly_white"


def risk_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Risk level distribution donut chart. 风险等级分布环形图。"""
    counts = df['risk_level'].value_counts().reindex(['Low', 'Medium', 'High', 'Critical']).fillna(0)
    
    fig = go.Figure(data=[go.Pie(
        labels=counts.index,
        values=counts.values,
        hole=0.5,
        marker_colors=[RISK_COLORS.get(l, "#999") for l in counts.index],
        textinfo='label+percent',
        textfont_size=13,
    )])
    fig.update_layout(
        title="Risk Level Distribution / 风险等级分布",
        template=PLOTLY_TEMPLATE,
        height=380,
        margin=dict(t=50, b=20, l=20, r=20),
        showlegend=True,
        legend=dict(orientation="h", y=-0.1),
    )
    return fig


def supplier_risk_bar(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of supplier avg risk scores. 供应商风险评分排名。"""
    supplier_risk = df.groupby('supplier_name')['risk_score'].mean().sort_values(ascending=True)
    
    colors = ['#C0392B' if v > 50 else '#F39C12' if v > 30 else '#27AE60' for v in supplier_risk.values]
    
    fig = go.Figure(go.Bar(
        x=supplier_risk.values,
        y=supplier_risk.index,
        orientation='h',
        marker_color=colors,
        text=[f"{v:.1f}" for v in supplier_risk.values],
        textposition='outside',
    ))
    fig.update_layout(
        title="Supplier Risk Ranking / 供应商风险排名",
        xaxis_title="Average Risk Score / 平均风险评分",
        template=PLOTLY_TEMPLATE,
        height=max(350, len(supplier_risk) * 40),
        margin=dict(t=50, b=40, l=180, r=40),
    )
    return fig


def delay_by_risk_event(df: pd.DataFrame) -> go.Figure:
    """Box plot of delays by risk event type. 各类风险事件的延迟分布。"""
    df_events = df[df['risk_event'] != 'None'].copy()
    
    order = df_events.groupby('risk_event')['delay_days'].median().sort_values(ascending=False).index
    
    fig = px.box(
        df_events,
        x='risk_event',
        y='delay_days',
        color='risk_event',
        category_orders={"risk_event": list(order)},
    )
    fig.update_layout(
        title="Delay Distribution by Risk Event / 各风险事件延迟分布",
        xaxis_title="Risk Event / 风险事件",
        yaxis_title="Delay (Days) / 延迟天数",
        template=PLOTLY_TEMPLATE,
        height=420,
        showlegend=False,
        margin=dict(t=50, b=80),
    )
    fig.update_xaxes(tickangle=-35)
    return fig


def monthly_trend_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """Dual-axis line chart: delay trend + on-time rate. 月度趋势双轴折线图。"""
    if monthly_df.empty:
        return go.Figure()
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Scatter(
            x=monthly_df['month'], y=monthly_df['avg_delay'],
            name="Avg Delay (days)", mode='lines+markers',
            line=dict(color=COLORS['accent'], width=2.5),
            marker=dict(size=7),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_df['month'], y=monthly_df['on_time_rate'],
            name="On-Time Rate (%)", mode='lines+markers',
            line=dict(color=COLORS['success'], width=2.5, dash='dot'),
            marker=dict(size=7),
        ),
        secondary_y=True,
    )
    
    fig.update_layout(
        title="Monthly Trend: Delay & On-Time Rate / 月度趋势：延迟与准时率",
        template=PLOTLY_TEMPLATE,
        height=400,
        margin=dict(t=50, b=40),
        legend=dict(orientation="h", y=1.12),
    )
    fig.update_yaxes(title_text="Avg Delay (Days)", secondary_y=False)
    fig.update_yaxes(title_text="On-Time Rate (%)", secondary_y=True)
    
    return fig


def country_risk_map(df: pd.DataFrame) -> go.Figure:
    """Choropleth map showing risk by supplier country. 供应商国家风险地图。"""
    if 'supplier_country' not in df.columns:
        return go.Figure()
    
    country_risk = df.groupby('supplier_country').agg(
        avg_risk=('risk_score', 'mean'),
        total_orders=('order_id', 'count'),
    ).reset_index()
    
    # Map country names to ISO codes
    country_iso = {
        "China": "CHN", "Germany": "DEU", "India": "IND", "Brazil": "BRA",
        "Japan": "JPN", "USA": "USA", "Netherlands": "NLD", "Turkey": "TUR",
        "South Korea": "KOR", "Finland": "FIN", "Vietnam": "VNM",
    }
    country_risk['iso_alpha'] = country_risk['supplier_country'].map(country_iso)
    
    fig = px.choropleth(
        country_risk,
        locations='iso_alpha',
        color='avg_risk',
        hover_name='supplier_country',
        hover_data={'total_orders': True, 'avg_risk': ':.1f'},
        color_continuous_scale='YlOrRd',
        labels={'avg_risk': 'Risk Score'},
    )
    fig.update_layout(
        title="Supplier Country Risk Map / 供应商国家风险地图",
        template=PLOTLY_TEMPLATE,
        height=420,
        margin=dict(t=50, b=20, l=10, r=10),
        geo=dict(showframe=False, showcoastlines=True, projection_type='natural earth'),
    )
    return fig


def risk_score_histogram(df: pd.DataFrame) -> go.Figure:
    """Histogram of risk scores with threshold lines. 风险评分分布直方图。"""
    fig = go.Figure()
    
    fig.add_trace(go.Histogram(
        x=df['risk_score'],
        nbinsx=30,
        marker_color=COLORS['secondary'],
        opacity=0.8,
        name="Orders",
    ))
    
    # Threshold lines
    for threshold, label, color in [(25, "Low/Med", "#27AE60"), (50, "Med/High", "#F39C12"), (75, "High/Crit", "#C0392B")]:
        fig.add_vline(x=threshold, line_dash="dash", line_color=color, line_width=1.5,
                      annotation_text=label, annotation_position="top")
    
    fig.update_layout(
        title="Risk Score Distribution / 风险评分分布",
        xaxis_title="Risk Score / 风险评分",
        yaxis_title="Count / 数量",
        template=PLOTLY_TEMPLATE,
        height=370,
        margin=dict(t=50, b=40),
    )
    return fig


def value_at_risk_treemap(df: pd.DataFrame) -> go.Figure:
    """Treemap of value-at-risk by supplier and risk level. 风险价值树状图。"""
    if 'risk_level' not in df.columns:
        return go.Figure()
    
    df_high = df[df['risk_level'].isin(['High', 'Critical'])].copy()
    if df_high.empty:
        return go.Figure()
    
    grouped = df_high.groupby(['supplier_name', 'risk_level']).agg(
        value_at_risk=('order_value_usd', 'sum'),
        count=('order_id', 'count'),
    ).reset_index()
    
    fig = px.treemap(
        grouped,
        path=['risk_level', 'supplier_name'],
        values='value_at_risk',
        color='risk_level',
        color_discrete_map=RISK_COLORS,
        hover_data={'count': True, 'value_at_risk': ':,.0f'},
    )
    fig.update_layout(
        title="Value at Risk by Supplier / 各供应商风险敞口",
        template=PLOTLY_TEMPLATE,
        height=450,
        margin=dict(t=50, b=20),
    )
    return fig
