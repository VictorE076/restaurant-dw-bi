select count(*) from CUSTOMER;
select count(*) from CUSTOMER_ORDER;
select count(*) from ORDER_ITEM;


SET SERVEROUTPUT ON;


----- 1. CUSTOMER ( + 1980 clienti generati )
DECLARE
    v_first_names SYS.ODCIVARCHAR2LIST := SYS.ODCIVARCHAR2LIST('Andrei', 'Maria', 'Cristian', 'Elena', 'Vlad', 'Alexandru', 'Mihai', 'Raluca', 'Stefan', 
                                                                'Diana', 'Robert', 'Bianca', 'Adrian', 'Camelia', 'Ioana');

    v_last_names SYS.ODCIVARCHAR2LIST := SYS.ODCIVARCHAR2LIST('Popescu', 'Ionescu', 'Dumitrescu', 'Stan', 'Marinescu', 'Dobre', 'Tudor', 'Pavel', 'Radu', 
                                                                'Stoica', 'Georgescu', 'Neagu', 'Munteanu', 'Sandu', 'Voicu');

    v_first_name VARCHAR2(100);
    v_last_name VARCHAR2(100);
    v_email VARCHAR2(150);
    v_registration_date DATE;

BEGIN
    for i in 1..1980 loop

        v_first_name := v_first_names(trunc(dbms_random.value(1, v_first_names.count + 1)));
        v_last_name := v_last_names(trunc(dbms_random.value(1, v_last_names.count + 1)));
        v_email := lower(v_first_name) || '.' || lower(v_last_name) || i || '@example.com';
        v_registration_date := DATE '2024-01-01' + trunc(dbms_random.value(0, 366));

--        DBMS_OUTPUT.PUT_LINE(v_first_name || ' ' || v_last_name || ' - ' || v_email || ' - ' || to_char(v_registration_date, 'YYYY-MM-DD'));
        INSERT INTO CUSTOMER (first_name, last_name, email, registration_date) VALUES (v_first_name, v_last_name, v_email, v_registration_date);        

    end loop;
END;
/

select count(*) as total_customers, count(email) as customers_with_email, count(distinct email) as unique_emails
from CUSTOMER;

commit;



----- 2. CUSTOMER_ORDER + ORDER_ITEM ( Generare tranzactii )

DECLARE

    v_customer_id number;
    v_employee_id number;
    v_order_channel_id number;
    v_order_date date;
    
    v_order_id number;
    
    v_number_of_items number;
    v_quantity number;
    v_payment_method_id NUMBER;
    
    
    v_customer_ids SYS.ODCINUMBERLIST;
    v_employee_ids SYS.ODCINUMBERLIST;
    v_order_channel_ids SYS.ODCINUMBERLIST;
    v_payment_method_ids SYS.ODCINUMBERLIST;
    
    v_generated_orders number := 0;
    v_slot number;
    
BEGIN
    
    select customer_id bulk collect into v_customer_ids
    from CUSTOMER;
    
    select order_channel_id bulk collect into v_order_channel_ids
    from ORDER_CHANNEL;
    
    select payment_method_id bulk collect into v_payment_method_ids
    from PAYMENT_METHOD;
    
    for r in (select restaurant_id from RESTAURANT) loop
    
        select e.employee_id bulk collect into v_employee_ids
        from EMPLOYEE e
        where e.restaurant_id = r.restaurant_id and e.is_active = 1;
    
        -- 7000 de comenzi suplimentare per restaurant
        for i in 1..7000 loop
        
            v_generated_orders := v_generated_orders + 1;
            
            -- 20% clienti anonimi
            if mod(i, 5) = 0 then
                v_customer_id := null;
            else
                v_customer_id := v_customer_ids(trunc(DBMS_RANDOM.value(1, v_customer_ids.count + 1)));
            end if;
            
            v_employee_id := v_employee_ids(trunc(DBMS_RANDOM.value(1, v_employee_ids.count + 1)));
            v_order_channel_id := v_order_channel_ids(trunc(DBMS_RANDOM.value(1, v_order_channel_ids.count + 1)));
            
            -- Perioada ( 1/1/2025 - 30/11/2026 inclusiv)
            v_order_date := date '2025-01-01' + trunc(DBMS_RANDOM.value(0, 699));
            
            INSERT INTO CUSTOMER_ORDER (restaurant_id, customer_id, employee_id, order_channel_id, order_date) VALUES 
                                        (r.restaurant_id, v_customer_id, v_employee_id, v_order_channel_id, v_order_date)
            RETURNING order_id INTO v_order_id;
            
--            DBMS_OUTPUT.PUT_LINE(r.restaurant_id || ' - ' || i || ' - ' || nvl(to_char(v_customer_id), 'Anonymous') || ' - ' || 
--                                    v_employee_id || ' - ' || v_order_channel_id || ' - ' || to_char(v_order_date, 'YYYY-MM-DD') || ' - ' || v_order_id);
            
            v_number_of_items := trunc(DBMS_RANDOM.value(1, 6));
            
            -- Primele "v_number_of_items" ( {1, 2, 3, 4, 5} ) preparate, ordonate aleator
            for d in (select dish_id, name, current_price from dish where is_active = 1 order by DBMS_RANDOM.value fetch first v_number_of_items rows only) loop
                
                v_quantity := trunc(DBMS_RANDOM.value(1, 4));

                INSERT INTO ORDER_ITEM (order_id, dish_id, quantity, unit_price) VALUES (v_order_id, d.dish_id, v_quantity, d.current_price);
                
--                DBMS_OUTPUT.PUT_LINE('Order: ' || v_order_id || ' | Dish: ' || d.name || ' | Quantity: ' || v_quantity || 
--                                        ' | Unit price: ' || d.current_price || ' | Subtotal: ' || (v_quantity * d.current_price));
            
            end loop;
            
            -- 80% comenzi finalizate
            v_slot := mod(v_generated_orders - 1, 10) + 1;
            
            if v_slot <= 8 then
            
                v_payment_method_id := v_payment_method_ids(trunc(DBMS_RANDOM.value(1, v_payment_method_ids.count + 1)));
                
                UPDATE CUSTOMER_ORDER 
                SET status = 'COMPLETED', payment_method_id = v_payment_method_id
                WHERE order_id = v_order_id;
            
            -- 10% comenzi anulate     
            elsif v_slot = 10 then
            
                UPDATE CUSTOMER_ORDER
                SET status = 'CANCELLED'
                WHERE order_id = v_order_id;
                
            end if;

        end loop;
    end loop;
END;
/

select count(*) from CUSTOMER_ORDER;
select count(*) from ORDER_ITEM;
select count(*) from CUSTOMER;

select status, count(*) as total_orders
from CUSTOMER_ORDER
group by status
order by status;

select restaurant_id, count(*) as total_orders
from CUSTOMER_ORDER
group by restaurant_id
order by restaurant_id;

select e.employee_id, e.first_name, e.last_name, count(*) as total_orders
from EMPLOYEE e, CUSTOMER_ORDER co
where e.employee_id = co.employee_id
group by e.employee_id, e.first_name, e.last_name
order by total_orders desc;

select order_id, order_date, status, restaurant_id, order_channel_id, customer_id, employee_id, payment_method_id
from CUSTOMER_ORDER
order by order_id desc
fetch first 5 rows only;

select nvl(sum(quantity * unit_price), 0) as total
from ORDER_ITEM where order_id = 42122;

select order_id, status, payment_method_id
from CUSTOMER_ORDER where order_id = 42122;

select order_id, status, payment_method_id
from CUSTOMER_ORDER
where order_id = 42122;

select order_item_id, dish_id, quantity, unit_price, quantity * unit_price as subtotal
from ORDER_ITEM
where order_id = 42122;

select order_id, status, payment_method_id from CUSTOMER_ORDER where order_id = 42121;

select order_item_id, dish_id, quantity, unit_price, quantity * unit_price as subtotal
from ORDER_ITEM where order_id = 42121;

select * from CUSTOMER_ORDER where order_id = 42141;

select * from CUSTOMER_ORDER where order_id = 42142;

select * from ORDER_ITEM where order_id = 42142;


select * from CUSTOMER_ORDER where order_id = 42143;

select * from ORDER_ITEM where order_id = 42143;

select nvl(sum(quantity * unit_price), 0) as total from ORDER_ITEM where order_id = 42143;


--create or replace trigger TRG_TEST_ORDER_ROLLBACK before delete on CUSTOMER_ORDER
--for each row
--when (old.order_id = 42143)
--declare
--    v_count number;
--begin
--    select count(*)
--    into v_count
--    from ORDER_ITEM
--    where order_id = :old.order_id;
--
--    if v_count = 0 then
--        raise_application_error(-20001, 'Test rollback: pozitiile au fost sterse temporar.');
--    else
--        raise_application_error(-20002, 'Test rollback: pozitiile nu au fost sterse anterior.');
--    end if;
--end;
--/
--
--drop trigger TRG_TEST_ORDER_ROLLBACK;
--
--
--select order_id, status from CUSTOMER_ORDER
--where order_id = 42143 for update nowait;
--rollback;


select trigger_name, status
from user_triggers
order by trigger_name;

commit;

select 'COUNTY' as table_name, count(*) as total_rows from COUNTY
union all
select 'JOB_POSITION', count(*) from JOB_POSITION
union all
select 'CUSTOMER', count(*) from CUSTOMER
union all
select 'DISH_CATEGORY', count(*) from DISH_CATEGORY
union all
select 'PAYMENT_METHOD', count(*) from PAYMENT_METHOD
union all
select 'ORDER_CHANNEL', count(*) from ORDER_CHANNEL
union all
select 'CITY', count(*) from CITY
union all
select 'DISH', count(*) from DISH
union all
select 'RESTAURANT', count(*) from RESTAURANT
union all
select 'EMPLOYEE', count(*) from EMPLOYEE
union all
select 'CUSTOMER_ORDER', count(*) from CUSTOMER_ORDER
union all
select 'ORDER_ITEM', count(*) from ORDER_ITEM;
