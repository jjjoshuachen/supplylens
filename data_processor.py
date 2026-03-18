"""
SupplyLens - Data Processing Module
供应链数据处理与分析引擎

Handles: data loading, cleaning, feature engineering, risk scoring, and aggregation.
"""
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any


def load_and_clean(file) -> pd.DataFrame:
    """Load CSV/Excel and perform basic cleaning. 加载并清洗数据。"""
    if hasattr(file, 'name') and file.name.endswith('.xlsx'):
        df = pd.read_excel(file)
    else:
        df = pd.read_csv(file)
    
    # Standardize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    
    # Drop fully empty rows/cols
    df = df.dropna(how='all').dropna(axis=1, how='all')
    
    # Parse dates if present
    for col in df.columns:
        if 'date' in col:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except Exception:
                pass
    
    return df


def compute_risk_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute composite risk score per row based on available metrics.
    根据延迟、缺陷率、货运成本比等指标计算综合风险评分 (0-100)。
    """
    df = df.copy()
    scores = pd.DataFrame(index=df.index)
    
    # Delay risk (0-40 points)
    if 'delay_days' in df.columns:
        max_delay = df['delay_days'].quantile(0.95) if df['delay_days'].max() > 0 else 30
        scores['delay_risk'] = (df['delay_days'].clip(0, max_delay) / max_delay * 40).round(1)
    
    # Quality risk (0-30 points)
    if 'defect_rate_pct' in df.columns:
        max_defect = df['defect_rate_pct'].quantile(0.95) if df['defect_rate_pct'].max() > 0 else 5
        scores['quality_risk'] = (df['defect_rate_pct'].clip(0, max_defect) / max_defect * 30).round(1)
    
    # Cost risk (0-30 points) - freight cost as % of order value
    if 'freight_cost_usd' in df.columns and 'order_value_usd' in df.columns:
        freight_ratio = df['freight_cost_usd'] / df['order_value_usd'].replace(0, np.nan)
        max_ratio = freight_ratio.quantile(0.95) if freight_ratio.max() > 0 else 0.15
        scores['cost_risk'] = (freight_ratio.clip(0, max_ratio) / max_ratio * 30).round(1)
    
    df['risk_score'] = scores.sum(axis=1).clip(0, 100).round(1)
    df['risk_level'] = pd.cut(
        df['risk_score'], bins=[0, 25, 50, 75, 100],
        labels=['Low', 'Medium', 'High', 'Critical'],
        include_lowest=True
    )
    
    return df


def get_supplier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate metrics per supplier for ranking.
    按供应商汇总关键指标，用于排名和对比。
    """
    agg = df.groupby('supplier_name').agg(
        total_orders=('order_id', 'count'),
        avg_delay=('delay_days', 'mean'),
        max_delay=('delay_days', 'max'),
        on_time_rate=('on_time_delivery', 'mean'),
        avg_defect_rate=('defect_rate_pct', 'mean'),
        total_value=('order_value_usd', 'sum'),
        avg_risk_score=('risk_score', 'mean'),
    ).round(2)
    
    agg['on_time_rate'] = (agg['on_time_rate'] * 100).round(1)
    agg = agg.sort_values('avg_risk_score', ascending=False)
    
    return agg.reset_index()


def get_route_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate metrics per shipping route. 按航线汇总。"""
    if 'shipping_route' not in df.columns:
        return pd.DataFrame()
    
    agg = df.groupby('shipping_route').agg(
        total_shipments=('order_id', 'count'),
        avg_delay=('delay_days', 'mean'),
        avg_risk_score=('risk_score', 'mean'),
        total_freight=('freight_cost_usd', 'sum'),
    ).round(2)
    
    return agg.sort_values('avg_risk_score', ascending=False).reset_index()


def get_risk_event_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze impact of each risk event type. 风险事件影响分析。"""
    if 'risk_event' not in df.columns:
        return pd.DataFrame()
    
    agg = df[df['risk_event'] != 'None'].groupby('risk_event').agg(
        occurrence_count=('order_id', 'count'),
        avg_delay_impact=('delay_days', 'mean'),
        avg_risk_score=('risk_score', 'mean'),
        total_value_at_risk=('order_value_usd', 'sum'),
    ).round(2)
    
    agg = agg.sort_values('total_value_at_risk', ascending=False)
    return agg.reset_index()


def get_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly aggregation for trend analysis. 月度趋势分析。"""
    if 'order_date' not in df.columns:
        return pd.DataFrame()
    
    df_copy = df.copy()
    df_copy['month'] = df_copy['order_date'].dt.to_period('M').astype(str)
    
    monthly = df_copy.groupby('month').agg(
        order_count=('order_id', 'count'),
        avg_delay=('delay_days', 'mean'),
        avg_risk_score=('risk_score', 'mean'),
        on_time_rate=('on_time_delivery', 'mean'),
        total_value=('order_value_usd', 'sum'),
    ).round(2)
    
    monthly['on_time_rate'] = (monthly['on_time_rate'] * 100).round(1)
    return monthly.reset_index()


def generate_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a structured summary dict for LLM analysis.
    生成结构化数据摘要，供LLM分析使用。
    """
    summary = {
        "total_orders": len(df),
        "date_range": f"{df['order_date'].min()} to {df['order_date'].max()}" if 'order_date' in df.columns else "N/A",
        "total_suppliers": df['supplier_name'].nunique() if 'supplier_name' in df.columns else 0,
        "total_value_usd": round(df['order_value_usd'].sum(), 2) if 'order_value_usd' in df.columns else 0,
        "avg_delay_days": round(df['delay_days'].mean(), 1) if 'delay_days' in df.columns else 0,
        "on_time_delivery_rate": f"{df['on_time_delivery'].mean():.1%}" if 'on_time_delivery' in df.columns else "N/A",
        "avg_risk_score": round(df['risk_score'].mean(), 1) if 'risk_score' in df.columns else 0,
        "risk_distribution": df['risk_level'].value_counts().to_dict() if 'risk_level' in df.columns else {},
        "top_risk_events": df[df['risk_event'] != 'None']['risk_event'].value_counts().head(5).to_dict() if 'risk_event' in df.columns else {},
        "highest_risk_suppliers": df.groupby('supplier_name')['risk_score'].mean().nlargest(3).to_dict() if 'supplier_name' in df.columns and 'risk_score' in df.columns else {},
    }
    return summary
