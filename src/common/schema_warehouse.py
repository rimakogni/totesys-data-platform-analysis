

def create_table(table_name :str = None):
    TABLE_SCHEMAS = {
                    "dim_date": """CREATE TABLE IF NOT EXISTS dim_date (
                        date_id DATE PRIMARY KEY,
                        year INT,
                        month INT,
                        day INT,
                        day_of_week INT,
                        day_name TEXT,
                        month_name TEXT,
                        quarter INT
                    );""",
                    "dim_staff": """CREATE TABLE IF NOT EXISTS dim_staff (
                        staff_id INT PRIMARY KEY,
                        first_name TEXT,
                        last_name TEXT,
                        department_name TEXT,
                        location TEXT,
                        email_address TEXT
                    );""",
                    "dim_location": """CREATE TABLE IF NOT EXISTS dim_location (
                        location_id INT PRIMARY KEY,
                        address_line_1 TEXT,
                        address_line_2 TEXT,
                        district TEXT,
                        city TEXT,
                        postal_code TEXT,
                        country TEXT,
                        phone TEXT
                    );""",
                    "dim_design": """CREATE TABLE IF NOT EXISTS dim_design (
                        design_id INT PRIMARY KEY,
                        design_name TEXT,
                        file_location TEXT,
                        file_name TEXT
                    );""",
                    "dim_currency": """CREATE TABLE IF NOT EXISTS dim_currency (
                        currency_id INT PRIMARY KEY,
                        currency_code TEXT,
                        currency_name TEXT
                    );""",
                    "dim_transaction": """CREATE TABLE IF NOT EXISTS dim_transaction (
                        transaction_id INT PRIMARY KEY,
                        transaction_type TEXT,
                        sales_order_id INT,
                        purchase_order_id INT
                    );""",
                    "dim_payment_type": """CREATE TABLE IF NOT EXISTS dim_payment_type (
                        payment_type_id INT PRIMARY KEY,
                        payment_type_name TEXT
                    );""",
                    "dim_counterparty": """CREATE TABLE IF NOT EXISTS dim_counterparty (
                        counterparty_id INT PRIMARY KEY,
                        counterparty_legal_name TEXT,
                        counterparty_legal_address_line_1 TEXT,
                        counterparty_legal_address_line_2 TEXT,
                        counterparty_legal_district TEXT,
                        counterparty_legal_city TEXT,
                        counterparty_legal_postal_code TEXT,
                        counterparty_legal_country TEXT,
                        counterparty_legal_phone_number TEXT
                    );""",
                    "fact_purchase_order": """CREATE TABLE IF NOT EXISTS fact_purchase_order (
                        purchase_record_id SERIAL PRIMARY KEY,
                        purchase_order_id INT,
                        created_date DATE,
                        created_time TIME,
                        last_updated_date DATE,
                        last_updated_time TIME,
                        staff_id INT,
                        counterparty_id INT,
                        item_code TEXT,
                        item_quantity INT,
                        item_unit_price NUMERIC(10,2),
                        currency_id INT,
                        agreed_delivery_date DATE,
                        agreed_payment_date DATE,
                        agreed_delivery_location_id INT,
                        FOREIGN KEY (created_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (last_updated_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (currency_id) REFERENCES dim_currency(currency_id),
                        FOREIGN KEY (agreed_delivery_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (agreed_payment_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (staff_id) REFERENCES dim_staff(staff_id),
                        FOREIGN KEY (counterparty_id) REFERENCES dim_counterparty(counterparty_id),
                        FOREIGN KEY (agreed_delivery_location_id) REFERENCES dim_location(location_id)
                    );""",
                    "fact_payment": """CREATE TABLE IF NOT EXISTS fact_payment (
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
                    );""",
                    "fact_sales_order": """CREATE TABLE IF NOT EXISTS fact_sales_order (
                        sales_record_id SERIAL PRIMARY KEY,
                        sales_order_id INT,
                        created_date DATE,
                        created_time TIME,
                        last_updated_date DATE,
                        last_updated_time TIME,
                        sales_staff_id INT,
                        counterparty_id INT,
                        units_sold INT,
                        unit_price NUMERIC(10,2),
                        currency_id INT,
                        design_id INT,
                        agreed_payment_date DATE,
                        agreed_delivery_date DATE,
                        agreed_delivery_location_id INT,
                        FOREIGN KEY (created_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (last_updated_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (currency_id) REFERENCES dim_currency(currency_id),
                        FOREIGN KEY (agreed_delivery_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (agreed_payment_date) REFERENCES dim_date(date_id),
                        FOREIGN KEY (sales_staff_id) REFERENCES dim_staff(staff_id),
                        FOREIGN KEY (counterparty_id) REFERENCES dim_counterparty(counterparty_id),
                        FOREIGN KEY (currency_id) REFERENCES dim_currency(currency_id),
                        FOREIGN KEY (design_id) REFERENCES dim_design(design_id)
                    );"""
                }
    primary_keys = {
            # Table name: {primary key: given?}
            "dim_date": {"date_id": True},
            "dim_staff": {"staff_id": True},
            "dim_location": {"location_id": True},
            "dim_design": {"design_id": True},
            "dim_currency": {"currency_id": True},
            "dim_transaction": {"transaction_id": True},
            "dim_payment_type": {"datpayment_type_ide_id": True},
            "dim_counterparty": {"counterparty_id": True},
            "fact_purchase_order": {"purchase_record_id": "purchase_order_id"},
            "fact_payment": {"payment_record_id": "payment_id"},
            "fact_sales_order": {"sales_record_id": "sales_order_id"}
        }
    if table_name in primary_keys:
        return {
            "ddl": TABLE_SCHEMAS[table_name],
            "primary_key": primary_keys[table_name]
        }
    else:
        return {
            "ddl": TABLE_SCHEMAS,
            "primary_key": primary_keys
        }
