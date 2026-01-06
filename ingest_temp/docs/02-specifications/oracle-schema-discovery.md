# Oracle Schema Discovery - Wave Planning Tables

**Date:** 2025-12-29
**Status:** 🔍 IN PROGRESS - Phase 1
**Environment:** QTEST (Schema discovery)
**Purpose:** Document Oracle table schemas for wave planning input/output

---

## Executive Summary

This document captures the Oracle table schemas discovered from QTEST database for wave planning integration.

**Discovery Method:**
- Excel file analysis (reverse engineering from qprod3 exports)
- Oracle metadata queries (ALL_TABLES, ALL_TAB_COLUMNS)
- Connection testing via OracleService

---

## Input Tables (Wave Planning Data Sources)

### 1. Shipments Table

**Purpose:** Store shipment orders to be planned into waves

**Expected Columns** (from Excel analysis):
- `SHIPMENT_ID` - Unique shipment identifier (Primary Key?)
- `PRODUCT_NR` - Product/article number
- `BU_QUANTITY` - Business unit quantity (quantity to ship)
- `ORDER_TYPE_NR` - Order type classification (B2C=20, B2B=10)
- Additional columns TBD from Oracle schema query

**Excel Source:** `Plik testowy - Wysyłki do zaplanowania z artykułem.xls`

**Discovery SQL:**
```sql
-- Find shipments table
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND (table_name LIKE '%SHIP%' OR table_name LIKE '%ORDER%');

-- Get full column list (once table name confirmed)
SELECT column_name, data_type, data_length, nullable, data_default
FROM all_tab_columns
WHERE table_name = 'SH_SHIPMENTS'  -- Placeholder name
ORDER BY column_id;

-- Get constraints (primary keys, foreign keys)
SELECT constraint_name, constraint_type, search_condition
FROM all_constraints
WHERE table_name = 'SH_SHIPMENTS';
```

**Status:** ⏸️ PENDING - Requires QTEST connection

---

### 2. Stock Table

**Purpose:** Current stock locations and available quantities

**Expected Columns** (from Excel analysis):
- `SP_NR` - Storage point number (warehouse location)
- `PRODUCT_NR` - Product/article number
- `QUANTITY_AVAILABLE` - Available quantity at location
- Additional columns TBD from Oracle schema query

**Excel Source:** `Plik testowy - aktualny stock qprod3.xls`

**Discovery SQL:**
```sql
-- Find stock table
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND table_name LIKE '%STOCK%';

-- Get full column list
SELECT column_name, data_type, data_length, nullable
FROM all_tab_columns
WHERE table_name = 'SH_STOCK'  -- Placeholder name
ORDER BY column_id;
```

**Status:** ⏸️ PENDING - Requires QTEST connection

---

### 3. Product Structures Table

**Purpose:** Product dimensions, weights, and physical properties

**Expected Columns** (from Excel analysis):
- `PRODUCT_NR` - Product/article number (Primary Key?)
- `VOLUME` - Product volume (cm³ or m³?)
- `WEIGHT_BRUTTO` - Gross weight (kg or g?)
- `CARTON_OR_PIECE` - Carton/Piece indicator (added in FEAT-020)
- `BATCH_REQUIREMENT` - Batch picking requirement (added in FEAT-020)
- Additional columns TBD from Oracle schema query

**Excel Source:** `Plik testowy -aktualne struktury qprod3.xlsx`

**Discovery SQL:**
```sql
-- Find product structures table
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND (table_name LIKE '%PRODUCT%' OR table_name LIKE '%STRUCT%');

-- Get full column list
SELECT column_name, data_type, data_length, nullable
FROM all_tab_columns
WHERE table_name = 'SH_PRODUCT_STRUCTURES'  -- Placeholder name
ORDER BY column_id;
```

**Status:** ⏸️ PENDING - Requires QTEST connection

---

## Output Tables (Wave Planning Results)

### 4. Wave Headers Table

**Purpose:** Store wave planning results (header level)

**Table Name:** `ifc_l4s.sh_ship_waves` (from FEAT-011 spec)

**Expected Columns:**
- `WAVE_ID` - Unique wave identifier (Primary Key)
- `WAVE_TYPE` - Wave type (B2C / B2B / Mixed?)
- `TOTAL_DISTANCE` - Total picking distance (cm)
- `TOTAL_VOLUME` - Total wave volume
- `TOTAL_WEIGHT` - Total wave weight
- `CREATED_DATE` - Wave creation timestamp
- `STATUS` - Wave status (PLANNED / RELEASED / COMPLETED?)
- Additional columns TBD from Oracle schema query

**Discovery SQL:**
```sql
-- Verify table exists
SELECT table_name
FROM all_tables
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVES';

-- Get full column list
SELECT column_name, data_type, data_length, nullable
FROM all_tab_columns
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVES'
ORDER BY column_id;

-- Get constraints
SELECT constraint_name, constraint_type, search_condition
FROM all_constraints
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVES';
```

**Status:** ⏸️ PENDING - Requires QTEST connection

---

### 5. Wave Items Table

**Purpose:** Store individual shipments assigned to each wave

**Table Name:** `ifc_l4s.sh_ship_wave_items` (from FEAT-011 spec)

**Expected Columns:**
- `WAVE_ID` - Foreign key to sh_ship_waves (composite PK?)
- `SHIPMENT_ID` - Foreign key to shipments table (composite PK?)
- `SEQUENCE` - Picking sequence number within wave
- `PRODUCT_NR` - Product/article number
- `QUANTITY` - Quantity in wave
- `LOCATION` - Pick location (SP_NR?)
- Additional columns TBD from Oracle schema query

**Discovery SQL:**
```sql
-- Verify table exists
SELECT table_name
FROM all_tables
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVE_ITEMS';

-- Get full column list
SELECT column_name, data_type, data_length, nullable
FROM all_tab_columns
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVE_ITEMS'
ORDER BY column_id;

-- Get foreign keys
SELECT constraint_name, constraint_type, r_constraint_name
FROM all_constraints
WHERE owner = 'IFC_L4S'
  AND table_name = 'SH_SHIP_WAVE_ITEMS'
  AND constraint_type = 'R';  -- Foreign keys
```

**Status:** ⏸️ PENDING - Requires QTEST connection

---

## Column Mapping (Excel → Oracle)

**Shipments Mapping:**
| Excel Column | Oracle Column | Data Type | Notes |
|--------------|---------------|-----------|-------|
| SHIPMENT_ID | ? | ? | Primary key |
| PRODUCT_NR | ? | ? | Foreign key to structures |
| BU_QUANTITY | ? | ? | Quantity to ship |
| ORDER_TYPE_NR | ? | ? | B2C=20, B2B=10 |

**Stock Mapping:**
| Excel Column | Oracle Column | Data Type | Notes |
|--------------|---------------|-----------|-------|
| SP_NR | ? | ? | Storage location |
| PRODUCT_NR | ? | ? | Foreign key to structures |
| QUANTITY_AVAILABLE | ? | ? | Available qty at location |

**Structures Mapping:**
| Excel Column | Oracle Column | Data Type | Notes |
|--------------|---------------|-----------|-------|
| PRODUCT_NR | ? | ? | Primary key |
| VOLUME | ? | ? | Product volume |
| WEIGHT_BRUTTO | ? | ? | Gross weight |
| CARTON_OR_PIECE | ? | ? | Added in FEAT-020 |
| BATCH_REQUIREMENT | ? | ? | Added in FEAT-020 |

**Status:** ⏸️ PENDING - Requires schema discovery completion

---

## Discovery Procedure

### Prerequisites
- [ ] QTEST password obtained
- [ ] OracleService tested and working
- [ ] WMS_USER permissions confirmed

### Steps

1. **Connect to QTEST** via OracleService
   ```python
   from app.services.oracle_service import OracleService

   service = OracleService()
   success, msg = service.test_connection('QTEST', password)
   print(f"Connection: {msg}")
   ```

2. **Discover Input Tables**
   - Run discovery SQL for shipments table
   - Run discovery SQL for stock table
   - Run discovery SQL for structures table
   - Document column names, data types, constraints

3. **Verify Output Tables Exist**
   - Check `ifc_l4s.sh_ship_waves` exists
   - Check `ifc_l4s.sh_ship_wave_items` exists
   - Document schemas

4. **Create Column Mappings**
   - Map Excel columns to Oracle columns
   - Identify data type conversions needed
   - Document primary/foreign key relationships

5. **Sample Data Queries**
   - Fetch 10 sample rows from each input table
   - Verify data matches Excel exports
   - Check for data quality issues

6. **Update Documentation**
   - Fill in table names (replace placeholders)
   - Complete column mappings
   - Add sample data examples
   - Update FEAT-011 specification

---

## Sample Queries (Ready to Execute)

```python
# After connecting to QTEST via OracleService

# 1. List all tables accessible to WMS_USER
query1 = """
SELECT table_name, num_rows, last_analyzed
FROM all_tables
WHERE owner = 'WMS_USER'
ORDER BY table_name
"""

# 2. Find shipment-related tables
query2 = """
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND (table_name LIKE '%SHIP%'
    OR table_name LIKE '%ORDER%'
    OR table_name LIKE '%WAVE%')
"""

# 3. Find stock-related tables
query3 = """
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND (table_name LIKE '%STOCK%'
    OR table_name LIKE '%INVENTORY%'
    OR table_name LIKE '%QTY%')
"""

# 4. Find product-related tables
query4 = """
SELECT table_name
FROM all_tables
WHERE owner = 'WMS_USER'
  AND (table_name LIKE '%PRODUCT%'
    OR table_name LIKE '%ARTICLE%'
    OR table_name LIKE '%STRUCT%'
    OR table_name LIKE '%DIMENSION%')
"""

# 5. Check if output tables exist in IFC_L4S schema
query5 = """
SELECT table_name
FROM all_tables
WHERE owner = 'IFC_L4S'
  AND table_name IN ('SH_SHIP_WAVES', 'SH_SHIP_WAVE_ITEMS')
"""
```

---

## Next Steps

Once schema discovery is complete:

1. ✅ **Update this document** with actual table/column names
2. ✅ **Update FEAT-011 spec** with complete schema details
3. ✅ **Create OracleReader** class using discovered schema
4. ✅ **Create OracleWriter** class for output tables
5. ✅ **Proceed to Phase 2** (Oracle Reader implementation)

---

**Status:** 📝 TEMPLATE READY - Awaiting QTEST password for schema discovery
**Next Action:** Provide QTEST password to begin Phase 1 execution
**Owner:** Tech Lead / Database Review Agent
