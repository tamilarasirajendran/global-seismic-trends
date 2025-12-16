# config.py

# USGS Earthquake API
USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

# Last 5 years range (example: 2020–2024)
START_YEAR = 2020
END_YEAR = 2024
MIN_MAG = 3.0  # consider earthquakes with magnitude >= 3.0

# MySQL connection details
MYSQL_USER = "root"
MYSQL_PASSWORD = "your_password"  
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_DB = "earthquakes_db"
