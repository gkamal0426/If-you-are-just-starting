# selector/base_selector.py
import logging
from helper.decorators import STRATEGY_REGISTRY, strategy_log_execution, log_exceptions
from strikes_selector.strategies import StrategyMixin
from strikes_selector.utils import SelectorsUtils
import traceback
from helper.processstartwait import timewait

class StrikeSelector(StrategyMixin, SelectorsUtils):
    def __init__(self, session):
        self.session = session
        self.MAXP = float(session.max_amount)
        self.MINP = self.MAXP / 2
        self.MAXDIFF = float(session.max_diff_premium)
        self.DIFF = self.MAXP * float(session.max_diff_premium) - self.MAXP
        self.otas_saved_status = False
        self.token_n_symbols = session.tokens_and_symbols
        self.ltpdata = session.ltp_feed.copy()
        self.strategy = session.process.lower()

    def _log_error(self, msg):
        logging.error(f"❌ {msg} \n  Traceback: {traceback.format_exc()}")

    def _valid_variable(self):
        if not isinstance(self.token_n_symbols, list): 
            self._log_error(f"📛 Tokens and symbols details are missing")
            return False
        if self.strategy not in STRATEGY_REGISTRY:
            self._log_error(f"⚠️ Strategy '{self.strategy}' not supported")
            return False
        return True
        
    
    @strategy_log_execution
    @log_exceptions
    def pick_strikes_for_process(self, strategy_name):
        self.strategy = strategy_name.lower()
        
        if not self._valid_variable():
            return None
        
        while timewait(self.session.order_time, remarks = "Order place"): pass
        
        self.token_n_symbols = self.update_ltp_in_symbols()

        try:
            result = STRATEGY_REGISTRY[self.strategy](self, self.token_n_symbols)
            
            self.support_to_save(result)
            
            logging.info(f"✅ {strategy_name}'s selected strikes : {result}")
            
            self.display_selected_strikes(result)
            return result
        except Exception as e:
            self._log_error(f"❌ Error in strategy '{self.strategy}': {e}\n  Traceback: {traceback.format_exc()}")
            return None
