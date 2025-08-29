import MetaTrader5 as mt5
import time
import talib

class TradingBot:
    def __init__(self, login, server, password):
        self.login = login
        self.server = server
        self.password = password
        self.sl = 0.0
        self.tp = 0.0
        self.ea_magic_number = 9986989

        # Establish connection to the MetaTrader 5 terminal
        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        # Shut down connection to the MetaTrader 5 terminal
        mt5.shutdown()

    def get_info(self, symbol):
        info = mt5.symbol_info(symbol)
        return info

    def modify_open_trades(self, sl_points, tp_points):
        positions = mt5.positions_get()

        for position in positions:
            self.sl = position.price_open - sl_points * mt5.symbol_info(position.symbol).point
            self.tp = position.price_open + tp_points * mt5.symbol_info(position.symbol).point

            modify_request = {
                "action": mt5.TRADE_ACTION_SLTP,
                "symbol": position.symbol,
                "position": position.ticket,
                "sl": self.sl,
                "tp": self.tp,
                "magic": self.ea_magic_number,
                "comment": "Modified by Python",
            }

            result = mt5.order_send(modify_request)

            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"Failed to modify position {position.ticket}. Error: {result.comment}")

    def open_trade(self, action, symbol, lot, sl_points, tp_points, deviation):
        symbol_info = self.get_info(symbol)

        if action == 'buy':
            trade_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).ask
        elif action == 'sell':
            trade_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(symbol).bid
        point = mt5.symbol_info(symbol).point
        self.sl = price - sl_points * point
        self.tp = price + tp_points * point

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

    def close_trade(self, action, buy_request, deviation):
        symbol = buy_request['symbol']
        if action == 'buy':
            trade_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).ask
        elif action == 'sell':
            trade_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(symbol).bid
        position_id = buy_request['position']
        lot = buy_request['volume']

        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,
            "position": position_id,
            "price": price,
            "deviation": deviation,
            "magic": self.ea_magic_number,
            "comment": "Python script close",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(close_request)

    def check_conditions(self, symbol):
        close_prices = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 50)
        close_prices = [x['close'] for x in close_prices]

        sma50 = talib.SMA(close_prices, timeperiod=50)
        sma20 = talib.SMA(close_prices, timeperiod=20)
        macd, _, _ = talib.MACD(close_prices)

        if sma50[-2] < sma20[-2] and sma50[-1] > sma20[-1] and macd[-2] < 0 and macd[-1] > 0:
            return True
        else:
            return False

    def monitor_market(self, symbol, sl_points, tp_points, deviation, threshold):
        initial_price = mt5.symbol_info_tick(symbol).bid

        while True:
            current_price = mt5.symbol_info_tick(symbol).bid

            if current_price - initial_price >= threshold * mt5.symbol_info(symbol).point:
                if self.check_conditions(symbol):
                    self.open_trade('sell', symbol, lot=0.1, sl_points=20, tp_points=300, deviation=deviation)
                    self.modify_open_trades(sl_points=20, tp_points=300)
                    initial_price = current_price

            time.sleep(0.1)

if __name__ == "__main__":
    bot = TradingBot(login="", server="", password="")

    bot.monitor_market(symbol="EURUSD", sl_points=20, tp_points=300, deviation=40, threshold=0.1)
