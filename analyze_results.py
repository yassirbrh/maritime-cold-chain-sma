import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv("results/summary.csv")
history = pd.read_csv("results/convergence.csv")

output = Path("results/figures")
output.mkdir(exist_ok=True)

colors = {
    "S1": "#64748b",
    "S2": "#dc2626",
    "S3": "#2563eb",
    "S4": "#16a34a"
}

def save(fig, name):
    fig.tight_layout()
    fig.savefig(output / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(output / f"{name}.png", dpi=300,
                bbox_inches="tight")
    plt.close(fig)


# Figure 1 : Global utility
for condition in ["normal", "scarcity", "failure"]:

    fig, ax = plt.subplots(figsize=(7, 4))

    for scenario in ["S1", "S2", "S3", "S4"]:
        data = df[
            (df.condition == condition)
            & (df.scenario == scenario)
        ]

        ax.plot(data.step, data.global_utility,
                label=scenario, color=colors[scenario],
                linestyle="--" if scenario == "S4" else "-",
                marker="o", markersize=3)

    if condition == "failure":
        ax.axvline(6, color="gray", linestyle=":")

    ax.set_xlabel("Simulation hour")
    ax.set_ylabel("Global utility")
    ax.legend()
    ax.grid(alpha=0.25)

    save(fig, f"utility_{condition}")


# Figure 2 : Communication loss
fig, ax = plt.subplots(figsize=(7, 4))

for condition in ["scarcity", "loss"]:
    data = df[
        (df.condition == condition)
        & (df.scenario == "S3")
    ]

    ax.plot(data.step, data.global_utility,
            marker="o", label=condition)

ax.set_xlabel("Simulation hour")
ax.set_ylabel("Global utility")
ax.legend()
ax.grid(alpha=0.25)
save(fig, "communication_loss")


# Figure 3 : Consensus convergence
data = history[
    (history.condition == "scarcity")
    & (history.step == 0)
]

fig, axes = plt.subplots(2, 1, figsize=(7, 5))

axes[0].plot(data.iteration, data["lambda"])
axes[0].set_ylabel("Scarcity price")

axes[1].plot(data.iteration, data.demand, label="Demand")
axes[1].plot(data.iteration, data.capacity,
             linestyle="--", label="Capacity")
axes[1].set_ylabel("Power (kW)")
axes[1].set_xlabel("Iteration")
axes[1].legend()

save(fig, "consensus_convergence")


# Tableau des métriques
table = df.groupby(["condition", "scenario"]).agg(
    energy_kwh=("energy_kwh", "sum"),
    weighted_violation=("weighted_violation", "sum"),
    violation_hours=("violation_hours", "sum"),
    mean_utility=("global_utility", "mean"),
    final_utility=("global_utility", "last"),
    jain_index=("jain_index", "mean"),
    poa=("poa", "mean"),
    iterations=("iterations", "mean"),
    dropped_messages=("dropped_messages", "max")
).round(4)

table.to_csv("results/metrics_summary.csv")

print(table.to_string())
print("\nFIGURES GENERATED SUCCESSFULLY")
