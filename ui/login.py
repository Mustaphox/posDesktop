import customtkinter as ctk
from auth import auth_manager
from ui.styles import Colors, Fonts, Dims

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master, fg_color=Colors.BG_MAIN)
        self.on_login_success = on_login_success
        
        self.place(relx=0.5, rely=0.5, anchor="center")
        
        # Card Container
        self.card = ctk.CTkFrame(self, width=400, height=500, fg_color=Colors.BG_CARD, corner_radius=Dims.PADDING)
        self.card.pack(padx=20, pady=20)
        self.card.pack_propagate(False) # Force size
        
        # Content
        ctk.CTkLabel(self.card, text="⚡", font=("Arial", 64)).pack(pady=(50, 10))
        
        ctk.CTkLabel(self.card, text="Welcome Back", font=Fonts.H1, text_color=Colors.TEXT_PRIMARY).pack(pady=(0, 5))
        ctk.CTkLabel(self.card, text="Sign in to your account", font=Fonts.BODY, text_color=Colors.TEXT_SECONDARY).pack(pady=(0, 30))
        
        self.username_entry = ctk.CTkEntry(self.card, placeholder_text="Username", width=280, height=45, font=Fonts.BODY)
        self.username_entry.pack(pady=10)
        
        self.password_entry = ctk.CTkEntry(self.card, placeholder_text="Password", show="*", width=280, height=45, font=Fonts.BODY)
        self.password_entry.pack(pady=10)
        self.password_entry.bind("<Return>", lambda event: self.login())
        
        self.login_button = ctk.CTkButton(self.card, text="Log In", command=self.login, width=280, height=45, 
                                          font=Fonts.BODY_BOLD, fg_color=Colors.PRIMARY)
        self.login_button.pack(pady=30)
        
        self.message_label = ctk.CTkLabel(self.card, text="", text_color=Colors.DANGER, font=Fonts.SMALL)
        self.message_label.pack(pady=5)
        
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            self.message_label.configure(text="Please fill in all fields")
            return
            
        success, message = auth_manager.login(username, password)
        
        if success:
            self.message_label.configure(text=message, text_color=Colors.SUCCESS)
            if self.on_login_success:
                self.on_login_success()
        else:
            self.message_label.configure(text=message, text_color=Colors.DANGER)
