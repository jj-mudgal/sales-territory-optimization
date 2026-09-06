# Sales Territory Optimization

**Data-driven territory design that balances rep workload and revenue potential using clustering and linear optimization — visualized end-to-end in Power BI.**

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?logo=scikitlearn)
![Optimization](https://img.shields.io/badge/Optimization-PuLP-green)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## ✮⋆˙ Overview

Sales organizations frequently struggle with **imbalanced territories** — some reps are overloaded with high-potential accounts, others are under-utilized. This project builds an algorithmic pipeline that redesigns territories to balance **workload** and **revenue potential** across the sales force, while keeping territories geographically coherent.

This mirrors the core problem sales-force-effectiveness consulting firms solve for pharma, healthcare, and FMCG clients — scoped here into a clean, reproducible portfolio project.

---

## ✮⋆˙ Key Features

- SQL-based data layer for account, rep, and sales data storage and querying
- Geographic clustering of accounts using K-Means
- Constrained optimization (linear programming) to balance workload and potential per rep
- Interactive Power BI dashboard connected directly to SQL for stakeholders to explore territory performance
- Map-based visualization of before/after territory assignments
- Quantified improvement in workload and potential variance post-optimization

---

## ✮⋆˙ How It Works

| Step | Technique | Purpose |
|------|-----------|---------|
| 1. Data Modeling | SQL (schema design) | Structure accounts, reps, sales, and territory tables in a relational database |
| 2. Data Extraction | SQL (joins, CTEs, window functions) | Aggregate revenue potential, workload, and visit frequency per account |
| 3. Clustering | Python, K-Means | Form initial geographic territory clusters |
| 4. Optimization | PuLP / scipy.optimize | Rebalance clusters under workload and potential constraints |
| 5. Load Back | SQL (UPDATE/INSERT) | Write optimized territory assignments back into the database |
| 6. Visualization | Plotly / Folium + Power BI (SQL-connected) | Map territories and surface performance insights |

---

## ✮⋆˙ Tech Stack

**Database & Querying:** SQL (PostgreSQL / SQL Server), CTEs, window functions, joins, stored procedures
**Languages & Libraries:** Python, pandas, numpy, scikit-learn, PuLP/scipy.optimize, Plotly, Folium
**BI & Visualization:** Power BI (SQL-connected live queries)
**Environment:** Jupyter Notebook

---

## ✮⋆˙ Project Structure

```
sales-territory-optimization/
├── sql/
│   ├── schema.sql
│   ├── account_aggregation.sql
│   ├── workload_potential_summary.sql
│   └── update_territory_assignments.sql
├── data/
│   └── accounts.csv
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_clustering.ipynb
│   └── 03_optimization.ipynb
├── src/
│   ├── clustering.py
│   ├── optimize.py
│   └── visualize.py
├── dashboard/
│   └── territory_dashboard.pbix
├── outputs/
│   └── territory_map.html
├── requirements.txt
├── LICENSE
└── README.md
```

---

## ✮⋆˙ Results

| Metric | Before Optimization | After Optimization | Improvement |
|--------|---------------------:|--------------------:|------------:|
| Workload Variance | 5,305.53 | 2,973.04 | **-43.96%** |
| Potential Variance | ₹65,164,229,104.71 | ₹9,814,000,488.78 | **-84.94%** |
| Workload Spread (max-min) | 243.45 | 127.93 | **-47.45%** |
| Accounts Reassigned | — | 295 | — |

These values are recorded in `outputs/balance_metrics.csv`.

---

## ✮⋆˙ SQL Database
The project uses PostgreSQL as the relational data layer.
Database Schema
The SQL schema contains the following core tables:
reps — sales representative information
territories — territory definitions
accounts — customer/account information, workload and revenue potential
territory_assignments_log — records territory assignment changes
The SQL files are available in the sql/ directory.
### Territory Performance View
A SQL view named territory_performance provides territory-level metrics for reporting and visualization.
The view contains:
territory_id
account_count
total_workload
total_potential
avg_workload
avg_potential
The view is designed to provide a clean SQL data source for the Power BI dashboard.
## ✮⋆˙ Power BI Integration
The project uses Power BI as the business intelligence layer.
The dashboard is designed to connect to the PostgreSQL database and use the territory_performance view for territory-level performance analysis.
Planned dashboard visuals include:
Total workload by territory
Total revenue potential by territory
Account count by territory
Average workload by territory
Average revenue potential by territory
Territory performance table
KPI cards
The Power BI report is intended to be saved as:
dashboard/territory_dashboard.pbix
Note: Power BI Desktop requires Windows. The PostgreSQL database and Power BI-ready SQL view have been prepared, but the .pbix file cannot be created in the current Mac/Linux Codespaces environment.
## ✮⋆˙ Getting Started

```bash
git clone https://github.com/<your-username>/sales-territory-optimization.git
cd sales-territory-optimization
pip install -r requirements.txt

# set up the database schema and load sample data
psql -U <user> -d <database> -f sql/schema.sql

jupyter notebook notebooks/01_eda.ipynb
```

Open `dashboard/territory_dashboard.pbix` in Power BI Desktop and connect it to your SQL database to explore the interactive dashboard.

---

## ✮⋆˙ Future Scope

- Replace straight-line distance with real travel-time matrices
- Add rep-level constraints (tenure, specialization, existing relationships)
- Support dynamic re-optimization as new accounts are added
- Deploy dashboard via Power BI Service for live stakeholder access

---

## ✮⋆˙ License

This project is licensed under the [MIT License](LICENSE).
