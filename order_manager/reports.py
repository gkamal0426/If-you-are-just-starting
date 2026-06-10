import logging
from helper.decorators import retry_on_exception
from order_manager.utils import filter_fields, display_executed_trades

class ReportChecker:
    def check_order_report(self):
        @retry_on_exception(retries=self.report_retry, wait=self.report_wait, fallback=(False, []))
        def _order_report():
            try:
                data = self.session.client.order_report().get("data", [])
            except Exception as e:
                logging.error(f"❌  Unable to download Order report Exception : {e}")
                return None
            mapped_orders = []
            for order in data:
                if str(order.get("nOrdNo")) in (str(self.call_order_no), str(self.put_order_no)):
                    mapped = filter_fields(order)
                    mapped["Status"] = order.get("ordSt")
                    mapped["Reason"] = order.get("rejRsn")
                    mapped_orders.append(mapped)
                    logging.info(f"Symbol: {mapped['Trade_Symbol']} Status: {mapped['Status']} Reason: {mapped['Reason']}")
            return mapped_orders
        return _order_report()

    def check_trade_report(self, display=True):
        @retry_on_exception(retries=self.report_retry, wait=self.report_wait, fallback=(False, []))
        def _trade_report():
            try:
                report = self.session.client.trade_report()
            except Exception as e:
                logging.error(f"❌  Unable to download trade report Exception : {e}")
                return False, None
            data = report.get("data", []) if report else []

            mapped_trades = [
                filter_fields(trade)
                for trade in data
                if str(trade.get("nOrdNo")) in (str(self.call_order_no), str(self.put_order_no))
            ]

            if not mapped_trades:
                logging.warning("Trades not found in trade report for given order numbers")
        
            ce_found = any(t.get("Option_Type", "").upper() == "CE" for t in mapped_trades)
            pe_found = any(t.get("Option_Type", "").upper() == "PE" for t in mapped_trades)

            if ce_found and pe_found:
                if display:
                    display_executed_trades(mapped_trades)
                return True, mapped_trades
        
            logging.warning(f"Trade incomplete: CE found={ce_found}, PE found={pe_found}")
            return False, mapped_trades
        return _trade_report()
