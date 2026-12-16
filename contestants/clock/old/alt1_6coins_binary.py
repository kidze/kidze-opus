import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _core import night_book, self_pause, to_5m_weights

NAME = "clock-night-continuation-6coins"
DESCRIPTION = ("Same evening-to-Asian-night continuation as the primary but spread over all six coins "
               "(BTC/ETH carry little edge; this is the diversified hedge against the alt effect fading).")
REBALANCE = None


def make_weights(bars):
    W, d, lr = night_book(bars, coins=("btc", "eth", "sol", "xrp", "ada", "doge"))
    W = W.mul(self_pause(W, lr, N_days=365), axis=0)
    return to_5m_weights(bars, d, W)
