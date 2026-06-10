import logging
from datetime import datetime
from helper.utils import get_week_of_month
def initialize_tokens_and_premiums(session):
    calltoken = puttoken = call_premium = put_premium = combinedpremium = 0
    for D in session.selected_strikes:
        if D["tag"].upper() == "CE":
            calltoken = D["token"]
        elif D["tag"].upper() == "PE":
            puttoken = D["token"]
    for T in session.initiated_orders:
        if T["Option_Type"].upper() == "CE":
            call_premium = T["Price"]
        elif T["Option_Type"].upper() == "PE":
            put_premium = T["Price"]
    combinedpremium = round((call_premium + put_premium), 2)
    logging.info(f"📝 Call Premium {call_premium}, Put Premium {put_premium} -> Combined {combinedpremium}")
    return combinedpremium, calltoken, puttoken

def update_snap(self, instltp, status):
    now = datetime.now()
    self.session.ltp_snapshots.append({
        "call_ltp": self.callltp, 
        "put_ltp": self.putltp,
        "comb_ltp": self.comb_ltp,
        "sl_threshold" : self.threshold_SL, 
        "trail_count" : self.tsl_update,
        "inst_ltp": instltp, 
        "timestamp": now.strftime('%Y-%m-%d %H:%M:%S'),
        "week_day": now.weekday(),
        "week_of_month": get_week_of_month(now),
        "status": status
    })
    return
