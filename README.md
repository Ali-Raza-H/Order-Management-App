# Order Management Dashboard

## Overview
- Manage customers, products, and orders in a PyQt5 dashboard with search and edits.
- Analytics view with KPIs, charts, filters, and export.
- Stock tracking with reorder thresholds, adjustments, and transaction history.
- Orders reserve stock on creation; failed orders roll back the stock change.
- Role-based access for admin vs staff workflows (Settings and destructive actions are admin-only).
- SQLite storage with automatic setup, schema migration, and default seed data.

## Requirements
- Python 3.11+ (tested with 3.11/3.12).
- Packages in `requirements.txt`.

## Install and Run (Windows)
1. `python -m venv .venv`
2. `.venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. `python -m app.main`

## Default Login
- Username: `admin`
- Password: `admin123`

## Database
- Location: `storage/orders.db`
- Created automatically on first run and migrated if an older schema is detected.
- Stock levels and thresholds live on products; transactions are logged in `stock_transactions`.
- Clear Database in Settings removes orders/products/customers but keeps users; deleting the DB file resets everything.

## Exports
- Settings -> Export Orders/Customers/Products/Analytics (admin only).
- The save dialog defaults to `storage/exports/` with timestamped filenames.
- Analytics export writes a CSV plus a JSON summary file next to it.

## User Management
- Settings -> Add User creates a staff account.
- Settings -> Add Admin creates an admin account.
- Delete User/Admin removes the selected account.
- Manage Access Levels changes roles between staff/admin.
- Safety rule: the last remaining admin cannot be deleted or demoted.

## Reset the DB
1. Close the app.
2. Delete `storage/orders.db` to fully reset data and users.
3. Re-launch the app to recreate tables, then optionally use Settings -> Insert Default Products.

## Project Structure
- `app/main.py`: entry point and bootstrap
- `app/config.py`: configuration and paths
- `app/data/`: database connection, schema initialization, repositories
- `app/services/`: business logic (auth, analytics, stock, exports)
- `app/ui/`: PyQt5 pages and components
- `app/resources/`: styles and icons
- `storage/`: local SQLite database
