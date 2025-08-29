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
        self.last_trade_price = None

        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        mt5.shutdown()

    def modify_open_trades(self, sl_points, tp_points):
        positions = mt5.positions_get()

        for position in positions:
            if position.magic == self.ea_magic_number and position.type == mt5.ORDER_TYPE_SELL:
                modify_request = {
                    "action": mt5.TRADE_ACTION_SLTP,
                    "symbol": position.symbol,
                    "position": position.ticket,
                    "sl": (self.last_trade_price + self.spread) + (sl_points * mt5.symbol_info(position.symbol).point),
                    "tp": (self.last_trade_price + self.spread) - (tp_points * mt5.symbol_info(position.symbol).point),
                    "magic": self.ea_magic_number,
                    "comment": "Modified by Python",
                }

                result = mt5.order_send(modify_request)

                if result.retcode != mt5.TRADE_RETCODE_DONE:
                    print(f"Failed to modify position {position.ticket}. Error: {result.comment}")
            else:
                print(position.magic, " Magic not equal")

    def open_trade(self, action, symbol, lot, deviation, current_price):
        symbol_info = mt5.symbol_info(symbol)

        if action == 'buy':
            trade_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).ask
            self.spread = price - mt5.symbol_info_tick(symbol).bid
        elif action == 'sell':
            trade_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(symbol).bid
            self.spread = price - mt5.symbol_info_tick(symbol).ask
     
        point = mt5.symbol_info(symbol).point

        self.sl = current_price + self.spread + 20 * point
        self.tp = current_price + self.spread - 1600 * point

        print(self.sl,"Sl", price,"Price", current_price , "urrent_price")
        print(20 * point)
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
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(buy_request)
        return result, buy_request
        
    def close_trade(self, ticket):
        position = mt5.positions_get(ticket=ticket)

        if not position:
            print(f"Position with ticket {ticket} not found.")
            return

        symbol = position[0].symbol
        position_id = position[0].ticket
        trade_type = mt5.ORDER_TYPE_SELL if position[0].type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        lot = position[0].volume

        if trade_type == mt5.ORDER_TYPE_SELL:
            price = mt5.symbol_info_tick(symbol).bid
        else:
            price = mt5.symbol_info_tick(symbol).ask

        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,
            "position": position_id,
            "price": price,
            "deviation": 40,
            "magic": self.ea_magic_number,
            "comment": "Closed by Python",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(close_request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            print(f"Position {ticket} closed successfully.")
        else:
            print(f"Failed to close position {ticket}. Error: {result.comment}")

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

    def monitor_market(self, symbol, lot, deviation):
        while True:
            current_price = mt5.symbol_info_tick(symbol).ask
            close_prices = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 100)["close"]
            
            rsi = self.calculate_rsi(close_prices, 14)
            if rsi[-1] > 50:  # فقط إذا كان مؤشر RSI أعلى من 70
                self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                print(f"Erste {current_price} Order  Buy : ")

            # انتظر لمدة ثانية قبل التحقق من السعر مرة أخرى
            time.sleep(1)

if __name__ == "__main__":
    bot = TradingBot(login="", server="", password="")
    
    bot.monitor_market(symbol="GBPUSD", lot=10.0, deviation=40)
