import customtkinter as ctk
import shutil
import csv
import os
from datetime import datetime
from tkinter import messagebox, filedialog
from database import get_db_connection
from ui.styles import Colors, Fonts, Dims

class ToolsFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        ctk.CTkLabel(self, text="System Tools", font=Fonts.H2, text_color=Colors.TEXT_PRIMARY).pack(pady=(0, 20), anchor="w")
        
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)
        
        # Backup Card
        self.create_tool_card(grid, 0, "💾 Database Backup", "Create a secure backup of your data.", "Backup Now", self.backup_db)
        
        # CVS Export Card
        self.create_tool_card(grid, 1, "📄 Export Data", "Download sales history as CSV.", "Export CSV", self.export_csv)

    def create_tool_card(self, parent, col, title, desc, btn_text, command):
        card = ctk.CTkFrame(parent, fg_color=Colors.BG_CARD, corner_radius=Dims.PADDING)
        card.grid(row=0, column=col, sticky="ew", padx=10)
        
        ctk.CTkLabel(card, text=title, font=Fonts.H3, text_color=Colors.TEXT_PRIMARY).pack(pady=(20, 5))
        ctk.CTkLabel(card, text=desc, font=Fonts.BODY, text_color=Colors.TEXT_SECONDARY).pack(pady=(0, 20))
        
        ctk.CTkButton(card, text=btn_text, command=command, font=Fonts.BODY_BOLD, 
                      fg_color=Colors.PRIMARY, height=Dims.BTN_HEIGHT).pack(pady=(0, 20))

    def backup_db(self):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            src = "pos.db"
            if not os.path.exists(src):
                messagebox.showerror("Error", "Database file not found!")
                return
                
            dst = f"backup_pos_{timestamp}.db"
            shutil.copy2(src, dst)
            messagebox.showinfo("Success", f"Backup created: {dst}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            
    def export_csv(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
            if not filename:
                return
                
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sales")
            rows = cursor.fetchall()
            
            if not rows:
                messagebox.showinfo("Info", "No sales to export")
                conn.close()
                return

            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(rows[0].keys()) # Header
                for row in rows:
                    writer.writerow(tuple(row))
                    
            conn.close()
            messagebox.showinfo("Success", "Export successful")
        except Exception as e:
            messagebox.showerror("Error", str(e))
