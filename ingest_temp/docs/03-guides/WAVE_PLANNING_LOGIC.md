# Wave Planning Logic & Data Analysis

**Date**: 2025-11-19
**Status**: Data analyzed, ready for implementation

---

## 📊 Data Files Overview

### 1. Shipments to Plan (with articles) ✅
**File**: `Plik testowy - Wysyłki do zaplanowania z artykułem.xls`
**Rows**: 149 shipments
**Purpose**: Orders/shipments that need to be picked

**Key Columns**:
```
- Lp.              : Line number
- ORDERER_NR       : Customer/orderer code (FITQ, LIE, etc.)
- DATE_CREATED     : When order was created
- DATE_SHIPPING    : When to ship
- ORDER_TYPE_NR    : Order type (B2C, B2B)
- ORDER_KIND       : Order category (WIELOSZT = multi-item)
- SHIPMENT_ID      : Unique shipment ID
- PRODUCT_NR       : Product code
- BU_QUANTITY      : Quantity to pick
```

**Sample Data**:
- Shipment 942908: FITQ order with products FQ104249, FQ02667
- Shipment 942862: LIE order with product LW14760-0000000001

---

### 2. Shipments to Plan (has stock) ✅
**File**: `Plik testowy - wysyłki do zaplanowania (jest stock) qprod3.xls`
**Rows**: 64 shipments
**Purpose**: Subset of shipments where all products have available stock

**Key Columns**:
```
- SHIPMENT_ID      : Unique shipment ID
- ORDERER_NR       : Customer code
- DATE_SHIPPING    : Ship date
- ORDER_TYPE_NR    : B2C/B2B
- ORDER_KIND       : Order category
```

**Difference from File 1**:
- No product details (PRODUCT_NR, BU_QUANTITY)
- Only shipments with confirmed stock availability
- 64 shipments vs 149 (only ~43% have full stock)

---

### 3. Current Stock ✅
**File**: `Plik testowy - aktualny stock qprod3 .xls`
**Rows**: 12,741 inventory records
**Purpose**: Shows WHERE each product is located in warehouse

**Key Columns**:
```
- SP_NR            : Storage location (WW1-04-A-015 format)
- SP_ID            : Location database ID
- CARDINAL_NR      : Cardinal number (place number)
- AISLE_NR         : Aisle number
- PRODUCT_NR       : Product code
- PRODUCT_ID       : Product database ID
- QUANTITY_AVAILABLE: Stock quantity at this location
- FIRM_NR          : Warehouse/firm code
- DELIVERY_ID      : Delivery batch ID
```

**Critical for**:
- Finding where to pick products
- Checking stock availability
- Calculating picking distances

---

### 4. Product Structures ✅
**File**: `Plik testowy -aktualne struktury qprod3 .xls`
**Rows**: 26,459 product records
**Purpose**: Physical properties of each product

**Key Columns**:
```
- PRODUCT_NR       : Product code
- PRODUCT_ID       : Database ID
- LEVEL_NR         : Packing level/unit
- WEIGHT_BRUTTO    : Gross weight (kg)
- WEIGHT_NETTO     : Net weight (kg)
- LENGTH           : Length (cm)
- WIDTH            : Width (cm)
- HEIGHT           : Height (cm)
- VOLUME           : Volume (m³)
```

**Critical for**:
- Wave volume constraints (max 5m³ for B2C, 10m³ for B2B)
- Wave weight constraints (max 500kg for B2C, 1000kg for B2B)
- Packing optimization

---

## 🎯 Wave Planning Logic (Complete Workflow)

### Phase 1: Data Preparation

```
1. LOAD SHIPMENTS
   ├─ Read: "Wysyłki do zaplanowania z artykułem.xls"
   ├─ Parse: 149 shipments with products
   └─ Group by: SHIPMENT_ID

2. ENRICH WITH STOCK LOCATIONS
   ├─ Read: "aktualny stock qprod3.xls"
   ├─ Join: PRODUCT_NR → find SP_NR (location)
   ├─ Filter: Only products with QUANTITY_AVAILABLE >= needed
   └─ Result: Each shipment line knows WHERE to pick

3. ENRICH WITH PRODUCT DIMENSIONS
   ├─ Read: "aktualne struktury qprod3.xls"
   ├─ Join: PRODUCT_NR → get VOLUME, WEIGHT_BRUTTO
   └─ Result: Each shipment line knows HOW MUCH space/weight

4. CALCULATE CONSTRAINTS
   For each shipment:
   ├─ Total volume = SUM(BU_QUANTITY × VOLUME)
   ├─ Total weight = SUM(BU_QUANTITY × WEIGHT_BRUTTO)
   ├─ Item count   = SUM(BU_QUANTITY)
   └─ Order type   = B2C or B2B (from ORDER_TYPE_NR)
```

---

### Phase 2: Wave Creation Strategy

#### Strategy A: Shipment-Based Grouping (Recommended)
```
Goal: Group complete shipments into waves

1. CLASSIFY SHIPMENTS
   ├─ B2C shipments (smaller, urgent)
   └─ B2B shipments (larger, bulk)

2. CREATE WAVES
   For each wave:
   ├─ Start with empty wave
   ├─ Add shipments while constraints met:
   │  ├─ B2C: max_volume=5m³, max_weight=500kg, max_shipments=20
   │  ├─ B2B: max_volume=10m³, max_weight=1000kg, max_shipments=6
   │  └─ Same DATE_SHIPPING (priority: ship date grouping)
   ├─ Calculate picking route using DistanceMatrix
   └─ Close wave when full or no more compatible shipments

3. OPTIMIZE WITHIN WAVE
   ├─ Sort picking locations by aisle/place
   ├─ Use WarehouseMetric for route calculation
   └─ Minimize total picking distance
```

#### Strategy B: Location-Based Grouping (Alternative)
```
Goal: Group items by warehouse zones

1. CLUSTER BY LOCATION
   ├─ Group items by aisle number
   ├─ Create zones (e.g., aisles 1-5, 6-10, etc.)
   └─ Prioritize same-zone picking

2. CREATE WAVES BY ZONE
   ├─ Pick all items from one zone first
   ├─ Minimize cross-zone travel
   └─ Still respect volume/weight constraints
```

---

### Phase 3: Using Our Design Patterns

```python
# 1. LOAD DATA (Repository Pattern)
stock_repo = LocationRepository.create_in_memory()  # From priority 5
shipment_repo = ShipmentRepository.create_in_memory()

# Load stock data
stock_data = pd.read_excel('aktualny stock.xls', skiprows=4)
for _, row in stock_data.iterrows():
    stock_repo.save({
        'location_id': row['SP_NR'],
        'product_id': row['PRODUCT_NR'],
        'quantity': row['QUANTITY_AVAILABLE']
    })

# 2. CREATE WAVES (Factory Pattern)
wave_factory = WaveFactory()  # From priority 4

for shipment_group in shipment_groups:
    if shipment_group['order_type'] == 'B2C':
        wave = wave_factory.create_wave('B2C', shipment_id=next_id())
    else:
        wave = wave_factory.create_wave('B2B', shipment_id=next_id())

    # Add items to wave
    for item in shipment_group['items']:
        can_add = wave.can_add_shipment(item)
        if can_add:
            wave.add_shipment(item)

# 3. TRACK PROGRESS (Observer Pattern)
dispatcher = EventDispatcher()  # From priority 1
metrics_observer = MetricsObserver()
dispatcher.attach_global(metrics_observer)

# Events fired during wave creation:
# - WaveCreatedEvent (when wave starts)
# - ShipmentAddedEvent (each item added)
# - ConstraintViolatedEvent (if constraint exceeded)
# - WaveClosedEvent (wave complete)

# 4. CALCULATE DISTANCES (Strategy Pattern)
metric = WarehouseMetric(layout_df, config)  # From priority 7
distance = metric.calculate_distance(loc1, loc2)

# 5. BUILD WAVE CONFIG (Builder Pattern)
wave_config = WaveBuilder() \
    .set_wave_id(1) \
    .set_wave_type('B2C') \
    .set_max_volume(5.0) \
    .set_max_weight(500.0) \
    .set_max_shipments(20) \
    .add_constraint('same_ship_date', True) \
    .build()

# 6. SAVE TO DATABASE (Repository Pattern)
wave_repo = WaveRepository.create_oracle(connection_pool)
wave_repo.save_wave(wave)
```

---

## 📋 Implementation Checklist

### Step 1: Data Loader Service (NEW)
```
[ ] Create ExcelDataLoader class
    [ ] load_shipments() → DataFrame with shipments
    [ ] load_stock() → DataFrame with inventory
    [ ] load_structures() → DataFrame with dimensions
    [ ] validate_data() → Check data quality

[ ] Create DataEnricher class
    [ ] enrich_with_locations() → Add SP_NR to shipments
    [ ] enrich_with_dimensions() → Add volume/weight
    [ ] calculate_constraints() → Per-shipment totals
    [ ] filter_available_stock() → Only pickable items
```

### Step 2: Wave Planning Service (NEW)
```
[ ] Create WavePlanningService class
    [ ] group_shipments_by_type() → B2C vs B2B
    [ ] create_wave_candidates() → Initial grouping
    [ ] apply_constraints() → Check limits
    [ ] optimize_picking_routes() → Use DistanceMatrix
    [ ] generate_waves() → Complete workflow

[ ] Integrate with existing patterns:
    [ ] Use WaveFactory for wave creation
    [ ] Use EventDispatcher for progress tracking
    [ ] Use Repository for saving waves
    [ ] Use WarehouseMetric for distances
```

### Step 3: Validation & Testing
```
[ ] Unit tests for data loader
[ ] Integration test: full workflow with 64 shipments
[ ] Performance test: processing time
[ ] Validate constraints (volume, weight, count)
[ ] Check picking route optimization
```

---

## 💡 Business Rules to Implement

### Rule 1: Stock Availability
```
IF shipment requires product X with quantity Q
THEN find stock location where QUANTITY_AVAILABLE >= Q
ELSE mark shipment as "waiting for stock"
```

### Rule 2: Wave Type Selection
```
IF ORDER_TYPE_NR contains "B2C"
THEN use B2C constraints (5m³, 500kg, 20 shipments)
ELSE use B2B constraints (10m³, 1000kg, 6 shipments)
```

### Rule 3: Ship Date Priority
```
GROUP shipments by DATE_SHIPPING
PRIORITIZE earlier ship dates
CREATE separate waves per ship date (don't mix dates)
```

### Rule 4: Multi-Item Shipments
```
IF ORDER_KIND == "WIELOSZT" (multi-item)
THEN keep all items from same SHIPMENT_ID together
DON'T split multi-item shipments across waves
```

### Rule 5: Location Optimization
```
SORT picking locations within wave:
1. By AISLE_NR (visit aisles in order)
2. By CARDINAL_NR (pick from front to back)
3. Calculate total distance using WarehouseMetric
```

---

## 📊 Expected Output

### Wave Summary
```
Wave ID: 1
Type: B2C
Shipments: 15
Items: 47
Total Volume: 4.2 m³ (84% of 5m³ limit)
Total Weight: 380 kg (76% of 500kg limit)
Ship Date: 2025-10-17
Picking Distance: 847 meters
Estimated Time: 32 minutes
Status: Ready to pick
```

### Picking List (per wave)
```
Wave 1 - B2C Shipments (15 shipments)
─────────────────────────────────────
Pick #1: WW1-04-A-015 → Product FQ104249 (Qty: 1) [Shipment 942908]
Pick #2: WW1-04-A-017 → Product FQ02667 (Qty: 1) [Shipment 942908]
Pick #3: WW1-05-A-020 → Product LW14760-001 (Qty: 2) [Shipment 942862]
...
Total picks: 47 items from 23 locations
Route distance: 847m
```

---

## 🚀 Quick Implementation Plan (4 days)

### Day 1: Data Integration
- Create ExcelDataLoader
- Load all 4 files
- Join data (shipments + stock + structures)
- Calculate constraints per shipment

### Day 2: Wave Planning Service
- Create WavePlanningService
- Implement grouping logic (B2C/B2B)
- Apply constraints
- Use WaveFactory to create waves

### Day 3: Route Optimization & Testing
- Calculate picking routes with DistanceMatrix
- Sort locations optimally
- Integration tests with 64 shipments
- Performance benchmarks

### Day 4: Polish & Documentation
- Observer events for tracking
- Save to Oracle via Repository
- Generate reports
- User documentation

---

## ❓ Questions Answered

**Q: What's the difference between the 2 shipment files?**
A:
- File 1 (149 rows): ALL shipments with product details
- File 2 (64 rows): Only shipments with confirmed stock (43% have full stock)
- Use File 1 for planning, cross-check with File 2 for stock validation

**Q: How do we know where to pick products?**
A: Join shipment PRODUCT_NR with stock SP_NR to get location

**Q: How do we calculate wave limits?**
A: Join with structures to get VOLUME and WEIGHT_BRUTTO per product

**Q: What's WIELOSZT mean?**
A: "Multi-item" orders - must keep all items from same shipment together

**Q: Do we support multiple warehouses?**
A: Yes! Stock has FIRM_NR (FITQ, LIE, etc.) - filter by warehouse

---

## 🎯 Success Metrics

**Functional**:
- ✅ Process all 149 shipments
- ✅ Create optimized waves respecting all constraints
- ✅ Calculate accurate picking routes
- ✅ Group by ship date and order type

**Performance**:
- ✅ Process 149 shipments in < 5 seconds
- ✅ Create waves in < 2 seconds
- ✅ Route optimization < 3 seconds

**Quality**:
- ✅ 0% constraint violations
- ✅ No split multi-item shipments
- ✅ Optimal picking distances

---

**Ready to implement!** All data understood, logic defined, patterns ready to use. 🚀
