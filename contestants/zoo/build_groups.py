from lab import *
import pandas as pd
d = pd.read_csv("sweep1.csv")
sel = d.groupby(["ind","tf"]).size().reset_index()[["ind","tf"]]
G = {}
t0 = time.time()
for _, r in sel.iterrows():
    G[(r.ind, r.tf)] = group_states(r.ind, r.tf)
    print(r.ind, r.tf, round(time.time()-t0), flush=True)
pickle.dump(G, open("groups.pkl", "wb"))
