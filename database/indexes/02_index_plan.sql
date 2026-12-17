--- Determinați suma totală a vânzărilor și cantitatea totală de mâncăruri vândute pentru
-- comenzile plasate cu tipul “Livrare externă” într-un anumit interval de timp, grupate după restaurante.  

-- fara 

explain plan set statement_id = 'fara' for 
select
    r.restaurant_id,
    r.restaurant_name,
    sum(f.sales_amount) as total_vanzari,
    sum(f.quantity) as cantitate_totala
from fact_sales f
join dim_restaurant r on f.restaurant_id=r.restaurant_id
where f.order_channel_id = (
    select order_channel_id
    from dim_order_channel
    where channel_name= 'External delivery'
)
and f.date_id between 20250301 and 20250303
group by r.restaurant_id, r.restaurant_name
order by total_vanzari desc;


select * from table(dbms_xplan.display(null, 'fara'));





-- cu index


explain plan set statement_id = 'cu_index' for 
select
    r.restaurant_id,
    r.restaurant_name,
    sum(f.sales_amount) as total_vanzari,
    sum(f.quantity) as cantitate_totala
from fact_sales f
join dim_restaurant r on f.restaurant_id=r.restaurant_id
where f.order_channel_id = (
    select order_channel_id
    from dim_order_channel
    where channel_name= 'External delivery'
)
and f.date_id between 20250301 and 20250303
group by r.restaurant_id, r.restaurant_name
order by total_vanzari desc;


select * from table(dbms_xplan.display(null, 'cu_index'));