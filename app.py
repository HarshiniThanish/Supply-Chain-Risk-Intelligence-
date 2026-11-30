import pandas as pd, plotly.express as px, streamlit as st
from data import make_suppliers, make_deliveries
from risk import score, mitigation

st.set_page_config("Supply Chain Risk Intelligence", layout="wide")
st.title(" Supply Chain Risk Intelligence")

up_s = st.sidebar.file_uploader("Suppliers CSV (optional)", type="csv")
up_d = st.sidebar.file_uploader("Deliveries CSV (optional)", type="csv")
sup = pd.read_csv(up_s) if up_s else make_suppliers()
dlv = pd.read_csv(up_d) if up_d else make_deliveries(sup)

res, d = score(sup, dlv)
res["action"] = res.apply(mitigation, axis=1)

levels = st.sidebar.multiselect("Risk level", ["High", "Medium", "Low"], ["High", "Medium", "Low"])
view = res[res.level.isin(levels)]

c1, c2, c3 = st.columns(3)
c1.metric("Suppliers", len(res))
c2.metric("High risk", int((res.level == "High").sum()))
c3.metric("Avg risk", f"{res.risk.mean():.2f}")

colors = {"Low": "green", "Medium": "orange", "High": "red"}
st.plotly_chart(px.bar(view, x="supplier", y="risk", color="level", color_discrete_map=colors),
                use_container_width=True)
st.dataframe(view[["supplier", "region", "risk", "level", "anomalies", "action"]],
             use_container_width=True)

pick = st.selectbox("Delivery trend", res.supplier)
dd = d[d.supplier == pick]
fig = px.line(dd, x="month", y="delay_rate", markers=True, title=f"{pick} delay rate")
fig.add_scatter(x=dd[dd.anomaly].month, y=dd[dd.anomaly].delay_rate, mode="markers",
                marker=dict(size=12, color="red"), name="Anomaly")
st.plotly_chart(fig, use_container_width=True)
st.download_button("Download report", res.to_csv(index=False), "risk_report.csv")
