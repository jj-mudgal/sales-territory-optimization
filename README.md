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

This mirrors the core problem sales-force-effectiveness consulting firms (e.g. ZS Associates) solve for pharma, healthcare, and FMCG clients — scoped here into a clean, reproducible portfolio project.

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
|--------|---------------------|---------------------|-------------|
| Workload Variance | _TBD_ | _TBD_ | _TBD_ |
| Potential Variance | _TBD_ | _TBD_ | _TBD_ |
| Avg. Territory Spread (km) | _TBD_ | _TBD_ | _TBD_ |

*(Fill in after running the pipeline on your dataset)*

---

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
