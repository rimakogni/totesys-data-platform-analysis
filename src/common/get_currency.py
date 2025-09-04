import json
import os


BASE_DIR = os.path.dirname(__file__)
JSON_PATH = os.path.join(BASE_DIR, "../json/currency_names.json")

with open(JSON_PATH, "r", encoding="utf-8") as file:
    CURRENCY_MAP = json.load(file)

with open("currency_names.json", "r", encoding="utf-8") as file:
    CURRENCY_MAP = json.load(file)

def get_currency_name(currency_code: str) -> str | None:
    if not currency_code:
        return None
    return CURRENCY_MAP.get(currency_code.upper()) # returns currency name or None


# def build_dim_currency(currency_df: pd.DataFrame) -> pd.DataFrame:
#     df = currency_df.copy()
#     df["currency_name"] = df["currency_code"].apply(lookup_currency_name)
#     keep = ["currency_id", "currency_code", "currency_name"]
#     return df[keep]