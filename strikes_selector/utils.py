import logging
from accounting_manager.save_variable_files import savedatainexcelfile

class SelectorsUtils:
    
    def display_selected_strikes(self, report):
        if not report:
            logging.info("❌ No trades to display.")
            return
        strike1, strike2 = 0, 0
        logging.info("📋 Selected Strikes")
        print("=" * 60)
        for i, RPT in enumerate(report, start=1):
            logging.info(f"🧾 {RPT.get('tag')} Strike")
            logging.info(f"Symbol     : {RPT.get('symbol')}")
            logging.info(f"Strike     : {RPT.get('strike')}(Token-{RPT.get('token')})")
            logging.info(f"LTP        : {RPT.get('ltp')}")
            print("-" * 60)
            if i == 1:
                strike1 = RPT.get('strike')
            elif i == 2:
                strike2 = RPT.get('strike')
        logging.info(f"ℹ️ Difference between strikes is {abs(strike1 - strike2)}")
        print("-" * 60)

    def update_ltp_in_symbols(self):
        if not isinstance(self.ltpdata, dict): return self.token_n_symbols
        for token, ltp in self.ltpdata.items():
            for data in self.token_n_symbols:
                if str(token) == str(data.get("token")):
                    data["ltp"] = float(ltp)
        return self.token_n_symbols

    def support_to_save(self, result):
        if not self.otas_saved_status:
            savedatainexcelfile(self.token_n_symbols, "Options_Token_and_Symbols")
            self.otas_saved_status = True
        else:
            logging.info("🔧 Options Token and Symbols file already saved")
        savedatainexcelfile(result, "Selected_Strike_Details")
    
