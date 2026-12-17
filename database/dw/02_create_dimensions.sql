--Scop: Definire 3 obiecte DIMENSION si ierarhii

create DIMENSION DIM_TIME_OBJ
        LEVEL day_lvl is (dim_date.date_id)
        LEVEL month_lvl is (dim_date.month_id)
        LEVEL quarter_lvl is (dim_date.quarter_id)
        LEVEL year_lvl is (dim_date.year_number)
        HIERARCHY cal_rollup(
            day_lvl CHILD of month_lvl CHILD of quarter_lvl CHILD of year_lvl
        )
        ATTRIBUTE day_lvl DETERMINES (
            dim_date.calendar_date,
            dim_date.day_number
        )
        ATTRIBUTE month_lvl DETERMINES (
            dim_date.month_number,
            dim_date.month_name
        )
        ATTRIBUTE quarter_lvl DETERMINES (
            dim_date.quarter_number
        );


create DIMENSION DIM_GEO_OBJ
        LEVEL restaurant_lvl is (dim_restaurant.restaurant_id)
        LEVEL city_lvl is (dim_restaurant.city_id)
        LEVEL county_lvl is (dim_restaurant.county_id)
        HIERARCHY geo_rollup (
            restaurant_lvl CHILD of city_lvl CHILD of county_lvl
        )
        ATTRIBUTE restaurant_lvl DETERMINES (
            dim_restaurant.restaurant_name,
            dim_restaurant.address,
            dim_restaurant.opening_date,
            dim_restaurant.is_active
        )
        ATTRIBUTE city_lvl DETERMINES (
            dim_restaurant.city_name
        )
        ATTRIBUTE county_lvl DETERMINES (
            dim_restaurant.county_name,
            dim_restaurant.county_code
        );

        
create DIMENSION DIM_DISH_OBJ
        LEVEL dish_lvl is (dim_dish.dish_id)
        LEVEL category_lvl is (dim_dish.category_id)
        HIERARCHY dish_rollup (
            dish_lvl CHILD of category_lvl
        )
        ATTRIBUTE dish_lvl DETERMINES (
            dim_dish.dish_name,
            dim_dish.is_active
        )
        ATTRIBUTE category_lvl DETERMINES (
            dim_dish.category_name
        );