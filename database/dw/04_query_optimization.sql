-- Optimizarea cererii complexe

ALTER SESSION SET QUERY_REWRITE_ENABLED = TRUE;
ALTER SESSION SET QUERY_REWRITE_INTEGRITY = TRUSTED;
ALTER SESSION SET OPTIMIZER_MODE = ALL_ROWS;

BEGIN
    dbms_stats.gather_schema_stats( ownname => 'RESTAURANT_DW');
END;
/

-- Planul initial (inainte de optimizare)

EXPLAIN PLAN SET STATEMENT_ID = 'Q_COMPLEX_BEFORE' for
SELECT
    d.year_number,
    r.county_name,
    p.category_name,
    COUNT(*) as total_items,
    SUM(f.quantity) as total_quantity,
    SUM(f.sales_amount) as total_sales
from fact_sales f, dim_date d, dim_restaurant r, dim_dish p
where f.date_id = d.date_id
AND f.restaurant_id = r.restaurant_id
AND f.dish_id = p.dish_id
AND d.year_number in (2025, 2026)
group by
    d.year_number, 
    r.county_name,
    p.category_name
having SUM(f.sales_amount) > 10000
order by 
    d.year_number,
    total_sales DESC;
    
select * from table(DBMS_XPLAN.DISPLAY('PLAN_TABLE', 'Q_COMPLEX_BEFORE', 'BASIC +COST +BYTES +PREDICATE'));

delete from plan_table where statement_id = 'Q_COMPLEX_BEFORE';


-- Creare vizualizare materializata cu query rewrite

create MATERIALIZED VIEW mv_sales_month_county_cat
BUILD IMMEDIATE
REFRESH COMPLETE ON DEMAND
ENABLE QUERY REWRITE
AS
SELECT 
    d.month_id,
    d.year_number,
    r.county_name,
    p.category_name,
    COUNT(*) as total_items,
    SUM(f.quantity) as total_quantity,
    SUM(f.sales_amount) as total_sales
from fact_sales f, dim_date d, dim_restaurant r, dim_dish p
where f.date_id = d.date_id
AND f.restaurant_id = r.restaurant_id
AND f.dish_id = p.dish_id
group by
    d.month_id,
    d.year_number,
    r.county_name,
    p.category_name;
    
ANALYZE TABLE mv_sales_month_county_cat COMPUTE STATISTICS;

drop MATERIALIZED view mv_sales_month_county_cat;

-- Planul optimizat (dupa crearea vizualizarii materializate)

ANALYZE TABLE mv_sales_month_county_cat COMPUTE STATISTICS;

ALTER SESSION SET QUERY_REWRITE_ENABLED = TRUE;
ALTER SESSION SET QUERY_REWRITE_INTEGRITY = TRUSTED;

EXPLAIN PLAN SET STATEMENT_ID = 'Q_COMPLEX_AFTER' for
SELECT
    d.year_number,
    r.county_name,
    p.category_name,
    COUNT(*) as total_items,
    SUM(f.quantity) as total_quantity,
    SUM(f.sales_amount) as total_sales
from fact_sales f, dim_date d, dim_restaurant r, dim_dish p
where f.date_id = d.date_id
AND f.restaurant_id = r.restaurant_id
AND f.dish_id = p.dish_id
AND d.year_number in (2025, 2026)
group by
    d.year_number, 
    r.county_name,
    p.category_name
having SUM(f.sales_amount) > 10000
order by 
    d.year_number,
    total_sales DESC;
    
select * from table(DBMS_XPLAN.DISPLAY('PLAN_TABLE', 'Q_COMPLEX_AFTER', 'BASIC +COST +BYTES +PREDICATE'));

delete from plan_table where statement_id = 'Q_COMPLEX_AFTER';
