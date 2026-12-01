-- Creare schema stea (6 dimensiuni denormalizate + FACT_SALES)

create table DIM_DATE (
    date_id NUMBER(8) CONSTRAINT pk_dim_date PRIMARY KEY ENABLE VALIDATE,
    calendar_date DATE CONSTRAINT nn_dim_date_cal NOT NULL ENABLE VALIDATE,
    day_number NUMBER(2) CONSTRAINT nn_dim_date_day NOT NULL ENABLE VALIDATE,
    month_number NUMBER(2) CONSTRAINT nn_dim_date_mon NOT NULL ENABLE VALIDATE,
    month_name VARCHAR2(20) CONSTRAINT nn_dim_date_mname NOT NULL ENABLE VALIDATE,
    month_id NUMBER(6) CONSTRAINT nn_dim_date_mid NOT NULL ENABLE VALIDATE,
    quarter_number NUMBER(1) CONSTRAINT nn_dim_date_qtr NOT NULL ENABLE VALIDATE,
    quarter_id NUMBER(5) CONSTRAINT nn_dim_date_qid NOT NULL ENABLE VALIDATE,
    year_number NUMBER(4) CONSTRAINT nn_dim_date_yr NOT NULL ENABLE VALIDATE,
    CONSTRAINT uq_dim_date_cal UNIQUE (calendar_date) ENABLE VALIDATE,
    CONSTRAINT chk_dim_date_day CHECK (day_number BETWEEN 1 and 31) ENABLE VALIDATE,
    CONSTRAINT chk_dim_date_mon CHECK (month_number BETWEEN 1 and 12) ENABLE VALIDATE,
    CONSTRAINT chk_dim_date_qtr CHECK (quarter_number BETWEEN 1 and 4) ENABLE VALIDATE,
    CONSTRAINT chk_dim_date_trunc CHECK (calendar_date = TRUNC(calendar_date)) ENABLE VALIDATE
);

create table DIM_RESTAURANT (
    restaurant_id NUMBER CONSTRAINT pk_dim_restaurant PRIMARY KEY ENABLE VALIDATE,
    restaurant_name VARCHAR2(150) CONSTRAINT nn_dim_rest_name NOT NULL ENABLE VALIDATE,
    address VARCHAR2(250) CONSTRAINT nn_dim_rest_addr NOT NULL ENABLE VALIDATE,
    city_id NUMBER CONSTRAINT nn_dim_rest_cid NOT NULL ENABLE VALIDATE,
    city_name VARCHAR2(100) CONSTRAINT nn_dim_rest_cname NOT NULL ENABLE VALIDATE,
    county_id NUMBER CONSTRAINT nn_dim_rest_cntid NOT NULL ENABLE VALIDATE,
    county_name VARCHAR2(100) CONSTRAINT nn_dim_rest_cntname NOT NULL ENABLE VALIDATE,
    county_code VARCHAR2(5) CONSTRAINT nn_dim_rest_cntcode NOT NULL ENABLE VALIDATE,
    opening_date DATE CONSTRAINT nn_dim_rest_open NOT NULL ENABLE VALIDATE,
    is_active NUMBER(1) CONSTRAINT nn_dim_rest_act NOT NULL ENABLE VALIDATE,
    CONSTRAINT chk_dim_rest_act CHECK (is_active IN (0,1)) ENABLE VALIDATE
);

create table DIM_DISH (
    dish_id NUMBER CONSTRAINT pk_dim_dish PRIMARY KEY ENABLE VALIDATE,
    dish_name VARCHAR2(150) CONSTRAINT nn_dim_dish_name NOT NULL ENABLE VALIDATE,
    category_id NUMBER CONSTRAINT nn_dim_dish_cid NOT NULL ENABLE VALIDATE,
    category_name VARCHAR2(100) CONSTRAINT nn_dim_dish_cname NOT NULL ENABLE VALIDATE,
    is_active NUMBER(1) CONSTRAINT nn_dim_dish_act NOT NULL ENABLE VALIDATE,
    CONSTRAINT chk_dim_dish_act CHECK (is_active IN (0,1)) ENABLE VALIDATE
);
    
create table DIM_CUSTOMER (
    customer_id NUMBER CONSTRAINT pk_dim_customer PRIMARY KEY ENABLE VALIDATE,
    customer_name VARCHAR2(201) CONSTRAINT nn_dim_cust_name NOT NULL ENABLE VALIDATE,
    is_anonymous NUMBER(1) CONSTRAINT nn_dim_cust_anon NOT NULL ENABLE VALIDATE,
    CONSTRAINT chk_dim_cust_id CHECK (customer_id >= 0) ENABLE VALIDATE,
    CONSTRAINT chk_dim_cust_anon CHECK (is_anonymous IN (0,1)) ENABLE VALIDATE
);

create table DIM_ORDER_CHANNEL (
    order_channel_id NUMBER CONSTRAINT pk_dim_channel PRIMARY KEY ENABLE VALIDATE,
    channel_name VARCHAR2(100) CONSTRAINT nn_dim_chan_name NOT NULL ENABLE VALIDATE,
    CONSTRAINT uq_dim_chan_name UNIQUE (channel_name) ENABLE VALIDATE
);

create table DIM_PAYMENT_METHOD (
    payment_method_id NUMBER CONSTRAINT pk_dim_payment PRIMARY KEY ENABLE VALIDATE,
    method_name VARCHAR2(100) CONSTRAINT nn_dim_pay_name NOT NULL ENABLE VALIDATE,
    CONSTRAINT uq_dim_pay_name UNIQUE (method_name) ENABLE VALIDATE
);

create table FACT_SALES (
    order_item_id NUMBER CONSTRAINT pk_fact_sales PRIMARY KEY ENABLE VALIDATE,
    order_id NUMBER CONSTRAINT nn_fact_order_id NOT NULL ENABLE VALIDATE,
    date_id NUMBER(8) CONSTRAINT nn_fact_date_id NOT NULL ENABLE VALIDATE,
    restaurant_id NUMBER CONSTRAINT nn_fact_rest_id NOT NULL ENABLE VALIDATE,
    dish_id NUMBER CONSTRAINT nn_fact_dish_id NOT NULL ENABLE VALIDATE,
    customer_id NUMBER CONSTRAINT nn_fact_cust_id NOT NULL ENABLE VALIDATE,
    order_channel_id NUMBER CONSTRAINT nn_fact_chan_id NOT NULL ENABLE VALIDATE,
    payment_method_id NUMBER CONSTRAINT nn_fact_pay_id NOT NULL ENABLE VALIDATE,    
    quantity NUMBER(6,0) CONSTRAINT nn_fact_qty NOT NULL ENABLE VALIDATE,
    unit_price NUMBER(10,2) CONSTRAINT nn_fact_price NOT NULL ENABLE VALIDATE,
    sales_amount NUMBER(16,2) CONSTRAINT nn_fact_amount NOT NULL ENABLE VALIDATE,
    CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES DIM_DATE(date_id) ENABLE VALIDATE,
    CONSTRAINT fk_fact_rest FOREIGN KEY (restaurant_id) REFERENCES DIM_RESTAURANT(restaurant_id) ENABLE VALIDATE,
    CONSTRAINT fk_fact_dish FOREIGN KEY (dish_id) REFERENCES DIM_DISH(dish_id) ENABLE VALIDATE,    
    CONSTRAINT fk_fact_cust FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMER(customer_id) ENABLE VALIDATE,
    CONSTRAINT fk_fact_chan FOREIGN KEY (order_channel_id) REFERENCES DIM_ORDER_CHANNEL(order_channel_id) ENABLE VALIDATE,
    CONSTRAINT fk_fact_pay FOREIGN KEY (payment_method_id) REFERENCES DIM_PAYMENT_METHOD(payment_method_id) ENABLE VALIDATE,
    CONSTRAINT chk_fact_qty CHECK (quantity > 0) ENABLE VALIDATE,
    CONSTRAINT chk_fact_price CHECK (unit_price > 0) ENABLE VALIDATE,
    CONSTRAINT chk_fact_amount CHECK (sales_amount > 0) ENABLE VALIDATE
);


select table_name, constraint_name, constraint_type, status, validated
from user_constraints
order by table_name, constraint_type;
