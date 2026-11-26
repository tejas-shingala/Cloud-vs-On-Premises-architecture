# Cloud vs On-Premises Architecture for a College
**Tiny Project - Data Engineering (Topic 9) | M.Sc. IT / MCA, Semester 1**

**Group No:** ____  **Members:** ____, ____, ____  **GitHub:** https://github.com/<username>/cloud-vs-onprem-college

## Problem statement
A college must decide where to keep its student, attendance, examination, library and
e-learning data: in its own server room (on-premises) or on the cloud (AWS-style).
This project designs both architectures, builds a Python cost model with clearly stated
assumptions, simulates latency, and compares cost and operational trade-offs.

## How to run
```bash
git clone https://github.com/<username>/cloud-vs-onprem-college.git
cd cloud-vs-onprem-college
pip install -r requirements.txt
python main.py
```
Everything is regenerated: data in `data/`, graphs/tables in `results/`, diagrams in `diagrams/`.

## Project structure
| File / Folder | Purpose |
|---|---|
| `config.py` | **All assumptions** (prices, growth, staff). Edit here and re-run. |
| `data_generator.py` | Synthetic students, attendance and exam CSV data |
| `cost_model.py` | Storage projection, cloud cost, on-prem cost (with amortization), break-even, sensitivity |
| `simulations.py` | Access-latency simulation (10,000 requests) |
| `diagrams.py` | Draws the two architecture diagrams |
| `visuals.py` | Matplotlib graphs |
| `tests.py` | 15 test cases -> `results/test_results.csv` |
| `main.py` | Runs the whole pipeline |
| `diagrams/` | `cloud_architecture.png`, `onprem_architecture.png` |
| `results/` | CSV tables, PNG graphs, `summary.txt` |

## Data flow
Source (SIS, attendance, exam, LMS, library) -> Ingestion -> Storage -> Processing -> Output (dashboard/reports).
Cloud uses S3, Glue, Athena, RDS/Redshift, QuickSight. On-premises uses LAN, ETL server, NAS/SAN, DB server, local BI.

## Main assumptions (full list in `config.py`)
- 5,000 students in year 1, growing 10% per year; about 0.6 GB of new data per student per year
- Cloud: Rs 2/GB-month storage, Rs 6,000/month per VM, Rs 25,000/month managed DB, Rs 7.5/GB transfer out
- On-prem: hardware bought up-front for year-5 demand (servers Rs 8 lakh each, storage Rs 45,000/TB), amortized over 5 years
- Admin staff: 1 person for cloud, 2 for on-premises, Rs 6 lakh/year each, 5% yearly raise
- Prices are ballpark estimates, **not vendor quotes**. Check current AWS/vendor pricing before submission and update `config.py`.

## Outputs produced (see `results/`)
`cost_comparison.csv`, `cloud_cost_breakdown.csv`, `onprem_cost_breakdown.csv`, `sensitivity.csv`,
`operational_comparison.csv`, `latency_summary.csv`, `test_results.csv`, `summary.txt` and the graphs
`cumulative_cost.png`, `yearly_cost.png`, `cost_breakdown.png`, `storage_growth.png`, `latency.png`, `sensitivity.png`.

## Mapping to the report format
| Report section | Where to find it |
|---|---|
| 6. System design & architecture | `diagrams/` |
| 7. Dataset & data generation | `data_generator.py`, `data/` |
| 8. Implementation & code | `cost_model.py`, `simulations.py`, `main.py` |
| 9. Results & discussion | `results/` |
| 10. Testing & validation | `results/test_results.csv` |
| 13. Limitations | Synthetic data, estimated prices, no real network test, no taxes or discounts, hardware refresh ignored |

## Limitations & future scope
- Costs use assumed prices; real quotes (AWS Pricing Calculator, vendor offers) would improve accuracy.
- The model ignores reserved-instance discounts, GST, hardware refresh after 5 years and migration effort.
- Future work: add a hybrid-architecture cost model, a Streamlit dashboard, and real AWS pricing via the AWS Pricing API.

## References
1. Reis, J., & Housley, M. (2022). *Fundamentals of Data Engineering*. O'Reilly.
2. Kleppmann, M. (2024). *Designing Data-Intensive Applications*. O'Reilly.
3. AWS documentation (S3, Glue, Athena, RDS pricing pages).
