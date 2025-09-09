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
                        payment_date DATE,
                        FOREIGN KEY (created_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (last_updated_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (currency_id) REFERENCES dim_currency(currency_id),
                        FOREIGN KEY (payment_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (transaction_id) REFERENCES dim_transaction(transaction_id),
                        FOREIGN KEY (counterparty_id) REFERENCES dim_counterparty(counterparty_id),
                        FOREIGN KEY (currency_id) REFERENCES dim_currency(currency_id),
                        FOREIGN KEY (payment_type_id) REFERENCES dim_payment_type(payment_type_id)
                    );"""
    
    pk_name = list(table_infor['primary_key'].keys())[0]
    assert pk_name == "payment_record_id"
    assert table_infor['primary_key'][pk_name] == "payment_id"