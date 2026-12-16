from ev2 import *
from core import ratio_weights
import importlib.util
spec = importlib.util.spec_from_file_location("m","strategy_primary.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
w = m.make_weights(B); w2 = ratio_weights(B, reb_h=48, hyst=0.25)
print('core==entry', float((w-w2).abs().max().max()))
end=None
for ph in range(0,48,6):
    ev(ratio_weights(B, reb_h=48, hyst=0.25, phase=ph),"1D",f'phase {ph}', end=pd.Timestamp("2024-01-01",tz="UTC"))
