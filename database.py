import sqlite3
import os
from datetime import datetime
import bcrypt
from utils.helpers import get_app_path

DB_NAME = get_app_path("pos.db")

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- CORE TABLES ---

    # Users
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'cashier', -- 'admin', 'manager', 'cashier'
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Products (Enhanced)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        barcode TEXT UNIQUE,
        category TEXT,
        price_buy REAL DEFAULT 0.0,
        price_sell REAL NOT NULL,
        stock_qty INTEGER DEFAULT 0,
        is_tobacco INTEGER DEFAULT 0, -- 1 = Yes, 0 = No
        tax_rate REAL DEFAULT 0.15,   -- Default 15% VAT
        supplier_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Sales (Enhanced)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id TEXT UNIQUE NOT NULL,
        cashier_id INTEGER,
        customer_id INTEGER,          -- Link to customer
        total_amount REAL NOT NULL,
        tax_amount REAL DEFAULT 0.0,
        tax_tobacco_amount REAL DEFAULT 0.0, -- Specific tobacco tax total
        discount_amount REAL DEFAULT 0.0,
        grand_total REAL NOT NULL,
        payment_method TEXT DEFAULT 'cash',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cashier_id) REFERENCES users (id)
    )
    ''')

    # Sale Items (Enhanced)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sale_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        price_at_sale REAL NOT NULL,
        cost_at_sale REAL DEFAULT 0.0, -- For profit calc
        tax_amount REAL DEFAULT 0.0,   -- Calculated tax for this item
        tobacco_tax_amount REAL DEFAULT 0.0,
        subtotal REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES sales (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # --- NEW MODULE TABLES ---

    # Customers
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE,
        email TEXT,
        points INTEGER DEFAULT 0,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Suppliers
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        tax_id TEXT,
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Purchases
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        invoice_number TEXT,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        total_cost REAL NOT NULL,
        notes TEXT,
        FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
    )
    ''')

    # Purchase Items
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS purchase_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        cost_price REAL NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (purchase_id) REFERENCES purchases (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')
    
    # Discounts (Configuration)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS discounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL, -- 'percentage' or 'fixed'
        value REAL NOT NULL,
        is_active INTEGER DEFAULT 1
    )
    ''')

    # Monthly Archives (Audit)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS monthly_archives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        month_year TEXT UNIQUE NOT NULL, -- e.g., '2023-10'
        total_sales REAL NOT NULL,
        total_tax_vat REAL NOT NULL,
        total_tax_tobacco REAL NOT NULL,
        total_profit REAL NOT NULL,
        start_date TIMESTAMP,
        end_date TIMESTAMP,
        closed_by INTEGER,
        closed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create default admin if not exists
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        password = "admin".encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password, salt)
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                       ('admin', hashed, 'admin'))
        print("Default admin user created: admin / admin")

    conn.commit()
    conn.close()
    
    # Run Safe Migrations for existing Databases
    migrate_db()

def migrate_db():
    """ Safely adds new columns to existing tables if they don't exist """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Helper to add column
    def add_col(table, col, dtype):
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col} {dtype}")
            print(f"Migrated: Added {col} to {table}")
        except sqlite3.OperationalError:
            pass # Column likely exists

    # Products upgrades
    add_col('products', 'is_tobacco', 'INTEGER DEFAULT 0')
    add_col('products', 'tax_rate', 'REAL DEFAULT 0.15')
    add_col('products', 'supplier_id', 'INTEGER')

    # Sales upgrades
    add_col('sales', 'customer_id', 'INTEGER')
    add_col('sales', 'tax_tobacco_amount', 'REAL DEFAULT 0.0')
    
    # Sale Items upgrades
    add_col('sale_items', 'cost_at_sale', 'REAL DEFAULT 0.0')
    add_col('sale_items', 'tax_amount', 'REAL DEFAULT 0.0')
    add_col('sale_items', 'tobacco_tax_amount', 'REAL DEFAULT 0.0')

    conn.commit()
    conn.close()

# --- Product CRUD ---

def add_product(name, barcode, category, price_buy, price_sell, stock_qty, is_tobacco=0, supplier_id=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO products (name, barcode, category, price_buy, price_sell, stock_qty, is_tobacco, supplier_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, barcode, category, price_buy, price_sell, stock_qty, is_tobacco, supplier_id))
        conn.commit()
        return True, "Product added successfully"
    except sqlite3.IntegrityError:
        return False, "Barcode already exists"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_all_products(search_query=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    base_query = "SELECT * FROM products"
    params = []
    
    if search_query:
        base_query += " WHERE name LIKE ? OR barcode LIKE ?"
        params.extend([f"%{search_query}%", f"%{search_query}%"])
        
    base_query += " ORDER BY name"
    
    cursor.execute(base_query, params)
    products = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return products

def update_product(id, name, barcode, category, price_buy, price_sell, stock_qty, is_tobacco=0, supplier_id=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE products 
            SET name=?, barcode=?, category=?, price_buy=?, price_sell=?, stock_qty=?, is_tobacco=?, supplier_id=?
            WHERE id=?
        ''', (name, barcode, category, price_buy, price_sell, stock_qty, is_tobacco, supplier_id, id))
        conn.commit()
        return True, "Product updated successfully"
    except sqlite3.IntegrityError:
        return False, "Barcode already exists"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_product(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM products WHERE id = ?", (id,))
        conn.commit()
        return True, "Product deleted"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

# --- Sales Transaction ---

def process_sale(cashier_id, cart_items, total_amount, tax_amount, tax_tobacco, discount_amount, grand_total, payment_method, customer_id=None):
    import time
    conn = get_db_connection()
    cursor = conn.cursor()
    
    transaction_id = f"TRX-{int(time.time())}"
    
    try:
        # 1. Create Sale Record
        cursor.execute('''
            INSERT INTO sales (transaction_id, cashier_id, customer_id, total_amount, tax_amount, tax_tobacco_amount, discount_amount, grand_total, payment_method)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (transaction_id, cashier_id, customer_id, total_amount, tax_amount, tax_tobacco, discount_amount, grand_total, payment_method))
        
        sale_id = cursor.lastrowid
        
        # 2. Add Items & Update Stock
        for item in cart_items:
            # item dict now needs: id, quantity, price, subtotal, tax_val, tobacco_tax_val, cost
            
            # Fetch current cost from DB to lock it in at moment of sale
            cursor.execute("SELECT price_buy FROM products WHERE id = ?", (item['id'],))
            res = cursor.fetchone()
            current_cost = res['price_buy'] if res else 0.0

            cursor.execute('''
                INSERT INTO sale_items (sale_id, product_id, quantity, price_at_sale, cost_at_sale, tax_amount, tobacco_tax_amount, subtotal)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (sale_id, item['id'], item['quantity'], item['price'], current_cost, item.get('tax',0), item.get('tobacco_tax',0), item['subtotal']))
            
            # Update stock
            cursor.execute('UPDATE products SET stock_qty = stock_qty - ? WHERE id = ?', 
                           (item['quantity'], item['id']))
            
        conn.commit()
        return True, transaction_id
        
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# --- Advanced Reports ---

def get_daily_sales_report(start_date, end_date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            count(*) as count, 
            sum(grand_total) as total_revenue,
            sum(tax_amount) as total_vat,
            sum(tax_tobacco_amount) as total_tobacco,
            sum(discount_amount) as total_discount
        FROM sales 
        WHERE date(created_at) BETWEEN ? AND ?
    ''', (start_date, end_date))
    summary = cursor.fetchone()
    
    cursor.execute('''
        SELECT s.*, u.username 
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE date(s.created_at) BETWEEN ? AND ?
        ORDER BY s.created_at DESC
    ''', (start_date, end_date))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    
    return {
        'summary': dict(summary),
        'transactions': rows
    }
    
def get_daily_sales(date_str=None):
    # Compatibility wrapper for existing code
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    report = get_daily_sales_report(date_str, date_str)
    return {
        'count': report['summary']['count'] or 0,
        'total': report['summary']['total_revenue'] or 0.0,
        'sales': report['transactions']
    }

def get_sales_history(search_query=""):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT s.*, u.username as cashier_name 
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE 1=1
    '''
    params = []
    
    if search_query:
        query += " AND (s.transaction_id LIKE ? OR u.username LIKE ?)"
        params.extend([f"%{search_query}%", f"%{search_query}%"])
        
    query += " ORDER BY s.created_at DESC"
    
    cursor.execute(query, params)
    sales = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return sales

def get_sale_items(sale_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT si.*, p.name as product_name, p.barcode
        FROM sale_items si
        LEFT JOIN products p ON si.product_id = p.id
        WHERE si.sale_id = ?
    ''', (sale_id,))
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items

def get_best_sellers(limit=5):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.name, sum(si.quantity) as total_qty, sum(si.subtotal) as total_revenue
        FROM sale_items si
        JOIN products p ON si.product_id = p.id
        GROUP BY p.id
        ORDER BY total_qty DESC
        LIMIT ?
    ''', (limit,))
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items

# --- Suppliers & Purchases ---

def get_all_suppliers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM suppliers ORDER BY name")
    data = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return data

def add_supplier(name, phone, tax_id, address):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO suppliers (name, phone, tax_id, address) VALUES (?,?,?,?)", 
                       (name, phone, tax_id, address))
        conn.commit()
        return True, "Supplier added"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def process_purchase(supplier_id, invoice_number, items, total_cost, notes):
    # items = [{'product_id': 1, 'quantity': 10, 'cost': 5.0, 'subtotal': 50.0}]
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO purchases (supplier_id, invoice_number, total_cost, notes) 
            VALUES (?, ?, ?, ?)
        ''', (supplier_id, invoice_number, total_cost, notes))
        pid = cursor.lastrowid
        
        for item in items:
            cursor.execute('''
                INSERT INTO purchase_items (purchase_id, product_id, quantity, cost_price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (pid, item['product_id'], item['quantity'], item['cost'], item['subtotal']))
            
            # Weighted Average Cost Logic (Simplified: Just update buy price? Or Avg?)
            # Commercial standard: Weighted Average.
            # New Avg Cost = ((Old Qty * Old Cost) + (New Qty * New Cost)) / (Old Qty + New Qty)
            
            cursor.execute("SELECT stock_qty, price_buy FROM products WHERE id=?", (item['product_id'],))
            p_data = cursor.fetchone()
            old_qty = p_data['stock_qty']
            old_cost = p_data['price_buy']
            
            new_qty = old_qty + item['quantity']
            if new_qty > 0:
                new_cost = ((old_qty * old_cost) + (item['quantity'] * item['cost'])) / new_qty
            else:
                new_cost = item['cost']
                
            cursor.execute("UPDATE products SET stock_qty=?, price_buy=? WHERE id=?", 
                           (new_qty, new_cost, item['product_id']))
                           
        conn.commit()
        return True, "Purchase Saved"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# --- Customer Management ---

def get_all_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers ORDER BY name")
    data = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return data

def add_customer(name, phone, email, notes):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO customers (name, phone, email, notes) VALUES (?,?,?,?)", 
                       (name, phone, email, notes))
        conn.commit()
        return True, "Customer added"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

# --- User Management ---

def get_all_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role, is_active, created_at FROM users")
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return users

def add_user(username, password, role):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                       (username, hashed, role))
        conn.commit()
        return True, "User added"
    except sqlite3.IntegrityError:
        return False, "Username already exists"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_user_password(user_id, new_password):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(new_password.encode('utf-8'), salt)
        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hashed, user_id))
        conn.commit()
        return True, "Password updated"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return True, "User deleted"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
