import logging
from helper.decorators import retry_on_exception, log_exceptions

class OrderExecutor:
    
    @log_exceptions
    def order_executor(self, order_Type): # Selected strike details
        for S in self.session.selected_strikes:
            symbol, tag = S["symbol"], S["tag"]
            order_number = self.place_order(symbol, order_Type)
            if tag == "CE" and order_number:
                self.call_order_no = order_number
            elif tag == "PE" and order_number:
                self.put_order_no = order_number
            else:
                logging.error(f"❌ Failed to place {tag} order.")
                break
        return

    def place_order(self, symbol, order_Type):
        @retry_on_exception(retries=self.max_retries, wait=self.wait)
        def _place():
            response = self.session.client.place_order(
                exchange_segment="nse_fo",
                product="NRML",
                price="0",
                order_type="MKT",
                quantity=str(self.session.quantity),
                validity="DAY",
                trading_symbol=symbol,
                transaction_type=order_Type,
                amo="NO",
                disclosed_quantity="0",
                market_protection="0",
                trigger_price="0",
                tag=None
            )
            if response.get("stat") == "Ok":
                return response.get("nOrdNo")
            raise Exception(f"API order response error: {response}")
        return _place()
