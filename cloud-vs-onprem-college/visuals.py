"""All Matplotlib graphs for the results section."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import LAKH


def cumulative_cost(comp, be, path):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(comp.year, comp.cloud_cumulative / LAKH, "o-", label="Cloud", color="#1f77b4", lw=2)
    ax.plot(comp.year, comp.onprem_cumulative / LAKH, "s-", label="On-Premises", color="#ff7f0e", lw=2)
    if be:
        ax.axvline(be, ls="--", color="gray")
        ax.text(be, ax.get_ylim()[0], f" break-even: year {be}", va="bottom", color="gray")
    ax.set_xlabel("Year"); ax.set_ylabel("Cumulative cost (INR lakh)")
    ax.set_xticks(comp.year); ax.set_title("Cumulative cost: Cloud vs On-Premises")
    ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def yearly_cost(comp, path):
    fig, ax = plt.subplots(figsize=(8, 5))
    w = 0.38
    ax.bar(comp.year - w / 2, comp.cloud_cost / LAKH, w, label="Cloud", color="#1f77b4")
    ax.bar(comp.year + w / 2, comp.onprem_amortized_cost / LAKH, w,
           label="On-Premises (amortized)", color="#ff7f0e")
    ax.set_xlabel("Year"); ax.set_ylabel("Yearly cost (INR lakh)")
    ax.set_xticks(comp.year); ax.set_title("Yearly cost (on-prem hardware amortized over 5 years)")
    ax.grid(axis="y", alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def cost_breakdown(cloud, onprem, info, path):
    cl = {k: cloud[k].sum() for k in ("storage", "backup", "compute", "database",
                                      "data_transfer", "support", "admin_staff")}
    op = {"hardware (capex)": info["capex"]}
    op.update({k: onprem[k].sum() for k in ("maintenance", "power_cooling", "space",
                                            "backup_dr", "admin_staff")})
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, data, title in ((axes[0], cl, "Cloud - 5-year cost split"),
                            (axes[1], op, "On-Premises - 5-year cost split")):
        vals = [v / LAKH for v in data.values()]
        ax.barh(list(data.keys()), vals, color="#1f77b4" if "Cloud" in title else "#ff7f0e")
        for i, v in enumerate(vals):
            ax.text(v, i, f" {v:.1f}", va="center", fontsize=8)
        ax.set_xlabel("INR lakh"); ax.set_title(title); ax.invert_yaxis()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def storage_growth(demand, path):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(demand.year, demand.storage_end_gb / 1000, color="#2ca02c")
    ax.set_xlabel("Year"); ax.set_ylabel("Total storage needed (TB)")
    ax.set_xticks(demand.year); ax.set_title("Projected storage growth")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def latency_plot(lat, path):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(lat["Cloud"], bins=80, alpha=0.6, label="Cloud", color="#1f77b4", range=(0, 200))
    ax.hist(lat["On-Premises"], bins=80, alpha=0.6, label="On-Premises", color="#ff7f0e", range=(0, 200))
    ax.set_xlabel("Latency (ms)"); ax.set_ylabel("Requests")
    ax.set_title("Simulated access latency (10,000 requests)"); ax.legend()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def sensitivity_plot(sens, path):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(sens.cloud_price_multiplier, sens.cloud_total / LAKH, "o-", label="Cloud (5-yr total)", color="#1f77b4")
    ax.plot(sens.cloud_price_multiplier, sens.onprem_total / LAKH, "s--", label="On-Premises (5-yr total)", color="#ff7f0e")
    ax.set_xlabel("Cloud unit-price multiplier (1.0 = base assumption)")
    ax.set_ylabel("5-year total (INR lakh)")
    ax.set_title("Sensitivity: what if cloud prices change?")
    ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
