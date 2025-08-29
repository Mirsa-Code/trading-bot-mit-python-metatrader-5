import MetaTrader5 as mt5
import time
import numpy as np
import talib
import matplotlib.pyplot as plt

class ElliotWaveBot:
    def __init__(self, login, server, password):
        self.login = login
        self.server = server
        self.password = password
        self.ea_magic_number = 100
        self.last_trade_price = None
        self.spread = None

        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        mt5.shutdown()

    def get_info(self, symbol):
        info = mt5.symbol_info(symbol)
        return info

    def open_trade(self, action, symbol, lot, deviation, current_price):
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

        sl = current_price - 100 * point
        tp = current_price + 100 * point

        buy_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,
            "price": price,
            "sl": sl,
            "tp": tp,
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


    def execute_strategy(self, symbol, timeframe, lot, deviation):
        while True:
            current_price = mt5.symbol_info_tick(symbol).ask

            # Perform Elliot Wave Analysis and get signals
            elliot_wave_signal = self.perform_elliot_wave_analysis(symbol, timeframe)

            if elliot_wave_signal == "Buy":
                self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                print(f"Buy trade opened at {current_price}")
            elif elliot_wave_signal == "Sell":
                self.open_trade('sell', symbol, lot=lot, deviation=deviation, current_price=current_price)
                print(f"Sell trade opened at {current_price}")

            positions = mt5.positions_get()
            for position in positions:
                if position.magic == self.ea_magic_number:
                    if elliot_wave_signal == "Buy" and position.type == mt5.ORDER_TYPE_SELL:
                        self.close_trade(position.ticket)
                        print(f"Sell trade closed at {current_price}")
                    elif elliot_wave_signal == "Sell" and position.type == mt5.ORDER_TYPE_BUY:
                        self.close_trade(position.ticket)
                        print(f"Buy trade closed at {current_price}")

            time.sleep(60)  # Wait for 1 minute before analyzing again

    def perform_elliot_wave_analysis(self, symbol, timeframe):
        # Replace this part with your actual Elliott Wave analysis logic
        # For demonstration, let's assume random signals for Buy and Sell
        random_signal = np.random.choice(["Buy", "Sell"])
        return random_signal
if __name__ == "__main__":
    bot = ElliotWaveBot(login="", server="",password="")
    
    bot.execute_strategy(symbol="GBPUSD", timeframe=mt5.TIMEFRAME_M1, lot=0.1, deviation=40)
