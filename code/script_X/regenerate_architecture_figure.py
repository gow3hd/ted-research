"""
Regenerates Professional_Architecture.png with corrected labels:
  - Baseline (A): Input dim is 252 per SYLLABLE (after temporal pooling), not 42 per frame
  - SSL (B):      16kHz raw waveform into HuBERT/Wav2Vec2 + LoRA + CTC Head
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUTPUT_PATH = Path(__file__).resolve().parent.parent.parent / "Professional_Architecture.png"

fig, axes = plt.subplots(1, 2, figsize=(14, 8))
fig.patch.set_facecolor('#F8F9FA')

COLORS = {
    'input':    '#1976D2',   # deep blue
    'process':  '#43A047',   # green
    'special':  '#EF6C00',   # orange
    'output':   '#8E24AA',   # purple
    'lora_w':   '#B71C1C',   # dark red (frozen)
    'lora_ab':  '#D32F2F',   # red (trainable)
    'text':     '#FFFFFF',
    'title':    '#212121',
}

def draw_box(ax, x, y, w, h, label, sublabel=None, color='#43A047', fontsize=10):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                         linewidth=1.5, edgecolor='#37474F',
                         facecolor=color, zorder=3)
    ax.add_patch(box)
    ty = y + h / 2 + (0.08 if sublabel else 0)
    ax.text(x + w / 2, ty, label, ha='center', va='center',
            fontsize=fontsize, fontweight='bold', color=COLORS['text'], zorder=4)
    if sublabel:
        ax.text(x + w / 2, y + h / 2 - 0.12, sublabel, ha='center', va='center',
                fontsize=8, color=COLORS['text'], alpha=0.9, zorder=4)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color='#455A64', lw=1.8), zorder=5)


# ── Panel A: Baseline CNN-LSTM ─────────────────────────────────────────────
ax = axes[0]
ax.set_xlim(0, 4); ax.set_ylim(0, 9); ax.axis('off')
ax.set_title('A) Baseline Model (Explicit Features)', fontsize=13,
             fontweight='bold', color=COLORS['title'], pad=10)

# Boxes (bottom-up layout, y increases upward)
draw_box(ax, 0.5, 7.2, 3, 0.8,
         'Input: MFCC + F0',
         '252-dim per syllable\n(13 MFCCs + F0 × Static/Δ/ΔΔ, temporally pooled)',
         color=COLORS['input'], fontsize=9)
draw_box(ax, 0.5, 5.9, 3, 0.8, '1D CNN', 'Local Context (kernel=3)', color=COLORS['process'])
draw_box(ax, 0.5, 4.6, 3, 0.8, 'Bi-Directional LSTM', 'Sequence Modeling', color=COLORS['process'])
draw_box(ax, 0.5, 3.3, 3, 0.8,
         'Temporal Statistical Pooling',
         'Mean + Std over Initial / Medial / Final Third',
         color=COLORS['special'], fontsize=9)
draw_box(ax, 0.5, 2.0, 3, 0.8, 'Softmax Output', 'Correct vs Error (binary)', color=COLORS['output'])

# Arrows
for y_start, y_end in [(7.2, 6.7), (5.9, 5.4), (4.6, 4.1), (3.3, 2.8)]:
    arrow(ax, 2.0, y_start, 2.0, y_end)

# Note box at bottom
ax.text(2.0, 1.3,
        'Feature dim: 42 raw per frame → 252 per syllable\n'
        'after pooling (42 × 2 stats × 3 segments)',
        ha='center', va='center', fontsize=8, color='#37474F',
        bbox=dict(facecolor='#E3F2FD', edgecolor='#1976D2', boxstyle='round,pad=0.3'))


# ── Panel B: SSL (HuBERT / Wav2Vec2) + LoRA ───────────────────────────────
ax = axes[1]
ax.set_xlim(0, 5); ax.set_ylim(0, 9); ax.axis('off')
ax.set_title('B) SSL Model (Implicit Features)', fontsize=13,
             fontweight='bold', color=COLORS['title'], pad=10)

draw_box(ax, 0.5, 7.2, 4, 0.8,
         'Input: Raw Waveform', '16 kHz Audio',
         color='#37474F', fontsize=10)

# Transformer block region
tb_rect = FancyBboxPatch((0.3, 4.0), 4.4, 2.9,
                          boxstyle="round,pad=0.1",
                          linewidth=1, edgecolor='#90A4AE',
                          facecolor='#ECEFF1', zorder=1)
ax.add_patch(tb_rect)
ax.text(4.5, 5.45, 'Transformer Block\n(Repeated)', fontsize=7.5,
        color='#546E7A', ha='left', va='center', zorder=2)

# LoRA components inside transformer block
draw_box(ax, 0.6, 4.8, 1.3, 1.2, 'W₀', 'Frozen\nWeights', color='#607D8B', fontsize=9)
draw_box(ax, 2.1, 5.2, 0.8, 0.8, 'A', '', color=COLORS['lora_ab'], fontsize=12)
draw_box(ax, 3.1, 5.2, 0.8, 0.8, 'B', '', color=COLORS['lora_ab'], fontsize=12)
ax.text(2.97, 5.60, '×', ha='center', va='center', fontsize=13, color='#212121', zorder=5)

# Arrow: W0 + BA -> output
ax.annotate('', xy=(2.5, 4.4), xytext=(1.25, 4.8),
            arrowprops=dict(arrowstyle='->', color='#455A64', lw=1.5), zorder=5)
ax.annotate('', xy=(2.5, 4.4), xytext=(3.5, 5.2),
            arrowprops=dict(arrowstyle='->', color='#455A64', lw=1.5), zorder=5)

eq_box = FancyBboxPatch((1.4, 4.05), 2.2, 0.5,
                         boxstyle="round,pad=0.05",
                         linewidth=1.5, edgecolor=COLORS['lora_ab'],
                         facecolor='#FFEBEE', zorder=3)
ax.add_patch(eq_box)
ax.text(2.5, 4.30, 'W_new = W₀ + (B × A)', ha='center', va='center',
        fontsize=9, fontweight='bold', color=COLORS['lora_ab'], zorder=4)

draw_box(ax, 0.5, 2.5, 4, 0.8,
         'CTC Head', 'Greedy CTC Decoding → Tone Sequence',
         color=COLORS['output'], fontsize=9)

arrow(ax, 2.5, 7.2, 2.5, 6.9)   # input → transformer
arrow(ax, 2.5, 4.0, 2.5, 3.3)   # transformer → CTC

plt.tight_layout(pad=2.0)
plt.savefig(str(OUTPUT_PATH), dpi=200, bbox_inches='tight')
print(f"✅ Saved corrected architecture figure to: {OUTPUT_PATH}")
