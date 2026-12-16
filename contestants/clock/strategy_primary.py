import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _core import night_book, self_pause, to_5m_weights

NAME = "clock-night-z"
DESCRIPTION = ("Alts (ADA DOGE XRP SOL), Mon-Fri 15-22 UTC: a >=4% and >=1 sigma move over the last 8-14h is followed in its "
               "direction for 10h into the Asian night (8 staggered hourly entries); size grows with the move's sigma "
               "(size = min(z, 2)); self-pauses when its own trailing 365-day paper P&L is negative.")
REBALANCE = None


def make_weights(bars):
    W, d, lr = night_book(bars, size_cap=2.0)
    W = W.mul(self_pause(W, lr, N_days=365), axis=0)
    return to_5m_weights(bars, d, W)
