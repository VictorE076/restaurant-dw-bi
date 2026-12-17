import streamlit as st

from services.oltp.menu import create_categ, create_dish, delete_categ, delete_dish, list_categ, list_dish, update_categ, update_dish

st.set_page_config(page_title = "Meniu si Categorii", layout = "wide")

st.title("Panou administrare meniu (Categorii si Preparate)")

if "flash_msg" in st.session_state:
    st.success(st.session_state.pop("flash_msg"))

try:
    df_categ = list_categ()
except Exception as e:
    st.error(f"Eroare la conectarea cu baza de date OLTP: {e}")
    st.stop()

tab_dish, tab_categ = st.tabs(["Preparate", "Categorii"])


# tab 1: Preparate

with tab_dish:
    if df_categ.empty:
        st.warning("Nu exista categorii. Adauga mai intai o categorie")
    else: 
        cat_map = {int(r["category_id"]): r["name"] for _, r in df_categ.iterrows()}
        col1, col2 = st.columns([2,1])

        filter_cat = col1.selectbox(
            "Filtreaza dupa categorie",
            options = [None] + list(cat_map.keys()),
            format_func = lambda c: "Toate categoriile" if c is None else cat_map[c],
        )

        filter_active = col2.checkbox("Afiseaza doar preparatele active", value = False)

        df_dish = list_dish(category_id = filter_cat, only_active = filter_active)

        st.subheader(f"Lista preparatelor ({len(df_dish)})")
        if df_dish.empty:
            st.info("Nu exista preparate pentru filtrele selectate")
        else:
            df_display = df_dish[["dish_id", "name", "category_name", "current_price", "is_active", "description"]].copy()
            df_display["is_active"] = df_display["is_active"].map({1: "Activ", 0: "Inactiv"})

            st.dataframe(
                df_display,
                use_container_width = True,
                hide_index = True,
                column_config = {
                    "dish_id" : st.column_config.NumberColumn("Id", format = "%d"),
                    "name" : "Preparat",
                    "category_name" : "Categorie",
                    "current_price": st.column_config.NumberColumn("Pret", format = "%.2f"),
                    "is_active": "Status",
                    "description": "Descriere",

                },
            )

        st.divider()
        add_dish, edit_dish = st.columns(2)

        with add_dish:
            st.subheader("Adauga preparat nou")
            with st.form("add_dish_form", clear_on_submit=True):
                d_name = st.text_input("Nume preparat")
                d_cat = st.selectbox(
                    "Categorie",
                    options = list(cat_map.keys()),
                    format_func = lambda c: cat_map[c],
                )

                d_price = st.number_input("Pret ", min_value = 0.01, value=25.00, step = 0.50)
                d_desc = st.text_area("Descriere (optional)", height=80)
                d_active = st.checkbox("Activ in meniu", value=True)

                if st.form_submit_button("Salveaza preparat", type = "primary"):
                    try:
                        create_dish(d_name, d_desc,d_price, d_cat, d_active)
                        st.session_state["flash_msg"] =f"Preparatul '{d_name.strip()}' a fost adaugat"
                        st.rerun()
                    except ValueError as ve:
                        st.warning(str(ve))
                    except Exception as e:
                        st.error(f"Eroare la adaugare: {e}")

        with edit_dish:
            st.subheader("Editeaza sau sterge preparat")
            if df_dish.empty:
                st.info("Nu exista preparate de editat")
            else:
                dish_options = {
                    int(r["dish_id"]): f"#{int(r['dish_id'])} - {r['name']} ({r['current_price']:.2f} RON)"
                    for _, r in df_dish.iterrows()
                }

                sel_dish_id = st.selectbox(
                    "Selecteaza preparatul",
                    options = list(dish_options.keys()),
                    format_func=lambda d: dish_options[d],

                )

                sel_dish = df_dish[df_dish["dish_id"] == sel_dish_id].iloc[0]
                cat_keys = list(cat_map.keys())

                default_cat_idx = cat_keys.index(int(sel_dish["category_id"]))

                with st.form("edit_dish_form"):
                    n_name = st.text_input("Nume preparat ", value = sel_dish["name"])
                    n_cat = st.selectbox(
                        "Categorie ",
                        options = cat_keys,
                        index = default_cat_idx,
                        format_func = lambda c: cat_map[c],
                    )

                    n_price = st.number_input(
                        "Pret ",
                        min_value = 0.01,
                        value = float(sel_dish["current_price"]),
                        step = 0.50,
                    )

                    n_desc = st.text_area("Descriere (optional)", value = sel_dish["description"] or "", height = 80)
                    n_active = st.checkbox("Activ in meniu ", value = bool(int(sel_dish["is_active"])))

                    b1, b2 = st.columns(2)
                    btn_upd_dish = b1.form_submit_button("Actualizeaza", type = "primary")
                    btn_del_dish = b2.form_submit_button("Sterge preparat")

                    if btn_upd_dish:
                        try:
                            update_dish(sel_dish_id, n_name, n_desc, n_price, n_cat, n_active)
                            st.session_state["flash_msg"] ="Preparatul a fost actualizat"
                            st.rerun()
                        except ValueError as ve:
                            st.warning(str(ve))
                        except Exception as e:
                            st.error(f"Eroare la actualizare: {e}")

                    if btn_del_dish:
                        try:
                            delete_dish(sel_dish_id)
                            st.session_state["flash_msg"] ="Preparatul a fost sters"
                            st.rerun()
                        except ValueError as ve:
                            st.warning(str(ve))
                        except Exception as e:
                            st.error(f"Eroare la stergere: {e}")
                            

# Categorii

with tab_categ:
    st.subheader(f"Categoriii de preparate ({len(df_categ)})")
    if df_categ.empty:
        st.info("Nu exista categorii")
    else:
        st.dataframe(
            df_categ,
            use_container_width=True,
            hide_index=True,
            column_config={
                "category_id" : st.column_config.NumberColumn("Id", format="%d"),
                "name": "Nume categorie",
                "description": "Descriere",
            },
        )

    st.divider()
    add_categ, edit_categ = st.columns(2)

    with add_categ:
        st.subheader("Adauga o categorie noua")
        with st.form("add_category_form", clear_on_submit=True):
            c_name = st.text_input("Nume categorie ")
            c_desc = st.text_area("Descriere (optional)", height = 80)
            if st.form_submit_button("Salveaza categorie", type = "primary"):
                try:
                    create_categ(c_name, c_desc)
                    st.session_state["flash_msg"] =f"Categoria '{c_name.strip()}' a fost adaugata"
                    st.rerun()
                except ValueError as ve:
                    st.warning(str(ve))
                except Exception as e:
                    st.error(f"Eroare la adaugare: {e}")


    with edit_categ:
        st.subheader("Editeaza sau sterge categorie")
        if df_categ.empty:
            st.info("Adauga cel putin o categorie pentru a o putea edita")
        else:
            cat_option = {
                int(r["category_id"]): f"#{int(r['category_id'])} - {r['name']}"
                for _, r in df_categ.iterrows()

            }

            select_cat_id = st.selectbox(
                "Selecteaza categoria  ",
                options = list(cat_option.keys()),
                format_func=lambda c: cat_option[c],
            )

            select_cat = df_categ[df_categ["category_id"] == select_cat_id].iloc[0]

            with st.form("edit_category_form"):
                edit_name = st.text_input("Nume categorie ", value = select_cat["name"])
                edit_desc = st.text_area("Descriere (optional)", value = select_cat["description"] or "", height = 80)

                categb1, categb2 = st.columns(2)

                btn_upd = categb1.form_submit_button("Actualizeaza", type = "primary")
                btn_del = categb2.form_submit_button("Sterge categorie")

                if btn_upd:
                    try:
                        update_categ(select_cat_id, edit_name, edit_desc)
                        st.session_state["flash_msg"] ="Categoria a fost actualizata"
                        st.rerun()
                    except ValueError as ve:
                        st.warning(str(ve))
                    except Exception as e:
                        st.error(f"Eroare la actualizare: {e}")

                if btn_del:
                    try:
                        delete_categ(select_cat_id)
                        st.session_state["flash_msg"] ="Categoria a fost stearsa"
                        st.rerun()
                    except ValueError as ve:
                        st.warning(str(ve))
                    except Exception as e:
                        st.error(f"Eroare la stergere: {e}")