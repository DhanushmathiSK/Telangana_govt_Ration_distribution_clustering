# Telangana PDS Analytics: Shop Performance Clustering

Clusters about 17,300 Fair Price Shops in Telangana by behavior, using monthly
transaction and card status data (Jan 2023 to May 2025), and flags unusual shops.

## Methods
Data integration, feature engineering, PCA, K-Means (k=5), DBSCAN, Streamlit dashboard.

## Folder structure
(paste the tree from Step 1)

## How to run
1. python -m venv venv && venv\Scripts\activate
2. pip install -r requirements.txt
3. streamlit run app/app.py

## Data
Source: Telangana Open Data Portal. Processed files are in data/processed/.
Raw files are not included.

## Key findings
(3 to 4 bullet points from your report)

## Limitations
Oct 2024 missing; data covers 28 months; flagged shops are review candidates, not proven fraud.