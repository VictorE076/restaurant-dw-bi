from services.db import get_oltp_connection


### Functii auxiliare
# SELECT (queries)
def _fetch_all(sql):

    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:
            
            cursor.execute(sql)
            
            return cursor.fetchall()

# INSERT, UPDATE, DELETE
def _execute_dml(sql, params):

    with get_oltp_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(sql, params)

            affected_rows = cursor.rowcount
            connection.commit()

            return affected_rows


##### CRUD tabela COUNTY

def list_counties():
    return _fetch_all("select county_id, name, code from COUNTY order by county_id")

def create_county(name, code):
    return _execute_dml("insert into COUNTY (name, code) values (:name, :code)", 
                        {"name": name, "code": code})

def update_county(county_id, name, code):
    return _execute_dml(
        """update COUNTY
           set name = :name, code = :code
           where county_id = :county_id""",
        {"name": name, "code": code, "county_id": county_id})

def delete_county(county_id):
    return _execute_dml("delete from COUNTY where county_id = :county_id",{"county_id": county_id})


##### CRUD tabela JOB_POSITION

def list_job_positions():
    return _fetch_all("select job_position_id, name from JOB_POSITION order by job_position_id")

def create_job_position(name):
    return _execute_dml("insert into JOB_POSITION (name) values (:name)", {"name": name})

def update_job_position(job_position_id, name):
    return _execute_dml(
        """update JOB_POSITION
           set name = :name
           where job_position_id = :job_position_id""",
        {"name": name, "job_position_id": job_position_id})

def delete_job_position(job_position_id):
    return _execute_dml(
        "delete from JOB_POSITION where job_position_id = :job_position_id",
        {"job_position_id": job_position_id})


##### CRUD tabela CITY

def list_cities():
    return _fetch_all("select city_id, name, county_id from CITY order by city_id")

def create_city(name, county_id):
    return _execute_dml("insert into CITY (name, county_id) values (:name, :county_id)", 
                        {"name": name, "county_id": county_id})

def update_city(city_id, name, county_id):
    return _execute_dml(
        """update CITY
           set name = :name, county_id = :county_id
           where city_id = :city_id""",
        {"name": name, "county_id": county_id, "city_id": city_id})

def delete_city(city_id):
    return _execute_dml("delete from CITY where city_id = :city_id", {"city_id": city_id})


##### CRUD tabela RESTAURANT

def list_restaurants():
    return _fetch_all(
        """select restaurant_id, name, address, opening_date, is_active, city_id
           from RESTAURANT order by restaurant_id""")

def create_restaurant(name, address, opening_date, is_active, city_id):
    return _execute_dml(
        """insert into RESTAURANT (name, address, opening_date, is_active, city_id) values
           (:name, :address, :opening_date, :is_active, :city_id)""",
        {"name": name, "address": address, "opening_date": opening_date, "is_active": is_active, "city_id": city_id})

def update_restaurant(restaurant_id, name, address, opening_date, is_active, city_id):
    return _execute_dml(
        """update RESTAURANT
           set name = :name, address = :address, opening_date = :opening_date, is_active = :is_active, city_id = :city_id
           where restaurant_id = :restaurant_id""",
        {"restaurant_id": restaurant_id, "name": name, "address": address, "opening_date": opening_date, 
            "is_active": is_active, "city_id": city_id})

def delete_restaurant(restaurant_id):
    return _execute_dml("delete from RESTAURANT where restaurant_id = :restaurant_id", {"restaurant_id": restaurant_id})


##### CRUD tabela EMPLOYEE 

def list_employees():
    return _fetch_all("""select employee_id, first_name, last_name, hire_date, is_active, restaurant_id, job_position_id
                from EMPLOYEE order by employee_id""")

def create_employee(first_name, last_name, hire_date, is_active, restaurant_id, job_position_id):
    return _execute_dml(
        """insert into EMPLOYEE (first_name, last_name, hire_date, is_active, restaurant_id, job_position_id) values
           (:first_name, :last_name, :hire_date, :is_active, :restaurant_id, :job_position_id)""",
        {"first_name": first_name, "last_name": last_name, "hire_date": hire_date, "is_active": is_active,
        "restaurant_id": restaurant_id, "job_position_id": job_position_id})

def update_employee(employee_id, first_name, last_name, hire_date, is_active, restaurant_id, job_position_id):
    return _execute_dml(
        """update EMPLOYEE
           set first_name = :first_name, last_name = :last_name, hire_date = :hire_date, is_active = :is_active,
           restaurant_id = :restaurant_id, job_position_id = :job_position_id
           where employee_id = :employee_id""",
        {"employee_id": employee_id, "first_name": first_name, "last_name": last_name, "hire_date": hire_date,
        "is_active": is_active, "restaurant_id": restaurant_id, "job_position_id": job_position_id})

def delete_employee(employee_id):
    return _execute_dml("delete from EMPLOYEE where employee_id = :employee_id", {"employee_id": employee_id})


