import oracledb
import pandas as pd
from services.db import get_oltp_connection

# categorie de preparate (dish_category)

def list_categ() -> pd.DataFrame:
    query ="""
    select category_id, name, description
    from dish_category
    order by category_id ASC
    """

    with get_oltp_connection() as con:
        with con.cursor() as curs:
            curs.execute(query)
            rows = curs.fetchall()
            columns = [col[0].lower() for col in curs.description]
        return pd.DataFrame(rows, columns = columns)


def create_categ(name: str, description: str | None) -> None:
    name = name.strip()
    desc = description.strip() if description and description.strip() else None

    if not name:
        raise ValueError("Numele categoriei este obligatoriu!")

    sql ="""
    insert into dish_category (name, description) values (:name, :description)
    """

    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, name=name, description = desc)
            con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 1:
            raise ValueError("Deja este o categorie cu acest nume!") from e
        raise


def update_categ(category_id: int, name: str, description: str | None) -> None:
    name = name.strip()
    desc = description.strip() if description and description.strip() else None

    if not name:
        raise ValueError("Numele categoriei este obligatoriu!")

    sql = """
    update dish_category
    set name = :name, description = :description
    where category_id = :category_id
    """

    try: 
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(
                    sql,
                    name = name,
                    description = desc,
                    category_id = int(category_id)
                )
            con.commit()
    except oracledb.IntegrityError as e:
            err_obj = e.args[0]
            if getattr(err_obj, "code", None) == 1:
                raise ValueError("Deja este o categorie cu acest nume!") from e
            raise

def delete_categ(category_id: int) -> None:
    sql = "delete from dish_category where category_id = :category_id"
    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, category_id = int(category_id))
            con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 2292:
            raise ValueError("Nu se poate sterge categoria deoarece are preparate asociate in meniu") from e
        raise



# Preparate (tabela dish)

def list_dish(category_id: int | None = None, only_active: bool = False) -> pd.DataFrame:
    query = """
    select d.dish_id, d.name, d.description, d.current_price, d.is_active, d.category_id, c.name as category_name
    from dish d
    join dish_category c on d.category_id = c.category_id
    where (:category_id is null or d.category_id = :category_id) and(:only_active = 0 or d.is_active = 1)
    order by c.name asc, d.name asc
    
    """

    with get_oltp_connection() as con:
        with con.cursor() as curs:
            curs.execute(
                query,
                category_id = int(category_id) if category_id is not None else None,
                only_active = 1 if only_active else 0,

            )

            rows = curs.fetchall()
            columns = [col[0].lower() for col in curs.description]
    return pd.DataFrame(rows, columns = columns)

def create_dish (name:str, description: str | None, current_price: float, category_id: int, is_active: bool = True,) -> None:
    name = name.strip()
    desc = description.strip() if description and description.strip() else None

    if not name:
        raise ValueError("Numele preparatului este obligatoriu!")

    if current_price is None or float(current_price) <= 0 :
        raise ValueError("Pretul trebuie sa fie un numar pozitiv")

    sql = """
    insert into dish (name, description, current_price, is_active, category_id) values (:name, :description, :current_price, :is_active, :category_id)
    
    """

    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(
                    sql,
                    name = name,
                    description = desc, 
                    current_price = round(float(current_price), 2),
                    is_active = 1 if is_active else 0,
                    category_id = int(category_id),
                )
            con.commit()
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        code = getattr(err_obj, "code", None)
        if code == 2291:
            raise ValueError("Categoria selectata nu exista") from e
        if code == 2290:
            raise ValueError("Date invalide (verifica pretul pozitiv si statusul activ)!") from e
        raise



def update_dish(dish_id: int, name: str, description: str | None, current_price: float, category_id: int, is_active: bool,) -> None:
    name = name.strip()
    desc = description.strip() if description and description.strip() else None

    if not name:
        raise ValueError("Numele preparatului este obligatoriu!")

    if current_price is None or float(current_price) <= 0:
        raise ValueError("Pretul trebuie sa fie un numar pozitiv!")

    sql = """
        update dish
        set name= :name, description = :description, current_price = :current_price, is_active = :is_active, category_id = :category_id
        where dish_id = :dish_id
    """


    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(
                    sql,
                    name = name,
                    description =desc,
                    current_price = round(float(current_price), 2),
                    is_active = 1 if is_active else 0,
                    category_id = int(category_id),
                    dish_id = int(dish_id),
                )
            con.commit()
            
    except oracledb.IntegrityError as e:
        err_obj = e.args[0]
        code = getattr(err_obj, "code", None)
        if code == 2291:
            raise ValueError("Categoria selectata nu exista") from e
        if code == 2290:
            raise ValueError("Date invalide (verifica pretul pozitiv si statusul activ)!") from e
        raise

def delete_dish(dish_id: int) -> None:
    sql = "delete from dish where dish_id = :dish_id"

    try:
        with get_oltp_connection() as con:
            with con.cursor() as curs:
                curs.execute(sql, dish_id = int(dish_id))
            con.commit()
    except oracledb.IntegrityError as e :
        err_obj = e.args[0]
        if getattr(err_obj, "code", None) == 2292:
            raise ValueError("Preparatul nu se poate sterge deoarece apare pe niste comenzi existente") from e
        raise

    


