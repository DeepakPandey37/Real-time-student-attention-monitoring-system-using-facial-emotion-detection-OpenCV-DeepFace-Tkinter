"""
============================================================
  ui_components.py — Reusable UI Widgets + Live Chart
============================================================
"""

import tkinter as tk
from tkinter import ttk
import numpy as np
import cv2
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config import (
    BG, PANEL, ACCENT, GREEN, RED, YELLOW, WHITE, SUBTEXT,
    EMOTIONS_LIST, EMOTION_COLORS,
    CAM_WIDTH, CAM_HEIGHT
)



def build_header(root) -> dict:
    """
    Builds the top header bar.
    Returns dict with keys: 'frame', 'clock_label'
    """
    hdr = tk.Frame(root, bg=ACCENT, pady=10)
    hdr.pack(fill="x")

    tk.Label(
        hdr,
        text="🎓  Student Attention Monitor  •  Online Class System",
        font=("Segoe UI", 15, "bold"),
        bg=ACCENT, fg=WHITE
    ).pack(side="left", padx=20)

    clock_label = tk.Label(hdr, text="", font=("Segoe UI", 10),
                           bg=ACCENT, fg=SUBTEXT)
    clock_label.pack(side="right", padx=20)

    return {"frame": hdr, "clock_label": clock_label}



def build_camera_panel(parent) -> dict:
    """
    Builds the left column: student info row, webcam display,
    control buttons, and status bar.

    Returns dict with all widget references needed by the main app.
    """
    left = tk.Frame(parent, bg=BG)
    left.pack(side="left", fill="y", padx=(0, 10))

  
    info = tk.Frame(left, bg=PANEL, padx=10, pady=6)
    info.pack(fill="x", pady=(0, 6))

    tk.Label(info, text="Student Name:", font=("Segoe UI", 10),
             bg=PANEL, fg=WHITE).pack(side="left")

    name_var = tk.StringVar(value="Student")
    tk.Entry(info, textvariable=name_var, font=("Segoe UI", 10),
             width=22, bg=ACCENT, fg=WHITE,
             insertbackground=WHITE, relief="flat").pack(side="left", padx=8)

    timer_label = tk.Label(info, text="⏱  00:00:00",
                           font=("Segoe UI", 10, "bold"),
                           bg=PANEL, fg=GREEN)
    timer_label.pack(side="right")


    cam_outer = tk.Frame(left, bg=ACCENT, bd=2)
    cam_outer.pack()
    cam_label = tk.Label(cam_outer, bg="black",
                         width=CAM_WIDTH, height=CAM_HEIGHT)
    cam_label.pack()

   
    ctrl = tk.Frame(left, bg=BG, pady=8)
    ctrl.pack(fill="x")

    btn_cfg = dict(font=("Segoe UI", 11, "bold"), pady=7,
                   relief="flat", cursor="hand2", bd=0)

    start_btn = tk.Button(ctrl, text="▶   Start Session",
                          bg=GREEN, fg="#000", width=16,
                          **btn_cfg)
    start_btn.pack(side="left", padx=(0, 6))

    stop_btn = tk.Button(ctrl, text="⏹   Stop Session",
                         bg=RED, fg=WHITE, width=16,
                         state="disabled", **btn_cfg)
    stop_btn.pack(side="left", padx=(0, 6))

    reset_btn = tk.Button(ctrl, text="🔄  Reset",
                          bg=ACCENT, fg=WHITE, width=10,
                          **btn_cfg)
    reset_btn.pack(side="left")

    
    status_var = tk.StringVar(value="● Ready — Press Start to begin monitoring")
    tk.Label(left, textvariable=status_var,
             font=("Segoe UI", 9), bg=BG, fg=SUBTEXT,
             anchor="w").pack(fill="x", pady=(2, 0))

    return {
        "frame":       left,
        "name_var":    name_var,
        "timer_label": timer_label,
        "cam_label":   cam_label,
        "start_btn":   start_btn,
        "stop_btn":    stop_btn,
        "reset_btn":   reset_btn,
        "status_var":  status_var,
    }


def build_dashboard_panel(parent) -> dict:
    """
    Builds the right column: info cards, score bar, stats row, live chart.
    Returns dict with all widget references.
    """
    right = tk.Frame(parent, bg=BG)
    right.pack(side="right", fill="both", expand=True)

    cards = tk.Frame(right, bg=BG)
    cards.pack(fill="x", pady=(0, 8))

    emotion_card = _info_card(cards, "CURRENT EMOTION", "😐\nN/A")
    emotion_card["frame"].pack(side="left", fill="y", padx=(0, 6))

    att_card = _info_card(cards, "ATTENTION STATUS", "⬛\n—")
    att_card["frame"].pack(side="left", fill="y", padx=(0, 6))

   
    score_frame = tk.Frame(cards, bg=PANEL, padx=14, pady=10)
    score_frame.pack(side="left", fill="both", expand=True)

    tk.Label(score_frame, text="ATTENTION SCORE",
             font=("Segoe UI", 8, "bold"),
             bg=PANEL, fg=SUBTEXT).pack()

    score_label = tk.Label(score_frame, text="— %",
                           font=("Segoe UI", 30, "bold"),
                           bg=PANEL, fg=GREEN)
    score_label.pack()

    style = ttk.Style()
    style.theme_use("default")
    style.configure("Score.Horizontal.TProgressbar",
                    troughcolor=ACCENT, background=GREEN, thickness=14)

    score_progress = ttk.Progressbar(
        score_frame, length=220, mode="determinate",
        maximum=100, style="Score.Horizontal.TProgressbar"
    )
    score_progress.pack(pady=4)

    alert_label = tk.Label(score_frame, text="",
                           font=("Segoe UI", 9, "bold"),
                           bg=PANEL, fg=RED)
    alert_label.pack()

    stats_row = tk.Frame(right, bg=BG)
    stats_row.pack(fill="x", pady=(0, 8))

    stat_labels = {}
    for title, key, default in [
        ("Total Detections",  "total_det_lbl", "0"),
        ("Attentive Frames",  "att_lbl",       "0"),
        ("Distracted Frames", "inatt_lbl",     "0"),
        ("No-Face Frames",    "noface_lbl",    "0"),
        ("Attention Rate",    "rate_lbl",      "—"),
    ]:
        box = tk.Frame(stats_row, bg=PANEL, padx=8, pady=6)
        box.pack(side="left", fill="both", expand=True, padx=(0, 4))
        tk.Label(box, text=title, font=("Segoe UI", 8),
                 bg=PANEL, fg=SUBTEXT).pack()
        lbl = tk.Label(box, text=default,
                       font=("Segoe UI", 13, "bold"),
                       bg=PANEL, fg=WHITE)
        lbl.pack()
        stat_labels[key] = lbl

    
    chart_outer = tk.Frame(right, bg=PANEL, padx=8, pady=8)
    chart_outer.pack(fill="both", expand=True)

    tk.Label(chart_outer, text="📊  Live Emotion Distribution",
             font=("Segoe UI", 10, "bold"),
             bg=PANEL, fg=WHITE).pack(anchor="w", pady=(0, 4))

    fig = Figure(figsize=(5.8, 2.8), dpi=96, facecolor=PANEL)
    ax  = fig.add_subplot(111)
    _draw_chart_empty(fig, ax)

    chart_canvas = FigureCanvasTkAgg(fig, master=chart_outer)
    chart_canvas.draw()
    chart_canvas.get_tk_widget().pack(fill="both", expand=True)

    return {
        "frame":          right,
        "emotion_card":   emotion_card,
        "att_card":       att_card,
        "score_label":    score_label,
        "score_progress": score_progress,
        "alert_label":    alert_label,
        "stat_labels":    stat_labels,
        "fig":            fig,
        "ax":             ax,
        "chart_canvas":   chart_canvas,
    }



def _draw_chart_empty(fig, ax):
    ax.clear()
    ax.set_facecolor(ACCENT)
    ax.bar(EMOTIONS_LIST, [0]*7,
           color=[EMOTION_COLORS[e] for e in EMOTIONS_LIST],
           edgecolor="none", width=0.6)
    ax.set_ylim(0, 10)
    _style_axes(fig, ax)
    fig.tight_layout(pad=1.0)


def update_chart(fig, ax, chart_canvas, emotion_counts: dict):
    """Redraw bar chart with latest emotion counts."""
    ax.clear()
    ax.set_facecolor(ACCENT)
    values = [emotion_counts[e] for e in EMOTIONS_LIST]
    bars = ax.bar(EMOTIONS_LIST, values,
                  color=[EMOTION_COLORS[e] for e in EMOTIONS_LIST],
                  edgecolor="none", width=0.6)
    for bar, val in zip(bars, values):
        if val > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.3,
                str(val), ha="center", va="bottom",
                color=WHITE, fontsize=8
            )
    top = max(values) if max(values) > 0 else 10
    ax.set_ylim(0, top + top * 0.2 + 2)
    _style_axes(fig, ax)
    fig.tight_layout(pad=1.0)
    chart_canvas.draw_idle()


def reset_chart(fig, ax, chart_canvas):
    """Reset chart to empty state."""
    _draw_chart_empty(fig, ax)
    chart_canvas.draw()


def _style_axes(fig, ax):
    ax.tick_params(colors=WHITE, labelsize=8)
    ax.set_title("Detections per Emotion  (live session)",
                 color=WHITE, fontsize=9, pad=6)
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['bottom', 'left']:
        ax.spines[spine].set_color("#335")
    fig.patch.set_facecolor(PANEL)



def show_cam_placeholder(cam_label):
    """Display a dark placeholder when camera is not running."""
    placeholder = np.zeros((CAM_HEIGHT, CAM_WIDTH, 3), dtype=np.uint8)
    placeholder[:] = (26, 26, 46)
    cv2.putText(placeholder, "Press  START  to begin",
                (140, 240), cv2.FONT_HERSHEY_SIMPLEX,
                0.9, (80, 80, 120), 2)
    img   = Image.fromarray(placeholder)
    imgtk = ImageTk.PhotoImage(image=img)
    cam_label.imgtk = imgtk
    cam_label.config(image=imgtk)


def update_cam_frame(cam_label, frame):
    """Push a BGR OpenCV frame to the Tkinter cam label."""
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img   = Image.fromarray(rgb_frame).resize((CAM_WIDTH, CAM_HEIGHT))
    imgtk = ImageTk.PhotoImage(image=img)
    cam_label.imgtk = imgtk
    cam_label.config(image=imgtk)


def _info_card(parent, title: str, default_text: str) -> dict:
    frame = tk.Frame(parent, bg=PANEL, padx=14, pady=10)
    tk.Label(frame, text=title, font=("Segoe UI", 8, "bold"),
             bg=PANEL, fg=SUBTEXT).pack()
    lbl = tk.Label(frame, text=default_text,
                   font=("Segoe UI", 20, "bold"),
                   bg=PANEL, fg=WHITE, justify="center")
    lbl.pack()
    return {"frame": frame, "label": lbl}