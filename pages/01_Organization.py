import streamlit as st
from services.oltp import organization as org
from utils.crud import render_crud

st.set_page_config(
    page_title = "Organization",
    page_icon = "🏢",
    layout = "wide"
)

st.title("Administrarea organizatiei")
st.caption("Gestionarea locatiilor si a personalului")

# Afisarea mesajelor dupa operatii
if "crud_message" in st.session_state:
    st.success(st.session_state.pop("crud_message"))

# Tab-urile paginii "Organization"
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Judete", "Orase", "Restaurante", "Functii", "Angajati"], 
                                       key = "organization_tabs", on_change = "rerun")

# COUNTY
with tab1:
    render_crud("county", ["Denumire", "Cod"], org.list_counties, org.create_county, org.update_county, org.delete_county)


# CITY
with tab2:

    try:
        county_options = {row[0]: row[1] for row in org.list_counties()}

    except Exception as error:
        st.error(f"Eroare la incarcarea judetelor: {error}")

    else:
        render_crud("city", ["Denumire", "Judet"], org.list_cities, org.create_city, org.update_city, org.delete_city,
                    fld_types = {"Judet": "select"}, fld_options = {"Judet": county_options})


# RESTAURANT
with tab3:

    try:
        counties = {row[0]: row[1] for row in org.list_counties()}
        city_options = {row[0]: f"{row[1]} - {counties[row[2]]}" for row in org.list_cities()}

    except Exception as error:
        st.error(f"Eroare la incarcarea oraselor: {error}")

    else:
        render_crud("restaurant", ["Denumire", "Adresa", "Data deschiderii", "Activ", "Oras"], org.list_restaurants,
                    org.create_restaurant, org.update_restaurant, org.delete_restaurant,
                    fld_types ={"Data deschiderii": "date", "Activ": "checkbox", "Oras": "select"},
                    fld_options = {"Oras": city_options},
                    form_order = ["Denumire", "Adresa", "Data deschiderii","Oras", "Activ"])

# JOB_POSITION
with tab4:
    render_crud("job_position", ["Denumire"], org.list_job_positions, org.create_job_position, org.update_job_position,
                org.delete_job_position)


# EMPLOYEE
with tab5:

    try:
        restaurant_options = {row[0]: row[1] for row in org.list_restaurants()}
        job_position_options = {row[0]: row[1] for row in org.list_job_positions()}

    except Exception as error:
        st.error(f"Eroare la incarcarea restaurantelor sau functiilor: {error}")

    else:
        render_crud("employee", ["Prenume", "Nume", "Data angajarii", "Activ", "Restaurant", "Functie"],
            org.list_employees, org.create_employee, org.update_employee, org.delete_employee,
            fld_types = {"Data angajarii": "date", "Activ": "checkbox", "Restaurant": "select", "Functie": "select"},
            fld_options = {"Restaurant": restaurant_options, "Functie": job_position_options},
            form_order = ["Prenume", "Nume", "Data angajarii", "Restaurant", "Functie", "Activ"])

