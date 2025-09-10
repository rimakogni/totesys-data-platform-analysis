import pytest
import pandas as pd
from src.common.filter_dates import build_dim_date_from_series

@pytest.fixture
def mock_sample_payment_df():
    df = pd.DataFrame()
    df['payment_id'] = [1,2,3,4,5]
    df['created_at'] = ['03/11/2022',
                        '03/11/2022',
                        '03/11/2022',
                        '03/11/2022',
                        '03/11/2022']
    df['last_updated'] = ['07/11/2022  07:55:12',
                          '03/11/2022  14:20:52',
                          '03/11/2022  14:20:52',
                          '07/11/2022  07:55:12',
                          '03/11/2022  14:20:52']
    df['transaction_id'] = [1,2,3,4,5]
    df['counterparty_id'] = [17,15,18,11,17]
    df['payment_amount'] = [56925.44,552548.62,205952.22,134075.69,57067.2]
    df['currency_id'] = [2,2,3,2,2]
    df['payment_type_id'] = [3,3,1,3,3]
    df['paid'] = ['TRUE','FALSE','FALSE','TRUE','FALSE']
    df['payment_date'] = ['07/11/2022','04/11/2022','03/11/2022','07/11/2022','06/11/2022']
    df['company_ac_number'] = [52923196,67305075,81718079,36643778,66213052]
    df['counterparty_ac_number'] = [32957646,31622269,47839086,95044396,91659548]
    return df

def test_filter_dates(mock_sample_payment_df):
    df = mock_sample_payment_df
    print('created_At\n', df['created_at'])
    pd_date = build_dim_date_from_series(pd.Series(df['created_at']),False)
    print(pd_date)

    assert isinstance(pd_date, pd.DataFrame)
    assert len(pd_date) == len(df)

def test_filter_dates_for_removing_duplicates():
    date_series = [
            "2022-11-03",
            "2022-11-08",
            "2022-11-07",
            "2022-11-07",
            "2022-11-08",
            # ... (add more dates)
            "2025-09-13",
            "2025-09-10",
            "2025-09-12",
            "2025-09-12",
            "2025-09-12",
            "2025-09-12",
            "2025-09-12",
            "2025-09-12",
            "2025-09-14",
            "2025-09-09"
        ]

    # Create pandas Series
    date_series = pd.Series(pd.to_datetime(date_series))

    pd_date = build_dim_date_from_series(date_series)
    print("\n",pd_date)

    assert isinstance(pd_date, pd.DataFrame)