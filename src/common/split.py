import pandas as pd

def split_datetime(x):
    x = pd.to_datetime(x)  
    
    if isinstance(x, pd.Series):
        return x.dt.date, x.dt.time  
    else:
        return x.date(), x.time()
    


# for single value
print(split_datetime("2025-09-02 14:35:00"))


# for panda series
s = pd.Series(["2025-09-02 14:35:00", "2025-09-03 09:15:00"])
dates, times = split_datetime(s)
print(dates)
print(times)
