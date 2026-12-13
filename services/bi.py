from datetime import date
from pathlib import Path
import pandas as pd
from services.db import get_dw_connection

reports = Path(__file__).resolve().parent.parent / "database" / "reports"

def _load_sql(filename: str) -> str:
    path = reports / filename
    if not path.exists():
        raise FileNotFoundError(f"Fisierul SQL lipseste: {path}")
    return path.read_text(encoding = "utf-8").strip().rstrip(";")


def _run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    with get_dw_connection() as con:
        with con.cursor() as curs:
            curs.execute(sql, params or {})
            rows = curs.fetchall()
            columns = [col[0].lower() for col in curs.description]
    return pd.DataFrame(rows, columns = columns)


def get_filter() -> dict:
    """Incarca valorile pentru filtrele din dimensiunile DW"""

    df_rest = _run_query(
        """
        select distinct restaurant_id, restaurant_name, city_name
        from dim_restaurant
        order by restaurant_name asc
"""
    )

    df_cities = _run_query(
        """
        select distinct city_id, city_name
        from dim_restaurant
        where city_id is not null
        order by city_name asc

"""
    )


    df_categories = _run_query(

        """
        select distinct category_id, category_name
        from dim_dish
        where category_id is not null
        order by category_name asc
"""
    )

    df_dates = _run_query(
        """
        select min(calendar_date) as min_date, max(calendar_date) as max_date
        from dim_date
"""
    )

    min_dt = date(2025, 1, 1)
    max_dt = date.today()

    if not df_dates.empty and pd.notna(df_dates.loc[0, "min_date"]):
        min_dt = pd.to_datetime(df_dates.loc[0, "min_date"]).date()

    if not df_dates.empty and pd.notna(df_dates.loc[0, "max_date"]):
        max_dt = pd.to_datetime(df_dates.loc[0, "max_date"]).date()


    return{
        "restaurants" : df_rest,
        "cities": df_cities,
        "categories": df_categories,
        "min_date": min_dt,
        "max_date": max_dt,
    }


def run_report(
        report_code: str, 
        start_date: date,
        end_date: date,
        restaurant_id: int | None = None,
        city_id: int | None = None,
        category_id: int | None = None,
) -> pd.DataFrame:

    """Executa raportul sql selectat din database/reports/"""
    p_start = start_date.strftime("%Y-%m-%d")
    p_end = end_date.strftime("%Y-%m-%d")


    if report_code == "R01":
        sql = _load_sql("r01.sql")
        params = {
            "p_start_date": p_start,
            "p_end_date": p_end,
            "p_restaurant_id": int(restaurant_id) if restaurant_id is not None else None,
        }

    elif report_code == "R02":
        sql = _load_sql("r02.sql")
        params = {
            "p_start_date": p_start,
            "p_end_date": p_end,
            "p_restaurant_id": int(restaurant_id) if restaurant_id is not None else None,
        }

    elif report_code == "R03":
        sql = _load_sql("r03.sql")
        params = {
            "p_start_date": p_start,
            "p_end_date": p_end,
            "p_city_id": int(city_id) if city_id is not None else None,
            "p_category_id": int(category_id) if category_id is not None else None,
        }

    elif report_code == "R04":
        sql = _load_sql("r04.sql")
        params = {
            "p_start_date": p_start,
            "p_end_date": p_end,
            "p_restaurant_id": int(restaurant_id) if restaurant_id is not None else None,
        }

    elif report_code == "R05":
        sql = _load_sql("r05.sql")

        params = {
            "p_start_date": p_start,
            "p_end_date": p_end,
        }

    else:
        raise ValueError(f"Codul raportului este necunoscut: {report_code}")

    return _run_query(sql, params)