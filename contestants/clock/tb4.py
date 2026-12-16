from tb2 import *
s=signals2(fs['bin']); W=manage(s)
turn=(W-W.shift(1).fillna(0)).abs().sum().sum(); ideal=2*s.abs().sum().sum()
print("turnover actual",turn,"ideal 2*entries",ideal,"ratio",turn/ideal)
# 2x-gross-edge: gross P&L per unit turnover (bps)
lr=LRV.fillna(0); pos=W.shift(1).fillna(0)
gross=(pos*lr).sum().sum(); print("gross pnl per unit turnover (bps):",gross/turn*1e4)
