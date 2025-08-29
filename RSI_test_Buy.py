import time
import MetaTrader5 as mt5
import numpy as np
class TradingBot:
    def __init__(self, login, server, password):
        self.login = login
        self.server = server
        self.password = password
        self.sl = 0.0
        self.tp = 0.0
        self.spread = None
        self.ea_magic_number = 10
        self.ea_magic_number_sell = 100
        self.last_trade_price = None  # سعر آخر صفقة مفتوحة

        # Establish connection to the MetaTrader 5 terminal
        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        # Shut down connection to the MetaTrader 5 terminal
        mt5.shutdown()

    def get_info(self, symbol):
        # Get symbol properties
        info = mt5.symbol_info(symbol)
        return info

    def modify_open_trades(self, sl_points, tp_points):
        # Get all open positions
        positions = mt5.positions_get()

        for position in positions:
            # Modify stop loss and take profit for all open trades
            if position.magic == self.ea_magic_number and position.type == mt5.ORDER_TYPE_BUY:
                modify_request = {
                    "action": mt5.TRADE_ACTION_SLTP,
                    "symbol": position.symbol,
                    "position": position.ticket,
                    "sl": self.last_trade_price  - (sl_points * mt5.symbol_info(position.symbol).point),
                    "tp": self.last_trade_price  + (tp_points * mt5.symbol_info(position.symbol).point),
                    "magic": self.ea_magic_number,
                    "comment": "Modified by Python",
                }

                # Send the modification request
                result = mt5.order_send(modify_request)

                if result.retcode != mt5.TRADE_RETCODE_DONE:
                    print(f"Failed to modify position {position.ticket}. Error: {result.comment}")
            else:
                 print(position.magic," Magic nicht gleich")

    def open_trade(self, action, symbol, lot, deviation,current_price):
        # Prepare the trade request structure
        symbol_info = self.get_info(symbol)

        if action == 'buy':
            trade_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).ask
            self.spread = price - mt5.symbol_info_tick(symbol).bid
        elif action == 'sell':
            trade_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(symbol).bid
            self.spread = price - mt5.symbol_info_tick(symbol).ask

        point = mt5.symbol_info(symbol).point
        
        self.sl = current_price + self.spread - 20 * point
        self.tp = current_price + self.spread + 1600 * point

        buy_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,
            "price": price,
            "sl": self.sl,
            "tp": self.tp,
            "deviation": deviation,
            "magic": self.ea_magic_number,
            "comment": "Sent by Python",
            "type_time": mt5.ORDER_TIME_GTC,  # Good till cancelled
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        # Send the trading request
        result = mt5.order_send(buy_request)
        return result, buy_request

    def close_trade(self, ticket):
        # Get the position by ticket number
        position = mt5.positions_get(ticket=ticket)
    
        if not position:
            print(f"Position with ticket {ticket} not found.")
            return
    
        # Extract relevant information from the position
        symbol = position[0].symbol
        position_id = position[0].ticket
        trade_type = mt5.ORDER_TYPE_SELL if position[0].type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        lot = position[0].volume

        # Determine the price based on the trade type (BID for SELL, ASK for BUY)
        if trade_type == mt5.ORDER_TYPE_BUY:
            price = mt5.symbol_info_tick(symbol).ask
        else:
            price = mt5.symbol_info_tick(symbol).bid

        # Prepare the close request
        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,  # Use the opposite trade type to close the position
            "position": position_id,
            "price": price,
            "deviation": 40,
            "magic": self.ea_magic_number,
            "comment": "Closed by Python",
            "type_time": mt5.ORDER_TIME_GTC,  # Good till cancelled
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
    
        # Send the close request
        result = mt5.order_send(close_request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            print(f"Position {ticket} closed successfully.")
        else:
            print(f"Failed to close position {ticket}. Error: {result.comment}")

    def close_all_trades(self):
        # Get all open positions and close them
        positions = mt5.positions_get()
        for position in positions:
            self.close_trade(position.ticket)
        #bot.close_trade(position.ticket)

    def Close_ea_magic_number(self):
        positions = mt5.positions_get()
        for position in positions:
            if position.magic == self.ea_magic_number_sell:
                self.close_trade(position.ticket)
            else:
                print(position.magic," Magic nicht gleich")

    def calculate_rsi(self, close_prices, period):
        deltas = np.diff(close_prices)
        seed = deltas[:period + 1]
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        rs = up / down
        rsi = np.zeros_like(close_prices)
        rsi[:period] = 100. - 100. / (1. + rs)

        for i in range(period, len(close_prices)):
            delta = deltas[i - 1]
            if delta > 0:
                upval = delta
                downval = 0.
            else:
                upval = 0.
                downval = -delta

            up = (up * (period - 1) + upval) / period
            down = (down * (period - 1) + downval) / period
            rs = up / down
            rsi[i] = 100. - 100. / (1. + rs)

        return rsi
    
    def has_open_trades(self):
        positions = mt5.positions_get()
        return len(positions) > 0

    
    def monitor_market(self, symbol, lot, deviation):
        while True:
            # Check the current market price
            current_price = mt5.symbol_info_tick(symbol).bid
            close_prices = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 100)["close"]
            rsi = self.calculate_rsi(close_prices, 3)
            
            if rsi[-1] < 30: #and not self.has_open_trades():
                
                self.last_trade_price = mt5.symbol_info_tick(symbol).bid
                self.Close_ea_magic_number()
                
                if self.has_open_trades() is not True:
                    
                    while rsi[-1] < 30:
                        time.sleep(6)
                        close_prices = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 100)["close"]
                        rsi = self.calculate_rsi(close_prices, 3)
                        
                        if rsi[-1] > 30:
                            print(rsi[-1], " grosse   als 30")
                            self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                            print(f"Erste {current_price} Order  Buy : ")
                            
                            
                        
                
            elif self.last_trade_price is not None and  (current_price  - self.last_trade_price) >= (20  * mt5.symbol_info(symbol).point):
               
                self.last_trade_price = current_price
                if (current_price  - self.last_trade_price) >= (200  * mt5.symbol_info(symbol).point):
                    self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                self.modify_open_trades(sl_points=20, tp_points=1600)
                print(f"nuer Order {current_price} mit Änderrung  Buy :  ")
            # انتظر لمدة ثانية قبل التحقق من السعر مرة أخرى
            time.sleep(1)
        print("")
if __name__ == "__main__":
    #bot = TradingBot(login=1004695, server="VantageInternational-Demo",password="Hoomiro2023")
#    bot = TradingBot(login=815604, server="ACYSecurities-Demo",password="c236e8pG")
    bot = TradingBot(login="", server="",password="")

    #bot.close_trade(ticket=position())
    bot.monitor_market(symbol="GBPUSD", lot=1.0, deviation=40)
    #   اغلاق الصفقات 

    # Start monitoring the market for BTCUSD symbol with a threshold of 0.00200 points
