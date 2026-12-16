from lib import *
b = bars()
print(b.index[0], b.index[-1], len(b))
print(b.listed.idxmax())
d = htf("1h")
print(d.close.tail(3)); print(d.close.notna().sum())
