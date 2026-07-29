import matplotlib.pyplot as plt
import numpy as np

# --- EXACT DATA FROM YOUR FINAL OUTPUT ---
labels = ['Q1: Sales By Category', 'Q2: Sales By Region']

# times (System OFF)
baseline_times = [1.3944, 2.3035]

# times (System ON)
view_times = [1.2085, 0.0399]

x = np.arange(len(labels))
width = 0.35

fig, ax = plt.subplots(figsize=(8, 6))

rects1 = ax.bar(x - width/2, baseline_times, width, label='Baseline (System OFF)', color='#ff6b6b') # Light Red
rects2 = ax.bar(x + width/2, view_times, width, label='AI_View (System ON)', color='#51cf66') # Light Green

ax.set_ylabel('Query Latency (Seconds)', fontsize=12)
ax.set_title('Impact of Predictive Materialization on Query Latency', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=11)
ax.legend(fontsize=11)

ax.set_axisbelow(True)
ax.yaxis.grid(color='gray', linestyle='dashed', alpha=0.3)

def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.4f}s',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontweight='bold', fontsize=9)

autolabel(rects1)
autolabel(rects2)

# --- SPEEDUP ANNOTATION ---
speedup = baseline_times[1] / view_times[1]

ax.annotate(f'{speedup:.0f}x Speedup!', 
            xy=(1 + width/2, view_times[1]), 
            xytext=(1 + width/2, 1.5),
            arrowprops=dict(facecolor='blue', shrink=0.05, width=2, headwidth=8),
            ha='center', fontsize=12, fontweight='bold', color='blue')

fig.tight_layout()

output_file = 'latency_comparison.png'
plt.savefig(output_file, dpi=300)
print(f"Graph saved as {output_file} with {speedup:.1f}x speedup.")
plt.show()