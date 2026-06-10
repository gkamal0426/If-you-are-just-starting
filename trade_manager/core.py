from datetime import datetime, timedelta
import time
import logging
from trade_manager.utils import update_snap
from helper.communication import telegram_message

class TradeSupervisorCore:
    def end_time_valid(self):   
        if datetime.now().time() >= datetime.strptime(self.session.end_time, "%H:%M").time():
            message = f"⏰ End time reached. Closing positions @ combined premium: {self.callltp + self.putltp}"
            logging.info(message)
            self.session.telegram.append(telegram_message(message))
            self.endtimeflag = self.order_close_flag = True
            update_snap(self, self.instltp, "End_Time_Reached")
            self.session.trade_remarks = self.session.trade_remarks + " : End Time Reached"
            return True
        return False


    def updated_ltp(self):
        ltpdata = self.ltp_feed.copy()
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
        return instltp

    
    def stop_loss_status(self):
    
        self.instltp = self.updated_ltp()
    
        if self.trail_SL >= self.comb_ltp:
            self.comb_premium = round(self.comb_ltp, 2)
            self.trail_SL = round(self.comb_premium * self.trailsl, 2) # in values 
            self.threshold_SL = round(self.comb_premium * self.stoploss, 2) # in values
            self.tsl_update += 1
            message = f"ℹ️ Trail SL Updated: Combined Premium {round(self.comb_premium, 2)}, SL {self.threshold_SL} 🟢"
            logging.info(message)
            self.session.telegram.append(telegram_message(message))
            update_snap(self, self.instltp, "Trail_SL_Updated")
            self.trail_sl_count += 1
            self.session.trade_remarks = "Trail SL update : " + str(self.trail_sl_count)
       
        elif self.comb_ltp > self.threshold_SL:
            message = f"🔔 Stoploss {self.threshold_SL} triggered. Combined LTP {self.comb_ltp}. Closing positions."
            logging.info(message)
            self.session.telegram.append(telegram_message(message))
            self.stoplossflag = self.order_close_flag = True
            update_snap(self, self.instltp, "SL_Triggered")
            self.session.trade_remarks = self.session.trade_remarks + " : SL Hit"
        return