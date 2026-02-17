import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import os

OUT = "/home/claude/figures"
os.makedirs(OUT, exist_ok=True)

DARK_BG   = "#0d0d0d"
GREEN     = "#00ff41"
DIM_GREEN = "#006622"
RED       = "#ff2244"
YELLOW    = "#ffdd00"
GREY      = "#444444"
WHITE     = "#e8e8e8"
BLUE      = "#2288ff"
ORANGE    = "#ff8800"

# =============================================================================
# FIGURE 1 — Radar Sweep Polar Plot (simulated detections)
# =============================================================================
fig1 = plt.figure(figsize=(9, 7), facecolor=DARK_BG)
ax1 = fig1.add_subplot(111, projection='polar', facecolor=DARK_BG)

# Radar active sweep zone: 15 to 165 degrees
sweep_start = np.radians(15)
sweep_end   = np.radians(165)
theta_zone  = np.linspace(sweep_start, sweep_end, 300)

# Shade the sweep zone
ax1.fill_between(theta_zone, 0, 40, color=DIM_GREEN, alpha=0.12, zorder=1)

# Range rings
for r in [10, 20, 30, 40]:
    ring = np.linspace(sweep_start, sweep_end, 300)
    ax1.plot(ring, [r]*300, color=DIM_GREEN, linewidth=0.8, linestyle='--', zorder=2)
    ax1.text(np.radians(170), r, f"{r} cm", color=DIM_GREEN,
             fontsize=8, va='center', fontfamily='monospace')

# Radial grid lines at 30-degree intervals
for angle_deg in [30, 60, 90, 120, 150]:
    a = np.radians(angle_deg)
    ax1.plot([a, a], [0, 40], color=DIM_GREEN, linewidth=0.6, zorder=2)

# Simulated detections
detections = [
    (52,  14, False),
    (53,  13, False),
    (78,  22, False),
    (90,   9, True),   # locked target
    (91,   8, True),
    (110, 31, False),
    (133, 17, False),
]

for ang_deg, dist, locked in detections:
    a = np.radians(ang_deg)
    color  = RED if locked else GREEN
    glow   = RED if locked else DIM_GREEN
    # Outer glow
    ax1.scatter(a, dist, s=220, color=glow,   alpha=0.25, zorder=4)
    # Mid ring
    ax1.scatter(a, dist, s=90,  color=color,  alpha=0.6,  zorder=5)
    # Core dot
    ax1.scatter(a, dist, s=30,  color=WHITE,  alpha=0.9,  zorder=6)
    # Label
    offset_a = a + np.radians(4)
    ax1.text(offset_a, dist + 2.5, f"{dist} cm",
             color=YELLOW, fontsize=7.5, fontfamily='monospace', zorder=7)

# Current sweep line at 90 degrees (locked position)
sweep_angle = np.radians(90)
ax1.plot([sweep_angle, sweep_angle], [0, 40],
         color=GREEN, linewidth=2.2, zorder=8, label='Sweep line')
# Trail lines
for offset, alpha in [(2, 0.45), (4, 0.2)]:
    for sign in [1, -1]:
        ax1.plot([sweep_angle + np.radians(sign*offset),
                  sweep_angle + np.radians(sign*offset)],
                 [0, 40], color=GREEN, linewidth=1, alpha=alpha, zorder=7)

# Axis styling
ax1.set_theta_zero_location('W')   # 0 deg at left  (matches Processing convention)
ax1.set_theta_direction(1)          # counter-clockwise
ax1.set_thetamin(0)
ax1.set_thetamax(180)
ax1.set_ylim(0, 44)
ax1.set_yticks([])
ax1.set_xticks(np.radians([15, 30, 60, 90, 120, 150, 165]))
ax1.set_xticklabels(['15°','30°','60°','90°','120°','150°','165°'],
                     color=GREEN, fontsize=9, fontfamily='monospace')
ax1.tick_params(colors=GREEN)
ax1.spines['polar'].set_color(DIM_GREEN)
ax1.grid(False)

# Legend
locked_patch  = mpatches.Patch(color=RED,   label='Locked target')
detect_patch  = mpatches.Patch(color=GREEN, label='Detected object')
sweep_line    = plt.Line2D([0],[0], color=GREEN, linewidth=2, label='Sweep line')
ax1.legend(handles=[locked_patch, detect_patch, sweep_line],
           loc='lower left', bbox_to_anchor=(0.0, -0.05),
           facecolor=DARK_BG, edgecolor=DIM_GREEN,
           labelcolor=WHITE, fontsize=9)

fig1.suptitle('Radar Sweep — Simulated Detections (15°–165°)',
              color=GREEN, fontsize=13, fontweight='bold',
              fontfamily='monospace', y=1.01)

fig1.savefig(f"{OUT}/radar_sweep_polar.png",
             dpi=150, bbox_inches='tight', facecolor=DARK_BG)
plt.close(fig1)
print("Saved: radar_sweep_polar.png")


# =============================================================================
# FIGURE 2 — System Architecture Block Diagram
# =============================================================================
fig2, ax2 = plt.subplots(figsize=(13, 6), facecolor=DARK_BG)
ax2.set_facecolor(DARK_BG)
ax2.set_xlim(0, 13)
ax2.set_ylim(0, 6)
ax2.axis('off')

def draw_block(ax, x, y, w, h, label, sublabel="", color=GREEN, text_color=DARK_BG):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.08",
                         facecolor=color, edgecolor=WHITE,
                         linewidth=1.2, zorder=3)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2 + (0.15 if sublabel else 0),
            label, ha='center', va='center',
            color=text_color, fontsize=9.5,
            fontweight='bold', fontfamily='monospace', zorder=4)
    if sublabel:
        ax.text(x + w/2, y + h/2 - 0.22,
                sublabel, ha='center', va='center',
                color=text_color, fontsize=7.5,
                fontfamily='monospace', zorder=4, alpha=0.85)

def draw_arrow(ax, x1, y1, x2, y2, label="", color=GREEN):
    ax.annotate("",
                xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=1.6, mutation_scale=14),
                zorder=2)
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx, my + 0.18, label, ha='center', va='bottom',
                color=YELLOW, fontsize=7.5, fontfamily='monospace', zorder=5)

# --- Row 1: Hardware layer ---
# HC-SR04
draw_block(ax2, 0.3, 3.8, 2.0, 1.1, "HC-SR04", "Ultrasonic Sensor", color="#003311", text_color=GREEN)
# Arduino
draw_block(ax2, 3.2, 3.8, 2.2, 1.1, "Arduino", "Firmware", color=GREEN, text_color=DARK_BG)
# Radar Servo
draw_block(ax2, 6.4, 4.5, 1.9, 1.0, "Radar Servo", "Pin 12", color="#003311", text_color=GREEN)
# Laser Servo
draw_block(ax2, 6.4, 3.2, 1.9, 1.0, "Laser Servo", "Pin 6", color="#003311", text_color=GREEN)
# Laser Module
draw_block(ax2, 9.0, 3.2, 1.9, 1.0, "Laser Module", "Pin 7", color="#440000", text_color=RED)

# --- Row 2: Software layer ---
draw_block(ax2, 3.2, 1.2, 2.2, 1.1, "Serial Bus", "115200 baud", color=GREY, text_color=WHITE)
draw_block(ax2, 6.4, 1.2, 2.2, 1.1, "Processing UI", "Radar_UI.pde", color=BLUE, text_color=WHITE)
draw_block(ax2, 9.6, 1.2, 2.2, 1.1, "Display", "1200×700 px", color="#002244", text_color=BLUE)

# --- Arrows hardware layer ---
draw_arrow(ax2, 2.3, 4.35, 3.2, 4.35, "Trig / Echo")
draw_arrow(ax2, 5.4, 4.6, 6.4, 4.95, "PWM")
draw_arrow(ax2, 5.4, 4.1, 6.4, 3.7,  "PWM")
draw_arrow(ax2, 8.3, 3.7, 9.0, 3.7,  "HIGH / LOW")

# --- Arrows software layer ---
draw_arrow(ax2, 4.3, 3.8, 4.3, 2.3,  "angle, dist.")
draw_arrow(ax2, 5.4, 1.75, 6.4, 1.75, "Serial string")
draw_arrow(ax2, 8.6, 1.75, 9.6, 1.75, "render")

# Lock-engage arrow (diagonal)
draw_arrow(ax2, 4.3, 3.8, 9.0, 3.55, "engageLaser()", color=RED)

# Labels
ax2.text(6.5, 5.75, "Hardware Layer", color=DIM_GREEN,
         fontsize=8, fontfamily='monospace', style='italic')
ax2.text(6.5, 0.75, "Software Layer", color="#2255aa",
         fontsize=8, fontfamily='monospace', style='italic')
ax2.axhline(3.0, color=GREY, linewidth=0.6, linestyle=':', xmin=0.02, xmax=0.98)

fig2.suptitle('System Architecture — Arduino Radar + Laser Lock-On',
              color=WHITE, fontsize=12, fontweight='bold',
              fontfamily='monospace')
fig2.savefig(f"{OUT}/system_architecture.png",
             dpi=150, bbox_inches='tight', facecolor=DARK_BG)
plt.close(fig2)
print("Saved: system_architecture.png")


# =============================================================================
# FIGURE 3 — Servo Sweep Timing with Lock Event
# =============================================================================
fig3, ax3 = plt.subplots(figsize=(11, 5), facecolor=DARK_BG)
ax3.set_facecolor(DARK_BG)

# Build the angle-vs-time trace
# Each full sweep covers 150 degrees @ 25ms/step = 3.75 s per half-sweep
step_ms   = 25
angles    = list(range(15, 166)) + list(range(165, 14, -1))  # one full cycle
t         = [i * step_ms / 1000.0 for i in range(len(angles))]  # seconds

# Simulate a lock event: target detected at angle=90 during second sweep
# Forward sweep: 15->165 (index 0..150), backward: 165->15 (index 151..300)
# Angle=90 in forward sweep → index 75
lock_idx   = 75
lock_end   = lock_idx + 28   # hold ~0.7 s

# Build full 2-cycle trace with a lock freeze inserted
t_full, a_full, phases = [], [], []
t_offset = 0.0

for cycle in range(2):
    for i, (ti, ai) in enumerate(zip(t, angles)):
        if cycle == 0 and i == lock_idx:
            # Insert lock plateau
            t_full.append(t_offset + ti)
            a_full.append(ai)
            phases.append('lock')
            for k in range(1, 29):
                t_full.append(t_offset + ti + k * 0.1)
                a_full.append(ai)
                phases.append('lock')
            t_offset += 28 * 0.1   # shift remaining time
        else:
            t_full.append(t_offset + ti)
            a_full.append(ai)
            phases.append('normal')

# Split into normal and locked segments for colouring
t_arr = np.array(t_full)
a_arr = np.array(a_full)
p_arr = np.array(phases)

# Plot normal sweep
mask_normal = p_arr == 'normal'
# Use masked approach: plot all, then overlay lock segment
ax3.plot(t_arr, a_arr, color=DIM_GREEN, linewidth=1.2, zorder=2)

# Overlay locked segment
mask_lock = p_arr == 'lock'
ax3.plot(t_arr[mask_lock], a_arr[mask_lock],
         color=RED, linewidth=3.5, zorder=3, label='Target locked (90°, laser active)')

# Shade lock region
t_lock = t_arr[mask_lock]
ax3.axvspan(t_lock[0], t_lock[-1], alpha=0.08, color=RED, zorder=1)
ax3.axvline(t_lock[0],  color=RED, linewidth=0.8, linestyle='--', zorder=4)
ax3.axvline(t_lock[-1], color=RED, linewidth=0.8, linestyle='--', zorder=4)

ax3.text(t_lock[0] + 0.05, 158,
         "LOCK", color=RED, fontsize=8.5, fontfamily='monospace', fontweight='bold')
ax3.text(t_lock[-1] + 0.05, 158,
         "RELEASE", color=RED, fontsize=8.5, fontfamily='monospace', fontweight='bold')

# Threshold line
ax3.axhline(90, color=YELLOW, linewidth=0.8, linestyle=':', alpha=0.5)
ax3.text(t_arr[-1] + 0.1, 90, '90°', color=YELLOW, fontsize=8,
         va='center', fontfamily='monospace')

# Sweep boundary lines
for boundary in [15, 165]:
    ax3.axhline(boundary, color=DIM_GREEN, linewidth=0.6, linestyle='--', alpha=0.4)
    ax3.text(t_arr[-1] + 0.1, boundary, f'{boundary}°', color=DIM_GREEN,
             fontsize=8, va='center', fontfamily='monospace')

# Styling
ax3.set_facecolor(DARK_BG)
ax3.set_xlabel('Time (s)', color=GREEN, fontfamily='monospace', fontsize=10)
ax3.set_ylabel('Servo Angle (degrees)', color=GREEN, fontfamily='monospace', fontsize=10)
ax3.tick_params(colors=GREEN, labelsize=9)
for spine in ax3.spines.values():
    spine.set_color(DIM_GREEN)
ax3.set_xlim(t_arr[0], t_arr[-1] + 0.5)
ax3.set_ylim(5, 175)
ax3.set_yticks([15, 30, 60, 90, 120, 150, 165])
ax3.yaxis.label.set_fontfamily('monospace')

legend = ax3.legend(facecolor=DARK_BG, edgecolor=DIM_GREEN,
                    labelcolor=WHITE, fontsize=9)
fig3.suptitle('Servo Sweep Timing — Forward/Backward Scan with Lock Event',
              color=WHITE, fontsize=12, fontweight='bold', fontfamily='monospace')
fig3.tight_layout()
fig3.savefig(f"{OUT}/servo_sweep_timing.png",
             dpi=150, bbox_inches='tight', facecolor=DARK_BG)
plt.close(fig3)
print("Saved: servo_sweep_timing.png")


# =============================================================================
# FIGURE 4 — HC-SR04 Pulse Timing Diagram
# =============================================================================
fig4, axes = plt.subplots(2, 1, figsize=(11, 5.5),
                           facecolor=DARK_BG, sharex=True)
fig4.subplots_adjust(hspace=0.1)

for ax in axes:
    ax.set_facecolor(DARK_BG)
    for spine in ax.spines.values():
        spine.set_color(DIM_GREEN)
    ax.tick_params(colors=GREEN, labelsize=8.5)
    ax.set_ylim(-0.3, 1.5)
    ax.set_yticks([0, 1])
    ax.yaxis.set_tick_params(labelsize=8)

ax_trig, ax_echo = axes

# --- Time axis (microseconds) ---
t_us = np.linspace(0, 23000, 50000)

# TRIG signal: 2 µs LOW stabilize, 10 µs HIGH pulse
trig = np.zeros_like(t_us)
trig[(t_us >= 2) & (t_us < 12)] = 1.0

# ECHO signal: starts shortly after trig falls, duration proportional to distance
# distance = 15 cm → roundtrip = 30 cm / 34000 cm·s⁻¹ = ~882 µs
echo_start = 460    # µs (sensor processing delay)
echo_end   = echo_start + 882   # ~882 µs for 15 cm
echo = np.zeros_like(t_us)
echo[(t_us >= echo_start) & (t_us < echo_end)] = 1.0

# Plot
ax_trig.step(t_us, trig, where='post', color=GREEN, linewidth=1.8)
ax_trig.fill_between(t_us, 0, trig, step='post', alpha=0.15, color=GREEN)
ax_echo.step(t_us, echo, where='post', color=ORANGE, linewidth=1.8)
ax_echo.fill_between(t_us, 0, echo, step='post', alpha=0.15, color=ORANGE)

# Annotations — TRIG
ax_trig.annotate('', xy=(12, 1.25), xytext=(2, 1.25),
                  arrowprops=dict(arrowstyle='<->', color=YELLOW, lw=1.2))
ax_trig.text(7, 1.32, '10 µs pulse', ha='center', va='bottom',
             color=YELLOW, fontsize=8, fontfamily='monospace')
ax_trig.text(1, 0.55, 'LOW\n(2 µs)', ha='center', va='center',
             color=WHITE, fontsize=7, fontfamily='monospace')

# Annotations — ECHO
ax_echo.annotate('', xy=(echo_end, 1.25), xytext=(echo_start, 1.25),
                  arrowprops=dict(arrowstyle='<->', color=YELLOW, lw=1.2))
ax_echo.text((echo_start + echo_end)/2, 1.32,
             f'882 µs  →  15 cm', ha='center', va='bottom',
             color=YELLOW, fontsize=8, fontfamily='monospace')

# Formula
ax_echo.text(4500, 0.55,
             'dist = (duration × 0.034) / 2',
             color=GREEN, fontsize=9, fontfamily='monospace',
             bbox=dict(facecolor='#001108', edgecolor=DIM_GREEN, pad=4))

# 20 ms timeout marker
ax_echo.axvline(20000, color=RED, linewidth=0.9, linestyle='--')
ax_echo.text(20100, 1.1, '20 ms timeout', color=RED,
             fontsize=7.5, fontfamily='monospace')

# Labels
ax_trig.set_ylabel('TRIG (pin 10)', color=GREEN, fontsize=9, fontfamily='monospace')
ax_echo.set_ylabel('ECHO (pin 11)', color=ORANGE, fontsize=9, fontfamily='monospace')
ax_echo.set_xlabel('Time (µs)', color=GREEN, fontsize=10, fontfamily='monospace')
ax_trig.set_yticklabels(['LOW', 'HIGH'], color=GREEN, fontfamily='monospace')
ax_echo.set_yticklabels(['LOW', 'HIGH'], color=GREEN, fontfamily='monospace')
ax_echo.set_xlim(-200, 23000)

fig4.suptitle('HC-SR04 Ultrasonic Sensor — Pulse Timing Diagram',
              color=WHITE, fontsize=12, fontweight='bold', fontfamily='monospace')
fig4.savefig(f"{OUT}/hcsr04_timing.png",
             dpi=150, bbox_inches='tight', facecolor=DARK_BG)
plt.close(fig4)
print("Saved: hcsr04_timing.png")

print("\nAll figures saved to:", OUT)
