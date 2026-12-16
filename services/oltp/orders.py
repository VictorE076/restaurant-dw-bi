from services.db import get_oltp_connection
from contextlib import contextmanager

### Functii auxiliare

# SELECT (queries)
def _fetch_all(sql, params = None):

    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(sql, params or {})
            return cursor.fetchall()


# DML operations - INSERT, UPDTE, DELETE
def _execute_dml(sql, params):

    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)

            affected_rows = cursor.rowcount
            connection.commit()

            return affected_rows


# Blocare comanda pe durata tranzactiei
def _lock_open_order(cursor, order_id):

    cursor.execute("select order_id from CUSTOMER_ORDER where order_id = :order_id for update nowait", {"order_id":order_id})

    if cursor.fetchone() is None:
        raise ValueError("Comanda nu exista.")

    # Verificare status dupa blocare
    cursor.execute("select status from CUSTOMER_ORDER where order_id = :order_id", {"order_id": order_id})

    status = cursor.fetchone()[0]

    if status != "OPEN":
        raise ValueError("Doar comenzile deschise pot fi modificate.")


# Gestionarea unei tranzactii pt o comanda OPEN
@contextmanager
def _order_transaction(order_id):

    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:

            try:
                _lock_open_order(cursor, order_id)
                yield cursor
                connection.commit()

            except Exception:
                connection.rollback()
                raise


# Executare operatie DML asupr unei comenzi OPEN
def _execute_order_dml(order_id, sql, params):
    with _order_transaction(order_id) as cursor:

        cursor.execute(sql, params)
        affected_rows = cursor.rowcount

        if affected_rows != 1:
            raise ValueError("Operatia nu a modificat inregistrarea asteptata.")

        return affected_rows



##### CRUD tabela PAYMENT_METHOD

def list_payment_methods():
    return _fetch_all("select payment_method_id, name from PAYMENT_METHOD order by payment_method_id")

def create_payment_method(name):
    return _execute_dml("insert into PAYMENT_METHOD (name) values (:name)", {"name": name})

def update_payment_method(payment_method_id, name):
    return _execute_dml("update PAYMENT_METHOD set name = :name where payment_method_id = :payment_method_id",
                        {"name": name, "payment_method_id": payment_method_id})

def delete_payment_method(payment_method_id):
    return _execute_dml("delete from PAYMENT_METHOD where payment_method_id = :payment_method_id",
                        {"payment_method_id": payment_method_id})


##### CRUD tabela ORDER_CHANNEL

def list_order_channels():
    return _fetch_all("select order_channel_id, name from ORDER_CHANNEL order by order_channel_id")


def create_order_channel(name):
    return _execute_dml("insert into ORDER_CHANNEL (name) values (:name)", {"name": name})

def update_order_channel(order_channel_id, name):
    return _execute_dml("update ORDER_CHANNEL set name = :name where order_channel_id = :order_channel_id",
                        {"name": name, "order_channel_id": order_channel_id})

def delete_order_channel(order_channel_id):
    return _execute_dml("delete from ORDER_CHANNEL where order_channel_id = :order_channel_id", 
                        {"order_channel_id": order_channel_id})


##### Operatii pt tabela CUSTOMER_ORDER

# Maxim 500 comenzi afisate in pagina, la un moment dat
def list_orders(restaurant_id = None, status = None, order_id = None, max_rows = 100):

    if not 1 <= max_rows <= 500:
        raise ValueError("Limita trebuie sa fie intre 1 si 500.")

    true_always = "1 = 1"
    sql = """select order_id, order_date, status, restaurant_id, order_channel_id, customer_id, employee_id,
            payment_method_id
            from CUSTOMER_ORDER""" + " where " + true_always

    params = {}

    if restaurant_id is not None:
        sql += " and restaurant_id = :restaurant_id"
        params["restaurant_id"] = restaurant_id

    if status is not None:
        sql += " and status = :status"
        params["status"] = status

    if order_id is not None:
        sql += " and order_id = :order_id"
        params["order_id"] = order_id

    sql += " order by order_id desc fetch first :max_rows rows only"
    params["max_rows"] = max_rows

    return _fetch_all(sql, params)


def get_order(order_id):
    rows = list_orders(order_id = order_id, max_rows = 1)
    return rows[0] if rows else None


# Crearea unei comenzi deschise (OPEN) cu payment_method nespecificat (null)
def create_order(restaurant_id, order_channel_id, customer_id = None, employee_id= None):

    # Verificare daca restaurantul e activ.
    # Angajatul e optional, dar daca e specificat trb sa fie activ si sa apartina de restaurantul selectat.
    sql = """insert into CUSTOMER_ORDER
            (order_date, status, restaurant_id, order_channel_id, customer_id, employee_id, payment_method_id)
            select SYSDATE, 'OPEN', r.restaurant_id, :order_channel_id, :customer_id, :employee_id, NULL
            from RESTAURANT r
            where r.restaurant_id = :restaurant_id and r.is_active = 1 
            and (:employee_id is null or exists (select 1
                                                from EMPLOYEE e
                                                where e.employee_id = :employee_id and e.restaurant_id = r.restaurant_id 
                                                and e.is_active = 1))"""

    affected_rows = _execute_dml(sql, {"restaurant_id": restaurant_id, "order_channel_id": order_channel_id,
                                       "customer_id": customer_id, "employee_id": employee_id})

    if affected_rows == 0:
        raise ValueError("Restaurant sau angajat nevalid.")

    return affected_rows


# Actualizarea informatiilor unei comenzi deschise (OPEN).
def update_order(order_id, restaurant_id, order_channel_id, customer_id = None, employee_id = None):

    # Se permite modificarea doar pt comenzile OPEN.
    # Restaurantul curent poate fi pastrat, iar un restaurant noutrb sa fie activ.
    # Angajatul selectat trebuie sa fie activ si sa apartina restaurantului.
    sql = """update CUSTOMER_ORDER o
            set restaurant_id = :restaurant_id, order_channel_id = :order_channel_id, customer_id = :customer_id,
            employee_id = :employee_id
            where o.order_id = :order_id and o.status = 'OPEN'
            and (o.restaurant_id = :restaurant_id or exists (select 1
                                                            from RESTAURANT r
                                                            where r.restaurant_id = :restaurant_id and r.is_active = 1))
            and (:employee_id is null or exists (select 1
                                                from EMPLOYEE e
                                                where e.employee_id = :employee_id and e.restaurant_id = :restaurant_id
                                                and e.is_active = 1))"""

    return _execute_order_dml(order_id, sql, {"order_id": order_id, "restaurant_id": restaurant_id, 
                                            "order_channel_id": order_channel_id, "customer_id": customer_id,
                                            "employee_id": employee_id})



# Selectare alfabetica a  clientilor
def list_customers():
    return _fetch_all("""select customer_id, first_name, last_name
                    from CUSTOMER
                    order by last_name, first_name, customer_id""")


# Angajatii activi ai restaurantului selectat
def list_employees_by_restaurant(restaurant_id):

    return _fetch_all("""select employee_id, first_name, last_name
                    from EMPLOYEE
                    where restaurant_id = :restaurant_id and is_active = 1
                    order by last_name, first_name, employee_id""", {"restaurant_id": restaurant_id})


# Consultare DISH-uri disponibile (active) in meniu
def list_active_dishes():
    return _fetch_all("select dish_id, name, current_price from DISH where is_active = 1 order by name")


# Consultarea dish-urilor dintr-o comanda si calcularea subtotalurilor (Pretul total al unui singur tip de preparat dintr-o
# comanda)
def list_order_items(order_id):
    return _fetch_all("""select oi.order_item_id, oi.dish_id, d.name, oi.quantity, oi.unit_price, 
                    oi.quantity * oi.unit_price as subtotal 
                    from ORDER_ITEM oi, DISH d 
                    where oi.dish_id = d.dish_id and oi.order_id = :order_id 
                    order by oi.order_item_id""", {"order_id": order_id})


# Calc. pretului total al unei comenzi
def get_order_total(order_id):
    rows = _fetch_all("select nvl(sum(quantity * unit_price), 0) from ORDER_ITEM where order_id = :order_id", 
                    {"order_id": order_id})

    return rows[0][0]


#Adaugarea unui preparat disponibil (activ) intr-o comandaa OPEN
def create_order_item(order_id, dish_id, quantity):
    if type(quantity) is not int or not 1 <= quantity <= 999999:
        raise ValueError("Cantitatea trebie sa fie intre 1 si 999999.")

    return _execute_order_dml(order_id, """insert into ORDER_ITEM (order_id, dish_id, quantity, unit_price)
                                        select :order_id, d.dish_id, :quantity, d.current_price
                                        from DISH d
                                        where d.dish_id = :dish_id and d.is_active = 1 and exists (select 1
                                                                                            from CUSTOMER_ORDER co
                                                                                            where co.order_id = :order_id
                                                                                            and co.status = 'OPEN')""", 
                            {"order_id": order_id, "dish_id": dish_id, "quantity": quantity})


# Modificarea cantitatii unui prepart dintr-o comanda OPEN (Nu modificam pretul istoric "unit_price"-ul preparatului)
def update_order_item(order_id, order_item_id, quantity):

    if type(quantity) is not int or not 1 <= quantity <= 999999:
        raise ValueError("Cantitatea trebuie sa fie intre 1 si 999999.")

    return _execute_order_dml(order_id, """update ORDER_ITEM 
                                        set quantity = :quantity
                                        where order_item_id = :order_item_id 
                                        and order_id = :order_id and exists (select 1
                                                                            from CUSTOMER_ORDER co
                                                                            where co.order_id = :order_id
                                                                            and co.status = 'OPEN')""", 
                            {"order_id": order_id, "order_item_id": order_item_id, "quantity": quantity})


# Stergere unui preparat dintr-o comanda OPEN
def delete_order_item(order_id, order_item_id):
    return _execute_order_dml(order_id, """delete from ORDER_ITEM
                                        where order_item_id = :order_item_id and order_id = :order_id 
                                        and exists (select 1
                                                    from CUSTOMER_ORDER co
                                                    where co.order_id = :order_id and co.status = 'OPEN')""", 
                            {"order_id": order_id, "order_item_id": order_item_id})



##### Operatii tranzactionale pt CUSTOMER_ORDER

# Finalizarea unei comenzi OPEN (OPEN -> COMPLETED) cu dish-uri + payment_method validw
def complete_order(order_id, payment_method_id):
    with _order_transaction(order_id) as cursor:

        # Verificarea existentei dish-urilor in ORDER_ITEM
        cursor.execute("select count(*) from ORDER_ITEM where order_id = :order_id", {"order_id": order_id})
        
        item_count = cursor.fetchone()[0]
        if item_count == 0:
            raise ValueError("Comnada nu poate fi finalizata fara preparate.")

        if payment_method_id is None:
            raise ValueError("Selecteaza o metoda de plata.")

        cursor.execute("select count(*) from PAYMENT_METHOD where payment_method_id = :payment_method_id", 
                       {"payment_method_id": payment_method_id})

        if cursor.fetchone()[0] == 0:
            raise ValueError("Metoda de plata nu e valida.")

        # Actualizare simultana a statusului si metodei de plata
        cursor.execute("""update CUSTOMER_ORDER
                          set status = 'COMPLETED', payment_method_id = :payment_method_id
                          where order_id = :order_id and status = 'OPEN'""", 
                          {"order_id": order_id, "payment_method_id": payment_method_id})

        affected_rows = cursor.rowcount

        if affected_rows != 1:
            raise ValueError("Comanda nu a putut fi finalizata.")

        return affected_rows


# Anularea unei comenzi OPEN (OPEN -> CANCELLED). Pastrez istoricul comnezii anulate.
def cancel_order(order_id):

    return _execute_order_dml(order_id, """update CUSTOMER_ORDER
                                           set status = 'CANCELLED', payment_method_id = null 
                                           where order_id = :order_id and status = 'OPEN'""", 
                            {"order_id": order_id})


# Stergerea unei comenzi OPEN (cu tot cu preparatele sale)
def delete_order(order_id):
    with _order_transaction(order_id) as cursor:

        cursor.execute("delete from ORDER_ITEM where order_id = :order_id", {"order_id": order_id})
        cursor.execute("delete from CUSTOMER_ORDER where order_id = :order_id and status = 'OPEN'", {"order_id": order_id})

        affected_rows = cursor.rowcount

        if affected_rows != 1:
            raise ValueError("Comanda nu a putut fi stearsa.")

        return affected_rows




