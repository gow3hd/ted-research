"""
Regenerates Professional_Pooling_Fixed.png with corrected terminology:
  WRONG: Onset / Nucleus / Coda  (these are phoneme-internal structural terms)
  RIGHT: Initial Third / Medial Third / Final Third  (reflects what the code actually does —
         equal temporal division of the syllable F0 contour)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUTPUT_PATH = Path(__file__).resolve().parent.parent.parent / "Professional_Pooling_Fixed.png"

# ── Synthetic F0 contour (Tone 2: rising) ─────────────────────────────────
t = np.linspace(0, 1, 300)
# Smooth rising contour with slight noise
f0 = 150 + 100 * t + 15 * np.sin(10 * np.pi * t) * np.exp(-4 * t)
f0 += np.random.RandomState(7).normal(0, 3, len(t))

fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor('#FAFAFA')
ax.set_facecolor('#FAFAFA')

# Shade the three equal thirds
third = len(t) // 3
regions = [
    (t[:third],          f0[:third],           '#E0F7FA', '#00838F', 'REGION 1:\nINITIAL THIRD'),
    (t[third:2*third],   f0[third:2*third],    '#FFFDE7', '#F9A825', 'REGION 2:\nMEDIAL THIRD'),
    (t[2*third:],        f0[2*third:],         '#F3E5F5', '#6A1B9A', 'REGION 3:\nFINAL THIRD'),
]

for (ts, fs, bg_col, line_col, label) in regions:
    ax.axvspan(ts[0], ts[-1], alpha=0.35, color=bg_col, zorder=0)
    mid_x = (ts[0] + ts[-1]) / 2
    ax.text(mid_x, 310, label, ha='center', va='center',
            fontsize=10, fontweight='bold', color=line_col)

# Dividing dashed lines
for x in [t[third], t[2*third]]:
    ax.axvline(x, color='#90A4AE', linestyle='--', lw=1.8, zorder=1)

# F0 contour
ax.plot(t, f0, color='#1A1A2E', lw=2, zorder=2, label='Extracted F0 Contour')

# Pooling annotations (mean ± std callouts)
for idx, (ts, fs, _, color, _) in enumerate(regions):
    mx, sx = np.mean(ts), np.std(ts)
    mf, sf = np.mean(fs), np.std(fs)
    y_tip = mf - 45
    ax.annotate('', xy=(mx, mf), xytext=(mx, y_tip),
                arrowprops=dict(arrowstyle='->', color=color, lw=1.5))
    ax.text(mx, y_tip - 8,
            f'Pool:\nMean: {mf:.0f}Hz\nStd: {sf:.0f}Hz',
            ha='center', va='top', fontsize=9, color='#212121',
            bbox=dict(facecolor='white', edgecolor=color, boxstyle='round,pad=0.3'))

ax.set_xlim(0, 1)
ax.set_ylim(70, 340)
ax.set_xlabel('Syllable Duration (normalised)', fontsize=12)
ax.set_ylabel('Frequency (Hz)', fontsize=12)
ax.set_title('Feature Engineering: Temporal Statistical Pooling Strategy\n'
             '(Syllable divided into three equal temporal thirds — not phoneme segments)',
             fontsize=12, fontweight='bold')
ax.legend(loc='upper left', fontsize=10)
ax.grid(axis='y', alpha=0.3)

# Footer note clarifying the terminology choice
fig.text(0.5, 0.01,
         'Note: "Initial/Medial/Final Third" refers to equal time divisions of the syllable '
         'F0 signal, NOT phonological Onset/Nucleus/Coda structure.',
         ha='center', fontsize=8, color='#546E7A', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig(str(OUTPUT_PATH), dpi=200, bbox_inches='tight')
print(f"✅ Saved corrected pooling figure to: {OUTPUT_PATH}")
