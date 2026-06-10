# selector/strategies.py
from helper.decorators import strategy
import logging

class StrategyMixin:
    @strategy("strangle")
    def _select_strangle(self, OTAS):
        selected_strangle_symbols, SLTP = [], self.MINP
        selectedce, selectedpe = None, None
        celist = [data for data in OTAS if data["tag"] == "CE"]
        pelist = [data for data in OTAS if data["tag"] == "PE"]
        for D in celist:
            try: cltp = float(D["ltp"])
            except: cltp = 0
            if self.MINP <= cltp <= self.MAXP and cltp >= SLTP:
                SLTP = cltp
                selectedce = D
        if not selectedce:
            self._log_error("Could not get Call symbol within Max and Min amount range")
            return None
        DIFF = SLTP * self.MAXDIFF - SLTP
        for D in pelist:
            try: cltp = float(D["ltp"])
            except: cltp = 0
            if abs(cltp - SLTP) <= DIFF:
                DIFF = abs(cltp - SLTP)
                selectedpe = D
        selected_strangle_symbols.append(selectedce)
        selected_strangle_symbols.append(selectedpe)
        return selected_strangle_symbols

    @strategy("straddle")
    def _select_straddle(self, OTAS):
        selected_straddle_symbols = []
        mindiff, selectedce, selectedpe = float("inf"), None, None
        celist = [data for data in OTAS if data["tag"] == "CE"]
        pelist = [data for data in OTAS if data["tag"] == "PE"]
        for ce in celist:
            for pe in pelist:
                if ce["strike"] == pe["strike"]:
                    try: celtp = float(ce["ltp"])
                    except: celtp = 0
                    try: peltp = float(pe["ltp"])
                    except: peltp = 0
                    diff = abs(celtp - peltp)
                    if diff < mindiff:
                        mindiff = diff
                        selectedce = ce
                        selectedpe = pe
        call_ltp = float(selectedce.get("ltp", 0))
        put_ltp = float(selectedpe.get("ltp", 0))
        if abs(call_ltp - put_ltp) / max(call_ltp, put_ltp) > 0.3:
            self._log_error("Mismatch in straddle strike prices. ")
            logging.info(f"Call LTP - {call_ltp} and Put LTP - {put_ltp}")
            return None
        selected_straddle_symbols.append(selectedce)
        selected_straddle_symbols.append(selectedpe)
        return selected_straddle_symbols


