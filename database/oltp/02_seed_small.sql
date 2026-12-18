----- 1. COUNTY ( 3 judete )
INSERT INTO COUNTY (name, code) VALUES ('Ilfov', 'IF');
INSERT INTO COUNTY (name, code) VALUES ('Cluj', 'CJ');
INSERT INTO COUNTY (name, code) VALUES ('Brasov', 'BV');
commit;

select * from COUNTY order by county_id;

----- 2. JOB_POSITION ( 5 functii )
INSERT INTO JOB_POSITION (name) VALUES ('Manager');
INSERT INTO JOB_POSITION (name) VALUES ('Waiter');
INSERT INTO JOB_POSITION (name) VALUES ('Cashier');
INSERT INTO JOB_POSITION (name) VALUES ('Cook');
INSERT INTO JOB_POSITION (name) VALUES ('Bartender');
commit;

select * from JOB_POSITION order by job_position_id;

----- 3. DISH_CATEGORY ( 6 categorii )
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Pizza', 'Pizza with various toppings');
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Pasta', 'Italian pasta dishes');
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Burgers', 'Beef, chicken and vegetarian burgers');
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Salads', 'Fresh vegetables salads');
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Desserts', 'Cakes, ice cream and other sweets');
INSERT INTO DISH_CATEGORY (name, description) VALUES ('Drinks', 'Alcoholic and non-alcoholic beverages');

select * from dish_category;
commit;

----- 4. PAYMENT_METHOD ( 3 metode )
INSERT INTO PAYMENT_METHOD (name) VALUES ('Cash');
INSERT INTO PAYMENT_METHOD (name) VALUES ('Card');
INSERT INTO PAYMENT_METHOD (name) VALUES ('Meal voucher');
commit;
select * FROM payment_method order by 1;

----- 5. ORDER_CHANNEL ( 3 canale  )
INSERT INTO ORDER_CHANNEL  (name) VALUES ('Dine-in');
INSERT INTO ORDER_CHANNEL  (name) VALUES ('Takeaway');
INSERT INTO ORDER_CHANNEL  (name) VALUES ('External delivery');
commit;
select * from order_channel order by 1;


----- 6. CUSTOMER ( 20 clienti )
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Andrei', 'Popescu', 'andrei.popescu@example.com', DATE '2024-01-15');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Maria', 'Ionescu', 'maria.ionescu@example.com', DATE '2024-02-08');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Alexandru', 'Dumitrescu', 'alex.dumitrescu@example.com', DATE '2024-02-23');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Elena', 'Stan', 'elena.stan@example.org', DATE '2024-03-12');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Mihai', 'Radu', 'mihai.radu@example.com', DATE '2024-03-27');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Ioana', 'Marin',  'ioana.marin@example.net', DATE '2024-04-04');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Vlad', 'Dobre', 'vlad.dobre@example.com', DATE '2024-04-19');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Ana', 'Matei', 'ana.matei@example.com', DATE '2024-05-11');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Cristian', 'Tudor', 'cristian.tudor@example.com', DATE '2024-05-25');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Bianca', 'Neagu', 'bianca.neagu@example.com', DATE '2024-06-07');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Daniel', 'Enache', null, DATE '2024-06-18');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Raluca', 'Pavel', 'raluca.pavel@example.net', DATE '2024-07-14');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('George', 'Sandu', 'george.sandu@example.net', DATE '2024-07-29');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Laura', 'Munteanu', 'laura.munteanu@example.net', DATE '2024-08-03');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Stefan', 'Ilie', 'stefan.ilie@example.com', DATE '2024-08-21');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Diana', 'Petrescu', 'diana.petrescu@example.com', DATE '2024-09-10');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Adrian', 'Stoica', 'adrian.stoica@example.org', DATE '2024-10-05');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Cristina', 'Mihalache', null, DATE '2024-10-22');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Robert', 'Georgescu', 'robert.georgescu@example.com', DATE '2024-11-17');
INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES ('Gabriela', 'Nistor', 'gabriela.nistor@example.org', DATE '2024-12-09');

select count(*) from customer;
select * from customer order by 1;

commit;

select count(*) as total_customer , count(email) as customers_with_emails from customer;

----- 7. CITY ( 5 inserari de orase )
INSERT INTO CITY (name, county_id) VALUES ('Voluntari', (select county_id from COUNTY where code = 'IF'));
INSERT INTO CITY (name, county_id) VALUES ('Otopeni', (select county_id from COUNTY where  code = 'IF'));
INSERT INTO CITY (name, county_id) VALUES ('Cluj-Napoca', (select county_id from COUNTY where code = 'CJ'));
INSERT INTO CITY (name, county_id) VALUES ('Turda', (select county_id from COUNTY where code = 'CJ'));
INSERT INTO CITY (name, county_id) VALUES ('Brasov', (select county_id from COUNTY where code  = 'BV'));

select * from city order by 1;

select c.city_id, c.name as city_name, co.name as county_name
from CITY c, COUNTY co
where c.county_id = co.county_id
order by c.city_id;

commit;

----- 8. DISH ( 20 de preparate )
INSERT INTO DISH (name, current_price, category_id) VALUES ('Margherita', 29, (select category_id from DISH_CATEGORY where name = 'Pizza'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Quattro Formaggi', 39, (select category_id from DISH_CATEGORY where name = 'Pizza'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Diavola', 36, (select category_id from DISH_CATEGORY where name = 'Pizza'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Capricciosa', 38, (select category_id from DISH_CATEGORY where name = 'Pizza'));

INSERT INTO DISH (name, current_price, category_id) VALUES ('Carbonara', 37, (select category_id from DISH_CATEGORY where name = 'Pasta'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Bolognese', 35, (select category_id from DISH_CATEGORY where name = 'Pasta'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Arrabbiata', 30, (select category_id from DISH_CATEGORY where name = 'Pasta'));

INSERT INTO DISH (name, current_price, category_id) VALUES ('Classic Burger', 34, (select category_id from DISH_CATEGORY where name = 'Burgers'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Cheeseburger', 38, (select category_id from DISH_CATEGORY where name = 'Burgers'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Chicken Burger', 32, (select category_id from DISH_CATEGORY where name = 'Burgers'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Veggie Burger', 33, (select category_id from DISH_CATEGORY where name = 'Burgers'));

INSERT INTO DISH (name, current_price, category_id) VALUES ('Caesar Salad', 29, (select category_id from DISH_CATEGORY where name = 'Salads'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Greek Salad', 26, (select category_id from DISH_CATEGORY where name = 'Salads'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Tuna Salad', 32, (select category_id from DISH_CATEGORY where name = 'Salads'));

INSERT INTO DISH (name, current_price, category_id) VALUES ('Tiramisu', 23, (select category_id from DISH_CATEGORY where name = 'Desserts'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Cheesecake', 24, (select category_id from DISH_CATEGORY where name = 'Desserts'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Ice Cream', 18, (select category_id from DISH_CATEGORY where name = 'Desserts'));

INSERT INTO DISH (name, current_price, category_id) VALUES ('Lemonade', 15, (select category_id from DISH_CATEGORY where name = 'Drinks'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Espresso', 10, (select category_id from DISH_CATEGORY where name = 'Drinks'));
INSERT INTO DISH (name, current_price, category_id) VALUES ('Orange Juice', 16, (select category_id from DISH_CATEGORY where name = 'Drinks'));


SELECT d.dish_id, d.name, d.current_price, dc.name as category_name, d.is_active
from DISH d, DISH_CATEGORY dc
where d.category_id = dc.category_id
order  by d.dish_id;

select dc.name, count(*) as Total_dishes
from DISH d, DISH_CATEGORY dc
where d.category_id = dc.category_id
group by dc.name
order by dc.name;

commit;
select * from DISH;

----- 9. RESTAURANT (6 restaurante)
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('The Olive Garden Bistro', 'Strada Eroilor 42', DATE '2021-03-15',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Voluntari' and co.code = 'IF'));
        
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('Aero Bistro', 'Strada Aviatorilor 156', DATE '2022-05-10',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Otopeni' and co.code = 'IF'));
        
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('Casa Toscana', 'Strada Memorandumului 18', DATE '2020-06-20',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Cluj-Napoca' and co.code = 'CJ'));
        
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('Copper Kitchen', 'Calea Manastur 74', DATE '2023-09-12',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Cluj-Napoca' and co.code = 'CJ'));
        
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('La Terrazza', 'Strada Republicii 25', DATE '2023-04-05',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Turda' and co.code = 'CJ'));
        
INSERT INTO RESTAURANT (name, address, opening_date, city_id) VALUES ('Mountain View Bistro', 'Strada Lunga 86', DATE '2024-02-18',
        (select c.city_id from CITY c, COUNTY co where c.county_id = co.county_id and c.name = 'Brasov' and co.code = 'BV'));


select r.restaurant_id, r.name as restaurant_name, c.name as city_name, co.name as county_name, r.opening_date, r.is_active
from RESTAURANT r, CITY c, COUNTY co
where r.city_id =  c.city_id and c.county_id = co.county_id
order by r.restaurant_id;

commit;
select * from RESTAURANT;

----- 10. EMPLOYEE ( 15 angajati )

-- ANgajati la "The Olive Garden Bistro" 
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Sebastian', 'Luca', DATE '2021-04-12',
        (select restaurant_id from RESTAURANT where name = 'The Olive Garden Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Manager'));

INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Alina', 'Dumitru', DATE '2022-07-18',
        (select restaurant_id from RESTAURANT where name = 'The Olive Garden Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Waiter'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Paul', 'Voicu', DATE '2023-02-10',
        (select restaurant_id from RESTAURANT where name = 'The Olive Garden Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Cook'));

-- Angajati la "Aero Bistro"      
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Razvan', 'Oprea', DATE '2022-06-15',
        (select restaurant_id from RESTAURANT where name = 'Aero Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Cashier'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Irina', 'Dinu', DATE '2024-01-22',
        (select restaurant_id from RESTAURANT where name = 'Aero Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Cook'));

-- Angajati la "Casa Toscana"
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Bogdan', 'Serban', DATE '2020-07-03',
        (select restaurant_id from RESTAURANT where name = 'Casa Toscana'),
        (select job_position_id from JOB_POSITION where name = 'Manager'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Camelia', 'Barbu', DATE '2021-11-15',
        (select restaurant_id from RESTAURANT where name = 'Casa Toscana'),
        (select job_position_id from JOB_POSITION where name = 'Waiter'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Florin', 'Coman', DATE '2023-05-08',
        (select restaurant_id from RESTAURANT where name = 'Casa Toscana'),
        (select job_position_id from JOB_POSITION where name = 'Cook'));

-- Angajati la "Copper Kitchen"
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Tudor', 'Avram', DATE '2023-10-02',
        (select restaurant_id from RESTAURANT where name = 'Copper Kitchen'),
        (select job_position_id from JOB_POSITION where name = 'Waiter'));

INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Oana', 'Nita', DATE '2024-03-19',
        (select restaurant_id from RESTAURANT where name = 'Copper Kitchen'),
        (select job_position_id from JOB_POSITION where name = 'Bartender'));

-- Angajati la "La Terrazza"
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Lucian', 'Preda', DATE '2023-06-12',
        (select restaurant_id from RESTAURANT where name = 'La Terrazza'),
        (select job_position_id from JOB_POSITION where name = 'Cook'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Monica', 'Vasile', DATE '2024-02-16',
        (select restaurant_id from RESTAURANT where name = 'La Terrazza'),
        (select job_position_id from JOB_POSITION where name = 'Cashier'));
        
-- Angajati la "Mountain View Bistro"
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Marius', 'Stancu', DATE '2024-03-05',
        (select restaurant_id from RESTAURANT where name = 'Mountain View Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Manager'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Alexandra', 'Florea', DATE '2024-04-11',
        (select restaurant_id from RESTAURANT where name = 'Mountain View Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Waiter'));
        
INSERT INTO EMPLOYEE (first_name, last_name, hire_date, restaurant_id, job_position_id) VALUES ('Victor', 'Grigore', DATE '2024-08-20',
        (select restaurant_id from RESTAURANT where name = 'Mountain View Bistro'),
        (select job_position_id from JOB_POSITION where name = 'Bartender'));


select e.employee_id, e.first_name, e.last_name, r.name as restaurant_name, jp.name as job_position, e.hire_date, e.is_active
from EMPLOYEE e, RESTAURANT r, JOB_POSITION jp
where e.restaurant_id = r.restaurant_id
and e.job_position_id = jp.job_position_id
order by e.employee_id;

commit;
select * from EMPLOYEE;

---- 11. CUSTOMER_ORDER (60 de comenzi) + ORDER_ITEM (asociativ)
SET SERVEROUTPUT ON;

DECLARE

    v_customer_id number;
    v_employee_id number;
    v_order_channel_id number;
    v_order_date date;
    
    v_order_id number;
    
    v_number_of_items number;
    v_quantity number;
    v_payment_method_id NUMBER;
    
BEGIN
    for r in (select restaurant_id from RESTAURANT) loop
        for i in 1..10 loop

            select customer_id into v_customer_id
            from CUSTOMER
            order by DBMS_RANDOM.value
            fetch first 1 row only;
            
            -- 20% clienti anonimi
            if mod(i, 5) = 0 then
                v_customer_id := null;
            end if;
            
            select e.employee_id into v_employee_id
            from EMPLOYEE e
            where e.restaurant_id = r.restaurant_id and e.is_active = 1
            order by DBMS_RANDOM.value
            fetch first 1 row only; 
            
            select order_channel_id into v_order_channel_id
            from ORDER_CHANNEL
            order by DBMS_RANDOM.value
            fetch first 1 row only;
            
            -- Perioada ( 1/1/2025 - 30/11/2026 inclusiv)
            v_order_date := date '2025-01-01' + trunc(DBMS_RANDOM.value(0, 699));
            
            INSERT INTO CUSTOMER_ORDER (restaurant_id, customer_id, employee_id, order_channel_id, order_date) VALUES 
                                        (r.restaurant_id, v_customer_id, v_employee_id, v_order_channel_id, v_order_date)
            RETURNING order_id INTO v_order_id;
            
            DBMS_OUTPUT.PUT_LINE(r.restaurant_id || ' - ' || i || ' - ' || nvl(to_char(v_customer_id), 'Anonymous') || ' - ' || 
                                    v_employee_id || ' - ' || v_order_channel_id || ' - ' || to_char(v_order_date, 'YYYY-MM-DD') || ' - ' || v_order_id);
            
            v_number_of_items := trunc(DBMS_RANDOM.value(1, 6));
            
            -- Primele "v_number_of_items" ( {1, 2, 3, 4, 5} ) preparate, ordonate aleator
            for d in (select dish_id, name, current_price from dish where is_active = 1 order by DBMS_RANDOM.value fetch first v_number_of_items rows only) loop
                
                v_quantity := trunc(DBMS_RANDOM.value(1, 4));

                INSERT INTO ORDER_ITEM (order_id, dish_id, quantity, unit_price) VALUES (v_order_id, d.dish_id, v_quantity, d.current_price);
                
                DBMS_OUTPUT.PUT_LINE('Order: ' || v_order_id || ' | Dish: ' || d.name || ' | Quantity: ' || v_quantity || 
                                        ' | Unit price: ' || d.current_price || ' | Subtotal: ' || (v_quantity * d.current_price));
            
            end loop;
            
            -- 80% comenzi finalizate
            if i <= 8 then
            
                select payment_method_id into v_payment_method_id
                from PAYMENT_METHOD
                order by DBMS_RANDOM.value
                fetch first 1 row only;
                
                UPDATE CUSTOMER_ORDER 
                SET status = 'COMPLETED', payment_method_id = v_payment_method_id
                WHERE order_id = v_order_id;
            
            -- 10% comenzi anulate     
            elsif i = 10 then
            
                UPDATE CUSTOMER_ORDER
                SET status = 'CANCELLED'
                WHERE order_id = v_order_id;
                
            end if;

        end loop;
    end loop;
END;
/

-- ROLLBACK;

select count(*) from CUSTOMER_ORDER;
select count(*) from ORDER_ITEM;

select status, count(*) AS total_orders
from CUSTOMER_ORDER
group by status
order by 1;


commit;
select * from CUSTOMER_ORDER;
select * from ORDER_ITEM;
