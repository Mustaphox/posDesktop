import customtkinter as ctk
from ui.styles import Colors, Fonts, Dims
from database import get_daily_sales, get_all_products
from utils.helpers import format_currency
from datetime import datetime

class HomeFrame(ctk.CTkFrame):
    def __init__(self, master, nav_callback):
        super().__init__(master, fg_color="transparent")
        self.nav_callback = nav_callback
        
        # Header
        self.head = ctk.CTkFrame(self, fg_color="transparent")
        self.head.pack(fill="x", pady=(0, 20))
        
        greeting = datetime.now().strftime("Good %p,")
        ctk.CTkLabel(self.head, text=f"{greeting} Welcome Back!", font=Fonts.H1).pack(side="left")
        
        ctk.CTkButton(self.head, text="🔄 Refresh", width=80, 
                      command=self.load_data, fg_color=Colors.SECONDARY).pack(side="right")
        
        # Stats Grid
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=(0, 20))
        self.stats_frame.grid_columnconfigure(0, weight=1)
        self.stats_frame.grid_columnconfigure(1, weight=1)
        self.stats_frame.grid_columnconfigure(2, weight=1)
        
        # Action Shortcuts
        self.actions_frame = ctk.CTkFrame(self, fg_color=Colors.BG_CARD)
        self.actions_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(self.actions_frame, text="Quick Actions", font=Fonts.H2).pack(anchor="w", padx=20, pady=20)
        
        btns = ctk.CTkFrame(self.actions_frame, fg_color="transparent")
        btns.pack(fill="x", padx=20)
        
        from auth import auth_manager
        role = auth_manager.get_current_user_role()
        
        self.add_shortcut(btns, "🛒 Start Sale", lambda: self.nav_callback("show_pos"))
        self.add_shortcut(btns, "📦 Add Product", lambda: self.nav_callback("show_products"))
        
        if role == 'admin':
            self.add_shortcut(btns, "📊 View Reports", lambda: self.nav_callback("show_reports"))

        self.load_data()

    def add_shortcut(self, parent, text, cmd):
        ctk.CTkButton(parent, text=text, command=cmd, height=50, width=150, 
                      font=Fonts.H3, fg_color=Colors.PRIMARY).pack(side="left", padx=10)

    def create_stat_card(self, col, title, value, color):
        f = ctk.CTkFrame(self.stats_frame, fg_color=Colors.BG_CARD, height=120)
        f.grid(row=0, column=col, sticky="ew", padx=10)
        f.pack_propagate(False) # fixed height
        
        ctk.CTkLabel(f, text=title, font=Fonts.BODY, text_color=Colors.TEXT_SECONDARY).pack(pady=(20, 5))
        ctk.CTkLabel(f, text=value, font=("Segoe UI", 32, "bold"), text_color=color).pack()

    def load_data(self):
        # Clear stats
        for w in self.stats_frame.winfo_children(): w.destroy()
        
        # 1. Sales Data
        data = get_daily_sales()
        sales_count = data['count']
        revenue = data['total']
        
        # 2. Low Stock
        prods = get_all_products()
        low_stock = sum(1 for p in prods if p['stock_qty'] <= 5)
        
        self.create_stat_card(0, "Today's Revenue", format_currency(revenue), Colors.SUCCESS)
        self.create_stat_card(1, "Transactions", str(sales_count), Colors.PRIMARY)
        self.create_stat_card(2, "Low Stock Alerts", str(low_stock), Colors.DANGER if low_stock > 0 else Colors.SECONDARY)
