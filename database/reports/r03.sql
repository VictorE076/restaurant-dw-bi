--  Determinați 3 cele mai bine vândute preparate pentru fiecare categorie, intr-o anumită perioadă și pentru un anumit oraș selectat. 
--  Dacă sunt mai multe preparate din aceeași categorie care au aceeași valoare de vânzări, vor primi aceeași poziție în clasament. 


with preparate as (
                select d.category_id, d.category_name, d.dish_id, d.dish_name, sum(f.sales_amount) as total_vanzari, sum(f.quantity) as cant_vanduta,
                        dense_rank() over (
                                partition by d.category_id
                                order by sum(f.sales_amount) desc
                        ) as rang
                from fact_sales f
                join dim_dish d on f.dish_id = d.dish_id
                join dim_date dt on f.date_id = dt.date_id
                join dim_restaurant r on f.restaurant_id = r.restaurant_id
                where dt.calendar_date between to_date(:p_start_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
                and (:p_city_id is null or r.city_id = :p_city_id) and (:p_category_id is null or d.category_id = :p_category_id)
                group by d.category_id, d.category_name, d.dish_id, d.dish_name
)

select category_id, category_name, rang, dish_id, dish_name, total_vanzari, cant_vanduta
from preparate
where rang <=3
order by category_name, rang, dish_name, total_vanzari desc