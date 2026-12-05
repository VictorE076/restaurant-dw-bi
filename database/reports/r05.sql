-- Determinați distribuția multidimensională a tuturor vânzărilor, numărului de comenzi 
-- finalizate și a preparatelor vândute, simultan pentru combinațiile dintre oraș, mod de comanda 
-- și metodă de plată. Se vor include subtotalurile pe perechi de dimensiuni, totalul general si 
-- subtotalul individual pe fiecare dimensiune intr-o anumita perioadă de timp.  

 


select sum(f.sales_amount) as total_vanzari, count(distinct f.order_id) as nr_comenzi, sum(f.quantity) as total_preparate,
    case 
        when grouping(r.city_name) = 1 then 'Toate orasele'
        else r.city_name
    end as oras,
    case 
        when grouping(o.channel_name) = 1 then 'Toate canalele'
        else o.channel_name
    end as metoda_comanda,
    case 
        when grouping(p.method_name) = 1 then 'Toate metodele de plata'
        else p.method_name
    end as metoda_plata,
    grouping(r.city_name) as grp_oras,
    grouping(o.channel_name) as grp_canal,
    grouping(p.method_name) as grp_plata,
    
    case 
        when grouping(r.city_name) = 1 and grouping(o.channel_name) = 1 and grouping(p.method_name) = 1 then 'Total'
        when grouping(r.city_name) + grouping(o.channel_name) + grouping(p.method_name) = 2 then 'Subtotal 1 dimensiune'
        when grouping(r.city_name) + grouping(o.channel_name) + grouping(p.method_name) = 1 then 'Subtotal 2 dimensiuni'
        else '3 Dimensiuni'
    end as agregare
from fact_sales f
join dim_restaurant r on f.restaurant_id = r.restaurant_id
join dim_order_channel o on f.order_channel_id = o.order_channel_id
join dim_payment_method p on f.payment_method_id = p.payment_method_id
join dim_date d on f.date_id = d.date_id
where d.calendar_date between to_date(:p_start_date, 'yyyy-mm-dd') and to_date(:p_end_date, 'yyyy-mm-dd')
group by cube (
    r.city_name,
    o.channel_name,
    p.method_name
)
order by
    grouping(r.city_name),
    grouping(o.channel_name),
    grouping(p.method_name),
    total_vanzari desc
    