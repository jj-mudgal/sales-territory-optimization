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

- Geographic clustering of accounts using K-Means
- Constrained optimization (linear programming) to balance workload and potential per rep
- Interactive Power BI dashboard for stakeholders to explore territory performance
- Map-based visualization of before/after territory assignments
- Quantified improvement in workload and potential variance post-optimization

---

## ✮⋆˙ How It Works

| Step | Technique | Purpose |
|------|-----------|---------|
| 1. Data Prep | pandas, numpy | Clean account-level data (location, potential, workload) |
| 2. Clustering | K-Means | Form initial geographic territory clusters |
| 3. Optimization | PuLP / scipy.optimize | Rebalance clusters under workload and potential constraints |
| 4. Visualization | Plotly / Folium + Power BI | Map territories and surface performance insights |

---

## ✮⋆˙ Tech Stack

**Languages & Libraries:** Python, pandas, numpy, scikit-learn, PuLP/scipy.optimize, Plotly, Folium
**BI & Visualization:** Power BI
**Environment:** Jupyter Notebook

---

## ✮⋆˙ Project Structure

```
sales-territory-optimization/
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
jupyter notebook notebooks/01_eda.ipynb
```

Open `dashboard/territory_dashboard.pbix` in Power BI Desktop to explore the interactive dashboard.

---

## ✮⋆˙ Future Scope

- Replace straight-line distance with real travel-time matrices
- Add rep-level constraints (tenure, specialization, existing relationships)
- Support dynamic re-optimization as new accounts are added
- Deploy dashboard via Power BI Service for live stakeholder access

---

## ✮⋆˙ License

This project is licensed under the [MIT License](LICENSE).

---

## ✮⋆˙ Relevance

Built as a portfolio project demonstrating skills directly applicable to **sales force effectiveness, business analytics, and data-driven decision-making** roles — the exact problem space tackled by consulting firms like ZS Associates.
