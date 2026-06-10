import logging
from trade_manager.utils import update_snap
from helper.communication import telegram_message
import time
from helper.decorators import log_exceptions

class TradeEntryLogics:
    def __init__(self, session):
        self.session = session
        self.waittime = 3
        self.ltp_data = session.ltp_feed
        self.entry_slab = getattr(session, 'entry_slab', 1.10)
        self.inst_token = getattr(session, 'inst_token', 26000)
        self.comb_ltp = self.callltp = self.putltp = self.instltp = 0
        self.basepremium = self.calltoken = self.puttoken = None

    def updated_ltp(self):
        ltpdata = self.ltp_data.copy()
        callltp = putltp = instltp = 0
        for token, ltp in ltpdata.items():
            if str(self.calltoken) == str(token): 
                callltp = ltp
            elif str(self.puttoken) == str(token): 
                putltp = ltp
            elif str(self.inst_token) == str(token):
                instltp = ltp
        self.callltp = float(callltp)
        self.putltp = float(putltp)
        self.comb_ltp = self.callltp + self.putltp
        self.instltp = float(instltp)

    def initialize_tokens_and_premiums(self):
        calltoken = puttoken = call_premium = put_premium = combinedpremium = 0
        for D in self.session.selected_strikes:
            if D["tag"].upper() == "CE":
                calltoken = D["token"]
                call_premium = D["ltp"]
            elif D["tag"].upper() == "PE":
                puttoken = D["token"]
                put_premium = D["ltp"]
        combinedpremium = round((call_premium + put_premium), 2)
        logging.info(f"Selected strike premiums 📝 Call: {call_premium}, Put: {put_premium} → Combined: {combinedpremium}")
        self.basepremium, self.calltoken, self.puttoken = combinedpremium, calltoken, puttoken

    @log_exceptions
    def checkeligibility(self):
        self.initialize_tokens_and_premiums()
        counter = 0
        while True:
            self.updated_ltp()
            if self.comb_ltp >= self.basepremium * self.entry_slab:
                self.session.order_entry_flag = True
                logging.info(f" ✅ Entry condition met. Flag set. LTP - Call: {self.callltp}, Put: {self.putltp}")
                break
            else:
                if counter >=10:
                    cl, pl, tl= self.callltp, self.putltp, round(self.comb_ltp,2)
                    logging.info(f"LTP - Call: {cl}, Put: {pl}, Combined: {tl} | base premium: {self.basepremium}")
                    counter = 0
            counter += 1
            time.sleep(self.waittime)
