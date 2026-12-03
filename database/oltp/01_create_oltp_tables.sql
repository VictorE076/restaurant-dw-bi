----- 1. Tabele independente
CREATE TABLE COUNTY (
    county_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(100) NOT NULL,
    code VARCHAR2(5) NOT NULL,

    CONSTRAINT pk_county PRIMARY KEY (county_id),
    CONSTRAINT uq_county_name UNIQUE (name),
    CONSTRAINT uq_county_code UNIQUE (code)
);

CREATE TABLE JOB_POSITION (
    job_position_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(100) NOT NULL,

    CONSTRAINT pk_job_position PRIMARY KEY (job_position_id),
    CONSTRAINT uq_job_position_name UNIQUE (name)
);


CREATE TABLE CUSTOMER (
    customer_id NUMBER GENERATED ALWAYS AS IDENTITY,
    first_name VARCHAR2(100) NOT NULL,
    last_name VARCHAR2(100) NOT NULL,
    email VARCHAR2(150),
    registration_date DATE DEFAULT SYSDATE NOT NULL,
    
    CONSTRAINT pk_customer PRIMARY KEY (customer_id),
    CONSTRAINT uq_customer_email UNIQUE (email)
);

CREATE TABLE DISH_CATEGORY (
    category_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(100) NOT NULL,
    description VARCHAR2(250),
    
    CONSTRAINT pk_dish_category PRIMARY KEY (category_id),
    CONSTRAINT uq_dish_category_name UNIQUE (name)
);

CREATE TABLE PAYMENT_METHOD (
    payment_method_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2 (100) NOT NULL,

    CONSTRAINT pk_payment_method PRIMARY KEY (payment_method_id),
    CONSTRAINT uq_payment_method_name UNIQUE (name)
);

CREATE TABLE ORDER_CHANNEL (
    order_channel_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2 (100) NOT NULL,

    CONSTRAINT pk_order_channel PRIMARY KEY (order_channel_id),
    CONSTRAINT uq_order_channel_name UNIQUE (name)
);


select table_name from user_tables order by table_name;

----- 2. Tabele dependente
CREATE TABLE CITY (
    city_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(100) NOT NULL,
    county_id NUMBER NOT NULL,
    
    CONSTRAINT pk_city PRIMARY KEY (city_id),
    CONSTRAINT uq_city_county_id_name UNIQUE (county_id, name),
    CONSTRAINT fk_city_county FOREIGN KEY (county_id) REFERENCES COUNTY(county_id)
);

CREATE TABLE DISH (
    dish_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(150) NOT NULL,
    description VARCHAR2(500),
    current_price NUMBER(10,2) NOT NULL,
    is_active NUMBER(1) DEFAULT 1 NOT NULL,
    category_id NUMBER NOT NULL,

    CONSTRAINT pk_dish PRIMARY KEY (dish_id),
    CONSTRAINT chk_dish_current_price CHECK (current_price > 0),
    CONSTRAINT chk_dish_is_active CHECK (is_active = 0 OR is_active = 1),
    CONSTRAINT fk_dish_dish_category FOREIGN KEY (category_id) REFERENCES DISH_CATEGORY(category_id)
);

CREATE TABLE RESTAURANT (
    restaurant_id NUMBER GENERATED ALWAYS AS IDENTITY,
    name VARCHAR2(150) NOT NULL,
    address VARCHAR2(250) NOT NULL,
    opening_date DATE NOT NULL,
    is_active NUMBER(1) DEFAULT 1 NOT NULL,
    city_id NUMBER NOT NULL,

    CONSTRAINT pk_restaurant PRIMARY KEY (restaurant_id),
    CONSTRAINT chk_restaurant_is_active CHECK (is_active = 0 OR is_active = 1),
    CONSTRAINT fk_restaurant_city FOREIGN KEY (city_id) REFERENCES CITY(city_id)
);

CREATE TABLE EMPLOYEE  (
    employee_id NUMBER GENERATED ALWAYS AS IDENTITY,
    first_name VARCHAR2(100) NOT NULL,
    last_name VARCHAR2(100) NOT NULL,
    hire_date DATE NOT NULL,
    is_active NUMBER(1) DEFAULT 1 NOT NULL,
    restaurant_id NUMBER NOT NULL,
    job_position_id NUMBER NOT NULL,

    CONSTRAINT pk_employee PRIMARY KEY (employee_id),
    CONSTRAINT chk_employee_is_active CHECK (is_active = 0 OR is_active = 1),
    CONSTRAINT fk_employee_restaurant FOREIGN KEY (restaurant_id) REFERENCES RESTAURANT(restaurant_id),
    CONSTRAINT fk_employee_job_position FOREIGN KEY (job_position_id) REFERENCES JOB_POSITION(job_position_id)
);

SELECT COUNT(*) FROM user_tables;


----- 3. Tabele tranzactionale 
CREATE TABLE CUSTOMER_ORDER (
    order_id NUMBER GENERATED ALWAYS AS IDENTITY,
    order_date DATE DEFAULT SYSDATE NOT NULL,
    status VARCHAR2(20) DEFAULT 'OPEN' NOT NULL,
    restaurant_id NUMBER NOT NULL,
    order_channel_id NUMBER NOT NULL,
    customer_id NUMBER,
    employee_id NUMBER,
    payment_method_id NUMBER,
    
    CONSTRAINT pk_customer_order PRIMARY KEY (order_id),
    CONSTRAINT chk_customer_order_status CHECK (status IN ('OPEN', 'COMPLETED', 'CANCELLED')),
    CONSTRAINT chk_customer_order_payment_method_id CHECK (payment_method_id IS NOT NULL OR status <> 'COMPLETED'),
    CONSTRAINT fk_customer_order_restaurant FOREIGN KEY (restaurant_id) REFERENCES RESTAURANT(restaurant_id),
    CONSTRAINT fk_customer_order_order_channel FOREIGN KEY (order_channel_id) REFERENCES ORDER_CHANNEL(order_channel_id),
    CONSTRAINT fk_customer_order_customer FOREIGN KEY (customer_id) REFERENCES CUSTOMER(customer_id),
    CONSTRAINT fk_customer_order_employee FOREIGN KEY (employee_id) REFERENCES EMPLOYEE(employee_id),
    CONSTRAINT fk_customer_order_payment_method FOREIGN KEY (payment_method_id) REFERENCES PAYMENT_METHOD(payment_method_id)
);


-- Tabela asociativa (M:N intre CUSTOMER_ORDER si DISH)
CREATE TABLE ORDER_ITEM (
    order_item_id NUMBER GENERATED ALWAYS AS IDENTITY,
    quantity NUMBER(6, 0) NOT NULL,
    unit_price NUMBER (10, 2) NOT NULL,
    order_id NUMBER NOT NULL,
    dish_id NUMBER NOT NULL,

    CONSTRAINT pk_order_item PRIMARY KEY (order_item_id),
    CONSTRAINT uq_order_item_order_id_dish_id UNIQUE (order_id, dish_id),
    CONSTRAINT chk_order_item_quantity CHECK (quantity > 0),
    CONSTRAINT chk_order_item_unit_price CHECK (unit_price > 0),
    CONSTRAINT fk_order_item_customer_order FOREIGN KEY (order_id) REFERENCES CUSTOMER_ORDER(order_id),
    CONSTRAINT fk_order_item_dish FOREIGN KEY (dish_id) REFERENCES DISH(dish_id)
);

SELECT table_name FROM user_tables order by table_name;

--ALTER TABLE CUSTOMER_ORDER
--DROP CONSTRAINT chk_customer_order_status;
--
--ALTER TABLE CUSTOMER_ORDER
--ADD CONSTRAINT chk_customer_order_status
--CHECK (status IN ('OPEN', 'COMPLETED', 'CANCELLED'));

SELECT table_name FROM user_tables ORDER BY table_name;
SELECT COUNT(*) FROM user_tables;
SELECT table_name, constraint_name, constraint_type, status, validated
FROM user_constraints
ORDER BY table_name, constraint_type;

SELECT constraint_type, COUNT(*) AS total
FROM user_constraints
GROUP BY constraint_type
ORDER BY constraint_type;

SELECT table_name, column_name, generation_type
FROM user_tab_identity_cols
ORDER BY table_name;

select user from dual;
select count(*) from user_tables;
SELECT count(*) FROM COUNTY;
SELECT COUNT(*) FROM CUSTOMER_ORDER;
SELECT COUNT(*) FROM ORDER_ITEM;

