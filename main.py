from data import make_suppliers, make_deliveries
from risk import score, mitigation

sup = make_suppliers()
res, _ = score(sup, make_deliveries(sup))
res["action"] = res.apply(mitigation, axis=1)
print(res[["supplier", "region", "risk", "level", "action"]].head(10).to_string(index=False))
res.to_csv("risk_report.csv", index=False)
print("\nSaved risk_report.csv")
