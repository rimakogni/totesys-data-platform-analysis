from pydantic import BaseModel
from typing import Optional
from datetime import date, time

class dim_date(BaseModel): # this is new table
    date_id: date
    year: int
    month: int
    day: int
    day_of_week: int
    day_name: str
    month_name: str
    quarter: int

class dim_staff(BaseModel):
    staff_id: int
    first_name: str
    last_name: str
    department_name: str # department: deparment_name
    location: str        # department: location
    email_address: str

class dim_location(BaseModel):
    location_id: int
    address_line_1: str
    address_line_2: str
    district: str
    city: str
    postal_code: str
    country: str
    phone: str

class dim_design(BaseModel):
    design_id: int
    design_name: str
    file_location: str
    file_name: str

class dim_currency(BaseModel):
    currency_id: int
    currency_code: str
    currency_name: str # function to lookup code and giving name

class dim_transaction(BaseModel):
    transaction_id: int
    transaction_type: str
    sales_order_id: int
    purchase_order_id: int

class dim_payment_type(BaseModel):
    payment_type_id: int
    payment_type_name: str

class dim_counterparty(BaseModel):
    counterparty_id: int
    counterparty_legal_name: str
    counterparty_legal_address_line_1: str # address: address_line_1 ==> address_id = xxxx
    counterparty_legal_address_line_2: str # address: address_line_2
    counterparty_legal_district: str        # address: district
    counterparty_legal_city: str            # address: city
    counterparty_legal_postal_code: str     # address: postal_code
    counterparty_legal_country: str         # address: country
    counterparty_legal_phone_number: str    # address: phone

class fact_purchase_order(BaseModel):
    purchase_record_id: Optional[int] = None
    purchase_order_id: int
    created_date: date
    created_time: time
    last_updated_date: date
    last_updated_time: time
    staff_id: int
    counterparty_id: int
    item_code: str
    item_quantity: int
    item_unit_price: int # numeric
    currency_id: int
    agreed_delivery_date: date
    agreed_payment_date: date
    agreed_delivery_location_id: int

class fact_payment(BaseModel):
    payment_record_id: Optional[int] = None
    payment_id: int 
    created_date: date 
    created_time: time 
    last_updated_date: date 
    last_updated_time: time 
    transaction_id: int 
    counterparty_id: int 
    payment_amount: float # numeric
    currency_id: int 
    payment_type_id: int 
    paid: bool 
    payment_date: date 

class fact_sales_order(BaseModel):
    sales_record_id: Optional[int] = None
    sales_order_id: int 
    created_date: date 
    created_time: time 
    last_updated_date: date 
    last_updated_time: time 
    sales_staff_id: int             # staff_id
    counterparty_id: int 
    units_sold: int 
    unit_price: float # numeric(10, 2) 
    currency_id: int 
    design_id: int 
    agreed_payment_date: date 
    agreed_delivery_date: date 
    agreed_delivery_location_id: int 

class schema_design:
    """
        dependency_tables: dict, this contains a dict of all depend tables with their foregin keys; we need to merge and expand input dataframe columns
        col_names: dict, this contains all discrepancies on the namings
        datetime_keys: dict, this is mostly used by fact tables, where split columns: created_at, last_updated to date and time columns and update the dim_update table
        data_format: need to format the data
        func: to run specific function
    """
    datetime_keys = {'created_at': ['created_date','created_time'],'last_updated':['last_updated_date', 'last_updated_time']}
    fact_sales_order = {'col_names': {'sales_staff_id': 'staff_id'}, 'data_format': {'unit_price': '{:.2f}'.format}}
    dim_design = {}
    dim_currency = {'func': [{'func_name':'get_currency','input_parameters':['currency_code'], 'output_parmaeters': 'currency_name'}]}
    dim_staff = {'dependency_tables': {'department': 'department_id'}}
    dim_counterparty = {'col_names': {'address_id':'legal_address_id'},
                        'dependency_tables': {'address': 'address_id'}, 
                        'col_names1': 
                              {'counterparty_legal_address_line_1': 'address_line_1', 
                                'counterparty_legal_address_line_2': 'address_line_2',
                                'counterparty_legal_district': 'district',
                                'counterparty_legal_city': 'city',
                                'counterparty_legal_postal_code': 'postal_code',
                                'counterparty_legal_country': 'country',
                                'counterparty_legal_phone_number': 'phone'}}
    dim_location = {}
    fact_purchase_order = {'datetime_keys': datetime_keys}
    dim_payment_type = {}
    fact_payment = {'datetime_keys': datetime_keys, 'data_format': {'payment_amount': '{:.2f}'.format}}
    dim_transaction = {}
    # dim_date = []

class Tables: # according to ingest table name to find corresspondig tranformation tables
    design = {'dim_design': dim_design}
    currency = {'dim_currency': dim_currency}
    staff = {'dim_staff': dim_staff}
    counterparty = {'dim_counterparty': dim_counterparty}
    address = {'dim_location': dim_location}
    # department = part of staff and location
    purchase_order = {'fact_purchase_order': fact_purchase_order}
    payment_type = {'dim_payment_type': dim_payment_type}
    payment = {'fact_payment': fact_payment}
    transaction = {'dim_transaction': dim_transaction}
    sales_order = {'fact_sales_order': fact_sales_order}
    
