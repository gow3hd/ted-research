import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import textwrap

# ==========================================
# 1. CONFIGURATION
# ==========================================
FIG_WIDTH, FIG_HEIGHT = 8, 9 
BG_COLOR = "#FFFFFF"

COLORS = {
    'phase1': '#E3F2FD', # Light Blue
    'phase2': '#E8F5E9', # Light Green
    'phase3': '#FFF3E0', # Light Orange
    'box_data': '#FFFFFF',
    'box_process': '#2C3E50',
    'box_model': '#8E44AD',
    'text_dark': '#000000',
    'text_light': '#FFFFFF',
    'arrow': '#34495E'
}

fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
ax.set_xlim(0, 8)
ax.set_ylim(0, 9)
ax.axis('off')
fig.patch.set_facecolor(BG_COLOR)

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================
def wrap_text(text, width=15):
    return "\n".join(textwrap.wrap(text, width=width))

def draw_phase_bg(x, y, w, h, color, label):
    # Main Background Box
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", 
                          linewidth=0, facecolor=color, zorder=0)
    ax.add_patch(rect)
    
    # Vertical Header Bar (Left Side) - Widened to 1.0 to contain text
    header_w = 1.0 
    header_rect = FancyBboxPatch((x, y), header_w, h, boxstyle="round,pad=0.1", 
                                 linewidth=0, facecolor='black', alpha=0.1, zorder=1)
    ax.add_patch(header_rect)
    
    # Vertical Text Label - Split onto two lines (\n) for better fit
    # Centered at x + 0.5 (half of 1.0)
    ax.text(x + 0.5, y + h/2, label, fontsize=10, fontweight='bold', 
            color=COLORS['text_dark'], alpha=0.8, zorder=2, rotation=90, ha='center', va='center')

def draw_node(x, y, w, h, text, type='process', subtext=None):
    shadow = FancyBboxPatch((x+0.05, y-0.05), w, h, boxstyle="round,pad=0.02", 
                            facecolor='#BDC3C7', zorder=2)
    ax.add_patch(shadow)
    
    bg_col = COLORS['box_process'] if type == 'process' else COLORS['box_data']
    if type == 'model': bg_col = COLORS['box_model']
    
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", 
                          linewidth=1, edgecolor='#34495E', facecolor=bg_col, zorder=3)
    ax.add_patch(rect)
    
    txt_col = COLORS['text_light'] if type in ['process', 'model'] else COLORS['text_dark']
    wrap_w = 14 if w < 2.5 else 20
    wrapped_text = wrap_text(text, width=wrap_w)
    
    ax.text(x + w/2, y + h/2 + (0.1 if subtext else 0), wrapped_text, 
            ha='center', va='center', fontsize=9, fontweight='bold', color=txt_col, zorder=10)
    
    if subtext:
        wrapped_sub = wrap_text(subtext, width=18)
        ax.text(x + w/2, y + h/2 - 0.2, wrapped_sub, 
                ha='center', va='center', fontsize=7, color=txt_col, alpha=0.9, zorder=10)

def draw_arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=COLORS['arrow'], lw=1.5), zorder=5)

def draw_step_arrow(x1, y1, x2, y2, mid_x=None, mid_y=None):
    if mid_y: 
        path_x = [x1, x1, x2, x2]
        path_y = [y1, mid_y, mid_y, y2]
    elif mid_x: 
        path_x = [x1, mid_x, mid_x, x2]
        path_y = [y1, y1, y2, y2]
    else: 
        mid_x = (x1 + x2) / 2
        path_x = [x1, mid_x, mid_x, x2]
        path_y = [y1, y1, y2, y2]

    ax.plot(path_x[:-1], path_y[:-1], color=COLORS['arrow'], lw=1.5, zorder=5)
    ax.annotate("", xy=(x2, y2), xytext=(path_x[-2], path_y[-2]),
                arrowprops=dict(arrowstyle="->", color=COLORS['arrow'], lw=1.5), zorder=5)

# ==========================================
# 3. DRAWING
# ==========================================

# --- PHASE 1 (Top) ---
# Note: Added \n to title to keep it short
draw_phase_bg(0.2, 7.0, 7.5, 1.8, COLORS['phase1'], "PHASE 1:\nEMPIRICAL STATS")

# Nodes (Shifted right to x=1.5 due to wider sidebar)
draw_node(1.5, 7.2, 2.5, 0.8, "LATIC Corpus", type='data')
draw_node(5.0, 7.2, 2.5, 0.8, "Confusion Matrix", type='data', subtext="P(Error)")

# Arrow
draw_arrow(4.0, 7.6, 5.0, 7.6)

# --- PHASE 2 (Middle) ---
draw_phase_bg(0.2, 3.2, 7.5, 3.5, COLORS['phase2'], "PHASE 2:\nGENERATION PIPELINE")

# Left Stack (Shifted to x=1.5)
draw_node(1.5, 5.6, 2.5, 0.7, "Stochastic Injection", type='process')
draw_node(1.5, 4.6, 2.5, 0.7, "Piper TTS + Phase Vocoder", type='process', subtext="(Speaker Profile)")
draw_node(1.5, 3.6, 2.5, 0.7, "WORLD Vocoder F0 Mod.", type='process', subtext="(Tone Error Injection)")

# Right Node
draw_node(5.0, 4.4, 2.5, 1.0, "Synthetic Dataset", type='data')

# Arrows
draw_step_arrow(6.25, 7.2, 2.75, 6.3, mid_y=6.8) # Matrix to Injection
draw_arrow(2.75, 5.6, 2.75, 5.3) # Injection -> TTS
draw_arrow(2.75, 4.6, 2.75, 4.3) # TTS -> DSP
draw_step_arrow(4.0, 3.95, 5.0, 4.9, mid_x=4.5) # DSP -> Dataset

# --- PHASE 3 (Bottom) ---
draw_phase_bg(0.2, 0.2, 7.5, 2.8, COLORS['phase3'], "PHASE 3:\nMODEL COMPARISON")

# Left Branch
draw_node(1.3, 1.8, 3.0, 0.7, "Baseline Model", type='model')
draw_node(1.3, 0.8, 3.0, 0.7, "CNN-LSTM", type='process', subtext="(Explicit Features)")

# Right Branch
draw_node(4.7, 1.8, 3.0, 0.7, "SSL Model", type='model')
draw_node(4.7, 0.8, 3.0, 0.7, "HuBERT + LoRA", type='process', subtext="(Implicit Features)")

# Arrows
ax.plot([6.25, 6.25], [4.4, 2.9], color=COLORS['arrow'], lw=1.5, zorder=5) # Dataset Down
draw_step_arrow(6.25, 2.9, 2.8, 2.5, mid_y=2.9) # To Baseline
draw_step_arrow(6.25, 2.9, 6.2, 2.5, mid_y=2.9) # To SSL

draw_arrow(2.8, 1.8, 2.8, 1.5)
draw_arrow(6.2, 1.8, 6.2, 1.5)

# ==========================================
# 4. EXPORT
# ==========================================
plt.tight_layout()
plt.savefig("Pipeline_Final_NoOverflow.png", dpi=300, bbox_inches='tight')
plt.show()