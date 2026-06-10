import logging
import traceback
from helper.decorators import retry_on_exception, log_exceptions
from order_manager.utils import filter_fields, display_executed_trades
from helper.communication import telegram_message
from order_manager.reports import ReportChecker
from order_manager.executor import OrderExecutor



class OrderExecutionHandler(OrderExecutor, ReportChecker):
    def __init__(self, session):
        self.session = session
        self.max_retries = int(session.place_order_retry)
        self.wait = int(session.place_order_wait)
        self.report_retry = int(session.report_retry)
        self.report_wait = int(session.report_wait)
        self.call_order_no = self.put_order_no = None 

    
    @log_exceptions
    def execute(self, order_Type):
        if not isinstance(self.session.selected_strikes, list) or len(self.session.selected_strikes) > 2:
            logging.error("🚫 Selected strikes are either invalid or has more than 2 entries")
            return False, None
        self.order_executor(order_Type)
        order_status = self._find_action()
        if order_status is False:
            return False, None
            
        trade_status, trade_report = self.check_trade_report()
        if trade_status:
            return True, trade_report
        logging.error("❌ Trade report could not confirm both orders")
    
        return False, self.check_order_report()

    def _find_action(self):
        if self.call_order_no and self.put_order_no:
            message = f"✅ {self.session.process.upper()} : Both orders pushed successfully: 🟢Call:  ({self.call_order_no}) 🔴Put: ({self.put_order_no})"
            logging.info(message)
            self.session.telegram.append(telegram_message(message))
            return True
        else:
            if not self.call_order_no and not self.put_order_no:
                message = f"🔔 {self.session.process.upper()} : Neither CALL nor Put order placed."
            elif self.call_order_no and not self.put_order_no:
                message = f"🛑 {self.session.process.upper()} : CALL placed {self.call_order_no}, PUT failed."
            elif not self.call_order_no and self.put_order_no:
                message = f"🛑 {self.session.process.upper()} : PUT placed {self.put_order_no}, CALL failed."
            else:
                message = f"⚠️ {self.session.process.upper()} : Seems some bug {self.call_order_no} {self.put_order_no}. scenario dont exist"
            logging.critical(message)
            self.session.telegram.append(telegram_message(message))
            return False
