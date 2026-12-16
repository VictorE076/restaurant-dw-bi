import streamlit as st
from services.oltp import orders as ord_service
from services.oltp import organization as org
from utils.crud import render_crud, execute_operation

st.set_page_config(
    page_title = "Orders",
    page_icon = "🛒",
    layout = "wide"
)


st.title("Administrarea comenzilor")
st.caption("Gestionarea comenzilor, metodelor de plata si canalelor de comanda")


# Afisarea mesajelor dupa operatii
if "crud_message" in st.session_state:
    st.success(st.session_state.pop("crud_message"))


# Tab-urile paginii "Orders"
tab1, tab2, tab3 = st.tabs(["Comenzi", "Metode de plata", "Canale de comanda"], key = "orders_tabs", on_change = "rerun")



# Selector pt id-uri
def select_id(label, options, key, init = None, optional_label = None):

    choices = dict(options)

    if optional_label is not None:
        choices = {"none": optional_label, **choices}

        if init is None:
            init = "none"

    ids = list(choices.keys())
    ind = ids.index(init) if init in ids else (0 if ids else None)
    selected = st.selectbox(label, options = ids, format_func =lambda record_id: choices[record_id], index = ind, key = key)

    return None if selected == "none" else selected



# Formular pt INSERT si UPDATE - tabela CUSTOMER_ORDER
def render_order_form(pref, restaurants, channels, customers, order = None):

    restaurant_id = select_id("Restaurant", restaurants, f"{pref}_restaurant",
                            init = order[3] if order is not None else None)

    if restaurant_id is None:
        st.warning("Nu exista un restaurant selctat.")
        return

    employees = {row[0]: f"{row[1]} {row[2]} (ID: {row[0]})"
                for row in ord_service.list_employees_by_restaurant(restaurant_id)}

    init_employee = order[6] if order is not None else None

    if init_employee is not None and init_employee not in employees:
        init_employee = None
        st.warning("Angajatul anterior nu mai e disponibil pentru restaurantul selectat. Selecteaza un alt angajat sau Nespecificat.")

    with st.form(f"{pref}_form_{restaurant_id}", clear_on_submit = order is None):

        channel_id = select_id("Canal de comanda", channels, f"{pref}_channel",
                               init = order[4] if order is not None else None)

        customer_id = select_id("Client", customers, f"{pref}_customer", init = order[5] if order is not None else None,
                                optional_label = "Anonim")

        employee_id = select_id("Angajat", employees, f"{pref}_employee_{restaurant_id}", init = init_employee,
                                optional_label = "Nespecificat")

        button_label = "Adauga" if order is None else "Actualizeaza"

        if st.form_submit_button(button_label):
            if channel_id is None:
                st.warning("Selecteaza canalul de comanda.")
            elif order is None:
                execute_operation(ord_service.create_order, "Comanda adaugata.", restaurant_id, channel_id,
                                    customer_id, employee_id)
            else:
                execute_operation(ord_service.update_order, "Comanda actualizata.", order[0], restaurant_id, channel_id,
                                customer_id, employee_id)



# Gestionare preparate din comanda selectata
def render_order_items(order):
    order_id = order[0]
    status = order[2]
    st.divider()
    st.subheader("Preparatele comenzii selectate")
    st.markdown(f"**Comanda #{order_id} - {status}**")

    try:
        items = ord_service.list_order_items(order_id)
        total = ord_service.get_order_total(order_id)

    except Exception as error:
        st.error(f"Eroare la incarcarea preparatelor: {error}")
        return

    # Lista preparatelor si subtotalurile acestora (Subtotal = quantity * unit_price)
    data = []

    for row in items:
        data.append({"Preparat": row[2], "Cantitate": row[3], "Pret unitar": row[4], "Subtotal": row[5]})

    if data:
        st.dataframe(data, hide_index = True)
    else:
        st.info("Comanda nu contine prparate.")

    st.metric("Valoarea totala a comenzii", f"{total:.2f}".replace(".", ",") + " lei")

    # Comenzile finalizate si cele anulate permit doar consultarea (nu pot fi actualizate)
    if status != "OPEN":
        st.info("Doar comenzile deschise pot fi modificate.")
        return

    st.divider()

    try:
        dishes = ord_service.list_active_dishes()

    except Exception as error:
        st.error(f"Eroare la incarcarea meniului: {error}")
        return

    dish_options = { row[0]: f"{row[1]} - {row[2]:.2f} lei" for row in dishes}

    col_add, col_edit = st.columns(2)

    # Formular pt INSERT
    with col_add:

        with st.form(f"order_item_add_{order_id}", clear_on_submit = True):
            
            st.subheader("Adauga preparat")
            dish_id = st.selectbox("Preparat",options = list(dish_options.keys()),
                                   format_func = lambda record_id: dish_options[record_id])

            quantity = st.number_input("Cantitate", min_value = 1, max_value = 999999, value = 1, step = 1 )

            if st.form_submit_button("Adauga"):
                if dish_id is not None:
                    execute_operation(ord_service.create_order_item, "Preparat adaugat.", order_id, dish_id, quantity)
                else:
                    st.warning("Selecteaza un preparat.")

    # Formulare pt UPDATE si DELETE
    with col_edit:
        st.subheader("Editeaza sau sterge")

        if not items:
            st.info("Nu exista preparate de modificat.")
            return

        records = {row[0]: row for row in items}

        selected_item_id = st.selectbox("Selecteaza preparatul", options = list(records.keys()),
                                        format_func = lambda record_id: records[record_id][2],
                                        key = f"order_item_select_{order_id}")

        selected_item = records[selected_item_id]

        with st.form(f"order_item_edit_{order_id}_{selected_item_id}"):
            quantity = st.number_input("Cantitate", min_value = 1, max_value=999999, value=int(selected_item[3]), step=1)

            st.caption(f"Pret unitar istoric: {selected_item[4]:.2f} lei")

            confirm_delete = st.checkbox("Confirma stergerea")
            col_update, col_delete = st.columns(2)
            update = col_update.form_submit_button("Actualizeaza")
            delete = col_delete.form_submit_button("Sterge")

            if update:
                execute_operation(ord_service.update_order_item, "Cantitate actualizata.", order_id, selected_item_id, 
                                quantity)

            if delete:
                if confirm_delete:
                    execute_operation(ord_service.delete_order_item, "Preparat sters.", order_id, selected_item_id)
                else:
                    st.warning("Confirma mai intai stergerea.")



# Finalizarea, anularea, stergerea comenzii selectate (Trb sa aiba statusul OPEN)
def render_order_actions(order, payment_methods):
    order_id = order[0]
    status = order[2]

    # Operatii doar pt comenzile OPEN
    if status != "OPEN":
        return

    st.divider()
    st.subheader("Finalizarea si admnistrarea comenzii")
    st.markdown(f"**Comanda #{order_id} - {status}**")

    total = ord_service.get_order_total(order_id)

    st.metric("Valoarea totala a comenzii",
              f"{total:.2f}".replace(".", ",") + " lei")

    st.divider()

    col_complete, col_manage = st.columns(2)

    # Formular pt finalizarea comenzii
    with col_complete:
        with st.form(f"order_complete_{order_id}"):
            st.subheader("Finalizeaza comanda")
            payment_method_id = select_id("Metoda de plata", payment_methods, f"order_payment_{order_id}",
                                        optional_label = "Selecteaza metoda de plata")

            confirm_complete = st.checkbox("COnfirma finalizarea")

            if st.form_submit_button("Finalizeaza"):
                if not confirm_complete:
                    st.warning("Confirma mai intai finalizarea.")
                elif payment_method_id is None:
                    st.warning("Selecteaza o metoda de plata.")
                else:
                    execute_operation(ord_service.complete_order, "Comanda finalizata.", order_id, payment_method_id)

    # Formular pt anularea sau stergerea comenzii
    with col_manage:
        with st.form(f"order_manage_{order_id}"):
            
            st.subheader("Anuleaza sau sterge")
            confirm_operation = st.checkbox("Confirma operatia")
            cancel = st.form_submit_button("Anuleeaza comanda")
            delete = st.form_submit_button("Sterge comanda")

            if cancel:
                if confirm_operation:
                    execute_operation(ord_service.cancel_order, "Comanda anulata.", order_id)
                else:
                    st.warning("Confirma mai intai operatia.")

            if delete:
                if confirm_operation:
                    execute_operation(ord_service.delete_order, "Comanda stearsa.", order_id)
                else:
                    st.warning("Confirma mai intai operatia.")



# UI pt gestionare comenzi
def render_orders():

    restaurants = org.list_restaurants()
    restaurant_names = {row[0]: row[1] for row in restaurants}
    restaurant_options = {row[0]: f"{row[1]} (ID: {row[0]})" for row in restaurants}
    active_restaurants = {row[0]: restaurant_options[row[0]] for row in restaurants if row[4] == 1}
    channels = {row[0]: row[1] for row in ord_service.list_order_channels()}
    customers = {row[0]: f"{row[1]} {row[2]} (ID: {row[0]})" for row in ord_service.list_customers()}
    employees = {row[0]: f"{row[1]} {row[2]}" for row in org.list_employees()}
    payment_methods = {row[0]: row[1] for row in ord_service.list_payment_methods()}

    # Filtrare comenzi
    st.subheader("Filtrarea comenzilor")

    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)

    with col1:
        restaurant_filter = select_id("Restaurant", restaurant_options, "order_restaurant_filter", optional_label="Toate")

    with col2:
        status_filter = st.selectbox("Status", ["Toate", "OPEN", "COMPLETED", "CANCELLED"], key = "order_status_filter")

    with col3:
        order_id_filter = st.text_input("ID comanda", key =  "order_id_filter").strip()

    with col4:
        max_rows = st.selectbox("Numar maxim de rezultate", [50, 100, 200, 500], index = 1,key = "order_limit")

    if order_id_filter and (not order_id_filter.isdecimal() or len(order_id_filter) > 38 or int(order_id_filter) == 0):
        st.warning("Introdu un ID de comanda valid.")
        rows = []
    else:
        rows = ord_service.list_orders(restaurant_id = restaurant_filter,
                                    status = None if status_filter == "Toate" else status_filter,
                                    order_id = int(order_id_filter) if order_id_filter else None, max_rows = max_rows or 100)

    # Lista comenzi
    st.subheader("Lista comenzilor")

    data = []

    for row in rows:
        data.append({
            "ID": row[0],
            "Data": row[1].strftime("%d/%m/%Y %H:%M"),
            "Status": row[2],
            "Restaurant": restaurant_names.get(row[3]),
            "Canal": channels.get(row[4]),
            "Client": customers.get(row[5], "Anonim"),
            "Angajat": employees.get(row[6], "Nespecificat"),
            "Metoda de plata": payment_methods.get(row[7], "-")})

    if data:
        st.dataframe(data, hide_index = True)
        st.caption(f"Rezultate afisate: {len(rows)}")
    else:
        st.info("Nu exista comenzi pt filtrele selectate.")

    st.divider()

    col_add, col_edit = st.columns(2)

    # Formular pt INSERT
    with col_add:
        with st.container(border = True):
            st.subheader("Adauga comanda")
            if active_restaurants:
                render_order_form("order_add", active_restaurants, channels, customers)
            else:
                st.warning("Nu exista restaurante active.")

    # Consultare + actualizare comenzii
    with col_edit:

        st.subheader("Gestioneaza comanda")

        if not rows:
            return

        records = {row[0]: row for row in rows}

        selected_id = st.selectbox("Selecteaza comanda", options = list(records.keys()),
                                    format_func = lambda record_id: f"#{record_id} - {records[record_id][2]}",
                                    key = "order_select")

        if selected_id is None:
            return

        order = ord_service.get_order(selected_id)

        if order is None:
            st.warning("Comanda nu mai exista.")
            return

        with st.container(border = True):
            st.write(f"Status: **{order[2]}**")
            st.write(f"Data: {order[1].strftime('%d/%m/%Y %H:%M')}")

            if order[2] == "OPEN":
                editable_restaurants = dict(active_restaurants)

                # Pastram restaurantul curent
                editable_restaurants[order[3]] = restaurant_options[order[3]]

                render_order_form(f"order_edit_{selected_id}", editable_restaurants, channels, customers, order)
            else:
                st.write("Restaurant:", restaurant_names.get(order[3]))
                st.write("Canal:", channels.get(order[4]))
                st.write("Client:", customers.get(order[5], "Anonim"))
                st.write("Angajat:", employees.get(order[6], "Nespecificat"))
                st.write("Metoda de plata:", payment_methods.get(order[7], "-"))
                st.info("Doar comenzile deschise pot fi actualizate.")

    # Gestionare a dish-urilor comenzii selectate
    render_order_items(order)

    #Finalizarea, anularea, stergerea comenzii
    render_order_actions(order, payment_methods)



# CUSTOMER_ORDER + ORDER_ITEM asociativ
with tab1:
    try:
        render_orders()
    except Exception as error:
        st.error(f"Eroare la gestionarea comenzilor: {error}")


# PAYMENT_METHOD
with tab2:
    render_crud("payment_method", ["Denumire"], ord_service.list_payment_methods, ord_service.create_payment_method,
                ord_service.update_payment_method, ord_service.delete_payment_method)


# ORDER_CHANNEL
with tab3:
    render_crud("order_channel", ["Denumire"], ord_service.list_order_channels, ord_service.create_order_channel,
                ord_service.update_order_channel, ord_service.delete_order_channel)




