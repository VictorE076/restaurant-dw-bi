# Serviciu pentru organizarea procesului ETL (Full Refresh) si citirea 
# metricilor comparattive OLTP vs DW pentru pagina Warehouse

from typing import Any
import pandas as pd
from services.db import get_dw_connection, get_oltp_connection

DW_TABLES = [
    "DIM_DATE",
    "DIM_RESTAURANT",
    "DIM_DISH",
    "DIM_CUSTOMER",
    "DIM_ORDER_CHANNEL",
    "DIM_PAYMENT_METHOD",
    "FACT_SALES"
]

OLTP_TABLES = [
    "COUNTY",
    "JOB_POSITION",
    "CUSTOMER",
    "DISH_CATEGORY",
    "PAYMENT_METHOD",
    "ORDER_CHANNEL",
    "CITY",
    "DISH",
    "RESTAURANT",
    "EMPLOYEE",
    "CUSTOMER_ORDER",
    "ORDER_ITEM"
]

def _fetch_reconciliation_stats(cursor) -> dict[str, Any]:
    """Calculeaza agregatele de control din DW (FACT_SALES) pe un cursor activ."""
    cursor.execute(
        """
        SELECT
            COUNT(DISTINCT order_id) AS nr_comenzi,
            COUNT(order_item_id) AS nr_pozitii,
            NVL(SUM(quantity), 0) AS suma_cantitati,
            NVL(SUM(sales_amount), 0) AS suma_vanzari
        FROM FACT_SALES
        """
    )
    row = cursor.fetchone()
    return {
        "nr_comenzi": int(row[0]),
        "nr_pozitii": int(row[1]),
        "suma_cantitati": int(row[2]),
        "suma_vanzari": round(float(row[3]), 2)
    }


def get_dw_reconciliation_stats() -> dict[str, Any]:
    """Returneaza agregatele curente din DW (FACT_SALES) pentru afisare in UI."""
    with get_dw_connection() as conn:
        cursor = conn.cursor()
        return _fetch_reconciliation_stats(cursor)


def get_oltp_reconciliation_stats() -> dict[str, Any]:
    """Returneaza agregatele de control din OLTP (exclusic comenzi COMPLETED)."""
    with get_oltp_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                COUNT(DISTINCT co.order_id) AS nr_comenzi,
                COUNT(oi.order_item_id) AS nr_pozitii,
                NVL(SUM(oi.quantity), 0) AS suma_cantitati,
                NVL(SUM(ROUND(oi.quantity * oi.unit_price, 2)), 0) AS suma_vanzari
            FROM CUSTOMER_ORDER co
            JOIN ORDER_ITEM oi ON co.order_id = oi.order_id
            WHERE co.status = 'COMPLETED'
            """
        )
        row = cursor.fetchone()
        return {
            "nr_comenzi": int(row[0]),
            "nr_pozitii": int(row[1]),
            "suma_cantitati": int(row[2]),
            "suma_vanzari": round(float(row[3]), 2)
        }


def get_dw_table_counts() -> dict[str, int]:
    """Returneaza numarul de randuri pentru fiecare dintre cele 7 tabele DW."""
    counts: dict[str, int] = {}
    with get_dw_connection() as conn:
        cursor = conn.cursor()
        for table_name in DW_TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            counts[table_name] = int(cursor.fetchone()[0])
    return counts


def get_oltp_table_counts() -> dict[str, int]:
    """Returneaza numarul de randuri pentru cele 12 tabele OLTP."""
    counts: dict[str, int] = {}
    with get_oltp_connection() as conn:
        cursor = conn.cursor()
        for table_name in OLTP_TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            counts[table_name] = int(cursor.fetchone()[0])
    return counts


def fetch_table_preview(schema_type: str, table_name: str, limit: int = 100, offset: int = 0) -> pd.DataFrame:
    """Returneaza un esantion paginat (primele 'limit' randuri) dintr-o tabela validata prin whitelist."""
    if schema_type == "DW":
        if table_name not in DW_TABLES:
            raise ValueError(f"Tabela DW invalida: {table_name}")
        conn_factory = get_dw_connection
    elif schema_type == "OLTP":
        if table_name not in OLTP_TABLES:
            raise ValueError(f"Tabela OLTP invalida: {table_name}")
        conn_factory = get_oltp_connection
    else:
        raise ValueError("Tip schema invalid. Trebuie sa fie 'DW' sau 'OLTP'.")

    safe_limit = max(1, min(int(limit), 1000))
    safe_offset = max(0, int(offset))
    query = f"SELECT * FROM {table_name} ORDER BY 1 OFFSET :row_offset ROWS FETCH FIRST :row_limit ROWS ONLY"

    with conn_factory() as conn:
        cursor = conn.cursor()
        cursor.execute(query, {"row_offset": safe_offset, "row_limit": safe_limit })
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
        return pd.DataFrame(rows, columns=columns)


def run_full_refresh() -> dict[str, Any]:
    """
    Executa RESTAURANT_DW.REFRESH_DW:
    1. Colecteaza starea DW inainte de refresh
    2. Apeleaza procedura PL/SQL (fara commit)
    3. Verifica reconcilierea exacta intre OLTP (COMPLETED) si DW (FACT_SALES)
    4. Executa commit daca reconcilierea este OK, altfel rollback
    """

    counts_before = get_dw_table_counts()
    oltp_expected = get_oltp_reconciliation_stats()

    conn = get_dw_connection()
    try:
        cursor = conn.cursor()
        cursor.callproc("RESTAURANT_DW.REFRESH_DW")

        dw_actual = _fetch_reconciliation_stats(cursor)
        if dw_actual != oltp_expected:
            raise RuntimeError(
                f"Reconciliere esuata! OLTP asteptat: {oltp_expected}, DW actual: {dw_actual}"
            )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    counts_after = get_dw_table_counts()
    return {
        "counts_before": counts_before,
        "counts_after": counts_after,
        "oltp_stats": oltp_expected,
        "dw_stats": dw_actual
    }