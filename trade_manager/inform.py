from helper.communication import telegram_message
from datetime import datetime, timedelta
import time
import logging
from colorama import Fore, Style, init
init()

class TradeSupervisorInformer:
    def feed_missing(self):
        now = datetime.now()
        if self.oldcallltp == self.callltp and self.oldputltp == self.putltp:
            pass
        else:
            self.lastfeedtime = now
        if now - self.lastfeedtime >= timedelta(seconds=self.session.feed_inactivity_threshold):
            inactive_secs = int((now - self.lastfeedtime).total_seconds())
            if self.session.websocket_flag:
                message = f"🔁 No change in LTP for {inactive_secs} sec"
                logging.info(message)
            else:
                message = f"🔁 No change in LTP for {inactive_secs} sec. Re-subscribing tokens."
                logging.info(message)
                inst_tokens = self.session.tokens_list.copy()
                self.session.subscribe(inst_tokens, True)

            self.session.telegram.append(telegram_message(f"{now} : {message}"))
        self.oldcallltp, self.oldputltp = self.callltp, self.putltp
        return
    
    def _emoji(self):
        emoji = None
        if self.previousltp < (float(self.callltp) + float(self.putltp)): emoji = f"{Fore.RED}▲{Style.RESET_ALL}"
        elif self.previousltp > (float(self.callltp) + float(self.putltp)): emoji = f"{Fore.GREEN}▼{Style.RESET_ALL}"
        else: emoji = "▬"
        return emoji

    def _bar(self):
        center_block = "▌" * min(9, max(2, round((self.callltp + self.putltp)/self.threshold_SL*100 - 90)))
        block_text_raw = f"⚡─╥─{center_block}─╥─⚡"
        return block_text_raw.center(18)

    
    def botmessage(self): #SLT is stoploss threshold
        if datetime.now() - self.lastlogtime >= timedelta(seconds=self.botcheck):
            emoji = self._emoji()
            hrtbt = self._bar()
            main_msg = (f"SL: {self.threshold_SL}, Call: {self.callltp}, Put: {self.putltp}, LTP: {round(self.callltp+self.putltp, 2)}").center(50)
            logging.info(f"⏳{hrtbt}{main_msg}  {emoji}")
            self.lastlogtime = datetime.now()
            self.previousltp = (float(self.callltp) + float(self.putltp))
        return
