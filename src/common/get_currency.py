import json
import os
import pandas as pd


BASE_DIR = os.path.dirname(__file__)
JSON_PATH = os.path.join(BASE_DIR, "../common/json/currency_names.json")

with open(JSON_PATH, "r", encoding="utf-8") as file:
    CURRENCY_MAP = json.load(file)

# with open("currency_names.json", "r", encoding="utf-8") as file:
#     CURRENCY_MAP = json.load(file)

def get_currency_name(currency_code):
    #print(f"*****currency_code: {currency_code}, type: {type(currency_code)}")
    if isinstance(currency_code, pd.Series):
        # Apply the lookup to each element of the Series
        return currency_code.apply(lambda x: CURRENCY_MAP.get(str(x).upper()) if pd.notna(x) else None)
    
    elif isinstance(currency_code, str):
        # Single string input
        if not currency_code:
            return None
        return CURRENCY_MAP.get(currency_code.upper())
    else:
        raise TypeError(f"Unsupported input type: {type(currency_code)}")


# def build_dim_currency(currency_df: pd.DataFrame) -> pd.DataFrame:
#     df = currency_df.copy()
#     df["currency_name"] = df["currency_code"].apply(lookup_currency_name)
#     keep = ["currency_id", "currency_code", "currency_name"]
#     return df[keep]