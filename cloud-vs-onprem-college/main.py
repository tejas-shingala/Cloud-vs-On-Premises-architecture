"""
Tiny Project - Data Engineering
Topic 9: Cloud vs On-Premises Architecture for a College
Run:  python main.py
"""
from pathlib import Path
import pandas as pd

import data_generator as dg
import cost_model as cm
import simulations as sim
import visuals as vz
import diagrams
import tests
from config import LAKH

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
R = Path("results"); R.mkdir(exist_ok=True)
Path("diagrams").mkdir(exist_ok=True)


def lakh(x):
    return f"Rs {x / LAKH:,.1f} lakh"


def main():
    print("1) Generating synthetic data ...")
    files, sizes = dg.save_all("data")
    print("   file sizes (MB):", sizes)

    print("2) Drawing architecture diagrams ...")
    diagrams.draw_all("diagrams")

    print("3) Running cost model ...")
    demand, cloud, onprem, info, comp = cm.build_comparison()
    be = cm.break_even_year(comp)
    sens = cm.sensitivity()
    ops = cm.operational_table()
    lat = sim.simulate_latency()
    lat_sum = sim.latency_summary(lat)

    demand.round(1).to_csv(R / "storage_demand.csv", index=False)
    cloud.round(0).to_csv(R / "cloud_cost_breakdown.csv", index=False)
    onprem.round(0).to_csv(R / "onprem_cost_breakdown.csv", index=False)
    comp.round(0).to_csv(R / "cost_comparison.csv", index=False)
    sens.round(0).to_csv(R / "sensitivity.csv", index=False)
    ops.to_csv(R / "operational_comparison.csv", index=False)
    lat_sum.to_csv(R / "latency_summary.csv")

    print("4) Creating graphs ...")
    vz.cumulative_cost(comp, be, R / "cumulative_cost.png")
    vz.yearly_cost(comp, R / "yearly_cost.png")
    vz.cost_breakdown(cloud, onprem, info, R / "cost_breakdown.png")
    vz.storage_growth(demand, R / "storage_growth.png")
    vz.latency_plot(lat, R / "latency.png")
    vz.sensitivity_plot(sens, R / "sensitivity.png")

    print("5) Running test cases ...")
    t = tests.run_all(files)
    t.to_csv(R / "test_results.csv", index=False)
    print(t[["Test Case", "Status"]].to_string(index=False))

    c5, o5 = comp.cloud_cost.sum(), comp.onprem_cash_cost.sum()
    cheaper = "Cloud" if c5 < o5 else "On-Premises"
    diff = abs(c5 - o5)
    lines = [
        "=" * 64,
        "RESULT SUMMARY  (all amounts in INR; see config.py for assumptions)",
        "=" * 64,
        f"Students: {comp.students.iloc[0]} (year 1) -> {comp.students.iloc[-1]} (year {len(comp)})",
        f"Storage needed by year {len(comp)}: {comp.storage_end_tb.iloc[-1]} TB",
        f"On-prem up-front hardware (capex): {lakh(info['capex'])}  ({info['servers']} servers, {info['storage_tb']:.1f} TB)",
        "",
        comp[["year", "cloud_cost", "onprem_cash_cost", "onprem_amortized_cost"]].round(0).to_string(index=False),
        "",
        f"{len(comp)}-year TOTAL  Cloud: {lakh(c5)} | On-Premises: {lakh(o5)}",
        f"Cheaper over {len(comp)} years: {cheaper} (by {lakh(diff)})",
        f"Break-even year (on-prem becomes cheaper than cloud): {be if be else 'not within horizon'}",
        "",
        "Simulated latency:", lat_sum.to_string(),
        "",
        "Operational comparison:", ops.to_string(index=False),
        "",
        "RECOMMENDATION",
        f"- On pure cost, {cheaper} is cheaper over {len(comp)} years under the stated assumptions.",
        "- Cloud wins on scalability, availability and no up-front investment;",
        "  on-premises wins on low latency and full data control.",
        "- Practical choice: keep sensitive records (student identity, marks) on-premises",
        "  and put e-learning content, backups and peak workloads in the cloud (hybrid).",
    ]
    text = "\n".join(lines)
    (R / "summary.txt").write_text(text, encoding="utf-8")
    print("\n" + text)
    print("\nAll outputs saved in 'results/', 'diagrams/' and 'data/'.")


if __name__ == "__main__":
    main()
