# etl_earthquakes.py
import requests
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
from config import (
    USGS_URL, START_YEAR, END_YEAR, MIN_MAG,
    MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT, MYSQL_DB
)

def get_engine():
    url = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    return create_engine(url)

def get_month_dates(year, month):
    start = datetime(year, month, 1)
    if month == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)
    return start, end

def fetch_one_month(year, month):
    start, end = get_month_dates(year, month)

    params = {
        "format": "geojson",
        "starttime": start.strftime("%Y-%m-%d"),
        "endtime": end.strftime("%Y-%m-%d"),
        "minmagnitude": MIN_MAG,
        "limit": 20000,
        "orderby": "time-asc"
    }

    resp = requests.get(USGS_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    rows = []
    for feat in data.get("features", []):
        prop = feat.get("properties", {})
        geom = feat.get("geometry", {}) or {}
        coords = geom.get("coordinates", [None, None, None])

        rows.append({
            "id": feat.get("id"),
            "time": prop.get("time"),
            "updated": prop.get("updated"),
            "latitude": coords[1],
            "longitude": coords[0],
            "depth_km": coords[2],
            "mag": prop.get("mag"),
            "magType": prop.get("magType"),
            "place": prop.get("place"),
            "status": prop.get("status"),
            "tsunami": prop.get("tsunami"),
            "sig": prop.get("sig"),
            "net": prop.get("net"),
            "nst": prop.get("nst"),
            "dmin": prop.get("dmin"),
            "rms": prop.get("rms"),
            "gap": prop.get("gap"),
            "magError": prop.get("magError"),
            "depthError": prop.get("depthError"),
            "magNst": prop.get("magNst"),
            "locationSource": prop.get("locationSource"),
            "magSource": prop.get("magSource"),
            "types": prop.get("types"),
            "ids": prop.get("ids"),
            "sources": prop.get("sources"),
            "type": prop.get("type"),
        })
    return pd.DataFrame(rows)

def extract_country(place):
    if pd.isna(place):
        return None
    if "," in place:
        return place.split(",")[-1].strip()
    return place.strip()

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # time columns
    df["time"] = pd.to_datetime(df["time"], unit="ms", errors="coerce")
    df["updated"] = pd.to_datetime(df["updated"], unit="ms", errors="coerce")

    # numeric columns
    num_cols = ["mag","depth_km","nst","dmin","rms",
                "gap","magError","depthError","magNst","sig","tsunami"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # country from place (text processing / simple regex logic)
    df["country"] = df["place"].apply(extract_country)

    # date parts
    df["year"] = df["time"].dt.year
    df["month"] = df["time"].dt.month
    df["day"] = df["time"].dt.day
    df["day_of_week"] = df["time"].dt.day_name()
    df["hour"] = df["time"].dt.hour

    # depth category
    def depth_cat(d):
        if pd.isna(d):
            return "unknown"
        if d <= 50:
            return "shallow"
        elif d <= 300:
            return "intermediate"
        else:
            return "deep"

    # strength flag
    def strength(m):
        if pd.isna(m):
            return "unknown"
        if m < 5:
            return "low"
        elif m < 7:
            return "moderate"
        else:
            return "strong"

    df["depth_category"] = df["depth_km"].apply(depth_cat)
    df["strength_flag"] = df["mag"].apply(strength)

    # missing values
    for c in ["mag","depth_km"]:
        med = df[c].median()
        df[c] = df[c].fillna(med)

    df["tsunami"] = df["tsunami"].fillna(0).astype(int)

    # quality
    df.dropna(subset=["id","time","latitude","longitude"], inplace=True)
    df.drop_duplicates(subset=["id"], inplace=True)

    return df

def main():
    all_parts = []
    for year in range(START_YEAR, END_YEAR + 1):
        for month in range(1, 13):
            print(f"Fetching {year}-{month:02d} ...")
            df_m = fetch_one_month(year, month)
            if not df_m.empty:
                all_parts.append(df_m)

    if not all_parts:
        print("No data fetched.")
        return

    df_raw = pd.concat(all_parts, ignore_index=True)
    print("Raw rows:", len(df_raw))

    df_clean = clean_dataframe(df_raw)
    print("Clean rows:", len(df_clean))

    engine = get_engine()
    df_clean.to_sql("earthquakes", engine, if_exists="replace", index=False)
    print("Loaded clean data into MySQL table 'earthquakes'.")

if __name__ == "__main__":
    main()
