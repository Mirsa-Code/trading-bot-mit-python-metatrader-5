import MetaTrader5 as mt5

class TradingBot:
    def __init__(self, login, server, password):
        self.login = login
        self.server = server
        self.password = password
        self.ea_magic_number = 10

        # Establish connection to the MetaTrader 5 terminal
        self.is_initialized = mt5.initialize(login=login, server=server, password=password)
        if not self.is_initialized:
            print("initialize() failed, error code =", mt5.last_error())
            quit()

    def __del__(self):
        # Shut down connection to the MetaTrader 5 terminal
        mt5.shutdown()

    def close_trade(self, ticket):
        # Get the position by ticket number
        position = mt5.positions_get(ticket=ticket)
        
        if not position:
            print(f"Position with ticket {ticket} not found.")
            return False
        
        position = position[0]  # Get the first position (if multiple positions exist for the same ticket)
        
        # Prepare the close request
        symbol = position.symbol
        trade_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(symbol).bid if trade_type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(symbol).ask
        lot = position.volume

        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": trade_type,
            "position": ticket,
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
            return True
        else:
            print(f"Failed to close position {ticket}. Error: {result.comment}")
            return False

    def close_all_trades(self):
        # Get all open positions and close them
        positions = mt5.positions_get()
        for position in positions:
            self.close_trade(position.ticket)
            
    def Close_ea_magic_number(self):
        positions = mt5.positions_get()
        for position in positions:
            if position.magic == self.ea_magic_number:
                self.close_trade(position.ticket)
            else:
                print(position.magic," Magic nicht gleich")
# Replace the login, server, and password with your actual MetaTrader 5 account details
login = 995756
server = "VantageInternational-Demo"
password = "Hoomiro2023."

# Create an instance of the TradingBot class
bot = TradingBot(login="", server="",password="c236e8pG")

# Close all open trades
#bot.close_all_trades()
bot.Close_ea_magic_number()