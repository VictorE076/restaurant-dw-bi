"""
Pagina Streamlit pentru DW, rularea procesului ETL (Full Refresh) si verificarea reconcilierii OLTP vs DW
"""

import time
import pandas as pd
import streamlit as st

# test standalone

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# 

from services.etl import (
    DW_TABLES,
    OLTP_TABLES,
    fetch_table_preview,
    get_dw_reconciliation_stats,
    get_dw_table_counts,
    get_oltp_reconciliation_stats,
    get_oltp_table_counts,
    run_full_refresh,
    search_table_by_id
)

st.set_page_config(page_title = "Data Warehouse & ETL", layout = "wide")
st.title("Administrare DW & ETL")
st.caption("Pagina de administrare a Data Warehouse-ului si a procesului ETL (Full Refresh)")


# Control ETL (Full Refresh)

st.subheader("Proces ETL (Full Refresh)")

col_btn, col_info = st.columns([1,2])

with col_btn:
    refresh_clicked = st.button("Ruleaza Full Refresh ETL", type = "primary", use_container_width = True)

with col_info:
    st.info("Procedura REFRESH_DW reincarca atomic dimensiunile si tabela de fapte 'FACT_SALES' (doar comenzile 'COMPLETED')")

if refresh_clicked:
    start_ts = time.perf_counter()
    try:
        with st.spinner("Se ruleaza procesul ETL (Full Refresh)..."):
            result = run_full_refresh()
        elapsed_time = time.perf_counter() - start_ts

        st.success(f"Procesul ETL (Full Refresh) s-a finalizat cu succes in {elapsed_time:.2f} secunde.")

        diff_rows = []
        for tbl in DW_TABLES:
            before_cnt = result["counts_before"].get(tbl, 0)
            after_cnt = result["counts_after"].get(tbl, 0)
            diff_rows.append(
                {
                    "Tabela DW": tbl,
                    "Randuri inainte de refresh": before_cnt,
                    "Randuri dupa refresh": after_cnt,
                    "Diferenta": after_cnt - before_cnt
                }
            )

        st.dataframe(pd.DataFrame(diff_rows), use_container_width = True, hide_index = True)

    except Exception as exc:
        st.error(f"Eroare la rularea procesului ETL (ROLLBACK efectuat): {exc}")

st.divider()


# Reconciliere OLTP (COMPLETED) vs DW (FACT_SALES)

st.subheader("Reconciliere OLTP vs Data Warehouse")

try:
    oltp_stats = get_oltp_reconciliation_stats()
    dw_stats = get_dw_reconciliation_stats()

    if oltp_stats == dw_stats:
        st.success("Reconciliere OLTP vs DW OK: datele sunt consistente.")
    else:
        st.warning("Reconciliere OLTP vs DW esuata: datele nu sunt consistente!")

    m1,m2,m3,m4 = st.columns(4)

    m1.metric("Comenzi (DW vs OLTP)",
              f"{dw_stats['nr_comenzi']:,}",
              delta = dw_stats["nr_comenzi"] - oltp_stats["nr_comenzi"]
              )

    m2.metric("Pozitii comanda",
              f"{dw_stats['nr_pozitii']:,}",
              delta = dw_stats["nr_pozitii"] - oltp_stats["nr_pozitii"]
              )

    m3.metric("Cantitate totala",
              f"{dw_stats['suma_cantitati']:,}",
              delta = dw_stats["suma_cantitati"] - oltp_stats["suma_cantitati"]
              )

    m4.metric("Valoare vanzari (RON)",
              f"{dw_stats['suma_vanzari']:,.2f}",
              delta = round(dw_stats["suma_vanzari"] - oltp_stats["suma_vanzari"], 2)
              )

    recon_df = pd.DataFrame(
        [
            {"Sursa": "RESTAURANT_OLTP (COMPLETED)", **oltp_stats},
            {"Sursa": "RESTAURANT_DW (FACT_SALES)", **dw_stats}
        ]
    ).rename(
        columns={
            "nr_comenzi": "Nr. Comenzi",
            "nr_pozitii": "Nr. Pozitii",
            "suma_cantitati": "Suma Cantitati",
            "suma_vanzari": "Suma Vanzari (RON)",
        }
    )

    st.dataframe(recon_df, use_container_width = True, hide_index = True)

except Exception as exc:
    st.error(f"Nu s-au putut incarca statisticile de reconciliere: {exc}")

st.divider()


# Explorator tabele (DW si OLTP)

st.subheader("Explorator tabele (DW & OLTP)")

tab_dw, tab_oltp = st.tabs(["Tabele Data Warehouse (7)", "Tabele Operationale OLTP (12)"])

with tab_dw:
    try:
        dw_counts = get_dw_table_counts()
        dw_summary_df = pd.DataFrame(
            [{"Tabela DW": k, "Numar Randuri": v} for k,v in dw_counts.items()]
        )

        col_tbl, col_prev = st.columns([1,2])

        with col_tbl:
            st.markdown("**Volum date per tabela DW**")
            st.dataframe(dw_summary_df, use_container_width = True, hide_index = True)

        with col_prev:
            st.markdown("**Previzualizare continut tabela DW**")
            c_sel, c_lim, c_page = st.columns([2,1,1])
            selected_dw_table = c_sel.selectbox("Alege tabela DW", DW_TABLES, key = "sel_dw")
            dw_limit = c_lim.selectbox("Randuri / pagina", [25,50,100,250,500], index = 1, key = "lim_dw")

            total_dw_rows = dw_counts.get(selected_dw_table, 0)
            total_dw_pages = max(1, (total_dw_rows + dw_limit - 1) // dw_limit)
            dw_page = c_page.number_input(
                f"Pagina (1 - {total_dw_pages})",
                min_value = 1,
                max_value = total_dw_pages,
                value = 1,
                step = 1,
                key = f"page_dw_{selected_dw_table}_{dw_limit}"
            )
            dw_offset = (dw_page - 1) * dw_limit

            dw_search_id = st.text_input(
                "Cauta dupa ID:",
                placeholder = "Ex: 1",
                key = f"search_dw_{selected_dw_table}"
            )

            if dw_search_id.strip():
                preview_dw = search_table_by_id("DW", selected_dw_table, dw_search_id)
                if preview_dw.empty:
                    st.warning(f"Nu s-a gasit nicio inregistrare cu ID-ul '{dw_search_id.strip()}' in tabela {selected_dw_table}.")
                else:
                    st.caption(f"Rezultatele gasite pentru ID **{dw_search_id.strip()}**: **{len(preview_dw)}** rand(uri)")
            else:
                preview_dw = fetch_table_preview("DW", selected_dw_table, limit = dw_limit, offset = dw_offset)
                if total_dw_rows > 0:
                    start_row = dw_offset + 1
                    end_row = min(dw_offset + len(preview_dw), total_dw_rows)
                    st.caption(f"Afisare randurile **{start_row:,} - {end_row:,}** din **{total_dw_rows:,}**")
            st.dataframe(preview_dw, use_container_width = True, hide_index = True)

    except Exception as exc:
        st.error(f"Eroare la citirea tabelelor DW: {exc}")

with tab_oltp:
    try:
        oltp_counts = get_oltp_table_counts()
        oltp_summary_df = pd.DataFrame(
            [{"Tabela OLTP": k, "Numar randuri": v} for k, v in oltp_counts.items()]
        )

        col_tbl_o, col_prev_o = st.columns([1,2])

        with col_tbl_o:
            st.markdown("**Volum date per tabela OLTP**")
            st.dataframe(oltp_summary_df, use_container_width = True, hide_index = True)

        with col_prev_o:
            st.markdown("**Previzualizare continut tabela OLTP**")
            c_sel_o, c_lim_o, c_page_o = st.columns([2,1,1])
            selected_oltp_table = c_sel_o.selectbox("Alege tabela OLTP", OLTP_TABLES, key = "sel_oltp")
            oltp_limit = c_lim_o.selectbox("Randuri / pagina", [25,50,100,250,500], index = 1, key = "lim_oltp")

            total_oltp_rows = oltp_counts.get(selected_oltp_table, 0)
            total_oltp_pages = max(1, (total_oltp_rows + oltp_limit - 1) // oltp_limit)
            oltp_page = c_page_o.number_input(
                f"Pagina (1 - {total_oltp_pages})",
                min_value = 1,
                max_value = total_oltp_pages,
                value = 1,
                step = 1,
                key = f"page_oltp_{selected_oltp_table}_{oltp_limit}"
            )
            oltp_offset = (oltp_page - 1) * oltp_limit         

            oltp_search_id = st.text_input(
                "Cauta dupa ID:",
                placeholder = "Ex: 1",
                key = f"search_dw_{selected_oltp_table}"
            )
            
            if oltp_search_id.strip():
                preview_oltp = search_table_by_id("OLTP", selected_oltp_table, oltp_search_id)
                if preview_oltp.empty:
                    st.warning(f"Nu s-a gasit nicio inregistrare cu ID-ul '{oltp_search_id.strip()}' in tabela {selected_oltp_table}.")
                else:
                    st.caption(f"Rezultatele gasite pentru ID **{oltp_search_id.strip()}**: **{len(preview_oltp)}** rand(uri)")
            else:   
                preview_oltp = fetch_table_preview("OLTP", selected_oltp_table, limit = oltp_limit, offset = oltp_offset)
                if total_oltp_rows > 0:
                    start_row_o = oltp_offset + 1
                    end_row_o = min(oltp_offset + len(preview_oltp), total_oltp_rows)
                    st.caption(f"Afisare randurile **{start_row_o:,} - {end_row_o:,}** din **{total_oltp_rows:,}**")
            st.dataframe(preview_oltp, use_container_width = True, hide_index = True)

    except Exception as exc:
        st.error(f"Eroare la citirea tabelelor OLTP: {exc}")