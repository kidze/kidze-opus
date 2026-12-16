import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _core import night_book, self_pause, to_5m_weights

NAME = "clock-night-z-6coins"
DESCRIPTION = ("The z-sized night continuation spread over all six coins (BTC/ETH carry little edge; hedge against the alt effect fading).")
REBALANCE = None


def make_weights(bars):
    W, d, lr = night_book(bars, coins=("btc", "eth", "sol", "xrp", "ada", "doge"), size_cap=2.0)
    W = W.mul(self_pause(W, lr, N_days=365), axis=0)
    return to_5m_weights(bars, d, W)
