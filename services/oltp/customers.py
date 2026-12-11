import oracledb
import pandas as pd
from requests import get
from services.db import get_oltp_connection

def list_customers(search_term: str | None = None) -> pd.DataFrame:
    query = """
    select customer_id, first_name, last_name, email, registration_date
    from customer
    where (:search is null or lower(first_name || ' ' || last_name) like '%' || lower(:search) || '%' 
    or lower(NVL(email, '')) like '%' || lower(:search) || '%')
    order by customer_id DESC
"""

    clean_search = search_term.strip() if search_term and search_term.strip() else None

    with get_oltp_connection() as con:
        with con.cursor() as curs:
            curs.execute(query, search = clean_search)
            rows = curs.fetchall()
            columns = [col[0].lower() for col in curs.description]
    return pd.DataFrame(rows, columns=columns)

def create_customer(first_name: str, last_name: str, email: str | None) -> None:
    first_name = first_name.strip()
    last_name = last_name.strip()
    email = email.strip() if email and email.strip() else None

    if not first_name or not last_name:
        raise ValueError("Numele si prenumele sunt obligatorii!")

    sql = """
    insert into customer (first_name, last_name, email) values (:first_name, :last_name, :email)
    
    """
    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, first_name=first_name, last_name=last_name, email=email)
            con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 1:
            raise ValueError("Deja exista un client cu aceasta adresa de email!") from e
        raise

def update_customer(customer_id: int, first_name: str, last_name: str, email: str | None) -> None:
    first_name = first_name.strip()
    last_name = last_name.strip()
    email = email.strip() if email and email.strip() else None

    if not first_name or not last_name:
        raise ValueError("Numele si prenumele sunt obligatorii!")

    sql = """
    update customer
    set first_name = :first_name, last_name = :last_name, email = :email
    where customer_id = :customer_id

    """

    try: 
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, first_name=first_name, last_name=last_name, email=email, customer_id=customer_id)
                con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 1:
            raise ValueError("Deja exista un client cu aceasta adresa de email!") from e
        raise

def delete_customer(customer_id: int) -> None:
    sql = """
    delete from customer
    where customer_id = :customer_id
    """

    try: 
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, customer_id = customer_id)
            con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 2292:
            raise ValueError("Clientul nu se poate sterge deaorece are comenzi asociate!") from e
        raise



