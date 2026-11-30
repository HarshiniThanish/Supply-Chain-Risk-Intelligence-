"""Synthetic supplier + delivery data. Replace with CSV/API loaders."""
import numpy as np, pandas as pd

HEADLINES = {
    "low": ["Record quarterly profit and expansion", "Wins quality award"],
    "mid": ["Faces minor logistics delays", "Mixed outlook for sector"],
    "high": ["Factory strike halts production", "Bankruptcy fears grow", "Port closure disrupts shipments"],
}

def make_suppliers(n=20, seed=42):
    r = np.random.default_rng(seed)
    regions = ["India", "China", "Germany", "USA", "Vietnam", "Mexico"]
    geo = {"India": .35, "China": .5, "Germany": .15, "USA": .1, "Vietnam": .45, "Mexico": .4}
    df = pd.DataFrame({
        "supplier": [f"Supplier-{i+1:02d}" for i in range(n)],
        "region": r.choice(regions, n),
        "financial_score": r.uniform(.2, 1, n).round(2),
        "single_source": r.choice([0, 1], n, p=[.7, .3]),
        "lead_time_days": r.integers(5, 60, n),
    })
    df["geo_risk"] = df.region.map(geo)
    tier = np.where(df.financial_score < .4, "high", np.where(df.financial_score < .7, "mid", "low"))
    df["news"] = [r.choice(HEADLINES[t]) for t in tier]
    return df

def make_deliveries(suppliers, months=12, seed=7):
    r = np.random.default_rng(seed)
    rows = []
    for s, fin in zip(suppliers.supplier, suppliers.financial_score):
        base = .35 * (1 - fin)
        for m in range(months):
            delay = np.clip(r.normal(base, .05), 0, 1)
            if r.random() < .06: delay = min(1, delay + .4)  # injected disruption
            rows.append((s, m + 1, round(delay, 3), int(r.integers(50, 200))))
    return pd.DataFrame(rows, columns=["supplier", "month", "delay_rate", "orders"])
