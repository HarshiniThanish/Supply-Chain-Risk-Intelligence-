import pandas as pd
from sklearn.ensemble import IsolationForest
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

WEIGHTS = {"delay": .25, "fin": .25, "geo": .20, "single": .15, "news": .15}
_sia = SentimentIntensityAnalyzer()

def sentiment(text):  # -1..1
    return _sia.polarity_scores(text)["compound"]

def detect_anomalies(deliveries, contamination=.06):
    d = deliveries.copy()
    model = IsolationForest(contamination=contamination, random_state=0)
    d["anomaly"] = model.fit_predict(d[["delay_rate", "orders"]]) == -1
    return d

def score(suppliers, deliveries):
    d = detect_anomalies(deliveries)
    agg = d.groupby("supplier").agg(delay_rate=("delay_rate", "mean"),
                                    anomalies=("anomaly", "sum")).reset_index()
    df = suppliers.merge(agg, on="supplier")
    df["sentiment"] = df.news.map(sentiment)
    w = WEIGHTS
    df["risk"] = (w["delay"] * (df.delay_rate / df.delay_rate.max())
                  + w["fin"] * (1 - df.financial_score)
                  + w["geo"] * df.geo_risk
                  + w["single"] * df.single_source
                  + w["news"] * (1 - (df.sentiment + 1) / 2)).round(3)
    df["level"] = pd.cut(df.risk, [-1, .3, .5, 2], labels=["Low", "Medium", "High"])
    return df.sort_values("risk", ascending=False).reset_index(drop=True), d

def mitigation(row):
    tips = []
    if row.single_source: tips.append("qualify a backup supplier")
    if row.financial_score < .4: tips.append("review credit terms / prepay less")
    if row.geo_risk > .4: tips.append("hold buffer stock / diversify region")
    if row.anomalies >= 2: tips.append("investigate delivery disruptions")
    if row.sentiment < -.3: tips.append("monitor negative news")
    return "; ".join(tips) or "no action needed"
