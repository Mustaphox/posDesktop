import customtkinter as ctk
from auth import auth_manager
from ui.styles import Colors, Fonts, Dims
from datetime import datetime

class Dashboard(ctk.CTkFrame):
    def __init__(self, master, on_logout):
        super().__init__(master, fg_color=Colors.BG_MAIN)
        self.on_logout = on_logout
        
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 1. Sidebar (Left)
        self.sidebar = ctk.CTkFrame(self, width=Dims.SIDEBAR_WIDTH, corner_radius=0, fg_color=Colors.BG_SIDEBAR)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.create_sidebar()
        
        # 2. Topbar (Top Right)
        self.topbar = ctk.CTkFrame(self, height=70, corner_radius=0, fg_color=Colors.BG_CARD)
        self.topbar.grid(row=0, column=1, sticky="ew")
        self.create_topbar()
        
        # 3. Content Area
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=Dims.PADDING, pady=Dims.PADDING)
        
        # Default View
        self.show_home()

    def create_sidebar(self):
        # Brand
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=Dims.PADDING, pady=30)
        ctk.CTkLabel(brand, text="POS PRO", font=("Segoe UI", 28, "bold"), text_color=Colors.PRIMARY).pack(anchor="w")
        ctk.CTkLabel(brand, text="Enterprise System", font=Fonts.SMALL, text_color=Colors.TEXT_SECONDARY).pack(anchor="w")
        
        # Navigation
        self.nav_btns = {}
        
        groups = [
            ("OPERATIONS", [
                ("🏠  Home", self.show_home),
                ("🛒  Point of Sale", self.show_pos),
                ("📦  Inventory", self.show_products),
                ("🚚  Purchases", self.show_purchases),
            ]),
            ("MANAGEMENT", [
                ("📊  Reports", self.show_reports),
                ("👥  Customers", self.show_customers_stub), # Stub for now, can route to POS or Reports logic
                ("👔  Employees", self.show_users),
            ]),
            ("SYSTEM", [
                ("🔧  Settings", self.show_tools),
            ])
        ]
        
        role = auth_manager.get_current_user_role()
        
        # Define Allowed Modules per Role
        # Admin gets everything by default (no filter needed logically, but we can be explicit)
        # Cashier gets ONLY: Home, POS, Inventory
        
        allowed_for_cashier = ["🏠  Home", "🛒  Point of Sale", "📦  Inventory"]
        
        for group_name, items in groups:
            visible_items = []
            
            for text, cmd in items:
                if role == 'admin':
                    visible_items.append((text, cmd))
                elif role == 'cashier':
                    if text in allowed_for_cashier:
                        visible_items.append((text, cmd))
            
            if visible_items:
                ctk.CTkLabel(self.sidebar, text=group_name, font=Fonts.SMALL_BOLD, 
                             text_color=Colors.TEXT_SECONDARY).pack(anchor="w", padx=Dims.PADDING, pady=(20, 5))
                             
                for text, cmd in visible_items:
                    btn = ctk.CTkButton(self.sidebar, text=text, command=lambda c=cmd, t=text: self.navigate(c, t),
                                        font=Fonts.BODY, height=40, fg_color="transparent", 
                                        text_color=Colors.TEXT_PRIMARY, anchor="w", corner_radius=8)
                    btn.pack(fill="x", padx=Dims.SMALL_PADDING, pady=2)
                    self.nav_btns[text] = btn

    def create_topbar(self):
        # Time
        self.lbl_time = ctk.CTkLabel(self.topbar, text="", font=Fonts.BODY, text_color=Colors.TEXT_SECONDARY)
        self.lbl_time.pack(side="left", padx=30)
        self.update_time()
        
        # User Profile
        user_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        user_frame.pack(side="right", padx=30)
        
        role = auth_manager.get_current_user_role().upper()
        name = auth_manager.current_user['username']
        
        ctk.CTkLabel(user_frame, text=name, font=Fonts.BODY_BOLD, text_color=Colors.TEXT_PRIMARY).pack(anchor="e")
        ctk.CTkLabel(user_frame, text=role, font=Fonts.SMALL, text_color=Colors.TEXT_SECONDARY).pack(anchor="e")
        
        ctk.CTkButton(self.topbar, text="Logout", width=80, height=32, command=self.logout_action,
                      fg_color=Colors.BG_MAIN, text_color=Colors.DANGER, hover_color=("#fee", "#411")).pack(side="right")

    def update_time(self):
        now = datetime.now().strftime("%A, %d %B %Y | %H:%M %p")
        self.lbl_time.configure(text=now)
        self.after(1000, self.update_time)

    def navigate(self, command, btn_name):
        for name, btn in self.nav_btns.items():
            btn.configure(fg_color="transparent", text_color=Colors.TEXT_PRIMARY)
        self.nav_btns[btn_name].configure(fg_color=Colors.PRIMARY, text_color="white")
        command()

    def clear_content(self):
        for w in self.content_frame.winfo_children(): w.destroy()

    def show_home(self):
        self.clear_content()
        from ui.home import HomeFrame
        # Pass a lambda specifically handling internal routing methods
        HomeFrame(self.content_frame, self.handle_internal_nav).pack(fill="both", expand=True)

    def handle_internal_nav(self, target):
        methods = {
            "show_pos": self.show_pos,
            "show_products": self.show_products,
            "show_reports": self.show_reports
        }
        if target in methods:
            # Highlight sidebar button logic would go here ideally
            methods[target]()

    def show_pos(self):
        self.clear_content()
        from ui.pos import POSFrame
        POSFrame(self.content_frame).pack(fill="both", expand=True)

    def show_products(self):
        self.clear_content()
        from ui.products import ProductFrame
        ProductFrame(self.content_frame).pack(fill="both", expand=True)
        
    def show_purchases(self):
        self.clear_content()
        from ui.purchases import PurchasesFrame
        PurchasesFrame(self.content_frame).pack(fill="both", expand=True)

    def show_reports(self):
        self.clear_content()
        from ui.reports import ReportsFrame
        ReportsFrame(self.content_frame).pack(fill="both", expand=True)

    def show_users(self):
        self.clear_content()
        from ui.users import UsersFrame
        UsersFrame(self.content_frame).pack(fill="both", expand=True)

    def show_tools(self):
        self.clear_content()
        from ui.tools import ToolsFrame
        ToolsFrame(self.content_frame).pack(fill="both", expand=True)
        
    def show_customers_stub(self):
        # Just reuse POS customer dialog logic or a simple placeholder
        # For professional feel, it redirects to a nice "Coming Soon" or reuses CRUD
        self.clear_content()
        ctk.CTkLabel(self.content_frame, text="Customer Management Module", font=Fonts.H1).pack(pady=50)
        ctk.CTkLabel(self.content_frame, text="(Accessible via POS for now)", font=Fonts.BODY).pack()

    def logout_action(self):
        auth_manager.logout()
        if self.on_logout: self.on_logout()
