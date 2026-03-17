"""
============================================================
  emotion_detector.py — Camera Capture + DeepFace Analysis
============================================================
"""

import cv2
from deepface import DeepFace
from config import (
    ATTENTIVE_EMOTIONS, INATTENTIVE_EMOTIONS,
    WHITE
)


class EmotionDetector:
    """
    Handles webcam capture and per-frame facial emotion detection.
    Runs entirely on a background thread — call start() / stop() from outside.
    All results are pushed into the shared app_state dict that the main
    app and UI layer can read safely.
    """

    def __init__(self):
        self.cap          = None
        self.is_running   = False

        
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

    
    def open_camera(self) -> bool:
        """Try to open the default webcam. Returns True on success."""
        self.cap = cv2.VideoCapture(0)
        return self.cap.isOpened()

    def release_camera(self):
        """Release the webcam resource."""
        if self.cap:
            self.cap.release()
        self.is_running = False

   
    def capture_loop(self, app_state: dict, frame_lock):
        """
        Continuously reads frames, detects faces, runs DeepFace analysis,
        and updates `app_state` in place. `frame_lock` is a threading.Lock
        that guards the 'current_frame' key.

        app_state keys written:
          - current_frame        (np.ndarray BGR)
          - current_emotion      (str)
          - attentive_count      (int, cumulative)
          - inattentive_count    (int, cumulative)
          - inattentive_streak   (int)
          - total_detections     (int, cumulative)
          - no_face_count        (int, cumulative)
          - emotion_counts       (dict[str, int])
          - emotion_history      (deque)
        """
        self.is_running = True

        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break

            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rgb   = cv2.cvtColor(gray,  cv2.COLOR_GRAY2RGB)
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )

            if len(faces) == 0:
                app_state['no_face_count'] += 1
                cv2.putText(
                    frame, "No face detected",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (0, 165, 255), 2
                )
            else:
                for (x, y, w, h) in faces:
                    face_roi = rgb[y:y+h, x:x+w]
                    try:
                        result  = DeepFace.analyze(
                            face_roi,
                            actions=['emotion'],
                            enforce_detection=False
                        )
                        emotion = result[0]['dominant_emotion']

                       
                        app_state['current_emotion'] = emotion
                        app_state['emotion_counts'][emotion] += 1
                        app_state['emotion_history'].append(emotion)
                        app_state['total_detections'] += 1

                        if emotion in ATTENTIVE_EMOTIONS:
                            app_state['attentive_count'] += 1
                            app_state['inattentive_streak'] = 0
                            box_color = (0, 212, 170)   
                        else:
                            app_state['inattentive_count'] += 1
                            app_state['inattentive_streak'] += 1
                            box_color = (60, 80, 233)   

                       
                        cv2.rectangle(frame, (x, y), (x+w, y+h), box_color, 2)
                        cv2.putText(
                            frame, emotion.upper(),
                            (x, y - 12),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2
                        )

                        
                        score = app_state.get('attention_score', 0)
                        cv2.putText(
                            frame, f"Attention: {score}%",
                            (10, frame.shape[0] - 15),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                            (0, 212, 170), 2
                        )

                    except Exception:
                        pass  

            with frame_lock:
                app_state['current_frame'] = frame.copy()