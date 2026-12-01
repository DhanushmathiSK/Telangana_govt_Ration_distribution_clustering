# Telangana PDS Analytics: Shop Performance Clustering

Clusters about 17,300 Fair Price Shops in Telangana by behavior, using monthly
transaction and card status data (Jan 2023 to May 2025), and flags unusual shops.

## Methods
Data integration, feature engineering, PCA, K-Means (k=5), DBSCAN, Streamlit dashboard.

## Folder structure
telangana-pds-analytics/
├── data/
│   └── processed/
├── notebooks/
├── app/
│   └── app.py
├── reports/
├── requirements.txt
├── .gitignore
└── README.md

## How to run
1. python -m venv venv && venv\Scripts\activate
2. pip install -r requirements.txt
3. streamlit run app/app.py

## Data
Source: Telangana Open Data Portal. Processed files are in data/processed/.
Raw files are not included.

## Key findings
**The headline insight

Ration use in Telangana is no longer local, and that non-local load is concentrated in about a third of shops while the rest stay almost purely local.

What the data shows:

Overall: 35.6% of all transactions happen at a shop other than the cardholder's home shop, and the share rose from 33.5% to 37.8% in 28 months.
It is uneven:
The 11,745 shops in the two mainstream rural clusters (68% of shops) have only about 13% non-local traffic.
The 5,588 shops in the Urban Portability Hubs, Busy Town and Volatile clusters (32% of shops) have 51% to 77% non-local traffic.
Registered cards give a misleading picture of demand. 1,702 shops handle more transactions than they have assigned cards, and their average portability share is 0.67 against 0.28 for all shops.

Why this matters

Supply planning: Stock allocated on registered cards under-supplies hub shops and over-supplies shops whose cardholders go elsewhere.
Fraud checks: Participation is the wrong measure unless you separate portability traffic from the shop's own cards. High participation is normal for hubs. Low participation is the real warning sign.
Policy: One Nation One Ration Card is actually being used, and use is growing fastest where shops are least stable (the Volatile cluster went from 49.7% to 59.1% non-local).

Supporting insights

Anomalies are concentrated. 61% of DBSCAN outliers sit in the Volatile cluster and none in the Stable Mainstream cluster, so monitoring can focus on a small group.
Review candidates are geographic. Low-participation shops cluster in Nalgonda, Mahabubabad, Nagarkurnool, Mahbubnagar and Suryapet.
Clusters capture behavior, not just geography. Purity is 0.938, but about half of the urban shops behave like town or rural shops.

## Limitations
Oct 2024 missing; data covers 28 months; flagged shops are review candidates, not proven fraud.
