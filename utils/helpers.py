def format_currency(amount):
    # Algerian Dinar Format: 1 250.00 DA
    return f"{amount:,.2f}".replace(",", " ") + " DA"

def validate_float(value):
    try:
        return float(value)
    except ValueError:
        return None

def validate_int(value):
    try:
        return int(value)
    except ValueError:
        return None

import sys
import os

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def get_app_path(filename):
    """ Get path for persistent data (like database) """
    if getattr(sys, 'frozen', False):
        # Initialized from PyInstaller .exe
        application_path = os.path.dirname(sys.executable)
    else:
        # Initialized from python script
        application_path = os.path.abspath(".")
    
    return os.path.join(application_path, filename)
