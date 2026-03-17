"""
============================================================
  main.py — Entry Point & Main Application Controller
============================================================
"""

import tkinter as tk
import threading
import time
import collections
from datetime import datetime

from config import (
    BG, GREEN, RED, YELLOW, WHITE,
    WINDOW_TITLE, WINDOW_SIZE, WINDOW_MIN_SIZE,
    EMOTIONS_LIST, EMOTION_COLORS, EMOTION_EMOJIS,
    ATTENTIVE_EMOTIONS, INATTENTIVE_EMOTIONS,
    UI_REFRESH_MS, CHART_UPDATE_EVERY, INATTENTIVE_ALERT_AT,
)
from emotion_detector import EmotionDetector
from session_manager  import SessionManager
from ui_components    import (
    build_header, build_camera_panel, build_dashboard_panel,
    show_cam_placeholder, update_cam_frame,
    update_chart, reset_chart,
)


class StudentAttentionMonitor:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*WINDOW_MIN_SIZE)
        self.root.configure(bg=BG)

       
        self.detector = EmotionDetector()
        self.session  = SessionManager()

        
        self.frame_lock = threading.Lock()
        self._init_state()

        
        self._build_ui()

        
        self._tick_clock()

    
    def _init_state(self):
        """Initialise (or re-initialise) the shared app_state dict."""
        emotion_history = collections.deque(maxlen=100)
        self.app_state  = SessionManager.fresh_state(emotion_history)

    
    def _build_ui(self):
        
        header = build_header(self.root)
        self.clock_label = header["clock_label"]

        
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)

       
        cam = build_camera_panel(body)
        self.name_var    = cam["name_var"]
        self.timer_label = cam["timer_label"]
        self.cam_label   = cam["cam_label"]
        self.start_btn   = cam["start_btn"]
        self.stop_btn    = cam["stop_btn"]
        self.reset_btn   = cam["reset_btn"]
        self.status_var  = cam["status_var"]

        
        self.start_btn.config(command=self.start_session)
        self.stop_btn.config(command=self.stop_session)
        self.reset_btn.config(command=self.reset_session)

        
        show_cam_placeholder(self.cam_label)

        dash = build_dashboard_panel(body)
        self.emotion_card   = dash["emotion_card"]
        self.att_card       = dash["att_card"]
        self.score_label    = dash["score_label"]
        self.score_progress = dash["score_progress"]
        self.alert_label    = dash["alert_label"]
        self._stat          = dash["stat_labels"]   
        self.fig            = dash["fig"]
        self.ax             = dash["ax"]
        self.chart_canvas   = dash["chart_canvas"]

   
    def start_session(self):
        if not self.detector.open_camera():
            from tkinter import messagebox
            messagebox.showerror(
                "Camera Error",
                "Webcam not found!\nPlease connect a camera and try again."
            )
            return

        self.is_running = True
        self.session.begin()

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status_var.set("● Session Active — Monitoring attention in real-time…")

      
        threading.Thread(
            target=self.detector.capture_loop,
            args=(self.app_state, self.frame_lock),
            daemon=True
        ).start()

        self._update_ui()

    def stop_session(self):
        self.is_running = False
        self.detector.release_camera()

        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("● Session stopped.")

        self.session.end(self.app_state, self.name_var.get())

    def reset_session(self):
        self.is_running = False
        self.detector.release_camera()

        
        self._init_state()

       
        self.emotion_card["label"].config(text="😐\nN/A", fg=WHITE)
        self.att_card["label"].config(text="⬛\n—", fg=WHITE)
        self.score_label.config(text="— %", fg=GREEN)
        self.score_progress["value"] = 0
        self.alert_label.config(text="")
        self.timer_label.config(text="⏱  00:00:00")
        for key in ("total_det_lbl", "att_lbl", "inatt_lbl", "noface_lbl"):
            self._stat[key].config(text="0")
        self._stat["rate_lbl"].config(text="—")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("● Ready — Press Start to begin monitoring")
        show_cam_placeholder(self.cam_label)
        reset_chart(self.fig, self.ax, self.chart_canvas)

  
    def _update_ui(self):
        if not self.is_running:
            return

        state = self.app_state

        
        with self.frame_lock:
            frame = state['current_frame']
        if frame is not None:
            update_cam_frame(self.cam_label, frame)

       
        total = state['total_detections']
        if total > 0:
            state['attention_score'] = int(
                (state['attentive_count'] / total) * 100
            )

        
        em    = state['current_emotion']
        emoji = EMOTION_EMOJIS.get(em, "😐")
        self.emotion_card["label"].config(
            text=f"{emoji}\n{em.upper()}",
            fg=EMOTION_COLORS.get(em, WHITE)
        )

       
        if em in ATTENTIVE_EMOTIONS:
            self.att_card["label"].config(text="✅\nATTENTIVE", fg=GREEN)
        elif em in INATTENTIVE_EMOTIONS:
            self.att_card["label"].config(text="⚠️\nDISTRACTED", fg=RED)
        else:
            self.att_card["label"].config(text="⬛\n—", fg=WHITE)

       
        sc       = state['attention_score']
        sc_color = GREEN if sc >= 70 else (YELLOW if sc >= 40 else RED)
        self.score_label.config(text=f"{sc} %", fg=sc_color)
        self.score_progress["value"] = sc
        from tkinter import ttk
        ttk.Style().configure("Score.Horizontal.TProgressbar",
                              background=sc_color)

       
        if state['inattentive_streak'] >= INATTENTIVE_ALERT_AT:
            self.alert_label.config(
                text=f"🔔 ALERT: {self.name_var.get()} seems distracted!"
            )
        else:
            self.alert_label.config(text="")

       
        self._stat["total_det_lbl"].config(text=str(total))
        self._stat["att_lbl"].config(text=str(state['attentive_count']))
        self._stat["inatt_lbl"].config(text=str(state['inattentive_count']))
        self._stat["noface_lbl"].config(text=str(state['no_face_count']))
        self._stat["rate_lbl"].config(
            text=f"{sc}%" if total > 0 else "—"
        )

      
        if total % CHART_UPDATE_EVERY == 0 and total > 0:
            update_chart(self.fig, self.ax, self.chart_canvas,
                         state['emotion_counts'])

        self.root.after(UI_REFRESH_MS, self._update_ui)

   
    def _tick_clock(self):
        now = datetime.now().strftime("%A, %d %b %Y  •  %H:%M:%S")
        self.clock_label.config(text=now)

        if getattr(self, 'is_running', False) and self.session.session_start:
            h, m, s = self.session.elapsed_hms()
            self.timer_label.config(text=f"⏱  {h:02}:{m:02}:{s:02}")

        self.root.after(1000, self._tick_clock)


if __name__ == "__main__":
    root = tk.Tk()
    app  = StudentAttentionMonitor(root)
    root.mainloop()