"""
WebEngage DataOps assignment — Q5 (Python / pandas)
Load, clean, and plot the monthly churn trend for Table 3.
"""
import pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# resolve paths relative to the repo root, so the script runs from anywhere
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "table_3.csv"

def load_and_clean(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]

    # dates arrive as strings with a redundant " 0:00:00"; parse to datetime
    for col in ("StartDate", "EndDate", "LastLogin"):
        df[col] = pd.to_datetime(df[col], errors="coerce")

    # Active customers have no EndDate by definition — keep it NaT, do not impute
    df["Status"] = df["Status"].str.strip().str.title()

    # numeric safety
    for col in ("MonthlyRevenue", "SupportTickets", "NPS"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.drop_duplicates(subset="CustomerID").sort_values("StartDate").reset_index(drop=True)
    return df


def monthly_churn(df: pd.DataFrame) -> pd.DataFrame:
    """Churn events per calendar month, plus the base of customers live at month start."""
    churned = df[df["Status"] == "Churned"].dropna(subset=["EndDate"]).copy()
    churned["month"] = churned["EndDate"].dt.to_period("M")

    counts = churned.groupby("month").size().rename("churned")

    # base = customers whose subscription was live at any point in that month
    months = pd.period_range(df["StartDate"].min().to_period("M"),
                             df["EndDate"].max().to_period("M"), freq="M")
    base = []
    for m in months:
        start = m.start_time
        # base = customers live on the FIRST day of the month. Using end-of-month would
        # count the churner in both numerator and denominator and understate the rate.
        live = df[(df["StartDate"] < start) & ((df["EndDate"].isna()) | (df["EndDate"] >= start))]
        base.append(len(live))
    out = pd.DataFrame({"month": months, "churned": counts.reindex(months).fillna(0).astype(int).values,
                        "active_base": base})
    out["churn_rate_pct"] = [
    round(c / b * 100, 2) if b else None
    for c, b in zip(out["churned"], out["active_base"])
]
    return out


def main():
    original_rows = len(pd.read_csv(RAW))
    df = load_and_clean(RAW)
    print(f"rows: {len(df)}  |  date range: {df.StartDate.min().date()} → {df.EndDate.max().date()}")
    print(f"status: {df.Status.value_counts().to_dict()}")
    print(f"missing EndDate (active by definition): {df.EndDate.isna().sum()}")
    print(f"duplicate CustomerIDs removed: {original_rows - len(df)}")

    trend = monthly_churn(df)
    print("\n=== monthly churn trend ===")
    print(trend.to_string(index=False))

    trend.to_csv(ROOT / "output" / "monthly_churn_trend.csv", index=False)
    fig, ax = plt.subplots(figsize=(12, 6))
    x = trend["month"].astype(str)
    ax.plot(x, trend["churned"], marker="o", linewidth=2, color="#1f77b4",
            label="Customers churned (count)")
    ax.set_title("Monthly churn trend — WebEngage Table 3 (200 customers)", fontsize=13, weight="bold")
    ax.set_xlabel("Month"); ax.set_ylabel("Customers churned", color="#1f77b4")
    ax.grid(alpha=.3, linestyle="--")
    ax.tick_params(axis="x", rotation=90, labelsize=7)
    ax.tick_params(axis="y", labelcolor="#1f77b4")

    # rate on a second axis: the count alone hides that the base shrinks over time
    ax2 = ax.twinx()
    ax2.plot(x, trend["churn_rate_pct"], linewidth=1.6, linestyle="--", color="#d62728",
             label="Churn rate % of base")
    ax2.set_ylabel("Churn rate (% of base at month start)", color="#d62728")
    ax2.tick_params(axis="y", labelcolor="#d62728")

    # label only the peaks — annotating all 53 points is noise
    for xi, yi in zip(x, trend["churned"]):
        if yi >= 5:
            ax.annotate(str(yi), (xi, yi), textcoords="offset points", xytext=(0, 7),
                        ha="center", fontsize=8)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8)
    fig.tight_layout()
    out = ROOT / "output" / "monthly_churn_trend.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=160)
    print(f"\nsaved {out}")

if __name__ == "__main__":
    main()
