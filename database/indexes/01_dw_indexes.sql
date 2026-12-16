begin
    execute immediate 'drop index idx_fact_channel';
exception
    when others then
        if sqlcode != -1418 then
            raise;
        end if;

end;
/

begin
    execute immediate 'drop index idx_fact_date';
exception
    when others then
        if sqlcode != -1418 then
            raise;
        end if;

end;
/

create bitmap index idx_fact_channel on fact_sales(order_channel_id);
create index idx_fact_date on fact_sales(date_id);

begin 
    dbms_stats.gather_table_stats(
        ownname => 'RESTAURANT_DW',
        tabname => 'FACT_SALES',
        cascade => TRUE
    );
end;
/

select index_name, index_type, table_name, status, distinct_keys, num_rows, last_analyzed
from user_indexes
where table_name = 'FACT_SALES';