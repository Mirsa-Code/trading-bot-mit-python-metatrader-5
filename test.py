import MetaTrader5 as mt5
import time

class MAMACDBot:
    def __init__(self, login, server, password):
        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        mt5.shutdown()

    def calculate_ma(self, symbol, timeframe, period):
        ma = mt5.iMA(symbol, timeframe, period, 0, mt5.MODE_SMA, mt5.PRICE_CLOSE, 0)
        return ma

    def calculate_macd(self, symbol, timeframe, fast_period, slow_period, signal_period):
        macd, signal, _ = mt5.iMACD(symbol, timeframe, fast_period, slow_period, signal_period, mt5.PRICE_CLOSE, 0)
        return macd, signal

    def monitor_market(self, symbol, ma_period, fast_period, slow_period, signal_period):
        while True:
            current_price = mt5.symbol_info_tick(symbol).bid

            ma_value = self.calculate_ma(symbol, mt5.TIMEFRAME_M15, ma_period)
            macd_value, signal_value = self.calculate_macd(symbol, mt5.TIMEFRAME_M15, fast_period, slow_period, signal_period)

            if current_price > ma_value and macd_value > signal_value:
                print("فرصة شراء")
            elif current_price < ma_value and macd_value < signal_value:
                print("فرصة بيع")

            time.sleep(1)

if __name__ == "__main__":
    bot = MAMACDBot(login=your_login, server=your_server, password=your_password)
    bot.monitor_market(symbol="USDJPY", ma_period=20, fast_period=12, slow_period=26, signal_period=9)




import numpy as np

def linear_regression(data, period):
    x = np.arange(1, period + 1)
    y = data[-period:]
    slope, intercept = np.polyfit(x, y, 1)
    return slope

# في داخل دورة الرصد
prices = [0.8765, 0.8750, 0.8790, 0.8825, 0.8800, 0.8835, 0.8870, 0.8840, 0.8825, 0.8805]
if linear_regression(prices, 5) > 0:
    # إشارة للشراء
else:
    # إشارة للبيع





    مؤشر القوة النسبية (Relative Strength Index - RSI):

def calculate_rsi(data, period):
    deltas = np.diff(data)
    seed = deltas[:period+1]
    up = seed[seed >= 0].sum() / period
    down = -seed[seed < 0].sum() / period
    rs = up / down
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return rsi

# في داخل دورة الرصد
prices = [0.8765, 0.8750, 0.8790, 0.8825, 0.8800, 0.8835, 0.8870, 0.8840, 0.8825, 0.8805]
if calculate_rsi(prices, 14) < 30:
    # إشارة للشراء
elif calculate_rsi(prices, 14) > 70:
    # إشارة للبيع


    مؤشر الزخم (Momentum Indicator):
def momentum(data, period):
    return data[-1] - data[-period]

# في داخل دورة الرصد
prices = [0.8765, 0.8750, 0.8790, 0.8825, 0.8800, 0.8835, 0.8870, 0.8840, 0.8825, 0.8805]
if momentum(prices, 5) > 0:
    # إشارة للشراء
else:
    # إشارة للبيع



استراتيجية MACD وRSI:


import MetaTrader5 as mt5
import time

class TradingBot:
    def __init__(self, login, server, password):
        # إعداد المتغيرات والاتصال بالمنصة
        # ...

    def monitor_market(self, symbol, lot, deviation):
        while True:
            current_price = mt5.symbol_info_tick(symbol).ask
            macd_value = mt5.iMACD(symbol, mt5.TIMEFRAME_M1, 12, 26, 9, mt5.PRICE_CLOSE, 0)
            rsi_value = mt5.iRSI_v2(symbol, mt5.TIMEFRAME_M1, 14, mt5.PRICE_CLOSE, 0)

            if self.last_trade_price is None:
                self.last_trade_price = mt5.symbol_info_tick(symbol).ask
                if macd_value > 0 and rsi_value < 50:
                    self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)

            elif self.last_trade_price is not None and (current_price - self.last_trade_price) >= (100 * mt5.symbol_info(symbol).point):
                if macd_value > 0 and rsi_value < 50:
                    self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                    self.modify_open_trades(sl_points=20, tp_points=1600)
                    self.last_trade_price = current_price

            time.sleep(60)  # انتظر دقيقة قبل التحقق من السعر مرة أخرى

if __name__ == "__main__":
    bot = TradingBot(login=815604, server="ACYSecurities-Demo", password="c236e8pG")
    bot.monitor_market(symbol="GBPUSD", lot=10.0, deviation=40)



استراتيجية Bollinger Bands وStochastic Oscillator:


import MetaTrader5 as mt5
import time

class TradingBot:
    def __init__(self, login, server, password):
        # إعداد المتغيرات والاتصال بالمنصة
        # ...

    def monitor_market(self, symbol, lot, deviation):
        while True:
            current_price = mt5.symbol_info_tick(symbol).ask
            bb_indicator = mt5.iBands(symbol, mt5.TIMEFRAME_M1, 20, 2, 0, mt5.MODE_SMA, 0)
            stochastic_value = mt5.iStochastic(symbol, mt5.TIMEFRAME_M1, 5, 3, 3, mt5.MODE_SMA, 0, mt5.MODE_SIGNAL, 0)

            if self.last_trade_price is None:
                self.last_trade_price = mt5.symbol_info_tick(symbol).ask
                if current_price < bb_indicator[0][0] and stochastic_value < 80:
                    self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)

            elif self.last_trade_price is not None and (current_price - self.last_trade_price) >= (100 * mt5.symbol_info(symbol).point):
                if current_price < bb_indicator[0][0] and stochastic_value < 80:
                    self.open_trade('buy', symbol, lot=lot, deviation=deviation, current_price=current_price)
                    self.modify_open_trades(sl_points=20, tp_points=1600)
                    self.last_trade_price = current_price

            time.sleep(60)  # انتظر دقيقة قبل التحقق من السعر مرة أخرى

if __name__ == "__main__":
    bot = TradingBot(login=815604, server="ACYSecurities-Demo", password="c236e8pG")
    bot.monitor_market(symbol="GBPUSD", lot=10.0, deviation=40)




استراتيجية MACD وRSI:


import MetaTrader5 as mt5
import time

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

    def open_trade(self, action, symbol, lot, deviation, current_price):
        # إضافة الكود الخاص بفتح الصفقة هنا
        # ...

    def modify_open_trades(self, sl_points, tp_points):
        # إضافة الكود الخاص بتعديل الصفقات المفتوحة هنا
        # ...

    def monitor_market(self, symbol, lot, deviation):
        while True:
            # إضافة كود متابعة السوق هنا
            # ...

            time.sleep(60)  # انتظر دقيقة قبل التحقق من السعر مرة أخرى

if __name__ == "__main__":
    bot = TradingBot(login=815604, server="ACYSecurities-Demo", password="c236e8pG")
    bot.monitor_market(symbol="GBPUSD", lot=10.0, deviation=40)



استراتيجية Bollinger Bands وStochastic Oscillator:


import MetaTrader5 as mt5
import time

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

    def open_trade(self, action, symbol, lot, deviation, current_price):
        # إضافة الكود الخاص بفتح الصفقة هنا
        # ...

    def modify_open_trades(self, sl_points, tp_points):
        # إضافة الكود الخاص بتعديل الصفقات المفتوحة هنا
        # ...

    def monitor_market(self, symbol, lot, deviation):
        while True:
            # إضافة كود متابعة السوق هنا
            # ...

            time.sleep(60)  # انتظر دقيقة قبل التحقق من السعر مرة أخرى

if __name__ == "__main__":
    bot = TradingBot(login=815604, server="ACYSecurities-Demo", password="c236e8pG")
    bot.monitor_market(symbol="GBPUSD", lot=10.0, deviation=40)


