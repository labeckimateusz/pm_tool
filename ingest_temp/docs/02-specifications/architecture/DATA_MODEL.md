# Data Model: Oracle Database Schema

**Project:** Liewood Wave Optimizer
**Database:** Quantum WMS (qguaradm schema)
**Environments:** QTEST3 (test), QPROD (production)
**Last Updated:** 2025-10-16

---

## Table of Contents

- [Overview](#overview)
- [Schema Diagram](#schema-diagram)
- [Table Definitions](#table-definitions)
- [Standard SQL Queries](#standard-sql-queries)
- [Data Access Patterns](#data-access-patterns)
- [Integration Tables](#integration-tables)

---

## Overview

This document describes the Oracle database schema used by the Picker Optimization System. The system primarily reads from the `qguaradm` schema (Quantum WMS) and writes results to the `ifc_l4s` schema (Logwin custom tables).

### Key Schemas

| Schema | Purpose | Access Level |
|--------|---------|--------------|
| `qguaradm` | Quantum WMS core tables | Read-only |
| `ifc_l4s` | Logwin custom integration tables | Read-write |

### Data Flow

```
┌──────────────────────────────────────────┐
│  Quantum WMS (qguaradm)                  │
│  ├─ Shipments (sorv_frm_orders)         │
│  ├─ Stock (lu_contents_fast)            │
│  ├─ Locations (storageplaces)           │
│  └─ Products (qcm_products)             │
└────────────────┬─────────────────────────┘
                 ↓ Read
┌──────────────────────────────────────────┐
│  Picker Optimization System              │
│  ├─ Data Loading                         │
│  ├─ Preprocessing                        │
│  ├─ Optimization                         │
│  └─ Result Generation                    │
└────────────────┬─────────────────────────┘
                 ↓ Write
┌──────────────────────────────────────────┐
│  Logwin Integration (ifc_l4s)            │
│  ├─ sh_ship_waves (wave headers)        │
│  └─ sh_ship_wave_items (wave items)     │
└──────────────────────────────────────────┘
```

---

## Schema Diagram

### Core Entities

```
┌─────────────────────┐
│ sorv_frm_orders     │ Orders
│ ─────────────────── │
│ order_id (PK)       │
│ order_nr            │
│ order_type_id (FK)  │
│ firm_id (FK)        │
│ status_id           │
└──────────┬──────────┘
           │ 1:N
           ↓
┌─────────────────────┐
│ shv_frm_shipments   │ Shipments
│ ─────────────────── │
│ shipment_id (PK)    │
│ shipment_nr         │
│ firm_id (FK)        │
│ status_id           │
└──────────┬──────────┘
           │ 1:N
           ↓
┌─────────────────────┐
│ sh_ship_items       │ Shipment Items
│ ─────────────────── │
│ shipitem_id (PK)    │
│ shipment_id (FK)    │
│ product_id (FK)     │
│ quantity            │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐         ┌─────────────────────┐
│ qcm_products        │ N:1     │ qcm_firms           │
│ ─────────────────── │─────────│ ─────────────────── │
│ product_id (PK)     │         │ firm_id (PK)        │
│ product_nr          │         │ firm_nr             │
│ default_owner_id    │◄────────│ firm_name           │
└─────────────────────┘         └─────────────────────┘

┌─────────────────────┐         ┌─────────────────────┐
│ storageplaces       │ N:1     │ sp_classes          │
│ ─────────────────── │─────────│ ─────────────────── │
│ sp_id (PK)          │         │ sp_class_id (PK)    │
│ sp_nr               │         │ name                │
│ aisle_nr            │         │ description         │
│ cardinal_nr         │         └─────────────────────┘
│ sp_class_id (FK)    │
└──────────┬──────────┘
           │ 1:N
           ↓
┌─────────────────────┐
│ load_units_fast     │ Load Units
│ ─────────────────── │
│ loadunit_id (PK)    │
│ sp_id (FK)          │
│ lu_nr               │
└──────────┬──────────┘
           │ 1:N
           ↓
┌─────────────────────┐
│ lu_contents_fast    │ Stock Contents
│ ─────────────────── │
│ loadunit_id (FK)    │
│ product_id (FK)     │
│ bu_quantity         │
│ owner_id (FK)       │
└─────────────────────┘
```

---

## Table Definitions

### 1. `qguaradm.sorv_frm_orders`

**Purpose:** Customer orders (Zamówienia od klienta)

**Description:** Contains order headers with type, status, creation date, and planned loading date.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `order_id` | NUMBER | No | Primary key |
| `order_nr` | VARCHAR2(50) | No | Order number (visible to user) |
| `order_type_id` | NUMBER | Yes | Order type (FK to qwh_order_types) |
| `firm_id` | NUMBER | No | Owner firm (FK to qcm_firms) |
| `status_id` | NUMBER | No | Order status (FK to qcm_sysclasses) |
| `created` | TIMESTAMP | No | Creation timestamp |
| `planned_load_date` | DATE | Yes | Planned loading date |

**Indexes:**
- PK: `order_id`
- IDX: `order_nr`
- FK: `order_type_id`, `firm_id`, `status_id`

---

### 2. `qguaradm.shv_frm_shipments`

**Purpose:** Shipment headers (Wysyłki)

**Description:** Contains shipment information, status, and operational data. One order can have multiple shipments.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `shipment_id` | NUMBER | No | Primary key |
| `shipment_nr` | VARCHAR2(50) | No | Shipment number |
| `firm_id` | NUMBER | No | Owner firm (FK to qcm_firms) |
| `status_id` | NUMBER | No | Shipment status |
| `created` | TIMESTAMP | No | Creation timestamp |
| `shipment_type` | VARCHAR2(10) | Yes | B2C or B2B |

**Indexes:**
- PK: `shipment_id`
- IDX: `shipment_nr`, `firm_id`, `status_id`

**Relationship:**
- Connected to orders via `sh_shipments_ext.order_id`

---

### 3. `qguaradm.sh_shipments_ext`

**Purpose:** Extended shipment information (Rozszerzone informacje o wysyłkach)

**Description:** Links shipments to orders.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `shipment_id` | NUMBER | No | FK to shv_frm_shipments |
| `order_id` | NUMBER | Yes | FK to sorv_frm_orders |

**Indexes:**
- PK: `shipment_id`
- FK: `order_id`

---

### 4. `qguaradm.sh_ship_items`

**Purpose:** Shipment items (Pozycje wysyłkowe)

**Description:** Contains products and quantities in each shipment.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `shipitem_id` | NUMBER | No | Primary key |
| `shipment_id` | NUMBER | No | FK to shv_frm_shipments |
| `product_id` | NUMBER | No | FK to qcm_products |
| `quantity` | NUMBER | No | Ordered quantity |
| `bu_quantity` | NUMBER | Yes | Quantity in base units |

**Indexes:**
- PK: `shipitem_id`
- FK: `shipment_id`, `product_id`
- IDX: Composite on (`shipment_id`, `product_id`)

---

### 5. `qguaradm.qcm_products`

**Purpose:** Product master data (Produkty)

**Description:** Contains information about all articles in the system.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `product_id` | NUMBER | No | Primary key |
| `product_nr` | VARCHAR2(50) | No | Product number (SKU) |
| `product_name` | VARCHAR2(200) | Yes | Product description |
| `default_owner_id` | NUMBER | Yes | Default owner (FK to qcm_firms) |
| `weight_netto` | NUMBER | Yes | Net weight (kg) |
| `weight_brutto` | NUMBER | Yes | Gross weight (kg) |
| `volume` | NUMBER | Yes | Volume (liters or m³) |

**Indexes:**
- PK: `product_id`
- UK: `product_nr`
- FK: `default_owner_id`

---

### 6. `qguaradm.qcm_package_headers`

**Purpose:** Product structure headers (Nagłówki struktur artykułowych)

**Description:** Links products to their packaging structures.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `package_id` | NUMBER | No | Primary key |
| `product_id` | NUMBER | No | FK to qcm_products |
| `package_type` | VARCHAR2(20) | Yes | Packaging type |

**Indexes:**
- PK: `package_id`
- FK: `product_id`

---

### 7. `qguaradm.qcm_package_levels`

**Purpose:** Product structure levels (Poziomy struktur dla artykułów)

**Description:** Defines packaging hierarchy (piece, case, pallet).

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `package_id` | NUMBER | No | FK to qcm_package_headers |
| `level_nr` | NUMBER | No | Level number (0=piece, 1=case, 2=pallet) |
| `weight_brutto` | NUMBER | Yes | Gross weight at this level (kg) |
| `weight_netto` | NUMBER | Yes | Net weight at this level (kg) |
| `length` | NUMBER | Yes | Length (cm) |
| `width` | NUMBER | Yes | Width (cm) |
| `height` | NUMBER | Yes | Height (cm) |
| `volume` | NUMBER | Yes | Volume (liters) |

**Indexes:**
- PK: Composite (`package_id`, `level_nr`)
- FK: `package_id`

**Note:** Level 0 is typically the base unit (piece/item).

---

### 8. `qguaradm.storageplaces`

**Purpose:** Storage locations (Miejsca składowania)

**Description:** Physical storage locations in the warehouse.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `sp_id` | NUMBER | No | Primary key |
| `sp_nr` | VARCHAR2(50) | No | Location identifier (e.g., WW1-12-A0-068) |
| `aisle_nr` | NUMBER | Yes | Aisle number |
| `cardinal_nr` | NUMBER | Yes | Sequential number within warehouse |
| `sp_class_id` | NUMBER | No | Location class (FK to sp_classes) |
| `level_nr` | VARCHAR2(10) | Yes | Level (A, B, C, etc.) |
| `active` | VARCHAR2(1) | Yes | Active flag (Y/N) |

**Indexes:**
- PK: `sp_id`
- UK: `sp_nr`
- FK: `sp_class_id`
- IDX: `aisle_nr`, `cardinal_nr`

**Format:** `WW{warehouse}-{aisle}-{level}-{position}`
- Example: `WW1-12-A0-068`
  - `WW1` = Warehouse 1
  - `12` = Aisle 12
  - `A0` = Level A (picking level)
  - `068` = Position 68

---

### 9. `qguaradm.sp_classes`

**Purpose:** Storage place classes (Klasy miejsc składowania)

**Description:** Classification of storage locations by purpose and type.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `sp_class_id` | NUMBER | No | Primary key |
| `name` | VARCHAR2(100) | No | Class name |
| `description` | VARCHAR2(500) | Yes | Description |
| `class_type` | VARCHAR2(20) | Yes | Type (PALLET, SHELF, FLOOR, etc.) |

**Indexes:**
- PK: `sp_class_id`
- UK: `name`

**Relevant Classes for Liewood:**

| Name | Description | Width (cm) | Places/Module |
|------|-------------|------------|---------------|
| `LIE ZBIORKA PALETY` | Pallet picking locations | 80 | 3 |
| `LIE ZBIORKA POLOWKOWE` | Half-pallet locations | 80 | 3 |
| `LIE ZBIORKA REGALY KARTONOWE` | Cardboard box locations | 45 | 6 |
| `LIE POSADZKA` | Floor-level locations | 80 | 3 |

---

### 10. `qguaradm.load_units_fast`

**Purpose:** Load units (Jednostki ładunkowe)

**Description:** Pallets, cartons, or virtual carriers holding products.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `loadunit_id` | NUMBER | No | Primary key |
| `lu_nr` | VARCHAR2(50) | No | Load unit number (barcode) |
| `sp_id` | NUMBER | Yes | Current location (FK to storageplaces) |
| `lu_type_id` | NUMBER | Yes | Load unit type |
| `created` | TIMESTAMP | No | Creation timestamp |

**Indexes:**
- PK: `loadunit_id`
- UK: `lu_nr`
- FK: `sp_id`

---

### 11. `qguaradm.lu_contents_fast`

**Purpose:** Load unit contents (Zawartość nośników)

**Description:** Products and quantities on each load unit.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `loadunit_id` | NUMBER | No | FK to load_units_fast |
| `position_nr` | NUMBER | No | Position within load unit |
| `product_id` | NUMBER | No | FK to qcm_products |
| `bu_quantity` | NUMBER | No | Quantity in base units |
| `owner_id` | NUMBER | No | Owner (FK to qcm_firms) |
| `delivery_id` | NUMBER | Yes | Delivery reference |

**Indexes:**
- PK: Composite (`loadunit_id`, `position_nr`)
- FK: `product_id`, `owner_id`
- IDX: `product_id`, `owner_id`

**Note:** This table is crucial for determining stock availability at each location.

---

### 12. `qguaradm.qwh_luc_res`

**Purpose:** Load unit content reservations (Rezerwacje ilości dla nośników)

**Description:** Reserved quantities (for shipments, blocks, etc.).

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `reservation_id` | NUMBER | No | Primary key |
| `loadunit_id` | NUMBER | No | FK to load_units_fast |
| `position_nr` | NUMBER | No | Position on load unit |
| `bu_quantity` | NUMBER | No | Reserved quantity |
| `reservation_type` | VARCHAR2(20) | Yes | Type of reservation |

**Indexes:**
- PK: `reservation_id`
- FK: Composite (`loadunit_id`, `position_nr`)

**Usage:** Subtract `qwh_luc_res.bu_quantity` from `lu_contents_fast.bu_quantity` to get available stock.

---

### 13. `qguaradm.qcm_firms`

**Purpose:** Firms/Clients (Firmy - dane o właścicielach artykułów)

**Description:** Data about product owners (clients).

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `firm_id` | NUMBER | No | Primary key |
| `firm_nr` | VARCHAR2(20) | No | Firm code (e.g., 'LIE', 'FITQ', 'LAM') |
| `firm_name` | VARCHAR2(200) | Yes | Full firm name |

**Indexes:**
- PK: `firm_id`
- UK: `firm_nr`

**Relevant Firms:**
- `LIE` - Liewood
- `FITQ` - FitQ
- `LAM` - Lama

---

### 14. `qguaradm.qcm_sysclasses`

**Purpose:** System classes (Klasy systemowe)

**Description:** Classification of statuses and other system parameters.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `sysclass_id` | NUMBER | No | Primary key |
| `class_type` | VARCHAR2(50) | No | Type of classification |
| `class_value` | VARCHAR2(100) | No | Value/code |
| `description` | VARCHAR2(500) | Yes | Description |

**Indexes:**
- PK: `sysclass_id`
- IDX: Composite (`class_type`, `class_value`)

**Example Class Types:**
- `ORDER_STATUS` - Order status codes
- `SHIPMENT_STATUS` - Shipment status codes

---

### 15. `qguaradm.qwh_order_types`

**Purpose:** Order types (Typy zleceń)

**Description:** Types of orders (outbound, inbound, etc.).

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `order_type_id` | NUMBER | No | Primary key |
| `order_type_code` | VARCHAR2(20) | No | Type code |
| `description` | VARCHAR2(200) | Yes | Description |

**Indexes:**
- PK: `order_type_id`
- UK: `order_type_code`

---

### 16. `qguaradm.shv_frm_ship_waves` (Quantum Native)

**Purpose:** Quantum's native wave table

**Description:** Native wave management in Quantum WMS.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `wave_id` | NUMBER | No | Primary key |
| `wave_nr` | VARCHAR2(50) | No | Wave number |
| `status` | VARCHAR2(20) | Yes | Wave status |

**Note:** This is Quantum's built-in table. Logwin uses custom tables in `ifc_l4s` instead.

---

### 17. `qguaradm.shv_grd_ship_wave_items` (Quantum Native)

**Purpose:** Quantum's native wave items

**Description:** Shipment assignments to waves in Quantum.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `wave_id` | NUMBER | No | FK to shv_frm_ship_waves |
| `shipment_id` | NUMBER | No | FK to shv_frm_shipments |

**Note:** Logwin uses `ifc_l4s.sh_ship_wave_items` instead.

---

## Integration Tables (ifc_l4s Schema)

These are **custom Logwin tables** where the Picker Optimization System writes its results.

### 18. `ifc_l4s.sh_ship_waves`

**Purpose:** Wave headers created by Logwin application

**Description:** Stores wave metadata created by the Picker Optimization System.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `wave_id` | NUMBER | No | Primary key (sequence generated) |
| `wave_nr` | VARCHAR2(50) | No | Wave number (business key) |
| `description` | VARCHAR2(500) | Yes | Wave description |
| `status` | VARCHAR2(20) | No | Status (CR/OK/CF/ER) |
| `created_by` | VARCHAR2(50) | Yes | User/system that created wave |
| `created_date` | TIMESTAMP | No | Creation timestamp |
| `phase` | VARCHAR2(20) | Yes | Phase 1 or Phase 2 |
| `policy` | VARCHAR2(20) | Yes | Policy 1 or Policy 2 |
| `total_distance_m` | NUMBER | Yes | Total picking distance (meters) |
| `shipment_count` | NUMBER | Yes | Number of shipments in wave |

**Indexes:**
- PK: `wave_id`
- UK: `wave_nr`

**Status Codes:**
- `CR` - Created (initial state)
- `OK` - Confirmed (ready for execution)
- `CF` - Completed (finished picking)
- `ER` - Error (problem encountered)

---

### 19. `ifc_l4s.sh_ship_wave_items`

**Purpose:** Shipments assigned to waves

**Description:** Links shipments to waves created by Logwin application.

**Key Columns:**

| Column Name | Data Type | Nullable | Description |
|-------------|-----------|----------|-------------|
| `wave_item_id` | NUMBER | No | Primary key (sequence generated) |
| `wave_id` | NUMBER | No | FK to ifc_l4s.sh_ship_waves |
| `shipment_id` | NUMBER | No | FK to qguaradm.shv_frm_shipments |
| `sequence_nr` | NUMBER | Yes | Picking sequence within wave |
| `created_date` | TIMESTAMP | No | Creation timestamp |

**Indexes:**
- PK: `wave_item_id`
- FK: `wave_id`, `shipment_id`
- UK: Composite (`wave_id`, `shipment_id`)

---

## Standard SQL Queries

These are the standard queries used by the application (from `Zapytania SQL.docx`).

### Query 1: Product Structures (Struktury Artykułów)

**Purpose:** Get product dimensions and weights at different packaging levels.

```sql
SELECT
    qf.firm_nr AS firm_nr,
    qp.product_nr AS product_nr,
    qp.product_id AS product_id,
    qpl.level_nr AS level_nr,
    qpl.weight_brutto AS weight_brutto,
    qpl.weight_netto AS weight_netto,
    qpl.length AS length,
    qpl.width AS width,
    qpl.height AS height,
    qpl.volume AS volume
FROM qcm_products qp
JOIN qcm_package_headers qph ON qp.product_id = qph.product_id
JOIN qcm_package_levels qpl ON qph.package_id = qpl.package_id
JOIN qcm_firms qf ON qf.firm_id = qp.default_owner_id
WHERE
    qf.firm_nr IN ('LIE', 'FITQ', 'LAM')
    AND qpl.level_nr = 0  -- Base unit level
```

**Returns:** Product dimensions at piece level (level_nr = 0).

---

### Query 2: Picking Locations (Miejsca Zbiórkowe)

**Purpose:** Get all picking locations for wave planning.

```sql
SELECT
    sp.sp_nr AS sp_nr,
    sp.aisle_nr AS aisle_nr,
    sc.name AS name,
    sp.cardinal_nr AS cardinal_nr,
    sc.sp_class_id AS sp_class_id,
    sp.sp_id AS sp_id
FROM storageplaces sp
JOIN qguaradm.sp_classes sc ON sc.sp_class_id = sp.sp_class_id
WHERE
    sc.name IN (
        'LIE POSADZKA',
        'LIE ZBIORKA PALETY',
        'LIE ZBIORKA POLOWKOWE',
        'LIE ZBIORKA REGALY KARTONOWE',
        'FITQ POSADZKA',
        'FITQ POLKA',
        'POLKA FITQ',
        'POLKA LAM',
        'LAM POSADZKA',
        'LAM POLKA'
    )
```

**Returns:** All picking locations for relevant clients.

---

### Query 3: Current Stock (Aktualny Stock)

**Purpose:** Get available stock at each picking location.

```sql
SELECT
    f.firm_nr AS firm_nr,
    spc.name AS name,
    sp.sp_nr AS sp_nr,
    sp.sp_id AS sp_id,
    sp.cardinal_nr AS cardinal_nr,
    sp.aisle_nr AS aisle_nr,
    p.product_nr AS product_nr,
    p.product_id AS product_id,
    lc.bu_quantity - NVL(lrs.bu_quantity_res, 0) AS quantity_available,
    lc.delivery_id AS delivery_id
FROM lu_contents_fast lc
JOIN load_units_fast lu ON lc.loadunit_id = lu.loadunit_id
JOIN storageplaces sp ON lu.sp_id = sp.sp_id
JOIN qcm_products p ON p.product_id = lc.product_id
JOIN sp_classes spc ON sp.sp_class_id = spc.sp_class_id
JOIN qcm_firms f ON lc.owner_id = f.firm_id
RIGHT OUTER JOIN (
    SELECT
        SUM(lr.bu_quantity) AS bu_quantity_res,
        lr.loadunit_id,
        lr.position_nr
    FROM qwh_luc_res lr
    GROUP BY lr.loadunit_id, lr.position_nr
) lrs ON lc.loadunit_id = lrs.loadunit_id AND lc.position_nr = lrs.position_nr
WHERE
    f.firm_nr IN ('LIE', 'FITQ', 'LAM')
    AND lc.bu_quantity - NVL(lrs.bu_quantity_res, 0) > 0
    AND spc.name IN (
        'LIE POSADZKA',
        'LIE ZBIORKA PALETY',
        'LIE ZBIORKA POLOWKOWE',
        'LIE ZBIORKA REGALY KARTONOWE',
        'FITQ POSADZKA',
        'FITQ POLKA',
        'POLKA FITQ',
        'POLKA LAM',
        'LAM POSADZKA',
        'LAM POLKA'
    )
```

**Returns:** Available stock (after subtracting reservations) at each picking location.

**Key Logic:**
- `bu_quantity - NVL(bu_quantity_res, 0)` = available quantity
- Only returns locations with stock > 0
- Filters by firm and location class

---

## Data Access Patterns

### Read Operations

1. **Load Shipments for Planning**
   - Query orders with status "Ready for picking"
   - Join shipments and shipment items
   - Aggregate volumes, weights, item counts
   - Filter by date range, client, priority

2. **Load Stock for Allocation**
   - Query available stock (net of reservations)
   - Join with locations and product dimensions
   - Filter by SP_CLASS (picking locations only)

3. **Load Location Master Data**
   - Query all picking locations
   - Include SP_CLASS information
   - Filter inactive locations

### Write Operations

1. **Create Wave**
   - Insert into `ifc_l4s.sh_ship_waves`
   - Status = 'CR' (Created)
   - Include phase, policy, distance metrics

2. **Assign Shipments to Wave**
   - Insert into `ifc_l4s.sh_ship_wave_items`
   - Set picking sequence
   - Link to wave_id

3. **Update Wave Status**
   - Update `ifc_l4s.sh_ship_waves.status`
   - Transitions: CR → OK → CF (or ER on error)

### Transaction Management

**Rule:** All wave writes must be in a single transaction.

```python
with oracle_connection.transaction():
    # Insert wave header
    wave_id = insert_wave_header(wave_data)

    # Insert wave items
    for shipment in wave_shipments:
        insert_wave_item(wave_id, shipment)

    # Commit transaction
    # Rollback on any error
```

---

## Data Quality Considerations

### Required Validations

1. **Shipment Data**
   - All shipment items must have valid product_id
   - Product dimensions must be available
   - Volume/weight > 0

2. **Stock Data**
   - Available quantity > 0 (after reservations)
   - Location must be active
   - SP_CLASS must be picking location

3. **Location Data**
   - SP_NR format must be valid
   - Cardinal numbers must be sequential
   - SP_CLASS must exist in configuration

### Data Refresh Frequency

| Data Type | Refresh Interval | Notes |
|-----------|------------------|-------|
| Shipments | Real-time | Query before each optimization run |
| Stock | Real-time | Availability can change quickly |
| Locations | Daily | Structure changes infrequently |
| Products | Daily | Dimensions rarely change |

---

## Security & Access Control

### Read-Only Access Required

- `qguaradm.*` - All Quantum tables

### Read-Write Access Required

- `ifc_l4s.sh_ship_waves`
- `ifc_l4s.sh_ship_wave_items`

### Credentials Management

Store credentials in `.env` file (never commit to git):

```bash
ORACLE_HOST=oracle-server.example.com
ORACLE_PORT=1521
ORACLE_SERVICE_NAME=QTEST3
ORACLE_USER=app_user
ORACLE_PASSWORD=secure_password
```

---

## Change Log

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-10-16 | Claude Code | Initial schema documentation |

---

**Status:** ✅ Complete
**Next Review:** When schema changes occur
