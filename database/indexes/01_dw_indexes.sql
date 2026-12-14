drop index idx_fact_channel;
drop index idx_fact_date;


create bitmap index idx_fact_channel on fact_sales(order_channel_id);
create index idx_fact_date on fact_sales(date_id);

select index_name, index_type, table_name, status
from user_indexes
where table_name = 'FACT_SALES';


begin
    dbms_stats.gather_table_stats(
    ownname => 'RESTAURANT_DW',
    tabname => 'FACT_SALES',
    cascade => TRUE);
end;

/