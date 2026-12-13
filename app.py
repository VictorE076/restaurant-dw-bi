import streamlit as st
from services.db import get_oltp_connection

# Homepage
st.set_page_config(
    page_title = "Restaurant Management & BI",
    page_icon = "🍴",
    layout = "wide"
)

st.title("Administrarea lantului de restaurante")
st.caption("Data Warehouse & Business Intelligence")

try:
    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("select count(*) from RESTAURANT")
            restaurant_count = cursor.fetchone()[0]
            
            cursor.execute("select count(*) from EMPLOYEE")
            employee_count = cursor.fetchone()[0]

            cursor.execute("select count(*) from CUSTOMER")
            customer_count = cursor.fetchone()[0]

            cursor.execute("select count(*) from CUSTOMER_ORDER")
            order_count = cursor.fetchone()[0]

    st.success("Conexiune OLTP activa", icon="✅")

    # 2*2 grid
    t_11, t_12 = st.columns(2)
    t_21, t_22 = st.columns(2)

    t_11.metric("Restaurante", f"{restaurant_count:,}".replace(",", "."), border = True)
    t_12.metric("Angajati", f"{employee_count:,}".replace(",", "."), border = True)
    t_21.metric("Clienti", f"{customer_count:,}".replace(",", "."), border = True)
    t_22.metric("Comenzi", f"{order_count:,}".replace(",", "."), border = True)

except Exception as error:
    st.error(f"Eroare la accesarea bazei de date OLTP: {error}")

st.divider()

st.subheader("Modulele aplicatiei")

with st.expander("Administrarea informatiilor OLTP"):
    st.write("Consultarea, introducerea, modificarea si stergerea datelor operationale.")

with st.expander("Actualizarea depozitului de date"):
    st.write("Propagarea modificarilor din OLTP catre DW si verificarea rezultatelor.")

with st.expander("Rapoarte Business Intelligence"):
    st.write("Analiza vanzarilor prin rapoarte dinamice, filtre si reprezentari grafice.")
