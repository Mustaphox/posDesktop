import customtkinter as ctk
from database import add_product, get_all_products, update_product, delete_product
from utils.helpers import format_currency, validate_float, validate_int
from ui.styles import Colors, Fonts, Dims
from tkinter import messagebox

class ProductFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # --- Top Bar ---

        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.pack(fill="x", pady=(0, Dims.PADDING))
        
        title_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        title_frame.pack(side="left")
        ctk.CTkLabel(title_frame, text="Product Management", font=Fonts.H2, text_color=Colors.TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(title_frame, text="Manage inventory and pricing", font=Fonts.SMALL, text_color=Colors.TEXT_SECONDARY).pack(anchor="w")
        
        self.add_btn = ctk.CTkButton(self.top_bar, text="+ Add Product", font=Fonts.BODY_BOLD, 
                                     height=Dims.BTN_HEIGHT, fg_color=Colors.PRIMARY,
                                     command=self.open_add_dialog)
        self.add_btn.pack(side="right")

        # --- Filter / Search Bar ---
        self.filter_frame = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, corner_radius=Dims.CORNER_RADIUS)
        self.filter_frame.pack(fill="x", pady=(0, Dims.PADDING))
        
        ctk.CTkLabel(self.filter_frame, text="Search:", font=Fonts.BODY).pack(side="left", padx=15, pady=10)
        self.search_entry = ctk.CTkEntry(self.filter_frame, placeholder_text="Name or Barcode...", width=300, font=Fonts.BODY)
        self.search_entry.pack(side="left", padx=(0,15), pady=10)
        self.search_entry.bind("<KeyRelease>", self.load_products)
        
        # --- Table Header ---
        self.header_frame = ctk.CTkFrame(self, fg_color=Colors.SECONDARY, height=40, corner_radius=Dims.CORNER_RADIUS)
        self.header_frame.pack(fill="x", pady=(0, 5))
        
        # Structure: (Name, Weight, Anchor)
        self.cols_config = [
            ("ID", 1, "center"), 
            ("Name", 5, "w"), 
            ("Barcode", 3, "center"), 
            ("Price", 2, "e"), 
            ("Stock", 2, "center"), 
            ("Category", 3, "w"), 
            ("Type", 2, "center"), # Added explicit header for Type
            ("Actions", 3, "center")
        ]
        
        for i, (col, w, anchor) in enumerate(self.cols_config):
            self.header_frame.grid_columnconfigure(i, weight=w)
            ctk.CTkLabel(self.header_frame, text=col, font=Fonts.BODY_BOLD, text_color="white").grid(row=0, column=i, sticky="ew", pady=8)

        # --- Product List ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True)
        
        self.load_products()

    def load_products(self, event=None):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        search = self.search_entry.get()
        products = get_all_products(search)
        
        for i, p in enumerate(products):
            row = ctk.CTkFrame(self.scroll_frame, fg_color=Colors.BG_CARD if i % 2 == 0 else "transparent", corner_radius=5)
            row.pack(fill="x", pady=2)
            
            for j, (name, w, anchor) in enumerate(self.cols_config):
                row.grid_columnconfigure(j, weight=w)
                
                if name == "ID":
                    ctk.CTkLabel(row, text=str(p['id']), font=Fonts.BODY).grid(row=0, column=0)
                elif name == "Name":
                    ctk.CTkLabel(row, text=p['name'], font=Fonts.BODY, anchor="w").grid(row=0, column=1, sticky="ew", padx=10)
                elif name == "Barcode":
                    ctk.CTkLabel(row, text=p['barcode'] or "-", font=Fonts.MONO).grid(row=0, column=2)
                elif name == "Price":
                    ctk.CTkLabel(row, text=format_currency(p['price_sell']), font=Fonts.BODY).grid(row=0, column=3, sticky="e", padx=10)
                elif name == "Stock":
                    stock = p['stock_qty']
                    color = Colors.DANGER if stock <= 5 else Colors.TEXT_PRIMARY
                    ctk.CTkLabel(row, text=str(stock), font=Fonts.BODY, text_color=color).grid(row=0, column=4)
                elif name == "Category":
                    ctk.CTkLabel(row, text=p['category'] or "-", font=Fonts.BODY, anchor="w").grid(row=0, column=5, sticky="ew", padx=10)
                elif name == "Type":
                    type_lbl = "TOBACCO" if p.get('is_tobacco') else "STD" 
                    type_col = Colors.DANGER if p.get('is_tobacco') else Colors.TEXT_SECONDARY
                    ctk.CTkLabel(row, text=type_lbl, font=Fonts.SMALL, text_color=type_col).grid(row=0, column=6)
                elif name == "Actions":
                    actions = ctk.CTkFrame(row, fg_color="transparent")
                    actions.grid(row=0, column=7, pady=5)
                    ctk.CTkButton(actions, text="Edit", width=60, height=28, font=Fonts.SMALL,
                                  fg_color=Colors.SECONDARY, hover_color=Colors.SECONDARY_HOVER,
                                  command=lambda item=p: self.open_edit_dialog(item)).pack(side="left", padx=2)
                    ctk.CTkButton(actions, text="Del", width=60, height=28, font=Fonts.SMALL,
                                  fg_color=Colors.DANGER, hover_color=Colors.DANGER_HOVER,
                                  command=lambda item=p: self.delete_product_action(item)).pack(side="left", padx=2)

    def open_add_dialog(self):
        ProductDialog(self, "Add Product", on_save=self.load_products)
        
    def open_edit_dialog(self, product):
        ProductDialog(self, "Edit Product", product=product, on_save=self.load_products)

    def delete_product_action(self, product):
        if messagebox.askyesno("Confirm Delete", f"Delete {product['name']}?"):
            success, msg = delete_product(product['id'])
            if success:
                self.load_products()
            else:
                messagebox.showerror("Error", msg)

class ProductDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, product=None, on_save=None):
        super().__init__(parent)
        self.title(title)
        # Taller window to fit all fields
        self.geometry("450x650")
        self.configure(fg_color=Colors.BG_MAIN)
        self.product = product
        self.on_save = on_save
        
        # Center Window (rough approx)
        self.geometry(f"+{parent.winfo_rootx()+100}+{parent.winfo_rooty()+50}")
        
        # 1. Header (Top)
        ctk.CTkLabel(self, text=title, font=Fonts.H2, text_color=Colors.PRIMARY).pack(pady=20, side="top")
        
        # 2. Buttons (Bottom - Pack first to ensure visibility)
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=20, fill="x", padx=30, side="bottom")
        
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="transparent", border_width=1, 
                      text_color=Colors.TEXT_PRIMARY, command=self.destroy).pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Save Product", fg_color=Colors.SUCCESS, text_color="white",
                      command=self.save).pack(side="right", expand=True, fill="x", padx=(10, 0))

        # 3. Form (Fills remaining space)
        # Using Scrollable Frame just in case
        self.form_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.form_frame.pack(padx=30, fill="both", expand=True)
        
        self.fields = {}
        labels = ["Name *", "Barcode", "Category", "Buy Price", "Sell Price *", "Stock Qty"]
        keys = ["name", "barcode", "category", "price_buy", "price_sell", "stock_qty"]
        
        for i, lbl in enumerate(labels):
            ctk.CTkLabel(self.form_frame, text=lbl, font=Fonts.BODY, anchor="w").pack(fill="x", pady=(5,0))
            entry = ctk.CTkEntry(self.form_frame, height=Dims.INPUT_HEIGHT, font=Fonts.BODY)
            entry.pack(fill="x", pady=(2,0))
            self.fields[keys[i]] = entry
            
            if product:
                val = product.get(keys[i])
                if val is not None:
                    entry.insert(0, str(val))
                    
        # Tobacco Toggle
        self.tobacco_var = ctk.IntVar(value=product['is_tobacco'] if product else 0)
        ctk.CTkCheckBox(self.form_frame, text="Tobacco Product (100% Tax)", variable=self.tobacco_var, 
                        font=Fonts.BODY).pack(pady=20, anchor="w")
        
        self.grab_set()
        
    def save(self):
        data = {k: v.get() for k, v in self.fields.items()}
        
        if not data['name'] or not data['price_sell']:
            messagebox.showerror("Validation Error", "Name and Sell Price are required.")
            return
            
        price_buy = validate_float(data['price_buy']) or 0.0
        price_sell = validate_float(data['price_sell'])
        stock_qty = validate_int(data['stock_qty']) or 0
        is_tobacco = self.tobacco_var.get()
        
        if price_sell is None:
            messagebox.showerror("Validation Error", "Invalid Sell Price format")
            return
            
        if self.product:
            success, msg = update_product(self.product['id'], data['name'], data['barcode'], 
                                          data['category'], price_buy, price_sell, stock_qty, 
                                          is_tobacco=is_tobacco)
        else:
            success, msg = add_product(data['name'], data['barcode'], data['category'], 
                                       price_buy, price_sell, stock_qty,
                                       is_tobacco=is_tobacco)
                                       
        if success:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            messagebox.showerror("Database Error", msg)
