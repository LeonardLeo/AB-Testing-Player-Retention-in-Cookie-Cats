"""Generate aggregate figures without player identifiers."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

COLORS = ["#35516e","#a35e39"]


def render(data, report, output):
    output = Path(output)
    plt.rcParams.update({"figure.facecolor":"#faf9f6","axes.facecolor":"#faf9f6",
        "axes.spines.top":False,"axes.spines.right":False,"font.size":11,
        "text.color":"#273341","axes.labelcolor":"#273341","axes.titleweight":"normal"})
    fig,axs=plt.subplots(1,2,figsize=(10,4.6),layout="constrained")
    for ax,(key,outcome) in zip(axs,report["outcomes"].items()):
        groups=[outcome[g] for g in ("gate_30","gate_40")]
        rates=[g["rate"] for g in groups]
        error=[[r-g["ci"][0] for r,g in zip(rates,groups)],[g["ci"][1]-r for r,g in zip(rates,groups)]]
        bars=ax.bar(["Gate 30","Gate 40"],rates,color=COLORS,width=.52,yerr=error,capsize=4)
        ax.bar_label(bars,labels=[f"{r:.2%}" for r in rates],padding=8)
        ax.set_ylim(0,.55)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.set_title("Day 1 retention" if key=="retention_1" else "Day 7 retention",loc="left")
        ax.set_ylabel("Share of assigned players")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    fig.suptitle("Retention by gate position | 95% Wilson intervals",fontsize=15,x=.03,ha="left")
    fig.savefig(output/"retention_rates.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4.2),layout="constrained")
    margin=report["outcomes"]["retention_1"]["practical_margin_pp"]
    ax.axvspan(-margin,margin,color="#e9e4d9",label="Illustrative practical margin")
    ax.axvline(0,color="#777777",linewidth=1)
    for y,(key,v) in zip([1,0],report["outcomes"].items()):
        d=v["difference"]*100;lo,hi=[x*100 for x in v["difference_ci"]]
        ax.errorbar(d,y,xerr=[[d-lo],[hi-d]],fmt="o",color=COLORS[0],capsize=5,markersize=8)
        ax.text(hi+.09,y+.13,f"{d:+.2f} pp",fontsize=10)
    ax.set_yticks([1,0],["Day 1","Day 7"]);ax.set_ylim(-.5,1.5)
    ax.set_xlabel("Gate 40 minus gate 30 (percentage points)")
    ax.set_title("Estimated change in retention",loc="left",fontsize=15)
    ax.legend(loc="lower right",frameon=False)
    fig.savefig(output/"retention_effects.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4.8),layout="constrained")
    for group,color in zip(("gate_30","gate_40"),COLORS):
        vals=np.sort(data.loc[data.version==group,"sum_gamerounds"].to_numpy())
        thresholds=np.unique(np.r_[0,np.geomspace(1,1000,120).astype(int)])
        share=(len(vals)-np.searchsorted(vals,thresholds,side="left"))/len(vals)
        ax.step(thresholds,share,where="post",label=group.replace("_"," ").title(),color=color,linewidth=2)
    ax.set_xscale("symlog",linthresh=1);ax.set_xlim(0,1000);ax.set_ylim(0,1.02)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set(xlabel="Game rounds (logarithmic scale above 1)",ylabel="Share playing at least this many rounds")
    ax.set_title("Distribution of gameplay across all assigned players",loc="left",fontsize=15)
    ax.legend(frameon=False);ax.grid(alpha=.15)
    fig.savefig(output/"gameplay_distribution.png",dpi=160);plt.close(fig)
