-- Determinați, pentru fiecare restaurant, ziua cu cele mai multe încasări 
-- dintr-o perioadă dată, afișând data exactă, suma vânzărilor și numărul de comenzi finalizate. 


with zilnic as (
        select r.restaurant_id, r.restaurant_name, r.city_name, d.date_id, d.calendar_date, sum(f.sales_amount) as incasari, count(distinct f.order_id) as nr_comenzi,
                dense_rank() over (
                    partition by r.restaurant_id
                    order by sum(f.sales_amount) desc
                ) as rang_zi
        from fact_sales f
        join dim_restaurant r on f.restaurant_id = r.restaurant_id
        join dim_date d on f.date_id = d.date_id
        where d.calendar_date between to_date(:p_strat_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
        and (:p_city_id is null or r.city_id = :p_city_id)
        and (:p_restaurant_id is null or r.restaurant_id = :p_restaurant_id)
        group by r.restaurant_id, r.restaurant_name, r.city_name, d.date_id, d.calendar_date
)

select restaurant_id, restaurant_name, city_name, date_id, to_char(calendar_date, 'yyyy-mm-dd') as data_record, incasari, nr_comenzi
from zilnic
where rang_zi = 1
order by incasari desc, restaurant_name, data_record;