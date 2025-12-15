import customtkinter as ctk

class Colors:
    # Modern Professional Palette (Slate Blue & Dark Grey)
    PRIMARY = "#2563EB"       # Intense Blue (Action)
    PRIMARY_HOVER = "#1D4ED8"
    
    SECONDARY = "#64748B"     # Slate Grey (Neutral)
    SECONDARY_HOVER = "#475569"
    
    SUCCESS = "#10B981"       # Emerald Green
    SUCCESS_HOVER = "#059669"
    
    DANGER = "#EF4444"        # Red
    DANGER_HOVER = "#DC2626"
    
    WARNING = "#F59E0B"       # Amber
    
    # Backgrounds
    BG_MAIN = ("#F1F5F9", "#0F172A")   # Light Slate / Dark Navy
    BG_CARD = ("#FFFFFF", "#1E293B")   # White / Slate 800
    BG_SIDEBAR = ("#FFFFFF", "#1E293B")
    
    # Text
    TEXT_PRIMARY = ("#0F172A", "#F8FAFC")
    TEXT_SECONDARY = ("#64748B", "#94A3B8")
    
    # Borders
    BORDER = ("#E2E8F0", "#334155")

class Fonts:
    # Clean Commercial Typography
    H1 = ("Segoe UI", 26, "bold")
    H2 = ("Segoe UI", 22, "bold")
    H3 = ("Segoe UI", 18, "bold")
    
    BODY = ("Segoe UI", 14)
    BODY_BOLD = ("Segoe UI", 14, "bold")
    
    SMALL = ("Segoe UI", 12)
    SMALL_BOLD = ("Segoe UI", 12, "bold")
    
    MONO = ("Consolas", 13)

class Dims:
    PADDING = 24
    SMALL_PADDING = 12
    CORNER_RADIUS = 10
    
    BTN_HEIGHT = 42
    INPUT_HEIGHT = 42
    
    SIDEBAR_WIDTH = 260
