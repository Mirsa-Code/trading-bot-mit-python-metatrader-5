
import MetaTrader5 as mt5
import pandas as pd

# get the list of positions on symbols whose names contain "*EURUSD*"
positions=mt5.positions_get(group="*EURUSD*")
if positions==None:
    print("No positions with group=\"*EURUSD*\", error code={}".format(mt5.last_error()))
elif len(positions)>0:
    print("positions_get(group=\"*EURUSD*\")={}".format(len(positions)))
    # display these positions as a table using pandas.DataFrame
    df=pd.DataFrame(list(positions),columns=positions[0]._asdict().keys())
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.drop(['time_update', 'time_msc', 'time_update_msc', 'external_id'], axis=1, inplace=True)
    print(df)
 
# shut down connection to the MetaTrader 5 terminal
