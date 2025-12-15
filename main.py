import customtkinter as ctk
from ui.login import LoginFrame
from ui.dashboard import Dashboard

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Desktop POS System")
        self.geometry("1100x700")
        
        # Start with Login
        self.show_login()
        
    def show_login(self):
        self.clear_window()
        self.login_frame = LoginFrame(self, on_login_success=self.show_dashboard)
        self.login_frame.pack(expand=True, fill="both")
        
    def show_dashboard(self):
        self.clear_window()
        self.dashboard = Dashboard(self, on_logout=self.show_login)
        self.dashboard.pack(expand=True, fill="both")
        
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()
