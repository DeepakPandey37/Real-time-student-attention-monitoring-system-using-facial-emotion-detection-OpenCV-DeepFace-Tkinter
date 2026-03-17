"""
============================================================
  config.py — Constants, Colors, Emotion Mappings
============================================================
"""

BG      = "#1a1a2e"
PANEL   = "#16213e"
ACCENT  = "#0f3460"
GREEN   = "#00d4aa"
RED     = "#e94560"
YELLOW  = "#ffd700"
WHITE   = "#e8e8e8"
SUBTEXT = "#888899"

EMOTION_COLORS = {
    'angry':    '#e94560',
    'disgust':  '#ff6b35',
    'fear':     '#ffd700',
    'happy':    '#00d4aa',
    'sad':      '#6c8ebf',
    'surprise': '#b5ead7',
    'neutral':  '#c0c0c0',
}

EMOTION_EMOJIS = {
    'happy':    '😄',
    'sad':      '😢',
    'angry':    '😠',
    'fear':     '😨',
    'disgust':  '🤢',
    'surprise': '😮',
    'neutral':  '😐',
}

ATTENTIVE_EMOTIONS   = {'happy', 'neutral', 'surprise'}
INATTENTIVE_EMOTIONS = {'angry', 'disgust', 'fear', 'sad'}
EMOTIONS_LIST        = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']


WINDOW_TITLE    = "🎓 Student Attention Monitor — Online Class System"
WINDOW_SIZE     = "1280x780"
WINDOW_MIN_SIZE = (1100, 700)

CAM_WIDTH  = 640
CAM_HEIGHT = 480

UI_REFRESH_MS        = 80     
CHART_UPDATE_EVERY   = 5      
INATTENTIVE_ALERT_AT = 6      

LOG_FILE = "session_logs.csv"