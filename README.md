## Global Seismic Trends: Data-Driven Earthquake Insights

This project analyzes 5 years of global earthquake data from the USGS Earthquake Catalog API using Python, MySQL, SQL, and Streamlit.

The pipeline:

Fetches earthquake data from the USGS API (GeoJSON format) for a 5‑year range

Cleans and preprocesses it with Pandas (types, missing values, datetime conversion)

Adds extra fields like country, year, month, day_of_week, hour, depth_category, strength_flag

Stores the final data in a MySQL table called earthquakes

Runs 30 SQL queries to study magnitude, depth, time trends, tsunamis, and data quality

Visualizes insights in a Streamlit dashboard (tabs for introduction, SQL queries, insights, and developer info)

## How to Run

Create the MySQL database and table using db_setup.sql.

Run etl_earthquakes.py to fetch, clean, and load the data.

Start the dashboard with streamlit run app_streamlit_nav.py.