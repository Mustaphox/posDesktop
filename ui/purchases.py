import customtkinter as ctk
from database import get_all_suppliers, add_supplier, get_all_products, process_purchase
from utils.helpers import format_currency, validate_float, validate_int
from ui.styles import Colors, Fonts, Dims
from tkinter import messagebox

class PurchasesFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.tabview = ctk.CTkTabview(self, fg_color="transparent")
        self.tabview.pack(fill="both", expand=True)
        
        self.tab_suppliers = self.tabview.add("Suppliers")
        self.tab_entry = self.tabview.add("New Purchase Invoice")
        
        self.build_suppliers_tab()
        self.build_entry_tab()
        
    def build_suppliers_tab(self):
        # Header
        h = ctk.CTkFrame(self.tab_suppliers, fg_color="transparent")
        h.pack(fill="x", pady=10)
        ctk.CTkButton(h, text="+ Add Supplier", command=self.add_supplier_dialog, 
                      fg_color=Colors.PRIMARY).pack(side="right")
        
        # List
        self.supp_scroll = ctk.CTkScrollableFrame(self.tab_suppliers, fg_color="transparent")
        self.supp_scroll.pack(fill="both", expand=True)
        self.load_suppliers()
        
    def load_suppliers(self):
        for w in self.supp_scroll.winfo_children(): w.destroy()
        suppliers = get_all_suppliers()
        
        for s in suppliers:
            row = ctk.CTkFrame(self.supp_scroll, fg_color=Colors.BG_CARD)
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row, text=s['name'], font=Fonts.BODY_BOLD).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=f"Tax ID: {s['tax_id']}", font=Fonts.SMALL).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=s['phone'], font=Fonts.SMALL).pack(side="left", padx=10)

    def add_supplier_dialog(self):
        d = ctk.CTkToplevel(self)
        d.title("Add Supplier")
        d.geometry("400x400")
        
        fields = {}
        for lbl in ["Name", "Phone", "Tax ID", "Address"]:
            ctk.CTkLabel(d, text=lbl).pack(pady=(10,0))
            e = ctk.CTkEntry(d)
            e.pack(fill="x", padx=20)
            fields[lbl] = e
            
        def save():
            succ, msg = add_supplier(fields['Name'].get(), fields['Phone'].get(), 
                                     fields['Tax ID'].get(), fields['Address'].get())
            if succ:
                self.load_suppliers()
                d.destroy()
            else:
                messagebox.showerror("Error", msg)
                
        ctk.CTkButton(d, text="Save", command=save, fg_color=Colors.SUCCESS).pack(pady=20)

    def build_entry_tab(self):
        # Layout: Left (Form), Right (Items)
        main = ctk.CTkFrame(self.tab_entry, fg_color="transparent")
        main.pack(fill="both", expand=True)
        
        left = ctk.CTkFrame(main, fg_color=Colors.BG_CARD, width=300)
        left.pack(side="left", fill="y", padx=10, pady=10)
        
        ctk.CTkLabel(left, text="Invoice Info", font=Fonts.H3).pack(pady=10)
        
        self.supp_var = ctk.StringVar(value="Select Supplier")
        self.selected_supp_id = None
        ctk.CTkButton(left, textvariable=self.supp_var, command=self.select_supplier_popup, 
                      fg_color=Colors.SECONDARY).pack(fill="x", padx=10, pady=5)
        
        self.inv_num = ctk.CTkEntry(left, placeholder_text="Invoice Number")
        self.inv_num.pack(fill="x", padx=10, pady=5)
        
        # Add Item Section
        ctk.CTkLabel(left, text="Add Item", font=Fonts.H3).pack(pady=(20, 10))
        
        self.prod_var = ctk.StringVar(value="Select Product")
        self.selected_prod_id = None 
        ctk.CTkButton(left, textvariable=self.prod_var, command=self.select_product_popup,
                      fg_color=Colors.SECONDARY).pack(fill="x", padx=10, pady=5)
        
        self.qty_entry = ctk.CTkEntry(left, placeholder_text="Qty")
        self.qty_entry.pack(fill="x", padx=10, pady=5)
        
        self.cost_entry = ctk.CTkEntry(left, placeholder_text="Unit Cost")
        self.cost_entry.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(left, text="Add Line", command=self.add_line_item, 
                      fg_color=Colors.PRIMARY).pack(fill="x", padx=10, pady=15)
        
        # Right Side - List
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        self.lines_scroll = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.lines_scroll.pack(fill="both", expand=True)
        
        # Bottom
        foot = ctk.CTkFrame(right, fg_color=Colors.BG_CARD, height=60)
        foot.pack(fill="x")
        
        self.lbl_total_cost = ctk.CTkLabel(foot, text="Total: 0.00 DA", font=Fonts.H2)
        self.lbl_total_cost.pack(side="left", padx=20)
        
        ctk.CTkButton(foot, text="SAVE INVOICE", command=self.save_invoice, 
                      fg_color=Colors.SUCCESS, font=Fonts.BODY_BOLD).pack(side="right", padx=20)
        
        self.invoice_lines = [] # {pid, name, qty, cost, sub}

    def select_supplier_popup(self):
        # Simplified logic for brevity
        supps = get_all_suppliers()
        d = ctk.CTkToplevel(self)
        d.geometry("300x400")
        s = ctk.CTkScrollableFrame(d)
        s.pack(fill="both", expand=True)
        for x in supps:
            ctk.CTkButton(s, text=x['name'], fg_color=Colors.BG_MAIN, 
                          command=lambda v=x: self.set_supp(v, d)).pack(fill="x", pady=2)
                          
    def set_supp(self, supp, win):
        self.supp_var.set(supp['name'])
        self.selected_supp_id = supp['id']
        win.destroy()

    def select_product_popup(self):
        prods = get_all_products()
        d = ctk.CTkToplevel(self)
        d.geometry("300x400")
        s = ctk.CTkScrollableFrame(d)
        s.pack(fill="both", expand=True)
        for x in prods:
            ctk.CTkButton(s, text=f"{x['name']} (Stock: {x['stock_qty']})", fg_color=Colors.BG_MAIN, 
                          command=lambda v=x: self.set_prod(v, d)).pack(fill="x", pady=2)
                          
    def set_prod(self, prod, win):
        self.prod_var.set(prod['name'])
        self.selected_prod_id = prod['id']
        win.destroy()

    def add_line_item(self):
        try:
            qty = int(self.qty_entry.get())
            cost = float(self.cost_entry.get())
            if not self.selected_prod_id: raise ValueError
        except:
            messagebox.showerror("Error", "Invalid Input")
            return
            
        sub = qty * cost
        self.invoice_lines.append({
            'product_id': self.selected_prod_id,
            'name': self.prod_var.get(),
            'quantity': qty,
            'cost': cost,
            'subtotal': sub
        })
        self.update_lines_ui()
        
    def update_lines_ui(self):
        for w in self.lines_scroll.winfo_children(): w.destroy()
        total = 0
        for item in self.invoice_lines:
            f = ctk.CTkFrame(self.lines_scroll, fg_color=Colors.BG_CARD)
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=item['name'], width=150, anchor="w").pack(side="left", padx=5)
            ctk.CTkLabel(f, text=f"x{item['quantity']} @ {item['cost']}", width=100).pack(side="left")
            ctk.CTkLabel(f, text=format_currency(item['subtotal']), width=80, anchor="e").pack(side="right", padx=10)
            total += item['subtotal']
            
        self.lbl_total_cost.configure(text=f"Total: {format_currency(total)}")
        self.current_total = total

    def save_invoice(self):
        if not self.invoice_lines or not self.selected_supp_id:
            messagebox.showwarning("Incomplete", "Select Supplier and add items")
            return
            
        succ, msg = process_purchase(self.selected_supp_id, self.inv_num.get(), 
                                     self.invoice_lines, self.current_total, "")
        if succ:
            messagebox.showinfo("Success", "Stock Updated!")
            self.invoice_lines = []
            self.update_lines_ui()
        else:
            messagebox.showerror("Error", msg)
