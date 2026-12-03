-- Scop: Procedura ETL Full Refresh

create or replace PROCEDURE RESTAURANT_DW.REFRESH_DW AS
    v_start_date DATE := DATE '2025-01-01';
    v_end_date DATE := DATE '2026-12-31';
    v_min_order_date DATE;
    v_max_order_date DATE;
    v_curr_date DATE;
    v_missing_dates NUMBER := 0;
    v_missing_pay NUMBER := 0;
BEGIN
--  Stergere date existente in ordine referentiala
    delete from fact_sales;
    
    delete from dim_payment_method;
    delete from dim_order_channel;
    delete from dim_customer;
    delete from dim_dish;
    delete from dim_restaurant;
    delete from dim_date;
    
--  Determinare interval calendaristic (01.01.2025 - 31.12.2026, extensibil)
    select MIN(TRUNC(order_date)), MAX(TRUNC(order_date))
      INTO v_min_order_date, v_max_order_date
      from restaurant_oltp.CUSTOMER_ORDER
      where status = 'COMPLETED';
      
    IF v_min_order_date IS NOT NULL AND v_min_order_date < v_start_date THEN
        v_start_date := v_min_order_date;
    END IF;
    
    IF v_max_order_date IS NOT NULL AND v_max_order_date > v_end_date THEN
        v_end_date := v_max_order_date;
    END IF;
    
--  Populare DIM_DATE
    v_curr_date := v_start_date;
    WHILE v_curr_date <= v_end_date LOOP
        INSERT INTO dim_date (
            date_id,
            calendar_date,
            day_number,
            month_number,
            month_name,
            month_id,
            quarter_number,
            quarter_id,
            year_number
        ) VALUES (
            TO_NUMBER(TO_CHAR(v_curr_date, 'YYYYMMDD')),
            v_curr_date,
            EXTRACT(DAY FROM v_curr_date),
            EXTRACT(MONTH FROM v_curr_date),
            TO_CHAR(v_curr_date, 'FMMonth', 'NLS_DATE_LANGUAGE=ENGLISH'),
            TO_NUMBER(TO_CHAR(v_curr_date, 'YYYYMM')),
            TO_NUMBER(TO_CHAR(v_curr_date, 'Q')),
            TO_NUMBER(TO_CHAR(v_curr_date, 'YYYY') || TO_CHAR(v_curr_date, 'Q')),
            EXTRACT(YEAR FROM v_curr_date)
        );
        v_curr_date := v_curr_date + 1;
    END LOOP;
    
--  Populare DIM_RESTAURANT
    INSERT INTO dim_restaurant (
        restaurant_id,
        restaurant_name,
        address,
        city_id,
        city_name,
        county_id,
        county_name,
        county_code,
        opening_date,
        is_active
    )
    select
        r.restaurant_id,
        r.name,
        r.address,
        c.city_id,
        c.name,
        cnt.county_id,
        cnt.name,
        cnt.code,
        TRUNC(r.opening_date),
        r.is_active
    from restaurant_oltp.RESTAURANT r
    join restaurant_oltp.CITY c ON r.city_id = c.city_id
    join restaurant_oltp.COUNTY cnt ON c.county_id = cnt.county_id;
    
--  Populare DIM_DISH
    INSERT INTO dim_dish (
        dish_id,
        dish_name,
        category_id,
        category_name,
        is_active
    )
    SELECT
        d.dish_id,
        d.name,
        dc.category_id,
        dc.name,
        d.is_active
    FROM restaurant_oltp.DISH d
    JOIN restaurant_oltp.DISH_CATEGORY dc ON d.category_id = dc.category_id;
    
--  Populare DIM_CUSTOMER (ID 0 = client anonim; fara email)
    INSERT INTO dim_customer (customer_id, customer_name, is_anonymous)
    VALUES (0, 'Anonymous customer', 1);
    
    INSERT INTO dim_customer (customer_id, customer_name, is_anonymous)
    SELECT
        customer_id,
        first_name || ' ' || last_name,
        0
    FROM restaurant_oltp.CUSTOMER;
    
--  Populare DIM_ORDER_CHANNEL
    INSERT INTO dim_order_channel (order_channel_id, channel_name)
    select order_channel_id, name
    from restaurant_oltp.ORDER_CHANNEL;
    
--  Populare DIM_PAYMENT_METHOD
    INSERT INTO dim_payment_method (payment_method_id, method_name)
    SELECT payment_method_id, name
    from restaurant_oltp.PAYMENT_METHOD;
    
--  Validari explicite inainte de incarcarea faptelor
    select count(*)
    into v_missing_dates
    from restaurant_oltp.CUSTOMER_ORDER co
    where co.status = 'COMPLETED'
    and not EXISTS (
        select 1
        from dim_date dd
        where dd.calendar_date = TRUNC(co.order_date)
    );
    
    IF v_missing_dates > 0 then
        RAISE_APPLICATION_ERROR(-20001, 'Exista comenzi COMPLETED cu date in afara DIM_DATE.');
    END IF;
    
    select count(*)
    into v_missing_pay
    from restaurant_oltp.CUSTOMER_ORDER co
    where co.status = 'COMPLETED'
    and co.payment_method_id is null;
    
    IF v_missing_pay > 0 then
        RAISE_APPLICATION_ERROR(-20002, 'Exista comenzi COMPLETED fara metoda de plata.');
    END IF;
    
--  Populare FACT_SALES
    INSERT INTO fact_sales (
        order_item_id,
        order_id,
        date_id,
        restaurant_id,
        dish_id,
        customer_id,
        order_channel_id,
        payment_method_id,
        quantity,
        unit_price,
        sales_amount
    )
    select
        oi.order_item_id,
        oi.order_id,
        TO_NUMBER(TO_CHAR(TRUNC(co.order_date), 'YYYYMMDD')),
        co.restaurant_id,
        oi.dish_id,
        NVL(co.customer_id, 0),
        co.order_channel_id,
        co.payment_method_id,
        oi.quantity,
        oi.unit_price,
        ROUND(oi.quantity * oi.unit_price, 2)
    FROM restaurant_oltp.ORDER_ITEM oi
    JOIN restaurant_oltp.CUSTOMER_ORDER co ON oi.order_id = co.order_id
    WHERE co.status = 'COMPLETED';
END REFRESH_DW;
/

EXEC restaurant_dw.REFRESH_DW;

select 'DIM_DATE' as tabela, count(*) as nr_randuri from dim_date
union all select 'DIM_RESTAURANT', count(*) from dim_restaurant
union all select 'DIM_DISH', count(*) from dim_dish
union all select 'DIM_CUSTOMER', count(*) from dim_customer
union all select 'DIM_ORDER_CHANNEL', count(*) from dim_order_channel
union all select 'DIM_PAYMENT_METHOD', count(*) from dim_payment_method
union all select 'FACT_SALES', count(*) from fact_sales;

commit;
