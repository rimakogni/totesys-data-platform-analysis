from src.common.schema_warehouse import *

def test_return_table_infor():
    table_name = 'fact_payment'
    table_infor = create_table(table_name)
    print(table_infor)
    assert table_infor['ddl'] == """CREATE TABLE IF NOT EXISTS fact_payment (
                        payment_record_id SERIAL PRIMARY KEY,
                        payment_id INT,
                        created_date DATE,
                        created_time TIME,
                        last_updated_date DATE,
                        last_updated_time TIME,
                        transaction_id INT,
                        counterparty_id INT,
                        payment_amount NUMERIC(10,2),
                        currency_id INT,
                        payment_type_id INT,
                        paid BOOLEAN,
                        payment_date DATE
                    );"""
    
    pk_name = list(table_infor['primary_key'].keys())[0]
    assert pk_name == "payment_record_id"
    assert table_infor['primary_key'][pk_name] == "payment_id"