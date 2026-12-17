-- Creare schema stea (6 dimensiuni denormalizate + FACT_SALES)

create table DIM_DATE (
    date_id NUMBER(8) CONSTRAINT pk_dim_date PRIMARY KEY RELY ENABLE VALIDATE,  -- adaugare const specifica DW
    calendar_date DATE CONSTRAINT nn_dim_date_cal NOT NULL,
    day_number NUMBER(2) CONSTRAINT nn_dim_date_day NOT NULL,
    month_number NUMBER(2) CONSTRAINT nn_dim_date_mon NOT NULL,
    month_name VARCHAR2(20) CONSTRAINT nn_dim_date_mname NOT NULL,
    month_id NUMBER(6) CONSTRAINT nn_dim_date_mid NOT NULL,
    quarter_number NUMBER(1) CONSTRAINT nn_dim_date_qtr NOT NULL,
    quarter_id NUMBER(5) CONSTRAINT nn_dim_date_qid NOT NULL,
    year_number NUMBER(4) CONSTRAINT nn_dim_date_yr NOT NULL,
    CONSTRAINT uq_dim_date_cal UNIQUE (calendar_date) RELY ENABLE VALIDATE,  -- adaugare const specifica DW
    CONSTRAINT chk_dim_date_day CHECK (day_number BETWEEN 1 and 31),
    CONSTRAINT chk_dim_date_mon CHECK (month_number BETWEEN 1 and 12),
    CONSTRAINT chk_dim_date_qtr CHECK (quarter_number BETWEEN 1 and 4),
    CONSTRAINT chk_dim_date_trunc CHECK (calendar_date = TRUNC(calendar_date))
);

create table DIM_RESTAURANT (
    restaurant_id NUMBER CONSTRAINT pk_dim_restaurant PRIMARY KEY RELY ENABLE VALIDATE, -- adaugare const specifica DW
    restaurant_name VARCHAR2(150) CONSTRAINT nn_dim_rest_name NOT NULL,
    address VARCHAR2(250) CONSTRAINT nn_dim_rest_addr NOT NULL,
    city_id NUMBER CONSTRAINT nn_dim_rest_cid NOT NULL,
    city_name VARCHAR2(100) CONSTRAINT nn_dim_rest_cname NOT NULL,
    county_id NUMBER CONSTRAINT nn_dim_rest_cntid NOT NULL,
    county_name VARCHAR2(100) CONSTRAINT nn_dim_rest_cntname NOT NULL,
    county_code VARCHAR2(5) CONSTRAINT nn_dim_rest_cntcode NOT NULL,
    opening_date DATE CONSTRAINT nn_dim_rest_open NOT NULL,
    is_active NUMBER(1) CONSTRAINT nn_dim_rest_act NOT NULL,
    CONSTRAINT chk_dim_rest_act CHECK (is_active IN (0,1))
);

create table DIM_DISH (
    dish_id NUMBER CONSTRAINT pk_dim_dish PRIMARY KEY RELY ENABLE VALIDATE, -- adaugare const specifica DW
    dish_name VARCHAR2(150) CONSTRAINT nn_dim_dish_name NOT NULL,
    category_id NUMBER CONSTRAINT nn_dim_dish_cid NOT NULL,
    category_name VARCHAR2(100) CONSTRAINT nn_dim_dish_cname NOT NULL,
    is_active NUMBER(1) CONSTRAINT nn_dim_dish_act NOT NULL,
    CONSTRAINT chk_dim_dish_act CHECK (is_active IN (0,1))
);
    
create table DIM_CUSTOMER (
    customer_id NUMBER CONSTRAINT pk_dim_customer PRIMARY KEY RELY ENABLE VALIDATE, -- adaugare const specifica DW
    customer_name VARCHAR2(201) CONSTRAINT nn_dim_cust_name NOT NULL,
    is_anonymous NUMBER(1) CONSTRAINT nn_dim_cust_anon NOT NULL,
    CONSTRAINT chk_dim_cust_id CHECK (customer_id >= 0),
    CONSTRAINT chk_dim_cust_anon CHECK (is_anonymous IN (0,1))
);

create table DIM_ORDER_CHANNEL (
    order_channel_id NUMBER CONSTRAINT pk_dim_channel PRIMARY KEY RELY ENABLE VALIDATE, -- adaugare const specifica DW
    channel_name VARCHAR2(100) CONSTRAINT nn_dim_chan_name NOT NULL,
    CONSTRAINT uq_dim_chan_name UNIQUE (channel_name) RELY ENABLE VALIDATE  -- adaugare const specifica DW
);

create table DIM_PAYMENT_METHOD (
    payment_method_id NUMBER CONSTRAINT pk_dim_payment PRIMARY KEY RELY ENABLE VALIDATE,  -- adaugare const specifica DW
    method_name VARCHAR2(100) CONSTRAINT nn_dim_pay_name NOT NULL,
    CONSTRAINT uq_dim_pay_name UNIQUE (method_name) RELY ENABLE VALIDATE  -- adaugare const specifica DW
);

create table FACT_SALES (
    order_item_id NUMBER CONSTRAINT pk_fact_sales PRIMARY KEY RELY ENABLE NOVALIDATE, -- adaugare const specifica DW
    order_id NUMBER CONSTRAINT nn_fact_order_id NOT NULL,
    date_id NUMBER(8) CONSTRAINT nn_fact_date_id NOT NULL,
    restaurant_id NUMBER CONSTRAINT nn_fact_rest_id NOT NULL,
    dish_id NUMBER CONSTRAINT nn_fact_dish_id NOT NULL,
    customer_id NUMBER CONSTRAINT nn_fact_cust_id NOT NULL,
    order_channel_id NUMBER CONSTRAINT nn_fact_chan_id NOT NULL,
    payment_method_id NUMBER CONSTRAINT nn_fact_pay_id NOT NULL,    
    quantity NUMBER(6,0) CONSTRAINT nn_fact_qty NOT NULL,
    unit_price NUMBER(10,2) CONSTRAINT nn_fact_price NOT NULL,
    sales_amount NUMBER(16,2) CONSTRAINT nn_fact_amount NOT NULL,
    CONSTRAINT uq_fact_order_dish UNIQUE (order_id, dish_id) RELY DISABLE NOVALIDATE, -- adaugare const specifica DW
    CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES DIM_DATE(date_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW
    CONSTRAINT fk_fact_rest FOREIGN KEY (restaurant_id) REFERENCES DIM_RESTAURANT(restaurant_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW
    CONSTRAINT fk_fact_dish FOREIGN KEY (dish_id) REFERENCES DIM_DISH(dish_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW  
    CONSTRAINT fk_fact_cust FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMER(customer_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW
    CONSTRAINT fk_fact_chan FOREIGN KEY (order_channel_id) REFERENCES DIM_ORDER_CHANNEL(order_channel_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW
    CONSTRAINT fk_fact_pay FOREIGN KEY (payment_method_id) REFERENCES DIM_PAYMENT_METHOD(payment_method_id) RELY DISABLE NOVALIDATE,  -- adaugare const specifica DW
    CONSTRAINT chk_fact_qty CHECK (quantity > 0),
    CONSTRAINT chk_fact_price CHECK (unit_price > 0),
    CONSTRAINT chk_fact_amount CHECK (sales_amount > 0)
);


select table_name, constraint_name, constraint_type, status, validated, rely
from user_constraints
where constraint_type in ('P', 'U', 'R', 'C')
order by table_name, constraint_type;
