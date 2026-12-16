import streamlit as st
from datetime import date


def execute_operation(operation, message, *args):
    try:
        affected_rows = operation(*args)
    except Exception as error:
        st.error(f"Eroare: {error}")
    else:
        if affected_rows > 0:
            st.session_state["crud_message"] = message
            st.rerun()
        else:
            st.warning("Nicio inregistrare modificata.")

# Generarea campurilor in functie de tipul acestora
def render_field(fld, fld_type, key, options = None, val = None):

    if fld_type == "select":
        option_ids = list(options.keys())

        if val is None:
            ind = 0 if option_ids else None
        else:
            ind = option_ids.index(val) if val in option_ids else None

        return st.selectbox(fld, options=option_ids, format_func=lambda record_id: options[record_id], index=ind, key=key)

    elif fld_type == "date":
        return st.date_input(fld, value = date.today() if val is None else val, format = "DD/MM/YYYY", key = key)

    elif fld_type == "checkbox":
        checked = st.checkbox(fld, value = True if val is None else bool(val), key= key)
        return int(checked)

    else:
        return st.text_input(fld, value = "" if val is None else str(val), key = key).strip()



def render_crud(pref, flds, list_fn, create_fn, update_fn, delete_fn, fld_types=None, fld_options=None, form_order=None):

    fld_types = fld_types or {}
    fld_options = fld_options or {}
    form_order = form_order or flds

    try:
        rows = list_fn()
    except Exception as error:
        st.error(f"Eroare la incarcarea datelor: {error}")
        return

    # Generare campuri formular
    def render_fields(key_pref, row = None):

        init_vals = {}

        if row is not None:
            init_vals = dict(zip(flds, row[1:]))

        vals = {}
        
        for fld in form_order:
            vals[fld] = render_field(fld, fld_types.get(fld, "text"), f"{key_pref}_{fld}",
                                        options = fld_options.get(fld), val = init_vals.get(fld))

        return [vals[fld] for fld in flds]

    def valid_values(vals):
        return all(val is not None and val != "" for val in vals)

    st.subheader("Lista inregistrarilor")

    col_names = ["ID"] + flds
    data = []

    for row in rows:
        record = dict(zip(col_names, row))

        for fld, options in fld_options.items():
            record[fld] = options.get(record[fld], record[fld])

        for fld in flds:
            if fld_types.get(fld) == "date":
                if record[fld] is not None:
                    record[fld] = record[fld].strftime("%d/%m/%Y")

        data.append(record)

    st.dataframe(data, hide_index = True)

    col_add, col_edit = st.columns(2)

    # Formular pt INSERT
    with col_add:
        with st.form(f"{pref}_add", clear_on_submit= True):

            st.subheader("Adauga")

            vals = render_fields(f"{pref}_add")

            if st.form_submit_button("Adauga"):

                if valid_values(vals):
                    execute_operation(create_fn, "Inregistrare adaugata.", *vals)
                else:
                    st.warning("Completeaza toate campurile.")

    # Formulare pt UPDATE si DELETE
    with col_edit:

        st.subheader("Editeaza sau sterge")

        if not rows:
            st.info("Nu exista inregistrari.")
            return

        records = {row[0]: row for row in rows}

        selected_id = st.selectbox("Selecteaza inregistrarea", options = list(records.keys()),
                        format_func =lambda record_id: (f"{records[record_id][1]} {records[record_id][2]} (ID: {record_id})" 
                        if pref == "employee" else f"{records[record_id][1]} (ID: {record_id})"),
                        key = f"{pref}_select")

        selected_row = records[selected_id]

        with st.form(f"{pref}_edit_{selected_id}"):

            vals = render_fields(f"{pref}_edit_{selected_id}", selected_row)
            confirm_delete = st.checkbox("Confirma stergerea")
            col_update, col_delete = st.columns(2)
            update = col_update.form_submit_button("Actualizeaza")
            delete = col_delete.form_submit_button("Sterge")

            if update:
                if valid_values(vals):
                    execute_operation(update_fn, "Inregistrare actualizata.", selected_id, *vals)
                else:
                    st.warning("Completeaza toate campurile.")

            if delete:
                if confirm_delete:
                    execute_operation(delete_fn, "Inregistrare stearsa.", selected_id)
                else:
                    st.warning("Confirma mai intai stergerea.")




