--Aflați valoarea totală a vânzărilor (în RON) și numărul de comenzi finalizate lunar, 
-- pentru fiecare restaurant. Trebuie incluse și lunile în care un restaurant deja deschis nu a 
-- înregistrat încă vânzări (se va afișa valoarea 0), și să excludă perioadele dinainte de deschiderea restaurantului. 


with calendar as (
        select distinct d.month_id, d.year_number, d.month_number, d.month_name
        from dim_date d
        where d.calendar_date between to_date(:p_start_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
),
restaurante_luni as (
        select r.restaurant_id, r.restaurant_name, r.city_name, c.month_id, c.year_number, c.month_number, c.month_name
        from dim_restaurant r
        cross join calendar c
        where c.month_id >= to_number(to_char(r.opening_date, 'YYYYMM')) and (:p_restaurant_id is null or r.restaurant_id = :p_restaurant_id)
)

select rl.restaurant_id, rl.restaurant_name, rl.city_name, rl.month_id, rl.year_number, rl.month_number, rl.month_name,
        to_char(rl.year_number) || '-' || LPAD(to_char(rl.month_number), 2, '0') as luna,
        nvl(sum(f.sales_amount), 0) as total_vanzari,
        count(distinct f.order_id) as nr_comenzi
from restaurante_luni rl
left join dim_date d on d.month_id = rl.month_id and d.calendar_date between to_date(:p_start_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
left join fact_sales f on f.restaurant_id = rl.restaurant_id and f.date_id = d.date_id
group by rl.restaurant_id, rl.restaurant_name, rl.city_name, rl.month_id, rl.year_number, rl.month_number, rl.month_name
order by rl.restaurant_name, rl.month_id