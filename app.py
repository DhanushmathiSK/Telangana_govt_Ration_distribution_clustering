from pathlib import Path
import pandas as pd
import streamlit as st
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

st.set_page_config(page_title="Telangana PDS Analytics", layout="wide")
DATA = Path(__file__).resolve().parent.parent / "data" / "processed"
COLORS = {0: "blue", 1: "green", 2: "orange", 3: "red", 4: "purple"}
FEATURES = ["avg_trans", "avg_cards", "participation", "portability_share",
            "rice_per_trans", "afsc_share", "cv_trans", "growth_pct"]

@st.cache_data
def load_shops():
    return pd.read_csv(DATA / "shops_clustered.csv", dtype={"shopNo": str, "distCode": str})

@st.cache_data
def load_monthly():
    return pd.read_csv(DATA / "dashboard_monthly.csv", dtype={"shopNo": str, "distCode": str},
                       parse_dates=["date"])

shops, monthly = load_shops(), load_monthly()
cname = shops.drop_duplicates("cluster").set_index("cluster")["cluster_name"].to_dict()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
districts = st.sidebar.multiselect("District", sorted(shops["distName"].unique()))
years = st.sidebar.multiselect("Year", sorted(monthly["year"].unique()),
                               default=sorted(monthly["year"].unique()))
clusters = st.sidebar.multiselect("Cluster", sorted(cname), default=sorted(cname),
                                  format_func=lambda c: f"{c}: {cname[c]}")

sf = shops[shops["cluster"].isin(clusters)]
mf = monthly[monthly["year"].isin(years) & monthly["cluster"].isin(clusters)]
if districts:
    sf = sf[sf["distName"].isin(districts)]
    mf = mf[mf["distName"].isin(districts)]

st.title("Telangana PDS: Fair Price Shop Performance Clusters")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Shops", f"{len(sf):,}")
c2.metric("Total transactions", f"{mf['noOfTrans'].sum():,.0f}")
c3.metric("Portability share", f"{mf['otherShopTransCnt'].sum() / max(mf['noOfTrans'].sum(), 1) * 100:.1f}%")
c4.metric("DBSCAN outliers", f"{int(sf['is_outlier'].sum()):,}")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Map", "Shop search", "Outliers"])

# ---------- Overview ----------
with tab1:
    left, right = st.columns(2)
    g = mf.groupby("date")[["otherShopTransCnt", "noOfTrans"]].sum()
    left.subheader("Portability share over time (%)")
    left.line_chart(g["otherShopTransCnt"] / g["noOfTrans"] * 100,
                    x_label="Month", y_label="Portability share (% of all transactions)")
    right.subheader("Shops per cluster")
    right.bar_chart(sf["cluster_name"].value_counts(),
                    x_label="Cluster", y_label="Number of shops")

    st.subheader("Portability share by cluster over time (%)")
    gc = mf.groupby(["date", "cluster_name"])[["otherShopTransCnt", "noOfTrans"]].sum()
    st.line_chart((gc["otherShopTransCnt"] / gc["noOfTrans"] * 100).unstack(),
                  x_label="Month", y_label="Portability share (% of transactions)")

    st.subheader("Cluster profile (mean of each feature)")
    st.dataframe(sf.groupby("cluster_name")[FEATURES].mean().round(2)
                 .assign(shops=sf["cluster_name"].value_counts()))

# ---------- Map ----------
with tab2:
    pts = sf.dropna(subset=["latitude", "longitude"])
    hot_choice = st.selectbox("Add hotspot heatmap for cluster", ["None"] + [cname[c] for c in sorted(cname)])
    MAX_POINTS = 3000
    shown = pts.sample(MAX_POINTS, random_state=1) if len(pts) > MAX_POINTS else pts
    if len(pts) > MAX_POINTS:
        st.caption(f"Showing a random {MAX_POINTS:,} of {len(pts):,} shops for speed. Filter by district to see all.")
    if pts.empty:
        st.warning("No shops with coordinates for this selection.")
    else:
        m = folium.Map(location=[pts["latitude"].mean(), pts["longitude"].mean()],
                       zoom_start=7 if len(districts) != 1 else 9, tiles="cartodbpositron")
        for r in shown.itertuples():
            folium.CircleMarker([r.latitude, r.longitude], radius=3, color=COLORS[r.cluster],
                                fill=True, fill_opacity=0.7,
                                tooltip=f"Shop {r.shopNo} | {r.cluster_name} | {r.distName}").add_to(m)
        if hot_choice != "None":
            hot = pts[pts["cluster_name"] == hot_choice]
            HeatMap(hot[["latitude", "longitude"]].values.tolist(), radius=15, blur=18).add_to(m)
        st.markdown(" &nbsp; ".join(f"<span style='color:{COLORS[c]}'>●</span> {c}: {cname[c]}"
                                    for c in sorted(cname)), unsafe_allow_html=True)
        st_folium(m, height=600, use_container_width=True, returned_objects=[])

# ---------- Shop search ----------
with tab3:
    q = st.text_input("Enter shopNo (e.g. 1425027)").strip()
    if q:
        row = shops[shops["shopNo"] == q]
        if row.empty:
            st.error("Shop not found.")
        else:
            s = row.iloc[0]
            st.subheader(f"Shop {q}: {s['officeName']}, {s['distName']}")
            st.write(f"**Cluster {s['cluster']}: {s['cluster_name']}**  |  "
                     f"DBSCAN outlier: {'Yes' if s['is_outlier'] else 'No'}  |  "
                     f"Low participation flag: {'Yes' if s['low_participation'] else 'No'}")
            avg = shops[shops["cluster"] == s["cluster"]][FEATURES].mean()
            cmp = pd.DataFrame({"Shop": s[FEATURES].astype(float), "Cluster average": avg})
            cmp["Shop vs cluster (%)"] = (cmp["Shop"] / cmp["Cluster average"] * 100).round(1)
            st.dataframe(cmp.round(3))
            st.bar_chart(cmp["Shop vs cluster (%)"],
                         x_label="Feature",
                         y_label="Shop value as % of cluster average (100 = same as average)")

            mine = monthly[monthly["shopNo"] == q].set_index("date")["noOfTrans"]
            peers = monthly[monthly["cluster"] == s["cluster"]].groupby("date")["noOfTrans"].mean()
            st.subheader("Monthly transactions: this shop vs cluster average")
            st.line_chart(pd.DataFrame({"This shop": mine, "Cluster average per shop": peers}),
                          x_label="Month", y_label="Transactions per month")

# ---------- Outliers ----------
with tab4:
    flagged = sf[sf["is_outlier"] | sf["low_participation"]].sort_values("part_z")
    st.write(f"{len(flagged)} shops flagged (DBSCAN noise or participation far below their cluster). "
             "These are candidates for review, not proof of fraud.")
    st.dataframe(flagged[["distName", "shopNo", "cluster_name", "avg_cards", "avg_trans",
                          "participation", "portability_share", "part_z", "is_outlier"]])
    st.download_button("Download flagged shops (CSV)", flagged.to_csv(index=False), "flagged_shops.csv")