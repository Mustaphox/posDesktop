import customtkinter as ctk
from database import get_all_products, process_sale, get_all_customers
from auth import auth_manager
from utils.helpers import format_currency
from ui.styles import Colors, Fonts, Dims
from tkinter import messagebox

class POSFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # Layout: 
        # Left (65%): Search Bar + Product Grid
        # Right (35%): Customer + Cart + Totals
        
        self.grid_columnconfigure(0, weight=65)
        self.grid_columnconfigure(1, weight=35)
        self.grid_rowconfigure(0, weight=1)
        
        self.left_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, Dims.PADDING))
        
        self.right_panel = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, corner_radius=Dims.CORNER_RADIUS)
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        
        self.setup_left_panel()
        self.setup_right_panel()
        
        self.cart = []
        self.products = []
        self.customers = []
        self.selected_customer_id = None
        self.discount_val = 0.0
        
        self.load_products()

    def setup_left_panel(self):
        # 1. Search Bar
        search_frame = ctk.CTkFrame(self.left_panel, fg_color=Colors.BG_CARD, height=70, corner_radius=Dims.CORNER_RADIUS)
        search_frame.pack(fill="x", pady=(0, Dims.PADDING))
        search_frame.pack_propagate(False)
        
        icon = ctk.CTkLabel(search_frame, text="🔍", font=("Segoe UI", 20))
        icon.pack(side="left", padx=20)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Scan Barcode or Search by Name...",
                                         font=Fonts.H3, border_width=0, fg_color="transparent")
        self.search_entry.pack(side="left", fill="both", expand=True, padx=10)
        self.search_entry.bind("<KeyRelease>", self.load_products)
        self.search_entry.bind("<Return>", self.quick_add)
        
        # 2. Product Catalog
        self.catalog_scroll = ctk.CTkScrollableFrame(self.left_panel, fg_color="transparent")
        self.catalog_scroll.pack(fill="both", expand=True)

    def setup_right_panel(self):
        # STRATEGY: Pack Bottom elements FIRST to ensure they are always visible (anchored to bottom).
        # Then pack Top elements (Header).
        # Finally pack the Middle element (Cart) with expand=True to taking remaining space.

        # --- BOTTOM SECTION (Payment, Total, Summaries) ---
        
        # 1. Final Total Card (Bottom-most)
        total_card = ctk.CTkFrame(self.right_panel, fg_color=Colors.PRIMARY, corner_radius=0, height=80)
        total_card.pack(side="bottom", fill="x")
        
        self.lbl_total = ctk.CTkLabel(total_card, text="0.00 DA", font=("Segoe UI", 32, "bold"), text_color="white")
        self.lbl_total.place(relx=0.5, rely=0.4, anchor="center")
        ctk.CTkLabel(total_card, text="Total Amount", font=Fonts.SMALL, text_color="white").place(relx=0.5, rely=0.7, anchor="center")
        
        # 2. Pay Button (Above Total Card)
        self.pay_btn = ctk.CTkButton(self.right_panel, text="PAY NOW", font=Fonts.H3, height=60,
                                     fg_color=Colors.SUCCESS, hover_color=Colors.SUCCESS_HOVER,
                                     command=self.checkout)
        self.pay_btn.pack(side="bottom", fill="x", padx=Dims.PADDING, pady=10)
        
        # 3. Totals Summary (Subtotal, Tax, Disc) - Above Pay Button
        totals = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        totals.pack(side="bottom", fill="x", padx=Dims.PADDING, pady=10)
        
        self.lbl_tobacco = self.add_summary_row(totals, "Tobacco Tax", color=Colors.DANGER)
        self.lbl_vat = self.add_summary_row(totals, "VAT (15%)")
        self.lbl_disc = self.add_summary_row(totals, "Discount", color=Colors.SUCCESS)
        self.lbl_subtotal = self.add_summary_row(totals, "Subtotal")
        
        # --- TOP SECTION ---
        
        # 4. Header (Customer)
        header = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        header.pack(side="top", fill="x", padx=Dims.PADDING, pady=Dims.PADDING)
        
        ctk.CTkLabel(header, text="Cart", font=Fonts.H2, text_color=Colors.TEXT_PRIMARY).pack(side="left")
        ctk.CTkButton(header, text="Clear", width=60, height=28, fg_color=Colors.BG_MAIN, 
                      text_color=Colors.DANGER, command=self.clear_cart).pack(side="right")
        
        self.cust_btn = ctk.CTkButton(self.right_panel, text="👤 Walk-in Customer", 
                                      fg_color=Colors.BG_MAIN, text_color=Colors.TEXT_PRIMARY,
                                      height=40, command=self.select_customer)
        self.cust_btn.pack(side="top", fill="x", padx=Dims.PADDING, pady=(0, 10))
        
        # --- MIDDLE SECTION (Expands) ---
        
        # 5. Cart Items
        self.cart_scroll = ctk.CTkScrollableFrame(self.right_panel, fg_color=Colors.BG_MAIN, corner_radius=Dims.CORNER_RADIUS)
        self.cart_scroll.pack(side="top", fill="both", expand=True, padx=Dims.PADDING, pady=(0, 10))

    def add_summary_row(self, parent, label, color=Colors.TEXT_SECONDARY):
        f = ctk.CTkFrame(parent, fg_color="transparent", height=24)
        f.pack(fill="x", pady=2)
        ctk.CTkLabel(f, text=label, font=Fonts.BODY, text_color=Colors.TEXT_SECONDARY).pack(side="left")
        v = ctk.CTkLabel(f, text="0.00", font=Fonts.BODY_BOLD, text_color=color)
        v.pack(side="right")
        return v

    def load_products(self, event=None):
        query = self.search_entry.get()
        self.products = get_all_products(query)
        
        for w in self.catalog_scroll.winfo_children(): w.destroy()
        
        # Grid layout for products
        cols = 3
        self.catalog_scroll.grid_columnconfigure(0, weight=1)
        self.catalog_scroll.grid_columnconfigure(1, weight=1)
        self.catalog_scroll.grid_columnconfigure(2, weight=1)
        
        for i, p in enumerate(self.products):
            self.create_product_card(p, i, cols)

    def create_product_card(self, p, i, cols):
        is_tob = p.get('is_tobacco', 0)
        name = p['name']
        price = format_currency(p['price_sell'])
        
        card = ctk.CTkButton(self.catalog_scroll, text="", fg_color=Colors.BG_CARD, 
                             hover_color=Colors.BORDER[0], height=100, corner_radius=Dims.CORNER_RADIUS,
                             command=lambda: self.add_to_cart(p))
        card.grid(row=i//cols, column=i%cols, sticky="ew", padx=5, pady=5)
        
        # Content workaround (Button text alignment is limited, using Labels on top of button logic is hard in Tkinter without complexity)
        # Using multiline text in button
        txt = f"{name}\n{price}"
        if is_tob: txt += "\n🚬 Tax Applied"
        card.configure(text=txt, font=Fonts.BODY_BOLD, text_color=Colors.TEXT_PRIMARY)

    def quick_add(self, event):
        query = self.search_entry.get()
        matches = [p for p in self.products if p['barcode'] == query]
        if matches:
            self.add_to_cart(matches[0])
            self.search_entry.delete(0, 'end')

    def add_to_cart(self, p):
        # Check existing
        for item in self.cart:
            if item['id'] == p['id']:
                item['quantity'] += 1
                self.update_cart()
                return

        self.cart.append({
            'id': p['id'], 'name': p['name'], 'price': p['price_sell'], 
            'quantity': 1, 'is_tobacco': p.get('is_tobacco', 0)
        })
        self.update_cart()

    def update_cart(self):
        for w in self.cart_scroll.winfo_children(): w.destroy()
        
        subtotal = 0
        tobacco = 0
        vat = 0
        
        for i, item in enumerate(self.cart):
            row = ctk.CTkFrame(self.cart_scroll, fg_color="transparent")
            row.pack(fill="x", pady=5)
            
            # Name
            ctk.CTkLabel(row, text=item['name'], font=Fonts.BODY_BOLD, width=120, anchor="w").pack(side="left")
            
            # Qty
            ctk.CTkButton(row, text="-", width=25, height=25, fg_color=Colors.BG_CARD, text_color=Colors.TEXT_PRIMARY,
                          command=lambda x=i: self.change_qty(x, -1)).pack(side="left", padx=2)
            ctk.CTkLabel(row, text=str(item['quantity']), width=20).pack(side="left")
            ctk.CTkButton(row, text="+", width=25, height=25, fg_color=Colors.BG_CARD, text_color=Colors.TEXT_PRIMARY,
                          command=lambda x=i: self.change_qty(x, 1)).pack(side="left", padx=2)
            
            # Calc
            qty = item['quantity']
            price = item['price']
            line_base = qty * price
            
            line_tob = line_base if item['is_tobacco'] else 0
            line_vat = (line_base + line_tob) * 0.15
            line_final = line_base + line_tob + line_vat
            
            item['subtotal'] = line_final # Storing final for simplicity in DB insertion later
            item['tax'] = line_vat      # CORRECT KEY for database.py
            item['tobacco_tax'] = line_tob # CORRECT KEY for database.py
            
            subtotal += line_base
            tobacco += line_tob
            vat += line_vat
            
            # Display Total
            ctk.CTkLabel(row, text=format_currency(line_final), font=Fonts.BODY_BOLD, anchor="e").pack(side="right")

        self.lbl_subtotal.configure(text=format_currency(subtotal))
        self.lbl_tobacco.configure(text=format_currency(tobacco))
        self.lbl_vat.configure(text=format_currency(vat))
        self.lbl_total.configure(text=format_currency(subtotal + tobacco + vat))
        
        self.current_totals = {
            'subtotal': subtotal, 'tax_vat': vat, 'tax_tobacco': tobacco,
            'grand_total': subtotal + tobacco + vat, 'discount': 0
        }

    def change_qty(self, idx, delta):
        self.cart[idx]['quantity'] += delta
        if self.cart[idx]['quantity'] < 1: self.cart.pop(idx)
        self.update_cart()

    def clear_cart(self):
        self.cart = []
        self.update_cart()

    def select_customer(self):
        customers = get_all_customers()
        d = ctk.CTkToplevel(self)
        d.title("Customer")
        d.geometry("300x400")
        
        s = ctk.CTkScrollableFrame(d)
        s.pack(fill="both", expand=True)
        
        ctk.CTkButton(s, text="Walk-in", fg_color="transparent", border_width=1, text_color="black",
                      command=lambda: self.set_cust(None, "Walk-in Customer", d)).pack(fill="x", pady=2)
                      
        for c in customers:
            ctk.CTkButton(s, text=c['name'], fg_color=Colors.BG_MAIN, 
                          command=lambda x=c: self.set_cust(x['id'], x['name'], d)).pack(fill="x", pady=2)

    def set_cust(self, cid, name, win):
        self.selected_customer_id = cid
        self.cust_btn.configure(text=f"👤 {name}")
        win.destroy()

    def checkout(self):
        if not self.cart: 
            messagebox.showwarning("Empty Cart", "Please add items to the cart first.")
            return

        # Double-click protection
        self.pay_btn.configure(state="disabled", text="PROCESSING...")
        self.update_idletasks()
        
        # Confirm (Optional, but safe)
        total_str = format_currency(self.current_totals['grand_total'])
        if not messagebox.askyesno("Confirm Payment", f"Confirm CASH payment of {total_str}?"):
            self.pay_btn.configure(state="normal", text="PAY NOW")
            return

        # Process Sale
        try:
            cashier = auth_manager.current_user['id']
            # FORCE CASH PAYMENT
            success, result = process_sale(
                cashier_id=cashier, 
                cart_items=self.cart, 
                total_amount=self.current_totals['subtotal'], 
                tax_amount=self.current_totals['tax_vat'],
                tax_tobacco=self.current_totals['tax_tobacco'],
                discount_amount=self.current_totals['discount'], 
                grand_total=self.current_totals['grand_total'],
                payment_method="cash",  # <--- ONLY CASH
                customer_id=self.selected_customer_id
            )
            
            if success:
                # Success Logic
                messagebox.showinfo("Payment Successful", f"Transaction Complete!\nInvoice: {result}\n\nStock Updated.")
                self.clear_cart()
                # Reset button state is handled by clear_cart refreshing UI potentially, but we ensure it here
            else:
                messagebox.showerror("Transaction Failed", f"Database Error:\n{result}")
                
        except Exception as e:
            messagebox.showerror("System Error", str(e))
        finally:
            self.pay_btn.configure(state="normal", text="PAY NOW")
