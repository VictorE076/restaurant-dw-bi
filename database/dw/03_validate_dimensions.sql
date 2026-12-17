--Scop: Validare efectiva a ierarhiilor si atributelor

create table DIMENSION_EXCEPTIONS (
    statement_id VARCHAR2(30),
    owner VARCHAR2(30),
    table_name VARCHAR2(30),
    dimension_name VARCHAR2(30),
    relationship VARCHAR2(11),
    bad_rowid ROWID
);

delete from DIMENSION_EXCEPTIONS;
COMMIT;

BEGIN
    DBMS_DIMENSION.VALIDATE_DIMENSION(
        dimension => 'RESTAURANT_DW.DIM_TIME_OBJ',
        incremental => FALSE,
        check_nulls => TRUE,
        statement_id => 'VAL_DIM_TIME'
    );
    
    DBMS_DIMENSION.VALIDATE_DIMENSION(
        dimension => 'RESTAURANT_DW.DIM_GEO_OBJ',
        incremental => FALSE,
        check_nulls => TRUE,
        statement_id => 'VAL_DIM_GEO'
    );
    
    DBMS_DIMENSION.VALIDATE_DIMENSION(
        dimension => 'RESTAURANT_DW.DIM_DISH_OBJ',
        incremental => FALSE,
        check_nulls => TRUE,
        statement_id => 'VAL_DIM_DISH'
    );
END;
/


SELECT * from DIMENSION_EXCEPTIONS;

select dimension_name, invalid, compile_state
from user_dimensions
order by dimension_name;