import io
import pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent

raw = (ROOT / "data" / "table_1_2.csv").read_text(encoding="utf-8-sig")
part1, part2 = raw.split("Table 2")
t1 = pd.read_csv(io.StringIO(part1.replace("Table 1", "").strip()))
t2 = pd.read_csv(io.StringIO(part2.strip()))
t2["total_cost"] = t2["total_cost"].astype(str).str.replace(r"[$,]","",regex=True).astype(float)

print("=== TABLE 1 (customer_subscriptions) ==="); print(t1.to_string(index=False))
print("\n=== TABLE 2 (vendor_deliveries) ==="); print(t2.to_string(index=False))

print("\n=== Q1.1 Total delivered qty per customer ===")
agg = t2.groupby("customer_id").agg(submitted=("submitted_qty","sum"), delivered=("delivered_qty","sum")).reset_index()
m = t1.merge(agg, on="customer_id", how="left").fillna(0)
print(m[["customer_id","vendor_name","region","mrr","status","delivered"]].to_string(index=False))

print("\n=== Q1.2 Customer Tier (MRR >= 1000) ===")
m["tier"] = m["mrr"].apply(lambda x: "Enterprise" if x >= 1000 else "SMB")
print(m[["customer_id","mrr","tier"]].to_string(index=False))

print("\n=== Q2.1 Fulfillment rate by vendor ===")
v = t2.groupby("vendor_name").agg(submitted=("submitted_qty","sum"), delivered=("delivered_qty","sum"))
v["fulfillment"] = (v.delivered/v.submitted*100).round(2)
v = v.sort_values("fulfillment", ascending=False)
print(v.to_string())
print(f"\n  highest      : {v.index[0]} ({v.fulfillment.iloc[0]}%)")
print(f"  SECOND HIGHEST: {v.index[1]} ({v.fulfillment.iloc[1]}%)")
print(f"  lowest       : {v.index[-1]} ({v.fulfillment.iloc[-1]}%)")

print("\n=== Q3.1 Region-wise active customers: count and MRR ===")
act = t1[t1.status=="Active"]
r = act.groupby("region").agg(active_customers=("customer_id","count"), mrr=("mrr","sum"))
allreg = pd.DataFrame({"region": sorted(t1.region.unique())}).set_index("region")
r = allreg.join(r).fillna(0).astype(int)
r["rev_per_customer"] = [ (row.mrr/row.active_customers if row.active_customers else 0.0) for row in r.itertuples() ]
print(r.to_string())
print(f"\n  Q3.2 highest revenue per active customer: {r.rev_per_customer.idxmax()} (${r.rev_per_customer.max():,.0f})")
print(f"  (highest TOTAL active MRR: {r.mrr.idxmax()} at ${r.mrr.max():,})")
