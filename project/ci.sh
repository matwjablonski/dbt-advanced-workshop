dbt parse --profiles-dir . --target ci
dbt ls --select '+fct_orders' --profiles-dir . --target ci
dbt seed --select order_status_labels --profiles-dir . --target ci
dbt build --select '+fct_orders' --profiles-dir . --target ci
dbt build --select 'fct_orders+' --profiles-dir . --target ci