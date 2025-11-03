import matplotlib.pyplot as plt
import numpy as np

endpoints = ['/hello', '/user/1', '/aggregation']

# Elixir app results
elixir_rps = [78776.83, 22496.26, 6868.86]
elixir_latency_avg = [6.06, 10.63, 34.72]
elixir_latency_max = [275.72, 70.72, 120.03]
elixir_transfer = [32.30, 12.01, 89.12]

# Python app results
python_rps = [9601.61, 5095.23, 1511.63]
python_latency_avg = [24.84, 47.25, 182.48]
python_latency_max = [57.56, 358.26, 1960.00]
python_transfer = [1.26, 1.25, 19.18]

fig, axes = plt.subplots(2, 2, figsize=(15, 12))
fig.suptitle('Elixir vs Python API Performance Comparison', fontsize=16, fontweight='bold')

elixir_color = '#4e2a84'
python_color = '#3776ab'

ax1 = axes[0, 0]
x = np.arange(len(endpoints))
width = 0.35
bars1 = ax1.bar(x - width/2, elixir_rps, width, label='Elixir', color=elixir_color, alpha=0.8)
bars2 = ax1.bar(x + width/2, python_rps, width, label='Python', color=python_color, alpha=0.8)

ax1.set_ylabel('Requests/sec', fontweight='bold')
ax1.set_title('Throughput (Requests per Second)', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(endpoints)
ax1.legend()
ax1.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}',
                ha='center', va='bottom', fontsize=9)

ax2 = axes[0, 1]
bars1 = ax2.bar(x - width/2, elixir_latency_avg, width, label='Elixir', color=elixir_color, alpha=0.8)
bars2 = ax2.bar(x + width/2, python_latency_avg, width, label='Python', color=python_color, alpha=0.8)

ax2.set_ylabel('Latency (ms)', fontweight='bold')
ax2.set_title('Average Latency', fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(endpoints)
ax2.legend()
ax2.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=9)

ax3 = axes[1, 0]
bars1 = ax3.bar(x - width/2, elixir_latency_max, width, label='Elixir', color=elixir_color, alpha=0.8)
bars2 = ax3.bar(x + width/2, python_latency_max, width, label='Python', color=python_color, alpha=0.8)

ax3.set_ylabel('Latency (ms)', fontweight='bold')
ax3.set_title('Maximum Latency', fontweight='bold')
ax3.set_xticks(x)
ax3.set_xticklabels(endpoints)
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=9)

ax4 = axes[1, 1]
ratios = [e/p for e, p in zip(elixir_rps, python_rps)]
bars = ax4.bar(x, ratios, color='#2ecc71', alpha=0.8)

ax4.set_ylabel('Performance Ratio (Elixir/Python)', fontweight='bold')
ax4.set_title('Throughput Performance Ratio', fontweight='bold')
ax4.set_xticks(x)
ax4.set_xticklabels(endpoints)
ax4.axhline(y=1, color='r', linestyle='--', alpha=0.5, label='Equal Performance')
ax4.legend()
ax4.grid(axis='y', alpha=0.3)

for bar in bars:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.1f}x',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('benchmark_comparison.png', dpi=300, bbox_inches='tight')
plt.show()

fig2, axes2 = plt.subplots(1, 2, figsize=(15, 6))
fig2.suptitle('Additional Performance Metrics', fontsize=16, fontweight='bold')

ax5 = axes2[0]
bars1 = ax5.bar(x - width/2, elixir_transfer, width, label='Elixir', color=elixir_color, alpha=0.8)
bars2 = ax5.bar(x + width/2, python_transfer, width, label='Python', color=python_color, alpha=0.8)

ax5.set_ylabel('Transfer Rate (MB/sec)', fontweight='bold')
ax5.set_title('Data Transfer Rate', fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(endpoints)
ax5.legend()
ax5.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=9)

ax6 = axes2[1]
ax6.axis('tight')
ax6.axis('off')

summary_data = [
    ['Metric', 'Elixir', 'Python', 'Ratio'],
    ['Avg RPS', f'{np.mean(elixir_rps):.0f}', f'{np.mean(python_rps):.0f}', 
     f'{np.mean(elixir_rps)/np.mean(python_rps):.1f}x'],
    ['Avg Latency (ms)', f'{np.mean(elixir_latency_avg):.1f}', 
     f'{np.mean(python_latency_avg):.1f}', 
     f'{np.mean(python_latency_avg)/np.mean(elixir_latency_avg):.1f}x slower'],
    ['Max Latency (ms)', f'{np.max(elixir_latency_max):.1f}', 
     f'{np.max(python_latency_max):.1f}', 
     f'{np.max(python_latency_max)/np.max(elixir_latency_max):.1f}x worse'],
]

table = ax6.table(cellText=summary_data, loc='center', cellLoc='center')
table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1, 2.5)

for i in range(4):
    table[(0, i)].set_facecolor('#34495e')
    table[(0, i)].set_text_props(weight='bold', color='white')

for i in range(1, len(summary_data)):
    for j in range(4):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#ecf0f1')

ax6.set_title('Performance Summary', fontweight='bold', pad=20)

plt.tight_layout()
plt.savefig('benchmark_summary.png', dpi=300, bbox_inches='tight')
plt.show()

print("\n" + "="*60)
print("PERFORMANCE BENCHMARK SUMMARY")
print("="*60)
print("\nEndpoint Performance Comparison:")
print("-" * 60)
for i, endpoint in enumerate(endpoints):
    print(f"\n{endpoint}:")
    print(f"  Requests/sec:  Elixir: {elixir_rps[i]:>10,.2f}  |  Python: {python_rps[i]:>10,.2f}  |  Ratio: {elixir_rps[i]/python_rps[i]:.1f}x")
    print(f"  Avg Latency:   Elixir: {elixir_latency_avg[i]:>10.2f}ms |  Python: {python_latency_avg[i]:>10.2f}ms |  Ratio: {python_latency_avg[i]/elixir_latency_avg[i]:.1f}x")
    print(f"  Max Latency:   Elixir: {elixir_latency_max[i]:>10.2f}ms |  Python: {python_latency_max[i]:>10.2f}ms |  Ratio: {python_latency_max[i]/elixir_latency_max[i]:.1f}x")

print("\n" + "="*60)
print("OVERALL AVERAGES")
print("="*60)
print(f"Average RPS:      Elixir: {np.mean(elixir_rps):>10,.2f}  |  Python: {np.mean(python_rps):>10,.2f}  |  Ratio: {np.mean(elixir_rps)/np.mean(python_rps):.1f}x")
print(f"Average Latency:  Elixir: {np.mean(elixir_latency_avg):>10.2f}ms |  Python: {np.mean(python_latency_avg):>10.2f}ms |  Ratio: {np.mean(python_latency_avg)/np.mean(elixir_latency_avg):.1f}x")
print("="*60 + "\n")