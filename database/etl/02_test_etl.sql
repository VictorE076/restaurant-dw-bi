-- Scop: Verificare idempotenta, reconciliere OLTP vs DW si cazuri limita

exec restaurant_dw.refresh_dw;
commit;

--OLTP(COMPLETED) vs DW(FACT_SALES)
--rezultatele trebuie sa fie identice
select
    'OLTP_COMPLETED' as sursa,
    count(distinct co.order_id) as nr_comenzi,
    count(oi.order_item_id) as nr_pozitii,
    NVL(sum(oi.quantity),0) as suma_cantitati,
    NVL(sum(round(oi.quantity * oi.unit_price,2)),0) as suma_vanzari
from RESTAURANT_OLTP.customer_order co
join RESTAURANT_OLTP.order_item oi on co.order_id = oi.order_id
where co.status = 'COMPLETED'
union all
SELECT
    'DW_FACT_SALES' as sursa,
    count(distinct order_id) as nr_comenzi,
    count(order_item_id) as nr_pozitii,
    nvl(sum(quantity), 0) as suma_cantitati,
    nvl(sum(sales_amount), 0) as suma_vanzari
from fact_sales;

--verificare excludere comenzi nefinalizate (OPEN/CANCELLED)
--trebuie sa returneze 0 randuri
select fs.order_id, co.status
from fact_sales fs
join RESTAURANT_OLTP.customer_order co ON fs.order_id = co.order_id
WHERE co.status <> 'COMPLETED';

--verificare client anonim
select * from dim_customer where customer_id=0;

select COUNT(*) as randuri_client_anonim
from fact_sales
where customer_id = 0;

--verificare pastrare pret istoric in FACT_SALES fata de pretul curent din OLTP

--pentru a putea testa aceasta verificare trebuie modificat pretul din tabela dish(id = 1)
--folosind conexiunea "RESTAURANT-OLTP"
--------------
--select * from dish;
--UPDATE restaurant_oltp.dish
--set current_price = current_price + 10 (dupa " - " pentru a reveni inapoi)
--where dish_id = 1;
--COMMIT;
--------------

SELECT
    fs.order_item_id,
    d.dish_name,
    fs.unit_price as pret_istoric_dw,
    od.current_price as pret_curent_oltp
from fact_sales fs
join dim_dish d on fs.dish_id = d.dish_id
join RESTAURANT_OLTP.dish od on fs.dish_id = od.dish_id
where fs.unit_price <> od.current_price;