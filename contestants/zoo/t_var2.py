exec(open("t_var.py").read().split("run(\"thr.03 reb None\")")[0])
top8=[('ichimoku','1D'),('keltner','4h'),('keltner','1D'),('bb_brk','1D'),('sma_filter','4h'),('wavetrend','1D'),('aroon','1D'),('ichimoku','4h')]
BRK=[(i,t) for i in ("ichimoku","keltner","bb_brk","donchian","supertrend","chandelier","squeeze") for t in ("4h","1D")]
D1=[x for x in zoocore.MEMBERS_ALL if x[1]=="1D"]
run("all37 thr.02", thr=0.02)
run("top8 thr.02", members=top8, thr=0.02)
run("top8 k.25 thr.02", members=top8, thr=0.02, k=0.25)
run("breakout14 thr.02", members=BRK, thr=0.02)
run("1D-only24 thr.02", members=D1, thr=0.02)
run("all37 k=.75 thr.02", k=0.75, thr=0.02)
