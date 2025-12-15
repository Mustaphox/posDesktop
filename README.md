# POS PRO - Enterprise Cashier System

## 🌟 Overview
**POS PRO** is a commercial-grade Desktop Point of Sale application designed for reliability and speed. It offers a complete suite of tools for running a retail business, from processing sales and tracking inventory to managing suppliers and analyzing financial performance. It is built to be **fully offline** and **audit-compliant**.

## ✨ Key Features
*   **Commercial POS Interface**: Fast, keyboard-friendly sales screen with barcode support.
*   **Advanced Tax Engine**: Native support for **VAT (15%)** and **Tobacco Excise Tax (100%)**.
*   **Inventory Management**: Track stock levels, set low-stock alerts, and manage product variants.
*   **Procurement**: Manage Suppliers and process Purchase Invoices to increase stock.
*   **CRM (Customer Relationship Management)**: Track customer purchase history.
*   **Financial Reporting**: Real-time Net Profit, Tax Breakdown, and Daily/Monthly Revenue reports.
*   **Role-Based Security**: Granular access control for Admins, Managers, and Cashiers.

---

## 🚀 Installation & Usage

### Method 1: Running the Executable (Windows)
1.  Navigate to the `dist` folder.
2.  Run `DesktopPOS.exe`.
3.  **First Run**: The system will automatically create the `pos.db` database file.
4.  **Login**:
    *   **Username**: `admin`
    *   **Password**: `admin`

### Method 2: Running from Source
1.  Install Python 3.10+.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the application:
    ```bash
    python main.py
    ```

---

## 📚 Modules & User Guide

### 1. Sales (POS)
*   **Scan & Go**: Use the search bar to scan barcodes or type product names.
*   **Tax Logic**: Tobacco products automatically trigger a 100% tax calculation + 15% VAT breakdown in real-time.
*   **Checkout**: Supports Cash and Card payments.

### 2. Purchases & Inventory
*   **Suppliers**: Register your vendors in the `Purchases > Suppliers` tab.
*   **Stock Intake**: Use `New Purchase Invoice` to receive goods. This automatically updates your inventory counts and recalculates average costs.

### 3. Reports
*   **Daily Dashboard**: Instant view of today's Revenue, VAT collected, and Profits.
*   **Profit & Loss**: Deep dive into revenue vs. cost of goods sold (COGS).
*   **Monthly Closing**: Admin-only feature to officially freeze a month's data for accounting purposes.

---

## 🛡️ Security & Backup
*   **Data Persistence**: All data is stored in `pos.db`.
*   **Backup**: Use `Tools > Backup Database` to create a timestamped copy of your data.
*   **Audit Trail**: Transactions cannot be hard-deleted, maintaining a secure ledger.

## 🏗️ Technical Architecture
*   **Framework**: CustomTkinter (Python)
*   **Database**: SQLite 3
*   **Build System**: PyInstaller (One-file Mode)

---

## 📞 Support
For technical support or feature requests, please contact the IT Administration team.

*v2.0.0 - Enterprise Release*
