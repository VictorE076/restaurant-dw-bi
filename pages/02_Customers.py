import streamlit as st
from services.oltp.customers import list_customers, create_customer, update_customer, delete_customer

st.set_page_config(page_title="Clienti", layout = "wide")
st.title("Administrare de Clienti")

if "flash_msg" in st.session_state:
    st.success(st.session_state.pop("flash_msg"))

# cautare si lista clientilor

search_cust = st.text_input("Cauta clienti dupa nume, prenume sau email")

try:
    df_customers = list_customers(search_cust)
except Exception as e:
    st.error(f"Eroare la conectarea cu baza de date OLTP: {e}")
    st.stop()

st.subheader("Lista Clienti:")
if df_customers.empty:
    st.info("Nu exista clienti care sa corespunda cu criteriile de cautare.")
else:
    st.dataframe(
        df_customers,
        use_container_width=True,
        hide_index = True,
        column_config = {
            "customer_id": st.column_config.NumberColumn("Id", format = "%d"),
            "first_name": "Prenume",
            "last_name": "Nume",
            "email": "Email",
            "registration_date": st.column_config.DatetimeColumn("Data inregistrarii", format = "YYYY-MM-DD HH:mm"),


        },
    )
st.divider()


# formulare pentru create update si delete

cus_add, cus_edit = st.columns(2)

with cus_add:
    st.subheader("Adauga un client nou:")
    with st.form("add_customer_form", clear_on_submit = True): 
        nf = st.text_input("Prenume ")
        nl = st.text_input("Nume")
        nm = st.text_input("Email (optional)")
        sub_add = st.form_submit_button("Adauga client")

        if sub_add:
            try:
                create_customer(nf, nl, nm)
                st.session_state["flash_msg"] = f"Clientul {nf} {nl} a fost adaugat!"
                st.rerun()
            except ValueError as ve:
                st.warning(str(ve))
            except Exception as e:
                st.error(f"Eroare la adugarea clientului: {e}")

with cus_edit:
    st.subheader("Editeaza sau sterge un client")
    if df_customers.empty:
        st.info("Adauga intai un client ca sa il poti edita sau sterge!")
    else: 
        options = {
            int(row["customer_id"]) : f"#{int(row['customer_id'])} - {row['first_name']} {row['last_name']} ({row['email'] or 'fara email'})"
            for _, row in df_customers.iterrows()
        }

        select_id = st.selectbox(
            "Selecteaza un client",
            options = list(options.keys()),
            format_func = lambda x: options[x],
        )

        select_row = df_customers[df_customers["customer_id"] == select_id].iloc[0]

        with st.form("edit_customer_form"):
            ef = st.text_input("Prenume", value = select_row["first_name"])
            el = st.text_input("Nume", value = select_row["last_name"])
            em = st.text_input("Email (optional)", value = select_row["email"] or "")

            btn1, btn2 = st.columns(2)
            sub_update = btn1.form_submit_button("Actualizeaza client", type = "primary")
            sub_delete = btn2.form_submit_button("Sterge client")


            if sub_update:
                try:
                    update_customer(select_id, ef, el, em)
                    st.session_state["flash_msg"] = "Clientul a fost actualizat!"
                    st.rerun()
                except ValueError as ve:
                    st.warning(str(ve))
                except Exception as e:
                    st.error(f"Eroare la actualizarea clientului: {e}")

            if sub_delete:
                try:
                    delete_customer(select_id)
                    st.session_state["flash_msg"] ="Clientul a fost sters!"
                    st.rerun()
                except ValueError as ve:
                    st.warning(str(ve))
                except Exception as e:
                    st.error(f"Eroare la stergerea clientului: {e}")
