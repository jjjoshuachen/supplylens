"""
Generate realistic supply chain sample data for SupplyLens demo.
供应链模拟数据生成器
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

n_records = 500

suppliers = [
    ("Shenzhen ElectroParts Co.", "China", "Electronics"),
    ("Bavaria Precision GmbH", "Germany", "Machinery"),
    ("Tamil Nadu Textiles Ltd.", "India", "Textiles"),
    ("São Paulo Chemicals S.A.", "Brazil", "Chemicals"),
    ("Osaka Advanced Materials", "Japan", "Electronics"),
    ("Michigan Auto Components", "USA", "Automotive"),
    ("Guangzhou Container Corp.", "China", "Logistics"),
    ("Rotterdam Port Services", "Netherlands", "Logistics"),
    ("Istanbul Trading House", "Turkey", "Textiles"),
    ("Seoul Semiconductor Inc.", "South Korea", "Electronics"),
    ("Helsinki Nordic Parts Oy", "Finland", "Machinery"),
    ("Ho Chi Minh Manufacturing", "Vietnam", "Textiles"),
]

routes = [
    "Shanghai → Rotterdam", "Shenzhen → Hamburg", "Mumbai → Felixstowe",
    "Santos → Antwerp", "Busan → Los Angeles", "Tokyo → Long Beach",
    "Ho Chi Minh → Singapore → Rotterdam", "Istanbul → Piraeus → Marseille",
    "Guangzhou → Suez → Rotterdam", "Helsinki → Stockholm → Hamburg",
]

risk_events = [
    "Port Congestion", "Customs Delay", "Weather Disruption",
    "Supplier Quality Issue", "Geopolitical Tension", "Equipment Failure",
    "Labor Strike", "Regulatory Change", "Demand Surge", "None"
]

records = []
base_date = datetime(2024, 1, 1)

for i in range(n_records):
    supplier = suppliers[np.random.randint(0, len(suppliers))]
    route = routes[np.random.randint(0, len(routes))]
    
    order_date = base_date + timedelta(days=np.random.randint(0, 365))
    planned_lead_time = np.random.randint(14, 60)
    
    # Simulate delays with some correlation to risk events
    risk = np.random.choice(risk_events, p=[0.12, 0.10, 0.08, 0.07, 0.06, 0.05, 0.04, 0.03, 0.05, 0.40])
    
    if risk == "None":
        actual_delay = max(0, np.random.normal(0, 2))
    elif risk in ["Port Congestion", "Weather Disruption", "Labor Strike"]:
        actual_delay = np.random.exponential(8) + np.random.randint(2, 10)
    elif risk in ["Geopolitical Tension", "Regulatory Change"]:
        actual_delay = np.random.exponential(12) + np.random.randint(5, 15)
    else:
        actual_delay = np.random.exponential(5) + np.random.randint(1, 7)
    
    actual_lead_time = planned_lead_time + int(actual_delay)
    
    order_value = round(np.random.lognormal(10, 1.2), 2)
    order_value = min(order_value, 500000)  # cap
    
    quantity = np.random.randint(50, 5000)
    defect_rate = round(max(0, np.random.normal(2.5, 1.5)), 2) if risk == "Supplier Quality Issue" else round(max(0, np.random.normal(0.8, 0.5)), 2)
    
    on_time = 1 if actual_delay <= 2 else 0
    
    records.append({
        "order_id": f"ORD-{2024}{i+1:04d}",
        "order_date": order_date.strftime("%Y-%m-%d"),
        "supplier_name": supplier[0],
        "supplier_country": supplier[1],
        "product_category": supplier[2],
        "shipping_route": route,
        "planned_lead_time_days": planned_lead_time,
        "actual_lead_time_days": actual_lead_time,
        "delay_days": int(actual_delay),
        "order_value_usd": order_value,
        "quantity_units": quantity,
        "defect_rate_pct": defect_rate,
        "risk_event": risk,
        "on_time_delivery": on_time,
        "freight_cost_usd": round(order_value * np.random.uniform(0.03, 0.12), 2),
    })

df = pd.DataFrame(records)
df.to_csv("sample_data/supply_chain_data.csv", index=False)
print(f"Generated {len(df)} records")
print(f"\nColumns: {list(df.columns)}")
print(f"\nRisk event distribution:\n{df['risk_event'].value_counts()}")
print(f"\nOn-time delivery rate: {df['on_time_delivery'].mean():.1%}")
print(f"\nAverage delay: {df['delay_days'].mean():.1f} days")
