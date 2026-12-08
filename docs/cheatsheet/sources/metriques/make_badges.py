import sys, matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
plt.rcParams.update({"mathtext.fontset": "cm", "svg.fonttype": "path"})
SEUIL, PROBA, MULTI, REG = "#0f766e", "#1d4ed8", "#7e22ce", "#b45309"
B = {
 "R": (r"R", SEUIL), "P": (r"P", SEUIL), "TNR": (r"\mathrm{TNR}", SEUIL), "FPR": (r"\mathrm{FPR}", SEUIL),
 "ACC": (r"\mathrm{ACC}", SEUIL), "BA": (r"\mathrm{BA}", SEUIL), "F1": (r"F_1", SEUIL), "Fbeta": (r"F_\beta", SEUIL),
 "MCC": (r"\mathrm{MCC}", SEUIL), "kappa": (r"\kappa", SEUIL),
 "AUCROC": (r"\mathrm{AUC}_{\mathrm{ROC}}", PROBA), "AP": (r"\mathrm{AP}", PROBA),
 "LogLoss": (r"\mathrm{LogLoss}", PROBA), "Brier": (r"\mathrm{Brier}", PROBA),
 "Mmacro": (r"M_{\mathrm{macro}}", MULTI), "Mweighted": (r"M_{\mathrm{weighted}}", MULTI),
 "Mmicro": (r"M_{\mathrm{micro}}", MULTI), "Topk": (r"\mathrm{Top}_k", MULTI),
 "MAE": (r"\mathrm{MAE}", REG), "MSE": (r"\mathrm{MSE}", REG), "RMSE": (r"\mathrm{RMSE}", REG),
 "MAPE": (r"\mathrm{MAPE}", REG), "R2": (r"R^2", REG),
}
out = sys.argv[1] if len(sys.argv) > 1 else "."
for name, (tex, color) in B.items():
    fig = plt.figure()
    fig.text(0, 0, f"${tex}$", fontsize=8.6, color=color)
    fig.savefig(f"{out}/ab_{name}.svg", bbox_inches="tight", pad_inches=0.01, transparent=True)
    plt.close(fig)
print("ok", len(B))
