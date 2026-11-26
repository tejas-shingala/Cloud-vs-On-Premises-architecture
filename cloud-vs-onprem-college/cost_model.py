"""Cost model: cloud vs on-premises for a college data system (all INR)."""
import copy
import math
import pandas as pd
from config import ASSUMPTIONS as A


def project_demand(a=A):
    """Students and storage needed in every year."""
    gb_per_student = sum(a["gb_per_student_year"].values())
    rows, cumulative = [], 0.0
    for y in range(1, a["years"] + 1):
        students = round(a["start_students"] * (1 + a["student_growth"]) ** (y - 1))
        start = cumulative
        cumulative += students * gb_per_student
        rows.append({"year": y, "students": students,
                     "new_data_gb": students * gb_per_student,
                     "storage_start_gb": start, "storage_end_gb": cumulative,
                     "avg_storage_gb": (start + cumulative) / 2})
    return pd.DataFrame(rows)


def _salary(a, fte, year):
    return fte * a["fte_salary"] * (1 + a["salary_growth"]) ** (year - 1)


def cloud_costs(demand, a=A):
    c, rows = a["cloud"], []
    for _, d in demand.iterrows():
        y = int(d.year)
        storage = d.avg_storage_gb * c["storage_per_gb_month"] * 12
        backup = storage * c["backup_ratio"]
        instances = math.ceil(d.students / a["students_per_server"]) + c["extra_instances"]
        compute = instances * c["instance_per_month"] * 12
        database = c["database_per_month"] * 12
        transfer = d.students * c["egress_gb_per_student_month"] * c["egress_per_gb"] * 12
        support = (storage + backup + compute + database + transfer) * c["support_pct"]
        admin = _salary(a, c["admin_fte"], y)
        total = storage + backup + compute + database + transfer + support + admin
        rows.append({"year": y, "storage": storage, "backup": backup, "compute": compute,
                     "database": database, "data_transfer": transfer, "support": support,
                     "admin_staff": admin, "total": total})
    return pd.DataFrame(rows)


def onprem_costs(demand, a=A):
    """On-prem must buy hardware up-front for the PEAK (year-N) demand."""
    o = a["onprem"]
    peak = demand.iloc[-1]
    servers = math.ceil(peak.students / a["students_per_server"]) + o["extra_servers"]
    server_cost = servers * o["server_price"]
    storage_tb = peak.storage_end_gb / 1000 * (1 + o["headroom"])
    storage_cost = storage_tb * o["storage_per_tb"]
    capex = server_cost + storage_cost + o["network_setup"] + o["rack_ups_setup"]
    capex_parts = {"servers": server_cost, "storage": storage_cost,
                   "network_setup": o["network_setup"], "rack_ups_setup": o["rack_ups_setup"]}

    rows = []
    for y in range(1, a["years"] + 1):
        maintenance = o["maintenance_pct"] * capex
        power = servers * o["power_per_server_year"]
        space = o["space_year"]
        backup = o["backup_pct"] * capex
        admin = _salary(a, o["admin_fte"], y)
        opex = maintenance + power + space + backup + admin
        rows.append({"year": y, "maintenance": maintenance, "power_cooling": power,
                     "space": space, "backup_dr": backup, "admin_staff": admin,
                     "opex": opex,
                     "cash_total": opex + (capex if y == 1 else 0),   # cash view
                     "amortized_total": opex + capex / a["years"]})   # amortization view
    info = {"servers": servers, "storage_tb": storage_tb, "capex": capex, "capex_parts": capex_parts}
    return pd.DataFrame(rows), info


def build_comparison(a=A):
    demand = project_demand(a)
    cloud = cloud_costs(demand, a)
    onprem, info = onprem_costs(demand, a)
    comp = pd.DataFrame({
        "year": demand.year,
        "students": demand.students,
        "storage_end_tb": (demand.storage_end_gb / 1000).round(2),
        "cloud_cost": cloud.total,
        "onprem_cash_cost": onprem.cash_total,
        "onprem_amortized_cost": onprem.amortized_total,
    })
    comp["cloud_cumulative"] = comp.cloud_cost.cumsum()
    comp["onprem_cumulative"] = comp.onprem_cash_cost.cumsum()
    return demand, cloud, onprem, info, comp


def break_even_year(comp):
    """First year in which cumulative on-prem cost <= cumulative cloud cost."""
    hit = comp[comp.onprem_cumulative <= comp.cloud_cumulative]
    return int(hit.year.iloc[0]) if len(hit) else None


def sensitivity(multipliers=(0.5, 0.75, 1.0, 1.25, 1.5, 2.0), a=A):
    """5-year cloud total when cloud unit prices change; on-prem stays fixed."""
    rows = []
    for m in multipliers:
        b = copy.deepcopy(a)
        for k in ("storage_per_gb_month", "instance_per_month", "database_per_month", "egress_per_gb"):
            b["cloud"][k] *= m
        _, _, _, _, comp = build_comparison(b)
        rows.append({"cloud_price_multiplier": m,
                     "cloud_total": comp.cloud_cost.sum(),
                     "onprem_total": comp.onprem_cash_cost.sum()})
    return pd.DataFrame(rows)


def operational_table(a=A):
    o = a["ops"]
    rows = [
        ("Availability (%)", o["cloud"]["availability_pct"], o["onprem"]["availability_pct"]),
        ("Downtime per year (hours)",
         round(8760 * (1 - o["cloud"]["availability_pct"] / 100), 1),
         round(8760 * (1 - o["onprem"]["availability_pct"] / 100), 1)),
        ("Time to add capacity", o["cloud"]["provision_time"], o["onprem"]["provision_time"]),
        ("Can scale down?", o["cloud"]["scale_down"], o["onprem"]["scale_down"]),
        ("Data control", o["cloud"]["data_control"], o["onprem"]["data_control"]),
        ("Typical access latency (ms, median)", o["cloud"]["latency_median_ms"], o["onprem"]["latency_median_ms"]),
    ]
    return pd.DataFrame(rows, columns=["Characteristic", "Cloud", "On-Premises"])
