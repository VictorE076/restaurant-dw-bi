import pandas as pd
import plotly.express as px
import streamlit as st
from services.bi import get_filter, run_report

st.set_page_config(page_title = "Rapoarte BI", layout = "wide")
st.title("Rapoarte si Vizualizari BI")

try:
    options = get_filter()
except Exception as e:
    st.error(f"Eroare la conectarea cu DW: {e}")
    st.stop()

REPORTS = {
    "R01" : {
        "title": "R01 - Vanzari si comenzi lunare per restaurant",
        "desc": "Valoarea totala a vanzarilor si namar de comenzi lunare, inclusiv lunile cu 0 vanzari dupa data deschiderii",
        "filters": ["date", "restaurant"],
    },

    "R02" : {
        "title": "R02 - Ponderea vanzarilor pe modalitate de comanda",
        "desc": "Distributia vanzarilor pe tipuri de comanda (in restaurant, la pachet, etc.) in restaurantele si perioada selectate",
        "filters":["date", "restaurant"],
    },

    "R03" : {
        "title": "R03 - Top 3 preparate per categorie",
        "desc": " Cele mai vandute 3 preparate din fiecare categorie, filtrare dupa oras, perioada, categorie ",
        "filters":["date", "city", "category"],
    },
    "R04" : {
        "title": "R04 - Evolutie si variatie procentuala lunara",
        "desc" : "Variatia procentuala a vanzarilott fata de luna anterioara pe calendar",
        "filters": ["date", "restaurant"],
    },
    "R05" : {
        "title": "R05 - Analiza multidimensioanala CUBE (Oras - Canal - Plata)",
        "desc" : "Distributia vanzarilor, comenzilor si cantitatilor pe combinatii de oras, metoda de plata, cu subtotaluri si total",
        "filters": ["date"]
    },

}

select_code = st.selectbox(
    "Selecteaza raportul analitic",
    options = list(REPORTS.keys()),
    format_func=lambda c: REPORTS[c]["title"],
)

meta = REPORTS[select_code]
st.caption(meta["desc"])

# Filtre dinamice

st.subheader("Filtre raport")
f_col = st.columns(4)

def_start = options["min_date"]
def_end = options["max_date"]

if def_start>def_end:
    def_start = def_end

start_date = f_col[0].date_input("Data inceput: ", value = def_start)
end_date = f_col[1].date_input("Data sfarsit: ", value=def_end)

if start_date>end_date:
    st.warning("Data de inceput trebuie sa fie inainte sau egala cu cea de sfarsit")
    st.stop()


restaurant_id = None
city_id = None
category_id = None


if "restaurant" in meta["filters"]:
    df_rest = options["restaurants"]
    rest_map = {
        int(r["restaurant_id"]): f"{r['restaurant_name']} ({r['city_name']})"
        for _, r in df_rest.iterrows()
    }

    restaurant_id = f_col[2].selectbox(
        "Restaurant",
        options=[None] + list(rest_map.keys()),
        format_func=lambda r: "Toate restaurantele" if r is None else rest_map[r],
    )

if "city" in meta["filters"]:
    df_cities = options["cities"]
    city_map = {int(r["city_id"]): r["city_name"] for _, r in df_cities.iterrows()}
    city_id = f_col[2].selectbox(
        "Oras",
        options=[None] + list(city_map.keys()),
        format_func=lambda c: "Toate orasele" if c is None else city_map[c],
    )

if "category" in meta["filters"]:
    df_cat = options["categories"]
    cat_map = {int(r["category_id"]): r["category_name"] for _, r in df_cat.iterrows()}
    category_id = f_col[3].selectbox(
        "Categorie preparate",
        options=[None] + list(cat_map.keys()),
        format_func=lambda cat: "Toate categoriile" if cat is None else cat_map[cat],
    )

st.divider()


# Executie raport

try:
    df= run_report(
        report_code=select_code,
        start_date=start_date,
        end_date=end_date,
        restaurant_id=restaurant_id,
        city_id=city_id,
        category_id=category_id,
    )

except Exception as e :
    st.error(f"Eroare la executarea raportului {select_code}: {e}")
    st.stop()

if df.empty:
    st.info("Nu existe date in DW pentru aceasta combinatie de filtre")
    st.stop()


## Prezentare grafica

if select_code == "R01":
    df["total_vanzari"] = pd.to_numeric(df["total_vanzari"], errors="coerce").fillna(0.0)
    df["nr_comenzi"] = pd.to_numeric(df["nr_comenzi"], errors = "coerce").fillna(0).astype(int)

    fig = px.line(
        df,
        x="luna",
        y="total_vanzari",
        color = "restaurant_name",
        markers = True,
        labels = {
            "luna": "Luna",
            "total_vanzari": "Vanzari totale",
            "restaurant_name" : "Restaurant",
        },
        title = "Evolutia luanra a vanzarilor pe restaurant",
        hover_data=["city_name", "nr_comenzi"],
    )

    fig.update_xaxes(type = "category")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Rezultate detaliate")
    st.dataframe(
        df[["restaurant_name", "city_name", "luna", "total_vanzari", "nr_comenzi"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "restaurant_name" : "Restaurant",
            "city_name": "Oras",
            "luna": "Luna",
            "total_vanzari": st.column_config.NumberColumn("Vanzari", format = "%.2f"),
            "nr_comenzi": st.column_config.NumberColumn("Comenzi finalizate", format="%d"),
        },
    )

elif select_code == "R02":
    df["total_vanzari"] = pd.to_numeric(df["total_vanzari"], errors = "coerce").fillna(0.0)
    df["nr_comenzi"] = pd.to_numeric(df["nr_comenzi"], errors = "coerce").fillna(0).astype(int)
    df["procent"] = pd.to_numeric(df["procent"], errors = "coerce")

    if df["total_vanzari"].sum() == 0 or df["procent"].isna().all():
        st.warning("Totalul vanzarilor in perioada selectata este 0 Ron - ponderea procentuala este indisponibila")
    else:
        fig = px.pie(
            df,
            names="channel_name",
            values = "total_vanzari",
            hole = 0.45,
            labels = {
                "channel_name" : "Modalitate comanda",
                "total_vanzari": "Vanzari",
            },
            title = "Distributia vanzarilor pe modalitate de comanda",
        )

        fig.update_traces(textposition = "inside", textinfo = "percent+label")
        st.plotly_chart(fig, use_container_width=True)

    df_disp = df[["channel_name", "total_vanzari", "nr_comenzi", "procent"]].copy()
    df_disp["procent_afisat"] = df_disp["procent"].apply(
        lambda v: "Indisponibil" if pd.isna(v) else f"{v:.2f}%"
    )

    st.subheader("Rezultate detaliate")
    st.dataframe(
        df_disp[["channel_name", "total_vanzari", "nr_comenzi", "procent_afisat"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "channel_name": "Modalitate comanda",
            "total_vanzari": st.column_config.NumberColumn("Vanzari ", format="%.2f"),
            "nr_comenzi": st.column_config.NumberColumn("Comenzi", format = "%d"),
            "procent_afisat": "Pondere ",
        },
    )

elif select_code == "R03":
    df["total_vanzari"] = pd.to_numeric(df["total_vanzari"], errors="coerce").fillna(0.0)
    df["cant_vanduta"]= pd.to_numeric(df["cant_vanduta"], errors = "coerce").fillna(0).astype(int)
    df["rang"] = pd.to_numeric(df["rang"], errors = "coerce").astype(int)

    df_plot = df.sort_values(["category_name", "total_vanzari"], ascending = [True, True]).copy()
    df_plot["eticheta"] = df_plot.apply(lambda r: f"#{r['rang']} {r['dish_name']} ({r['category_name']})", axis = 1)

    fig = px.bar(
        df_plot,
        x="total_vanzari",
        y="eticheta",
        color = "category_name",
        orientation="h",
        text = "total_vanzari",
        labels = {
            "total_vanzari": "Vanzari totale",
            "eticheta": "Preparat (Rang si Categorie)",
            "category_name": "Categorie",
        },
        title = "Top 3 prepaparate per categorie",
        hover_data = ["rang", "cant_vanduta"],
    )

    fig.update_traces(texttemplate="%{text:.2f} RON", textposition = "outside")
    fig.update_layout(height=max(420, len(df_plot) *34))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Clasament preparate")
    st.dataframe(
        df[["category_name", "rang", "dish_name", "total_vanzari", "cant_vanduta"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "category_name": "Categorie",
            "rang": st.column_config.NumberColumn("Rang ", format = "%d"),
            "dish_name": "Preparat",
            "total_vanzari": st.column_config.NumberColumn("Vanzari ", format="%.2f"),
            "cant_vanduta": st.column_config.NumberColumn("Cantitate vanduta", format="%d"),
        },
    )

elif select_code == "R04":
    df["total_vanzari"] = pd.to_numeric(df["total_vanzari"], errors="coerce").fillna(0.0)
    df["vanzari_luna_precedenta"] = pd.to_numeric(df["vanzari_luna_precedenta"], errors = "coerce")
    df["variatie_procentuala"] = pd.to_numeric(df["variatie_procentuala"], errors="coerce")

    df_var = df.dropna(subset=["variatie_procentuala"]).copy()
    if df_var.empty:
        st.info("Nu exista variatii procentuale pentru intervalul selectat")
    else:
        fig = px.bar(
            df_var,
            x="luna",
            y="variatie_procentuala",
            color = "restaurant_name",
            barmode = "group",
            text = "variatie_procentuala",
            labels = {
                "luna" : "Luna",
                "variatie_procentuala" : "Variatie fata de luna anterioara",
                "restaurant_name": "Reastaurant",
            },
            title = "Variatia procentuala lunara a vanzarilor per restaurant",
            hover_data = ["total_vanzari", "vanzari_luna_precedenta"],
        )

        fig.update_xaxes(type="category")
        fig.update_traces(texttemplate = "%{text:.2f}%", textposition = "outside")
        st.plotly_chart(fig, use_container_width=True)

    df_disp = df[["restaurant_name", "city_name", "luna", "total_vanzari", "vanzari_luna_precedenta", "variatie_procentuala"]].copy()

    df_disp["var_afis"] = df_disp["variatie_procentuala"].apply(
        lambda v: "Indisponibil " if pd.isna(v) else f"{v:+.2f}%"
    )

    st.subheader("Rezultatele detaliate: ")
    st.dataframe(
        df_disp[["restaurant_name", "city_name", "luna", "total_vanzari", "vanzari_luna_precedenta", "var_afis"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "restaurant_name": "Restaurant",
            "city_name": "Oras",
            "luna": "Luna",
            "total_vanzari": st.column_config.NumberColumn("Vanzari luna curenta", format = "%.2f"),
            "vanzari_luna_precedenta": st.column_config.NumberColumn("Vanzari luna anterioara ", format = "%.2f"),
            "var_afis": "Variatie",
        },
    )

elif select_code == "R05":
    df["total_vanzari"] = pd.to_numeric(df["total_vanzari"], errors="coerce").fillna(0.0)
    df["nr_comenzi"] = pd.to_numeric(df["nr_comenzi"], errors="coerce").fillna(0).astype(int)
    df["total_preparate"] = pd.to_numeric(df["total_preparate"], errors="coerce").fillna(0).astype(int)

    # separam cele 3 dimensiuni de subtotaluri/total

    df_det = df[(df["grp_oras"] == 0) & (df["grp_canal"] == 0) & (df["grp_plata"] == 0)].copy()

    df_subt= df[~((df["grp_oras"] == 0) & (df["grp_canal"] == 0) & (df["grp_plata"] == 0))].copy()

    if not df_det.empty:
        fig = px.bar(
            df_det,
            x="oras",
            y="total_vanzari",
            color = "metoda_comanda",
            barmode = "group",
            facet_col = "metoda_plata",
            labels={
                "oras": "Oras",
                "total_vanzari": "Vanzari",
                "metoda_comanda": "Modalitate comanda",
                "metoda_plata": "Metoda plata",
            },

            title = "Vanzari detaliate pe oras, modalitate de comanda si metoda de plata",
            hover_data=["nr_comenzi", "total_preparate"],

        )

        st.plotly_chart(fig, use_container_width=True)

    tab_det, tab_sub = st.tabs(
        [f"Detaliu 3 dimensiuni ({len(df_det)})", f"Suma subtotaluri si total general ({len(df_subt)})"]

    )

    col_cfg = { 
        "agregare": "Nivel agregare",
        "oras": "Oras",
        "metoda_comanda": "Modalitate comanda",
        "metoda_plata": "Metoda_plata",
        "total_vanzari": st.column_config.NumberColumn("Vanzari ", format="%.2f"),
        "nr_comenzi": st.column_config.NumberColumn("Comenzi ", format="%d"),
        "total_preparate": st.column_config.NumberColumn("Preparate Vandute", format="%d"),
    }

    with tab_det: 
        st.dataframe(
            df_det[["oras", "metoda_comanda", "metoda_plata", "total_vanzari", "nr_comenzi", "total_preparate"]],
            use_container_width=True,
            hide_index=True,
            column_config=col_cfg,
        )

    with tab_sub:
        st.dataframe(
            df_subt[["agregare", "oras", "metoda_comanda", "metoda_plata", "total_vanzari", "nr_comenzi", "total_preparate"]],
            use_container_width=True,
            hide_index=True,
            column_config=col_cfg,
        )
