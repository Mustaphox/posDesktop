import customtkinter as ctk
from database import get_all_users, add_user, delete_user, update_user_password
from tkinter import messagebox, simpledialog
from ui.styles import Colors, Fonts, Dims

class UsersFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, Dims.PADDING))
        ctk.CTkLabel(header, text="User Access", font=Fonts.H2, text_color=Colors.TEXT_PRIMARY).pack(side="left")
        ctk.CTkButton(header, text="+ Add User", font=Fonts.BODY_BOLD, fg_color=Colors.PRIMARY, 
                      height=Dims.BTN_HEIGHT, command=self.add_user_dialog).pack(side="right")
        
        # Table Header
        self.header_frame = ctk.CTkFrame(self, fg_color=Colors.SECONDARY, height=40, corner_radius=Dims.CORNER_RADIUS)
        self.header_frame.pack(fill="x", pady=(0, 5))
        
        cols = [("ID", 1), ("Username", 3), ("Role", 2), ("Actions", 2)]
        for i, (col, w) in enumerate(cols):
            self.header_frame.grid_columnconfigure(i, weight=w)
            ctk.CTkLabel(self.header_frame, text=col, font=Fonts.BODY_BOLD, text_color="white").grid(row=0, column=i, sticky="ew", pady=8)
        
        # List
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        
        self.load_users()
        
    def load_users(self):
        for w in self.scroll.winfo_children():
            w.destroy()
            
        users = get_all_users()
        
        for i, u in enumerate(users):
            row = ctk.CTkFrame(self.scroll, fg_color=Colors.BG_CARD if i % 2 == 0 else "transparent", corner_radius=5)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(0, weight=1)
            row.grid_columnconfigure(1, weight=3)
            row.grid_columnconfigure(2, weight=2)
            row.grid_columnconfigure(3, weight=2)
            
            ctk.CTkLabel(row, text=str(u['id']), font=Fonts.BODY).grid(row=0, column=0, pady=5)
            ctk.CTkLabel(row, text=u['username'], font=Fonts.BODY_BOLD).grid(row=0, column=1, pady=5)
            
            # Badge for role
            role_color = Colors.PRIMARY if u['role'] == 'admin' else Colors.SECONDARY
            role_lbl = ctk.CTkButton(row, text=u['role'].upper(), fg_color=role_color, height=24, width=80, hover=False, font=Fonts.SMALL)
            role_lbl.grid(row=0, column=2, pady=5)
            
            # Actions
            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=3, pady=5)
            
            ctk.CTkButton(actions, text="Reset Pwd", width=90, height=28, font=Fonts.SMALL,
                          fg_color=Colors.BG_MAIN, text_color=Colors.TEXT_PRIMARY, hover_color="#ddd",
                          command=lambda uid=u['id']: self.reset_pwd(uid)).pack(side="left", padx=2)
            
            if u['username'] != 'admin': 
                ctk.CTkButton(actions, text="Del", width=50, height=28, font=Fonts.SMALL,
                              fg_color=Colors.DANGER, hover_color=Colors.DANGER_HOVER,
                              command=lambda uid=u['id']: self.delete_u(uid)).pack(side="left", padx=2)

    def add_user_dialog(self):
        d = ctk.CTkToplevel(self)
        d.title("Add User")
        d.geometry("350x400")
        d.configure(fg_color=Colors.BG_MAIN)
        d.geometry(f"+{self.winfo_rootx()+100}+{self.winfo_rooty()+50}")
        
        ctk.CTkLabel(d, text="New User", font=Fonts.H3).pack(pady=20)
        
        f = ctk.CTkFrame(d, fg_color="transparent")
        f.pack(fill="x", padx=30)
        
        ctk.CTkLabel(f, text="Username", font=Fonts.BODY).pack(anchor="w")
        entry_user = ctk.CTkEntry(f, height=Dims.INPUT_HEIGHT)
        entry_user.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(f, text="Password", font=Fonts.BODY).pack(anchor="w")
        entry_pwd = ctk.CTkEntry(f, show="*", height=Dims.INPUT_HEIGHT)
        entry_pwd.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(f, text="Role", font=Fonts.BODY).pack(anchor="w")
        role_var = ctk.StringVar(value="cashier")
        ctk.CTkComboBox(f, values=["admin", "cashier"], variable=role_var, height=Dims.INPUT_HEIGHT).pack(fill="x")
        
        def save():
            u = entry_user.get()
            p = entry_pwd.get()
            r = role_var.get()
            if u and p:
                success, msg = add_user(u, p, r)
                if success:
                    self.load_users()
                    d.destroy()
                else:
                    messagebox.showerror("Error", msg)
            else:
                messagebox.showerror("Error", "All fields required")
                
        ctk.CTkButton(d, text="Save User", command=save, fg_color=Colors.SUCCESS, font=Fonts.BODY_BOLD, height=40).pack(pady=30, padx=30, fill="x")
        d.grab_set()

    def reset_pwd(self, user_id):
        new_pwd = simpledialog.askstring("Reset Password", "Enter new password:")
        if new_pwd:
            update_user_password(user_id, new_pwd)
            messagebox.showinfo("Success", "Password updated")

    def delete_u(self, user_id):
        if messagebox.askyesno("Confirm", "Delete user?"):
            delete_user(user_id)
            self.load_users()
