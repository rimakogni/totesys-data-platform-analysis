import pandas as pd

def build_dim_date_from_series(*series: pd.Series) -> pd.DataFrame:
    if not series:
        return pd.DataFrame(columns=[
            "date_id","date","year","month","day",
            "day_of_week","day_name","month_name","quarter"
        ])

    # merge multiple series together NaT
    merged = pd.concat([pd.to_datetime(s, errors="coerce") for s in series], ignore_index=True)
    dates = merged.dropna().drop_duplicates().sort_values()

    out = pd.DataFrame({
        "date_id": dates.dt.strftime("%Y%m%d").astype(int),  
        "date": dates.dt.date,                               
        "year": dates.dt.year,
        "month": dates.dt.month,
        "day": dates.dt.day,
        "day_of_week": dates.dt.weekday + 1,                 
        "day_name": dates.dt.day_name(),
        "month_name": dates.dt.month_name(),
        "quarter": dates.dt.quarter,
    })

    return out.reset_index(drop=True)


# s = pd.Series(["2025-01-01", "2025-01-01", "2025-02-15", None, "2025-03-01"])
# dim_date = build_dim_date_from_series(s)
""" 
would output:
    date_id        date  year  month  day  day_of_week   day_name month_name  quarter
0  20250101  2025-01-01  2025      1    1            3  Wednesday    January        1
1  20250215  2025-02-15  2025      2   15            6   Saturday   February        1
2  20250301  2025-03-01  2025      3    1            6   Saturday      March        1
"""