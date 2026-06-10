import time
import logging
from datetime import datetime, timedelta
from helper.decorators import log_exceptions
from trade_manager.utils import initialize_tokens_and_premiums 
from trade_manager.inform import TradeSupervisorInformer
from trade_manager.core import TradeSupervisorCore



class TradeSupervisor(TradeSupervisorInformer, TradeSupervisorCore):
    def __init__(self, session):

        self.stoplossflag = self.order_close_flag = self.endtimeflag = False
        self.close_trade_report = None
        self.tradelog = None
        self.lastlogtime = None
        self.lastfeedtime = None
        self.previousltp = self.oldcallltp = self.callltp = self.oldputltp = self.putltp = self.comb_ltp = 0
        self.tsl_update = 0
        self.ltp_feed = session.ltp_feed
        if session.process.lower() == "straddle":
            self.trailsl = session.trailsl_straddle # percentage terms like 0.95 or 0.98
            self.stoploss = session.stoploss_straddle # percentage terms like 1.10 or 1.15
        else:
            self.trailsl = session.trailsl_strangle 
            self.stoploss = session.stoploss_strangle 

        #self.trailsl = session.config[f"trailsl_{session.process.lower()}"]
        #self.stoploss = session.config[f"stoploss_{session.process.lower()}"]
        self.inst_token = session.inst_token
        self.botcheck = session.botcheck
        self.session = session
        self.session.order_close_flag = False
        self.trail_sl_count = 0
        
    @log_exceptions
    def supervision(self):
        self.comb_premium, self.calltoken, self.puttoken = initialize_tokens_and_premiums(self.session)
        if self.comb_premium == 0:
            return None
        self.lastlogtime = datetime.now()
        self.lastfeedtime = datetime.now()
        self.previousltp = self.comb_premium
        self.trail_SL = round(self.comb_premium * self.trailsl, 2) # in values 
        self.threshold_SL = round(self.comb_premium * self.stoploss, 2) # in values
        self.instltp = self.ltp_feed.get(str(self.inst_token), 0)
        
        while True:
            if not self.end_time_valid():
                self.stop_loss_status() # SLT stoploss threshold
            if self.session.order_close_flag: self.order_close_flag = True
            if self.order_close_flag:
                logging.info("📍Order close alarm generated moving to next step")
                self.session.order_close_flag = self.order_close_flag
                return {
                    "order_close_flag" : self.order_close_flag,
                    "ltp_snapshots" : self.session.ltp_snapshots,
                    "telegram_bot_message" : self.session.telegram
                }
            self.feed_missing()
            self.botmessage()        
            time.sleep(self.session.livefeedwait)
        

