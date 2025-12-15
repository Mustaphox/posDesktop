import PyInstaller.__main__
import customtkinter
import os
import sys

# 1. Get CustomTkinter Path (needed for --add-data)
ctk_path = os.path.dirname(customtkinter.__file__)

# 2. Define Separator (Windows uses ';')
sep = ';' if os.name == 'nt' else ':'

# 3. Define Arguments
args = [
    'main.py',                                      # Main Script
    '--name=DesktopPOS',                            # Executable Name
    '--noconfirm',                                  # Overwrite output
    '--onefile',                                    # Single EXE
    '--windowed',                                   # No Console
    '--icon=NONE',                                  # No Icon (Default)
    
    # Add Data: CustomTkinter Theme/JSON files are CRITICAL
    f'--add-data={ctk_path}{sep}customtkinter',
    
    # Add Data: User UI and Utils modules (source for inspection if needed, but mainly for potential assets)
    f'--add-data=ui{sep}ui',
    f'--add-data=utils{sep}utils',
    
    # Hidden Imports (Safety)
    '--hidden-import=customtkinter',
    '--hidden-import=PIL',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=bcrypt',
    '--hidden-import=fpdf',
    '--hidden-import=sqlite3',
    
    # Clean build
    '--clean',
]

print("===========================================")
print("     BUILDING POS SYSTEM (via Python)")
print("===========================================")
print(f"CTK Path found: {ctk_path}")
print("Running PyInstaller...")

# 4. Run Build
PyInstaller.__main__.run(args)

print("===========================================")
print("           BUILD COMPLETED")
print("===========================================")
