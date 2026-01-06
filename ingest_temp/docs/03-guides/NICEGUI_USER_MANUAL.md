# NiceGUI Operator UI Guide

This guide explains where to click in the NiceGUI app (menu → tab → section) and which fields/buttons to use for common tasks. It is written for warehouse operators and power users.

---

## 1) Menu Map (Left Sidebar)

- Dashboard
- Warehouse Setup
- Location Exceptions
- Warehouse Layout
- Distance Matrix
- Location Conversion
- Wave Optimization (Admin)
- Wave Planning
- AI Assistant
- Oracle DB
- Settings

Use this list to map answers to actual menu labels in the UI.

---

## 2) Standard Answer Format (for User Mode)

When guiding a user, respond with:

1) **Menu path**: `Menu → Tab → Section`  
2) **Steps**: 2–5 short, numbered actions  
3) **Fields to edit**: field name + example value  
4) **Button to click**: exact label  
5) **What to expect**: confirmation text or visible change  
6) **Source**: document or screen name

---

## 3) Task Recipes

### 3.1 Change wave weight limits (B2C / B2B)

- **Menu path**: `Wave Optimization (Admin) → Configuration → Wave Constraints Configuration`
- **Steps**:
  1. Open **Wave Optimization (Admin)**.
  2. Go to tab **Configuration**.
  3. In **B2C Constraints** or **B2B Constraints**, update **Max Weight (kg)**.
  4. Click **Save Configuration**.
- **Fields to edit**:
  - `Max Weight (kg)` (B2C / B2B)
- **Button to click**: `Save Configuration`
- **What to expect**: notification **“Wave configuration saved.”**
- **Notes**: The operator page **Wave Planning** uses limits saved here.

---

### 3.2 Generate waves (operator flow)

- **Menu path**: `Wave Planning → Create Waves`
- **Steps**:
  1. Open **Wave Planning**.
  2. Choose an algorithm in **Choose Algorithm**.
  3. Click **Load Latest Data Package**.
  4. Click **Create Waves**.
  5. (Optional) Click **Download CSV** to export.
- **Button to click**: `Load Latest Data Package`, then `Create Waves`
- **What to expect**: **“Data ready ✔”** and summary cards below.

---

### 3.3 Reindex documentation (Qdrant)

- **Menu path**: `Settings → Vector database → Reindex`
- **Steps**:
  1. Open **Settings**.
  2. Go to tab **Vector database**.
  3. (Optional) verify **Project root** / **Docs folder**.
  4. Click **Reindex Docs**.
- **Button to click**: `Reindex Docs`
- **What to expect**: status changes from **idle** to **Reindexing...** and logs appear below.

---

### 3.4 Reindex code (Qdrant)

- **Menu path**: `Settings → Vector database → Reindex`
- **Steps**:
  1. Open **Settings** → **Vector database**.
  2. (Optional) verify **Code base folder**.
  3. Click **Reindex Code**.
- **Button to click**: `Reindex Code`
- **What to expect**: logs stream in the output panel.

---

### 3.5 Build distance matrix

- **Menu path**: `Distance Matrix → Build Distance Matrix`
- **Steps**:
  1. Open **Distance Matrix**.
  2. Click **Build Matrix**.
  3. Wait for the success notification.
- **Button to click**: `Build Matrix`
- **What to expect**: **“Matrix Built Successfully!”**

---

### 3.6 Add location exception (blocked/hydrant)

- **Menu path**: `Location Exceptions → Add Exception`
- **Steps**:
  1. Open **Location Exceptions**.
  2. Enter **Location ID** (format: `WW1-15-A-044`).
  3. Select **Exception type** (e.g., `hydrant` or `blocked`).
  4. Click **Add Exception**.
  5. Click **Save to YAML**.
- **Button to click**: `Add Exception`, then `Save to YAML`
- **What to expect**: **“Saved exceptions to config/location_exceptions.yaml”**

---

### 3.7 Upload & convert locations (qprod → layout)

- **Menu path**: `Location Conversion → Upload & Convert`
- **Steps**:
  1. Open **Location Conversion**.
  2. (Optional) set **Warehouse**, **SP_CLASS Filter**, and **Row Range**.
  3. Upload the qprod Excel file.
  4. Click **Convert to layout_main** (if not auto-run).
- **Button to click**: `Upload qprod Excel` or `Convert to layout_main`
- **What to expect**: results appear in **Results Table** and **Statistics** tabs.

---

### 3.8 Update warehouse configuration (admin only)

- **Menu path**: `Warehouse Setup → Protected Configuration`
- **Steps**:
  1. Open **Warehouse Setup**.
  2. Enable **Enable Edit Mode (Admin Only)**.
  3. Edit fields in **Warehouse Parameters**.
  4. Click **Save All Changes**.
- **Button to click**: `Save All Changes`
- **What to expect**: a confirmation notification and a backup file created.

---

## 4) Document Sources

- `app/ui/layouts.py` (menu labels)
- `app/ui/pages/wave_page.py` (Wave Optimization + Wave Planning)
- `app/ui/pages/settings_page.py` (Reindex, paths, collections)
- `app/ui/pages/distance_matrix_page.py` (Matrix build)
- `app/ui/pages/exceptions_page.py` (Exceptions)
- `app/ui/pages/conversion_page.py` (Upload & Convert)
- `app/ui/pages/warehouse_page.py` (Warehouse Setup)

---

## 5) How to Update This Manual

1. Edit this file: `docs/03-guides/NICEGUI_USER_MANUAL.md`.
2. Save changes in git.
3. Reindex docs in the app: `Settings → Vector database → Reindex Docs`.
4. Ask the chatbot the same question again to confirm the new guidance.
