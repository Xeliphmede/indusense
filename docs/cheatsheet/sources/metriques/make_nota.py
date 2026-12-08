import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"mathtext.fontset": "cm", "svg.fonttype": "path"})
S={"n":r"$n$","yi":r"$y_i$","yhat":r"$\hat{y}_i$","res":r"$y_i - \hat{y}_i$","ybar":r"$\bar{y}$"}
for k,t in S.items():
    f=plt.figure(); f.text(0,0,t,fontsize=15,color="#b45309")
    f.savefig(f"nt_{k}.svg",bbox_inches="tight",pad_inches=0.02,transparent=True); plt.close(f)
