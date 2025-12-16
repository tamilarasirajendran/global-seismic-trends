import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from config import MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT, MYSQL_DB
from queries import QUERIES   # 30 SQL queries dict


# ---------- DB helpers ----------
def get_engine():
    url = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    return create_engine(url)


@st.cache_data
def load_data():
    engine = get_engine()
    df = pd.read_sql("SELECT * FROM earthquakes", engine)
    return df


def run_query(sql: str) -> pd.DataFrame:
    engine = get_engine()
    return pd.read_sql(sql, engine)


# ----------------- Main app -----------------
def main():
    st.set_page_config(page_title="Global Seismic Trends", layout="wide")

    df = load_data()

    # Top navigation bar
    menu = st.radio(
        "Navigation",
        ["Introduction", "SQL Queries", "Insights", "Developed By"],
        horizontal=True
    )

    # ---------- 1. Introduction ----------
    if menu == "Introduction":
        st.title("Global Seismic Trends: Data-Driven Earthquake Insights")

        st.markdown("""
        **Objective:**  
        Analyze global earthquake data from the USGS API for the last 5 years to understand patterns in magnitude, depth, time, and location.

        **Tech Stack:**  
        Python (Pandas, Requests, Regex), MySQL, SQLAlchemy, Streamlit.
        """)

        st.subheader("Sample data (first 20 rows)")
        st.dataframe(df.head(20))

    # ---------- 2. SQL Queries ----------
    elif menu == "SQL Queries":
        st.title("SQL Queries")

        query_name = st.selectbox("Select a query", list(QUERIES.keys()))
        sql = QUERIES[query_name]

        # Query text HIDE – only title + result
        st.subheader(f"Result for: {query_name}")

        if st.button("Run query"):
            result_df = run_query(sql)
            st.dataframe(result_df)

    # ---------- 3. Insights ----------
    elif menu == "Insights":
        st.title("Insights & Visualizations")

        st.sidebar.header("Filters (Insights)")
        years = sorted(df["year"].dropna().unique())
        year_sel = st.sidebar.multiselect("Year", years, default=years)

        mag_min, mag_max = float(df["mag"].min()), float(df["mag"].max())
        mag_range = st.sidebar.slider("Magnitude range", mag_min, mag_max, (mag_min, mag_max))

        q = df[df["year"].isin(year_sel)]
        q = q[(q["mag"] >= mag_range[0]) & (q["mag"] <= mag_range[1])]

        st.subheader("Summary")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total earthquakes", len(q))
        col2.metric("Max magnitude", round(q["mag"].max(), 2) if not q.empty else 0)

        # depth column name: if schema uses depthkm, use that
        depth_col = "depth_km"
        col3.metric(
            "Avg depth (km)",
            round(q["depth_km"].mean(), 2) if (not q.empty and depth_col in q.columns) else 0
        )

        if not q.empty:
            # Line chart – earthquakes per year
            st.subheader("Earthquakes per year (line chart)")
            year_counts = q.groupby("year")["id"].count().reset_index(name="count")
            st.line_chart(year_counts.set_index("year"))

            # Map – locations
            st.subheader("Earthquake locations (map)")
            map_df = q[["latitude", "longitude"]].dropna()
            if not map_df.empty:
                st.map(map_df)
            else:
                st.write("No locations to display for selected filters.")

            # Magnitude distribution
            st.subheader("Magnitude distribution")
            mag_bins = pd.cut(q["mag"], bins=10)
            mag_counts = (
                q.groupby(mag_bins)["id"]
                .count()
                .reset_index(name="count")
            )
            mag_counts["bin"] = mag_counts["mag"].astype(str)
            st.bar_chart(mag_counts.set_index("bin")["count"])

        else:
            st.warning("No data for selected filters. Please adjust filters.")

    # ---------- 4. Developed By ----------
    else:
        st.title("Developed By")
        st.markdown("""
        **Project Title:** Global Seismic Trends: Data-Driven Earthquake Insights  

        **Developed by:** *Tamilarasi Rajendran*  
        """)


if __name__ == "__main__":
    main()
