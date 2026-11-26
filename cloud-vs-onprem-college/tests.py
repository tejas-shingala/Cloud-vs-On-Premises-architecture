"""Test cases -> results/test_results.csv (same columns as report section 10)."""
import copy
import math
import pandas as pd
from config import ASSUMPTIONS as A
import cost_model as cm
import data_generator as dg


def run_all(files=None):
    cases = []

    def add(name, inp, expected, actual, ok=None):
        ok = (expected == actual) if ok is None else ok
        cases.append({"Test Case": name, "Input": inp, "Expected Output": expected,
                      "Actual Output": actual, "Status": "Pass" if ok else "Fail"})

    d = cm.project_demand()
    add("Year-1 students", "start=5000", 5000, int(d.students.iloc[0]))
    add("Year-5 students (10% growth)", "round(5000 * 1.1^4)", 7321, int(d.students.iloc[-1]))
    add("Year-1 storage (GB)", "5000 students x 0.6 GB", 3000.0, round(d.storage_end_gb.iloc[0], 1))
    add("Storage never decreases", "5-year projection", True, bool(d.storage_end_gb.is_monotonic_increasing))

    zero = copy.deepcopy(A); zero["student_growth"] = 0.0
    dz = cm.project_demand(zero)
    add("Zero growth keeps students constant", "growth=0%", 1, int(dz.students.nunique()))

    cloud = cm.cloud_costs(d)
    add("All cloud cost items positive", "5-year cloud table", True, bool((cloud.drop(columns="year") > 0).all().all()))

    onprem, info = cm.onprem_costs(d)
    add("On-prem servers needed", "ceil(7321/3000)+1", math.ceil(7321 / 3000) + 1, info["servers"])
    add("On-prem capex positive", "peak demand sizing", True, info["capex"] > 0)

    _, _, _, _, comp = cm.build_comparison()
    add("Cumulative costs only increase", "cloud & on-prem", True,
        bool(comp.cloud_cumulative.is_monotonic_increasing and comp.onprem_cumulative.is_monotonic_increasing))

    s = cm.sensitivity((1.0, 2.0))
    add("Doubling cloud prices raises cloud total", "multiplier 1.0 vs 2.0", True,
        bool(s.cloud_total.iloc[1] > s.cloud_total.iloc[0]))
    add("Cloud price change does not change on-prem", "multiplier 1.0 vs 2.0", True,
        bool(math.isclose(s.onprem_total.iloc[0], s.onprem_total.iloc[1])))

    if files:
        add("students.csv row count", "generate 5000", 5000, len(files["students.csv"]))
        add("Student IDs unique", "students.csv", True, bool(files["students.csv"].student_id.is_unique))
        add("Attendance values only P/A", "attendance.csv", ["A", "P"],
            sorted(files["attendance.csv"].status.unique().tolist()))
        sc = files["exams.csv"].score
        add("Exam scores within 0-100", "exams.csv", True, bool(sc.between(0, 100).all()))

    return pd.DataFrame(cases)
