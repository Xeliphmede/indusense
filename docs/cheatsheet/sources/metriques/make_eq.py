import sys, matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
plt.rcParams.update({"mathtext.fontset": "cm", "svg.fonttype": "path"})
INK = "#1e293b"
rm = lambda s: r"\mathrm{" + s + "}"
TP, FP, FN, TN = rm("TP"), rm("FP"), rm("FN"), rm("TN")
CLS = {  # classification, taille 9
 "recall":    rf"R = \dfrac{{{TP}}}{{{TP} + {FN}}}",
 "precision": rf"P = \dfrac{{{TP}}}{{{TP} + {FP}}}",
 "tnr":       rf"{rm('TNR')} = \dfrac{{{TN}}}{{{TN} + {FP}}}",
 "fpr":       rf"{rm('FPR')} = \dfrac{{{FP}}}{{{FP} + {TN}}} = 1 - {rm('TNR')}",
 "acc":       rf"{rm('ACC')} = \dfrac{{{TP} + {TN}}}{{{TP} + {TN} + {FP} + {FN}}}",
 "bacc":      rf"{rm('BA')} = \dfrac{{R + {rm('TNR')}}}{{2}}",
 "f1":        r"F_1 = \dfrac{2\,P\,R}{P + R}",
 "fbeta":     r"F_\beta = \dfrac{(1 + \beta^2)\,P\,R}{\beta^2 P + R}",
 "mcc":       rf"{rm('MCC')} = \dfrac{{{TP}\cdot{TN} - {FP}\cdot{FN}}}{{\sqrt{{({TP}+{FP})({TP}+{FN})({TN}+{FP})({TN}+{FN})}}}}",
 "kappa":     rf"\kappa = \dfrac{{{rm('ACC')} - p_e}}{{1 - p_e}}",
 "rocauc":    rf"{rm('AUC')}_{{{rm('ROC')}}} = \int_0^1 R \; d\,{rm('FPR')}",
 "ap":        r"\mathrm{AP} = \sum_{n} (R_n - R_{n-1})\, P_n",
 "logloss":   r"\mathrm{LogLoss} = -\dfrac{1}{n}\sum_{i=1}^{n} \left[ y_i \log p_i + (1 - y_i) \log(1 - p_i) \right]",
 "brier":     r"\mathrm{Brier} = \dfrac{1}{n}\sum_{i=1}^{n} (p_i - y_i)^2",
 "macro":     r"M_{\mathrm{macro}} = \dfrac{1}{K}\sum_{k=1}^{K} M_k",
 "weighted":  r"M_{\mathrm{weighted}} = \sum_{k=1}^{K} \dfrac{n_k}{n}\, M_k",
 "micro":     r"M_{\mathrm{micro}} = M\left(\sum_k \mathrm{TP}_k,\ \sum_k \mathrm{FP}_k,\ \sum_k \mathrm{FN}_k\right)",
 "topk":      r"\mathrm{Top}_k = \dfrac{1}{n}\sum_{i=1}^{n} \mathbf{1}\left[\, y_i \in \mathrm{top}_k(\hat{p}_i) \,\right]",
}
REG = {  # régression, taille 10.5
 "mae":  r"\mathrm{MAE} = \dfrac{1}{n}\sum_{i=1}^{n} \left| y_i - \hat{y}_i \right|",
 "mse":  r"\mathrm{MSE} = \dfrac{1}{n}\sum_{i=1}^{n} \left( y_i - \hat{y}_i \right)^2",
 "rmse": r"\mathrm{RMSE} = \sqrt{\mathrm{MSE}}",
 "mape": r"\mathrm{MAPE} = \dfrac{1}{n}\sum_{i=1}^{n} \left| \dfrac{y_i - \hat{y}_i}{y_i} \right|",
 "r2":   r"R^2 = 1 - \dfrac{\mathrm{MSE}}{\mathrm{Var}(y)}, \quad \mathrm{Var}(y) = \dfrac{1}{n}\sum_{i=1}^{n} \left( y_i - \bar{y} \right)^2",
}
out = sys.argv[1] if len(sys.argv) > 1 else "."
for eqs, size in ((CLS, 8.6), (REG, 10.5)):
    for name, tex in eqs.items():
        fig = plt.figure()
        fig.text(0, 0, f"${tex}$", fontsize=size, color=INK)
        fig.savefig(f"{out}/eq_{name}.svg", bbox_inches="tight", pad_inches=0.02, transparent=True)
        plt.close(fig)
print("ok", len(CLS) + len(REG))
