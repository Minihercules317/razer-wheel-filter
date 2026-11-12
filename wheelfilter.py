"""Debounce logic for a worn rotary encoder that reports spurious direction flips."""


class WheelFilter:
    """Feed raw steps (+1/-1, timestamp in seconds); returns the steps to emit.

    Steps arriving within `min_gap` seconds of the previous raw step are contact
    bounce (measured to be ~50% wrong) and are dropped. Of the rest, steps in the
    current direction pass straight through. A reversal is trusted outright after
    a pause of `settle` seconds; during movement the reversed steps are held until
    `confirm` of them arrive in a row, then released together. A step back in the
    old direction discards them.
    """

    def __init__(self, min_gap=0.04, settle=1.0, confirm=3):
        self.min_gap = min_gap
        self.settle = settle
        self.confirm = confirm
        self.direction = 0
        self.last_raw = None
        self.last_t = None
        self.held = 0

    def step(self, d, t):
        bounce = self.last_raw is not None and t - self.last_raw < self.min_gap
        self.last_raw = t
        if bounce:
            return []
        idle = self.last_t is None or t - self.last_t >= self.settle
        self.last_t = t
        if d == self.direction or idle:
            self.direction, self.held = d, 0
            return [d]
        self.held += 1
        if self.held < self.confirm:
            return []
        n, self.held = self.held, 0
        self.direction = d
        return [d] * n
