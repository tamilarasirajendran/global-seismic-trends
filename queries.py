# queries.py

QUERIES = {
    # Magnitude & Depth
    "1. Top 10 strongest earthquakes": """
        SELECT id, time, place, mag, depth_km
        FROM earthquakes
        ORDER BY mag DESC
        LIMIT 10;
    """,

    "2. Top 10 deepest earthquakes": """
        SELECT id, time, place, mag, depth_km
        FROM earthquakes
        ORDER BY depth_km DESC
        LIMIT 10;
    """,

    "3. Shallow < 50 km and mag > 7.5": """
        SELECT id, time, place, mag, depth_km
        FROM earthquakes
        WHERE depth_km < 50
          AND mag > 7.5;
    """,

    "4. Average depth per continent": """
        -- requires 'continent' column
        SELECT continent,
               AVG(depth_km) AS avg_depth_km
        FROM earthquakes
        GROUP BY continent
        ORDER BY avg_depth_km DESC;
    """,

    "5. Average magnitude per magType": """
        SELECT magType,
               COUNT(*) AS quake_count,
               AVG(mag) AS avg_mag
        FROM earthquakes
        WHERE magType IS NOT NULL
        GROUP BY magType
        ORDER BY avg_mag DESC;
    """,

    # Time Analysis
    "6. Year with most earthquakes": """
        SELECT year,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY year
        ORDER BY quake_count DESC
        LIMIT 1;
    """,

    "7. Month with highest earthquakes": """
        SELECT year,
               month,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY year, month
        ORDER BY quake_count DESC
        LIMIT 1;
    """,

    "8. Day of week with most earthquakes": """
        SELECT day_of_week,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY day_of_week
        ORDER BY quake_count DESC;
    """,

    "9. Earthquakes per hour of day": """
        SELECT hour,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY hour
        ORDER BY hour;
    """,

    "10. Most active reporting network (net)": """
        SELECT net,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY net
        ORDER BY quake_count DESC
        LIMIT 1;
    """,

    # Casualties & Economic Loss (assumed extra columns)
    #  "11. Top 5 places with highest casualties": """
    #     -- requires 'casualties' column
    #     SELECT place,
    #            country,
    #            SUM(casualties) AS total_casualties
    #     FROM earthquakes
    #     GROUP BY place, country
    #     ORDER BY total_casualties DESC
    #     LIMIT 5;
    # """,

    # "12. Total economic loss per continent": """
    #     -- requires 'continent' and 'economic_loss' columns
    #     SELECT continent,
    #            SUM(economic_loss) AS total_economic_loss
    #     FROM earthquakes
    #     GROUP BY continent
    #     ORDER BY total_economic_loss DESC;
    # """,

    # "13. Average economic loss by alert level": """
    #     -- requires 'alert' and 'economic_loss' columns
    #     SELECT alert,
    #            AVG(economic_loss) AS avg_economic_loss
    #     FROM earthquakes
    #     GROUP BY alert
    #     ORDER BY avg_economic_loss DESC;
    # """,

    # Event Type & Quality Metrics
    "14. Reviewed vs automatic (status)": """
        SELECT status,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY status;
    """,

    "15. Count by earthquake type": """
        SELECT type,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY type;
    """,

    "16. Number of earthquakes by data type (types)": """
        SELECT types,
               COUNT(*) AS quake_count
        FROM earthquakes
        GROUP BY types
        ORDER BY quake_count DESC;
    """,

    "17. Average RMS and gap per continent": """
        -- requires 'continent' column
        SELECT continent,
               AVG(rms) AS avg_rms,
               AVG(gap) AS avg_gap
        FROM earthquakes
        GROUP BY continent;
    """,

    "18. Events with high station coverage (nst > 50)": """
        SELECT id, time, place, mag, nst
        FROM earthquakes
        WHERE nst > 50
        ORDER BY nst DESC;
    """,

    # Tsunamis & Alerts
    "19. Tsunamis triggered per year": """
        SELECT year,
               COUNT(*) AS tsunami_quakes
        FROM earthquakes
        WHERE tsunami = 1
        GROUP BY year
        ORDER BY year;
    """,

    # "20. Earthquakes by alert levels": """
    #     -- requires 'alert' column
    #     SELECT alert,
    #            COUNT(*) AS quake_count
    #     FROM earthquakes
    #     GROUP BY alert
    #     ORDER BY quake_count DESC;
    # """,

    # Seismic Pattern & Trends
    "21. Top 5 countries by avg magnitude (past 10 years)": """
        SELECT country,
               COUNT(*) AS quake_count,
               AVG(mag) AS avg_mag
        FROM earthquakes
        WHERE country IS NOT NULL
          AND year >= (SELECT MAX(year) - 9 FROM earthquakes)
        GROUP BY country
        HAVING COUNT(*) >= 10
        ORDER BY avg_mag DESC
        LIMIT 5;
    """,

    "22. Countries with both shallow and deep in same month": """
        SELECT DISTINCT country, year, month
        FROM earthquakes
        WHERE country IS NOT NULL
        GROUP BY country, year, month
        HAVING SUM(depth_category = 'shallow') > 0
           AND SUM(depth_category = 'deep') > 0
        ORDER BY year, month, country;
    """,

    "23. Year-over-year growth in total earthquakes": """
        WITH yearly AS (
            SELECT year,
                   COUNT(*) AS quake_count,
                   LAG(COUNT(*)) OVER (ORDER BY year) AS prev_count
            FROM earthquakes
            GROUP BY year
        )
        SELECT year,
               quake_count,
               prev_count,
               CASE
                 WHEN prev_count IS NULL OR prev_count = 0 THEN NULL
                 ELSE ROUND((quake_count - prev_count) * 100.0 / prev_count, 2)
               END AS growth_percent
        FROM yearly
        ORDER BY year;
    """,

    "24. Top 3 most active regions (freq + avg mag)": """
        -- region = country
        WITH stats AS (
            SELECT country,
                   COUNT(*) AS quake_count,
                   AVG(mag) AS avg_mag
            FROM earthquakes
            WHERE country IS NOT NULL
            GROUP BY country
        )
        SELECT country,
               quake_count,
               ROUND(avg_mag, 2) AS avg_mag
        FROM stats
        ORDER BY quake_count DESC, avg_mag DESC
        LIMIT 3;
    """,

    # Depth, Location & Distance-Based
    "25. Avg depth within ±5° of equator by country": """
        SELECT country,
               AVG(depth_km) AS avg_depth_equatorial
        FROM earthquakes
        WHERE latitude BETWEEN -5 AND 5
          AND country IS NOT NULL
        GROUP BY country
        ORDER BY avg_depth_equatorial;
    """,

    "26. Countries with highest shallow:deep ratio": """
        WITH depth_counts AS (
            SELECT country,
                   SUM(depth_category = 'shallow') AS shallow_cnt,
                   SUM(depth_category = 'deep') AS deep_cnt
            FROM earthquakes
            WHERE country IS NOT NULL
            GROUP BY country
        )
        SELECT country,
               shallow_cnt,
               deep_cnt,
               CASE
                 WHEN deep_cnt = 0 THEN NULL
                 ELSE ROUND(shallow_cnt * 1.0 / deep_cnt, 2)
               END AS shallow_to_deep_ratio
        FROM depth_counts
        WHERE shallow_cnt > 0
        ORDER BY shallow_to_deep_ratio DESC
        LIMIT 10;
    """,

    "27. Avg magnitude difference: tsunami vs no-tsunami": """
        SELECT
            (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 1) AS avg_mag_tsunami,
            (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 0) AS avg_mag_no_tsunami,
            (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 1)
              - (SELECT AVG(mag) FROM earthquakes WHERE tsunami = 0) AS mag_diff;
    """,

    "28. Lowest data reliability (highest gap + rms)": """
        SELECT id,
               time,
               place,
               mag,
               gap,
               rms,
               (COALESCE(gap, 0) + COALESCE(rms, 0)) AS error_score
        FROM earthquakes
        ORDER BY error_score DESC
        LIMIT 20;
    """,

    "29. Consecutive earthquakes within 50 km & 1 hour": """
        WITH ordered AS (
            SELECT
                id,
                time,
                latitude,
                longitude,
                LEAD(id) OVER (ORDER BY time) AS next_id,
                LEAD(time) OVER (ORDER BY time) AS next_time,
                LEAD(latitude) OVER (ORDER BY time) AS next_lat,
                LEAD(longitude) OVER (ORDER BY time) AS next_lon
            FROM earthquakes
        ),
        pairs AS (
            SELECT
                id,
                time,
                next_id,
                next_time,
                2 * 6371 * ASIN(
                    SQRT(
                        POWER(SIN(RADIANS(next_lat - latitude) / 2), 2) +
                        COS(RADIANS(latitude)) * COS(RADIANS(next_lat)) *
                        POWER(SIN(RADIANS(next_lon - longitude) / 2), 2)
                    )
                ) AS distance_km,
                TIMESTAMPDIFF(MINUTE, time, next_time) AS minutes_diff
            FROM ordered
            WHERE next_id IS NOT NULL
        )
        SELECT *
        FROM pairs
        WHERE distance_km <= 50
          AND minutes_diff BETWEEN 0 AND 60
        ORDER BY time;
    """,

    "30. Deep-focus earthquakes > 300 km by country": """
        SELECT country,
               COUNT(*) AS deep_focus_quakes
        FROM earthquakes
        WHERE depth_km > 300
          AND country IS NOT NULL
        GROUP BY country
        ORDER BY deep_focus_quakes DESC
        LIMIT 10;
    """
}
