"""
Central place for ALL assumptions of the project (currency: Indian Rupees, INR).
Change a number here and re-run main.py to see how the comparison changes.
Prices are realistic ballpark figures for a mid-size Indian college, NOT quotes.
"""

LAKH = 100_000  # 1 lakh = 1,00,000

ASSUMPTIONS = {
    # ---------- College workload ----------
    "years": 5,                    # planning horizon
    "start_students": 5000,        # students in year 1
    "student_growth": 0.10,        # 10% more students every year
    "students_per_server": 3000,   # one app server serves this many students
    # data created per student per year (GB)
    "gb_per_student_year": {
        "academic": 0.02,
        "attendance": 0.05,
        "exam": 0.08,
        "library": 0.03,
        "elearning": 0.42,         # lecture videos, notes, submissions
    },

    # ---------- Cloud (pay-as-you-go, AWS-like) ----------
    "cloud": {
        "storage_per_gb_month": 2.0,      # S3 standard
        "backup_ratio": 0.20,             # snapshots/Glacier = 20% of storage bill
        "instance_per_month": 6000,       # one general-purpose VM
        "extra_instances": 1,             # spare instance for availability
        "database_per_month": 25000,      # managed DB (RDS-like)
        "egress_gb_per_student_month": 1.5,
        "egress_per_gb": 7.5,             # data transfer out
        "support_pct": 0.10,              # support plan = 10% of usage bill
        "admin_fte": 1.0,                 # cloud engineer
    },

    # ---------- On-premises (own data centre) ----------
    "onprem": {
        "server_price": 800_000,          # one rack server
        "extra_servers": 1,               # spare server
        "storage_per_tb": 45_000,         # usable TB incl. RAID overhead
        "headroom": 0.20,                 # buy 20% extra capacity
        "network_setup": 500_000,         # switches, firewall, cabling
        "rack_ups_setup": 300_000,        # rack, UPS, cooling set-up
        "maintenance_pct": 0.08,          # yearly AMC = 8% of hardware cost
        "power_per_server_year": 70_000,  # electricity + cooling
        "space_year": 120_000,            # server-room space
        "backup_pct": 0.03,               # tapes / DR copy = 3% of capex per year
        "admin_fte": 2.0,                 # system + network admin
    },

    # ---------- Common ----------
    "fte_salary": 600_000,                # yearly salary per admin
    "salary_growth": 0.05,

    # ---------- Operational characteristics (simulation inputs) ----------
    "ops": {
        "cloud":  {"availability_pct": 99.95, "provision_time": "Minutes",
                   "scale_down": "Yes (pay less)", "data_control": "Shared with provider",
                   "latency_median_ms": 45, "latency_sigma": 0.50},
        "onprem": {"availability_pct": 99.50, "provision_time": "4-8 weeks (procurement)",
                   "scale_down": "No (hardware already bought)", "data_control": "Full control",
                   "latency_median_ms": 8, "latency_sigma": 0.40},
    },
}
