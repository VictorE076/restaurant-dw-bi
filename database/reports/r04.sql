-- Determinați variația procentuală și evoluția lunara a vânzărilor pentru fiecare restaurant 
-- față de luna anterioară, pentru un interval selectat. Dacă este prima luna de deschidere a 
-- restaurantului sau dacă in luna anterioară vânzările au fost 0, variația procentuală va fi marcată cu NULL. 


with calendar as (
        select distinct d.month_id, d.year_number, d.month_number, d.month_name
        from dim_date d
        where d.calendar_date between add_months(trunc(to_date(:p_start_date, 'yyyy-mm-dd'), 'mm'), -1) and to_date(:p_end_date, 'yyyy-mm-dd')
        
),
luni as (select r.restaurant_id, r.restaurant_name, r.city_name, c.month_id, c.year_number, c.month_number, c.month_name
        from dim_restaurant r
        cross join calendar c
        where c.month_id >= to_number(to_char(r.opening_date, 'yyyymm')) and (:p_restaurant_id is null or r.restaurant_id = :p_restaurant_id)
),
vanzari_luna as (
        select l.restaurant_id, l.restaurant_name, l.city_name, l.month_id, l.year_number, l.month_number, l.month_name, nvl(sum(f.sales_amount), 0) as total_vanzari
        from luni l
        left join dim_date d on d.month_id = l.month_id and d.calendar_date between add_months(trunc(to_date(:p_start_date, 'yyyy-mm-dd'), 'mm'), -1) and to_date(:p_end_date, 'yyyy-mm-dd')
        left join fact_sales f on f.restaurant_id = l.restaurant_id and f.date_id = d.date_id
        group by l.restaurant_id, l.restaurant_name, l.city_name, l.month_id, l.year_number, l.month_number, l.month_name
        
),
variatie as (
        select restaurant_id, restaurant_name, city_name, month_id, year_number, month_number, month_name,
                to_char(year_number) || '-' || LPAD(to_char(month_number), 2, '0') as luna, total_vanzari,
                LAG(total_vanzari, 1) OVER (
                    partition by restaurant_id
                    order by month_id
                ) as vanzari_luna_precedenta
        from vanzari_luna
)

select restaurant_id, restaurant_name, city_name, month_id, luna, total_vanzari, vanzari_luna_precedenta,
        case 
            when vanzari_luna_precedenta is null or vanzari_luna_precedenta = 0 then null
            else round(((total_vanzari - vanzari_luna_precedenta) / vanzari_luna_precedenta)*100, 2)
        end as variatie_procentuala
from variatie
where month_id >= to_number(to_char(to_date(:p_start_date,'yyyy-mm-dd'), 'yyyymm'))
order by restaurant_name, month_id

 

