# Operator UI Tab Reference - Detailed User Guide

**Updated**: 2025-12-31
**Application**: `app/main.py` (NiceGUI + FastAPI)
**Port**: 8080
**User Persona**: Warehouse Operators & IT Administrators

---

## Overview

The new NiceGUI-based interface replaces the legacy Streamlit UI. It provides a more responsive and integrated experience for warehouse management and wave planning.

**Launch Command**:
```bash
# Using the helper script
./run.sh --reload

# Or directly
python app/main.py
```

**Access**: http://localhost:8080

---

## 🧭 Navigation Menu

The following sections are available in the left sidebar:

### 1. 📊 Dashboard
**Purpose**: High-level overview of system health and recent operations.
- View system status (Oracle connectivity, AI availability).
- Summary of recently generated waves.

### 2. 🏠 Warehouse Setup
**Purpose**: View and edit physical warehouse parameters.
- **Protected Configuration**: Edit aisle widths, module lengths, and picking levels.
- **Admin Only**: Enable "Edit Mode" to modify `warehouse_setup.yaml`.

### 3. 🚫 Location Exceptions
**Purpose**: Manage blocked locations.
- Mark hydrants, damaged racks, or columns to be avoided.
- Save changes directly to `location_exceptions.yaml`.

### 4. 🗺️ Warehouse Layout
**Purpose**: Visual representation of the warehouse.
- Interactive map of aisles and modules.
- Identify blocked or overflow areas visually.

### 5. 📏 Distance Matrix
**Purpose**: Calculate and cache warehouse walking distances.
- **Build Matrix**: Recomputes the 2.3M distance pairs using Numba acceleration.
- **Validation**: Test distances between specific location points.

### 6. 🔄 Location Conversion
**Purpose**: Convert WMS data to system layout.
- Upload `qprod` Excel files.
- Map `SP_NR` to `LAYOUT_MAIN` coordinates.

### 7. ⚙️ Wave Optimization (Admin)
**Purpose**: Configure the core optimization engines.
- Set weights for volume, distance, and shipment count.
- Configure algorithm-specific parameters (e.g., VRP timeouts).

### 8. 🌊 Wave Planning
**Purpose**: The primary operational tab for creating waves.
- **Load Data**: Ingest latest shipments and stock.
- **Generate**: Execute selected algorithms (V1-V6, ILS, etc.).
- **Download**: Export waves to Excel/CSV for the warehouse team.

### 9. 🤖 AI Assistant
**Purpose**: RAG-powered chatbot for support.
- Ask questions about warehouse logic or troubleshooting.
- Context-aware answers based on project documentation and code.

### 10. 🗄️ Oracle DB
**Purpose**: Manage direct integration with WMS.
- Test connection to QPROD/QTEST.
- Preview tables: `SH_SHIP_WAVES` and `SH_SHIP_WAVE_ITEMS`.

### 11. 🛠️ Settings
**Purpose**: System administration and Vector DB management.
- **Vector Database**: Reindex documentation or codebase for the AI Assistant.
- **Logs**: View live system logs and diagnostics.
