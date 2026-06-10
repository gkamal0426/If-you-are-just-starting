class PulseView:
    def __init__(self):
        self.bar = ""
        self.emoji = "🟢"
        self.trail_sl = None
        self.premium = None
        self.last_states = []

    def update(self, call_ltp, put_ltp, sl):
        self.premium = round(call_ltp + put_ltp, 2)
        self.trail_sl = sl
        self.bar = self._make_bar()
        self.emoji = self._get_emoji()
        self._store_state()

    def _make_bar(self):
        distance = round(self.trail_sl - self.premium, 2)
        block_count = max(1, int(distance))  # or scale differently
        return "⚡─╥─╢" + "▌" * min(9, block_count) + "─╥─⚡"

    def _get_emoji(self):
        if self.premium < self.trail_sl - 2:
            return "🟢"
        elif self.premium > self.trail_sl:
            return "🔴"
        else:
            return "🟡"

    def _store_state(self):
        self.last_states.append(self.emoji)
        if len(self.last_states) > 5:
            self.last_states.pop(0)

    def display(self):
        state_line = f"{self.bar} SL: {self.trail_sl}, Premium: {self.premium} {self.emoji}"
        trend_trail = "⏳ Trace: " + "".join(self.last_states)
        return state_line + "\n" + trend_trail
