"""
============================================================
  session_manager.py — Session Control + CSV Logging
============================================================
"""

import csv
import os
import time
from datetime import datetime
from tkinter import messagebox

from config import EMOTIONS_LIST, LOG_FILE


class SessionManager:
    """
    Manages session lifecycle (start / stop / reset) and
    persists session results to a CSV log file.

    The class does NOT touch any Tkinter widgets directly —
    it only reads/writes the app_state dict and returns
    result dicts that the main app uses to update the UI.
    """

    def __init__(self):
        self.session_start: float | None = None

  
    def begin(self) -> float:
        """Record session start time and return it."""
        self.session_start = time.time()
        return self.session_start

    
    def elapsed_hms(self) -> tuple[int, int, int]:
        """Return (hours, minutes, seconds) since session start."""
        if not self.session_start:
            return 0, 0, 0
        elapsed = int(time.time() - self.session_start)
        h, rem  = divmod(elapsed, 3600)
        m, s    = divmod(rem, 60)
        return h, m, s

    def elapsed_seconds(self) -> int:
        if not self.session_start:
            return 0
        return int(time.time() - self.session_start)

    
    def end(self, app_state: dict, student_name: str):
        """
        Show a session-summary popup and save results to CSV.
        Reads stats from app_state dict.
        """
        total      = app_state['total_detections']
        attentive  = app_state['attentive_count']
        inattentive= app_state['inattentive_count']
        no_face    = app_state['no_face_count']
        score      = app_state['attention_score']
        emotion_counts = app_state['emotion_counts']

        if total == 0:
            messagebox.showinfo(
                "Session Ended",
                "No faces were detected in this session."
            )
            return

        elapsed = self.elapsed_seconds()
        h, rem  = divmod(elapsed, 3600)
        m, s    = divmod(rem, 60)

        dominant = max(emotion_counts, key=emotion_counts.get)

        verdict = (
            "✅ EXCELLENT — Student was highly attentive!" if score >= 85 else
            "✅ GOOD — Student was mostly attentive."      if score >= 70 else
            "⚠️  FAIR — Moderate distraction observed."   if score >= 50 else
            "🚨 CONCERN — Student showed significant distraction."
        )

        summary = (
            f"╔══════════════════════════════════╗\n"
            f"  📊  SESSION SUMMARY REPORT\n"
            f"╠══════════════════════════════════╣\n"
            f"  Student Name    : {student_name}\n"
            f"  Session Duration: {h:02}:{m:02}:{s:02}\n\n"
            f"  Total Detections: {total}\n"
            f"  Attentive Frames: {attentive}\n"
            f"  Distracted Frames: {inattentive}\n"
            f"  No-Face Frames  : {no_face}\n\n"
            f"  Attention Score : {score}%\n"
            f"  Dominant Emotion: {dominant.upper()}\n\n"
            f"  Verdict: {verdict}\n"
            f"╚══════════════════════════════════╝"
        )
        messagebox.showinfo("Session Summary", summary)
        self._save_log(elapsed, score, dominant, app_state, student_name)

    @staticmethod
    def fresh_state(emotion_history_deque) -> dict:
        """
        Returns a brand-new app_state dict (all counters zeroed).
        Pass the existing deque so it gets cleared in-place.
        """
        emotion_history_deque.clear()
        return {
            'current_frame':      None,
            'current_emotion':    'N/A',
            'attention_score':    0,
            'total_detections':   0,
            'attentive_count':    0,
            'inattentive_count':  0,
            'inattentive_streak': 0,
            'no_face_count':      0,
            'emotion_counts':     {e: 0 for e in EMOTIONS_LIST},
            'emotion_history':    emotion_history_deque,
        }

    
    def _save_log(self, elapsed: int, rate: int, dominant: str,
                  app_state: dict, student_name: str):
        file_exists = os.path.exists(LOG_FILE)
        try:
            with open(LOG_FILE, "a", newline="") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow([
                        "Date", "Time", "Student", "Duration(s)",
                        "Total", "Attentive", "Distracted",
                        "NoFace", "AttentionScore%", "DominantEmotion"
                    ])
                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d"),
                    datetime.now().strftime("%H:%M:%S"),
                    student_name,
                    elapsed,
                    app_state['total_detections'],
                    app_state['attentive_count'],
                    app_state['inattentive_count'],
                    app_state['no_face_count'],
                    rate,
                    dominant
                ])
        except Exception:
            pass  