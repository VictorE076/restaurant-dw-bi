-- Determinați procentul vânzărilor pentru fiecare modalitate de comandă 
-- (in restaurant, la pachet) realizate intr-o anumită perioadă și pentru restaurantele selectate. 



select oc.order_channel_id, oc.channel_name, nvl(sum(f.sales_amount), 0) as total_vanzari, count(distinct f.order_id) as nr_comenzi,
        case
            when nvl(sum(sum(f.sales_amount)) over (), 0) = 0 then null
            else round(ratio_to_report(nvl(sum(f.sales_amount), 0)) over() *100, 2)
        end as procent
from dim_order_channel oc
left join fact_sales f on f.order_channel_id = oc.order_channel_id and (:p_restaurant_id  is null or f.restaurant_id = :p_restaurant_id)
        and f.date_id in (
                        select d.date_id
                        from dim_date d
                        where d.calendar_date between to_date(:p_start_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
        )

group by oc.order_channel_id, oc.channel_name
order by total_vanzari desc,oc.channel_name