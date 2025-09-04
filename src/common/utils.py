import pandas as pd

def to_boolean(series):
    if pd.api.types.is_bool_dtype(series):
        # Already boolean, return the original seires
        return series.astype('boolean')
    elif pd.api.types.is_integer_dtype(series):
        # if Integers: 0/1
        return series.astype(bool).astype('boolean')
    elif pd.api.types.is_object_dtype(series):
        # Strings: 'TRUE'/'FALSE', 'true'/'false', '1'/'0'
        series_lower = series.str.lower()
        return series_lower.map({'true': True, 'false': False, '1': True, '0': False}).astype('boolean')
    else:
        # fallback: attempt conversion
        return series.astype('boolean')