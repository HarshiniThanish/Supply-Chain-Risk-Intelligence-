# Supply-Chain-Risk-Intelligence
Weighted risk scoring + IsolationForest anomaly detection + VADER news sentiment, with a Streamlit dashboard.

    pip install -r requirements.txt
    python main.py            # CLI report -> risk_report.csv
    streamlit run app.py      # dashboard

CSV columns: suppliers -> supplier, region, financial_score, single_source, lead_time_days, geo_risk, news
deliveries -> supplier, month, delay_rate, orders
