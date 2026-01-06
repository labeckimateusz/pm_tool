# Oracle Integration Planning - Implementation Plan

**Date:** 2025-12-29
**Tech Lead:** Claude Code
**Status:** Planning Complete, Awaiting Approval
**Branch:** feature/nicegui-modernization

---

## Executive Summary

**Goal**: Replace Excel file upload with Oracle DB as data source + write wave planning results back to Oracle

**Current State**:
- Infrastructure exists (OracleService, OraclePage, database_config.yaml)
- Core logic missing (OracleReader, OracleWriter implementation)
- Excel workflow working (ExcelDataLoader)

**Recommendation**: Phased implementation (5 phases, 20-30 hours total)

---

## Tech Lead Pre-Analysis Evidence Summary

### CHECKPOINT 0: Request Understanding ✅

**User Request**: "Zaplanuj stworzenie funkcjonalności w Oracle DB. Podobny panel już jest w streamlit. Potrzebujemy połączyć się z bazą testową i z tabelami wg specyfikacji oraz z bazą produkcyjną. Nie wiem też gdzie jest ustawienie źródła danych - obecnie excel - ale na Oracle db?"

**Current Data Flow**:
```
Excel files (4 files) → ExcelDataLoader → pandas DataFrames → WavePlanningService → Excel export
```

**Target Data Flow**:
```
Oracle DB (QTEST/QPROD) → OracleReader → pandas DataFrames → WavePlanningService → OracleWriter → Oracle staging tables
```

**Scope**:
1. Read shipments/stock/orders from Oracle (input)
2. Write wave planning results to Oracle staging tables (output)
3. Maintain backward compatibility with Excel workflow

---

### Feature Registry Status ✅

**Oracle Integration (FEAT-011)**:
- **Status**: ⚠️ PARTIALLY IMPLEMENTED (infrastructure 50%, core logic 0%)
- **Last Modified**: 2025-12-12 (Oracle Database Setup tab added)
- **Test Coverage**: 0% (no Oracle tests exist)
- **Protection Level**: LOW (not production-critical yet)

**What Already Exists**:
- ✅ `OracleService` (app/services/oracle_service.py) - connection testing, table preview
- ✅ `OraclePage` (app/ui/pages/oracle_page.py) - NiceGUI UI for QTEST/QPROD setup
- ✅ `database_config.yaml` - QTEST (192.168.1.1) + QPROD (192.168.1.2) configs
- ✅ `python-oracledb` driver integration (Thin mode, no Instant Client needed)
- ✅ Password session storage (not saved to disk - secure)

**What's Missing**:
- ❌ `OracleReader` class (equivalent to `ExcelDataLoader`)
- ❌ `OracleWriter` implementation (currently placeholder raising NotImplementedError)
- ❌ Oracle table schema documentation (input + output tables)
- ❌ Schema mapping (Excel columns → Oracle columns)
- ❌ Integration tests
- ❌ Transaction management
- ❌ Error handling & rollback

---

### Documentation Findings 📚

**Feature Spec**: `docs/02-specifications/features/FEAT-011-oracle-integration.md`
- **Status**: ⚠️ OUTDATED (Draft, only covers output, missing input)
- **Tables Mentioned**:
  - Output: `ifc_l4s.sh_ship_waves`, `ifc_l4s.sh_ship_wave_items`
  - Input: **NOT DOCUMENTED** (shipments, stock, orders tables unknown)

**Missing Documentation**:
- ❌ Oracle input table schema (column definitions)
- ❌ Oracle output table schema (complete column list)
- ❌ Excel → Oracle column mapping
- ❌ Architecture documentation for Oracle integration
- ❌ Data flow diagrams

**Action Required**: Phase 1 - Schema Discovery

---

### Code Examination 💻

**Existing Infrastructure** (500 lines total):

1. **`app/services/oracle_service.py`** (122 lines) ✅
   ```python
   class OracleService:
       def test_connection(env_name, password) -> Tuple[bool, str]
       def fetch_table_data(env_name, password, table_name, limit=50) -> Tuple[DataFrame, str]
       def load_config() -> Dict
       def save_config(config_data: Dict)
   ```
   - Uses `python-oracledb` Thin mode (no Instant Client)
   - Connection params: host, port, service_name, user, password
   - Returns pandas DataFrames

2. **`app/ui/pages/oracle_page.py`** (~200 lines) ✅
   - NiceGUI page for Oracle setup
   - Environment switcher (QTEST ↔ QPROD)
   - Connection testing UI
   - Table data preview (SELECT * FROM table FETCH FIRST 50 ROWS)
   - Password session storage (`app.storage.user['oracle_passwords']`)

3. **`src/liewood_wave_optimizer/integration/oracle_writer.py`** (65 lines) ❌
   ```python
   class OracleWriter:
       def write_waves(waves: List[DataFrame]) -> bool:
           raise NotImplementedError("Oracle integration not yet implemented")

       def write_routes(routes: List[Dict]) -> bool:
           raise NotImplementedError("Oracle integration not yet implemented")
   ```
   - **PLACEHOLDER ONLY** - needs full implementation

4. **`src/liewood_wave_optimizer/wave_planning/data_loader.py`** (ExcelDataLoader)
   - Loads 4 Excel files:
     1. Shipments to plan: `Plik testowy - Wysyłki do zaplanowania z artykułem.xls`
     2. Stock: `Plik testowy - aktualny stock qprod3.xls`
     3. Structures: `Plik testowy -aktualne struktury qprod3.xlsx`
     4. Shipments with stock: `Plik testowy - wysyłki do zaplanowania (jest stock) qprod3.xls`
   - **NOTE**: File names contain "qprod3" → Excel files are **exports from Oracle**
   - Headers at row 5 (skiprows=4)
   - Returns: `ShipmentData`, `StockData`, `StructureData` (pandas DataFrames)

**Key Insight**: Excel files are Oracle exports → reverse engineering schema is possible

---

### Database Configuration 🗄️

**`config/database_config.yaml`**:
```yaml
QTEST:
  host: 192.168.1.1
  port: 1521
  service_name: QTEST
  user: WMS_USER
  password: ''  # Not stored, provided at runtime

QPROD:
  host: 192.168.1.2
  port: 1521
  service_name: QPROD
  user: WMS_USER
  password: ''
```

**Security**:
- ✅ Passwords NOT stored in YAML (entered in UI)
- ✅ Session-only storage (`app.storage.user`)
- ✅ Thin mode (no Instant Client files on disk)

---

### Git Branch State 🌿

```bash
Recent Oracle commits (60 days):
- a9385cb (2025-12-12): feat(database): Add Oracle Database Setup tab
- a0c5a7c: feat(ui): Complete NiceGUI migration
```

**Status**: ✅ Clean state, no abandoned branches, active development

---

### Tests 🧪

**Current Coverage**: 0%

**Files**: NONE (`find tests/ -name "*oracle*"` → empty)

**Blocker**: Cannot deploy to production without tests

---

## Verification Gates ✅

- [x] Feature Register: PASS - Infrastructure exists, needs core logic
- [x] Documentation: ⚠️ INCOMPLETE - Schema unknown, spec outdated
- [x] Performance Check: PASS - No performance-critical code
- [x] Branch State: PASS - Clean, no conflicts
- [x] Code Examination: PASS - Ready for implementation

---

## DECISION 🚦

**CAN PROCEED:** ✅ YES

**BLOCKERS:** NONE

**CONSTRAINTS:**
1. ✅ MUST maintain backward compatibility with Excel (dual mode support)
2. ✅ MUST use existing `OracleService` infrastructure
3. ✅ MUST add integration tests before QPROD deployment
4. ✅ MUST document Oracle table schema (Phase 1 prerequisite)
5. ✅ MUST implement transaction rollback for failed writes
6. ✅ MUST NOT remove `ExcelDataLoader` (fallback mechanism)

---

## Phased Implementation Plan

### Phase 1: Schema Discovery & Documentation (2-4 hours)

**Goal**: Document Oracle table schemas for input and output

**Prerequisites**:
- ✅ QTEST password (for connection)
- ✅ Access to Oracle tables

**Tasks**:
1. **Connect to QTEST** and query information schema:
   ```sql
   -- Discover input tables
   SELECT table_name FROM all_tables WHERE owner = 'WMS_USER' AND table_name LIKE '%SHIP%';
   SELECT table_name FROM all_tables WHERE owner = 'WMS_USER' AND table_name LIKE '%STOCK%';
   SELECT table_name FROM all_tables WHERE owner = 'WMS_USER' AND table_name LIKE '%ORDER%';

   -- Get column definitions
   SELECT column_name, data_type, data_length FROM all_tab_columns
   WHERE table_name = 'SH_SHIP_WAVES';
   ```

2. **Map Excel columns to Oracle columns**:
   - Compare Excel headers (row 5) with Oracle column names
   - Identify primary keys, foreign keys
   - Document data types and constraints

3. **Create schema documentation**:
   - File: `docs/02-specifications/oracle-schema.md`
   - Sections:
     - Input tables (shipments, stock, structures)
     - Output tables (sh_ship_waves, sh_ship_wave_items)
     - Column mappings (Excel → Oracle)
     - Sample queries

4. **Update FEAT-011 spec**:
   - Add input table schema
   - Add complete output table schema
   - Add data flow diagrams

**Deliverables**:
- ✅ `docs/02-specifications/oracle-schema.md`
- ✅ Updated FEAT-011 spec
- ✅ Column mapping document
- ✅ Sample SQL queries

**Success Criteria**:
- All input/output tables documented
- Column-level mapping complete
- Sample queries validated on QTEST

---

### Phase 2: Oracle Reader Implementation (4-6 hours)

**Goal**: Create `OracleReader` to replace `ExcelDataLoader` (dual mode)

**Dependencies**: Phase 1 complete (schema known)

**Tasks**:

1. **Create `src/liewood_wave_optimizer/integration/oracle_reader.py`**:
   ```python
   class OracleReader:
       """Read wave planning input data from Oracle DB.

       Mirrors ExcelDataLoader API for drop-in replacement.
       """

       def __init__(self, env_name: str, password: str):
           """Initialize with QTEST or QPROD connection."""
           self.env_name = env_name
           self.connection = self._create_connection(password)

       def load_shipments(self) -> ShipmentData:
           """Query shipments from Oracle (replaces Excel file 1+4)."""
           query = "SELECT * FROM sh_shipments WHERE status = 'PENDING'"
           df = pd.read_sql(query, self.connection)
           return ShipmentData(...)

       def load_stock(self) -> StockData:
           """Query stock from Oracle (replaces Excel file 2)."""
           query = "SELECT * FROM sh_stock WHERE qty > 0"
           df = pd.read_sql(query, self.connection)
           return StockData(...)

       def load_structures(self) -> StructureData:
           """Query product structures from Oracle (replaces Excel file 3)."""
           query = "SELECT * FROM sh_product_structures"
           df = pd.read_sql(query, self.connection)
           return StructureData(...)

       def close(self):
           """Close Oracle connection."""
           if self.connection:
               self.connection.close()
   ```

2. **Add configuration flag** in `config/wave_planning_config.yaml`:
   ```yaml
   data_source:
     type: excel  # or 'oracle_qtest' or 'oracle_qprod'
     excel_dir: data/test_data/  # fallback
     oracle_env: QTEST  # used when type=oracle_*
   ```

3. **Update `WavePlanningService`** to support both loaders:
   ```python
   # In wave_planning_service.py
   config = ConfigManager.get_instance().get_wave_constraints()
   source_type = config.get('data_source', {}).get('type', 'excel')

   if source_type == 'excel':
       loader = ExcelDataLoader(data_dir)
   elif source_type.startswith('oracle'):
       env_name = 'QTEST' if 'qtest' in source_type else 'QPROD'
       password = get_oracle_password(env_name)  # from session storage
       loader = OracleReader(env_name, password)

   shipments = loader.load_shipments()
   stock = loader.load_stock()
   structures = loader.load_structures()
   ```

4. **Add connection pooling**:
   - Reuse connections across multiple queries
   - Close connections properly (context manager)

**Deliverables**:
- ✅ `oracle_reader.py` (150-200 lines)
- ✅ Config flag for data source selection
- ✅ Backward compatibility with Excel
- ✅ Connection pooling

**Success Criteria**:
- Reads same data as Excel files
- Returns identical DataFrame structures
- No breaking changes to downstream code
- Connection properly closed

---

### Phase 3: Oracle Writer Implementation (4-6 hours)

**Goal**: Write wave planning results to Oracle staging tables

**Dependencies**: Phase 1 complete (output schema known)

**Tasks**:

1. **Implement `src/liewood_wave_optimizer/integration/oracle_writer.py`**:
   ```python
   class OracleWriter:
       """Write wave planning results to Oracle staging tables."""

       def __init__(self, env_name: str, password: str):
           """Initialize with QTEST or QPROD connection."""
           self.env_name = env_name
           self.connection = self._create_connection(password)

       def write_waves(self, waves: List[pd.DataFrame]) -> bool:
           """Write waves to sh_ship_waves table.

           Uses transactions for atomicity:
           - START TRANSACTION
           - INSERT INTO sh_ship_waves (...)
           - INSERT INTO sh_ship_wave_items (...)
           - COMMIT (or ROLLBACK on error)
           """
           try:
               cursor = self.connection.cursor()

               # Start transaction
               self.connection.begin()

               for wave_df in waves:
                   # Insert wave header
                   wave_id = self._insert_wave_header(cursor, wave_df)

                   # Insert wave items (batch insert)
                   self._insert_wave_items(cursor, wave_id, wave_df)

               # Commit transaction
               self.connection.commit()
               return True

           except Exception as e:
               # Rollback on error
               self.connection.rollback()
               logger.error(f"Wave write failed: {e}")
               return False

       def _insert_wave_header(self, cursor, wave_df) -> int:
           """Insert single wave header, return wave_id."""
           query = """
               INSERT INTO sh_ship_waves (wave_id, wave_type, total_distance, ...)
               VALUES (:wave_id, :wave_type, :total_distance, ...)
               RETURNING wave_id INTO :out_id
           """
           cursor.execute(query, {...})
           return cursor.lastrowid

       def _insert_wave_items(self, cursor, wave_id: int, wave_df):
           """Batch insert wave items using executemany."""
           query = """
               INSERT INTO sh_ship_wave_items (wave_id, shipment_id, sequence, ...)
               VALUES (:wave_id, :shipment_id, :sequence, ...)
           """
           # Prepare batch data
           batch_data = [
               {'wave_id': wave_id, 'shipment_id': row.shipment_id, ...}
               for _, row in wave_df.iterrows()
           ]
           cursor.executemany(query, batch_data)
   ```

2. **Add schema validation**:
   - Check DataFrame columns match Oracle table columns
   - Validate data types before insert
   - Prevent duplicate wave_id inserts

3. **Add duplicate prevention**:
   ```python
   def _check_wave_exists(self, wave_id: str) -> bool:
       """Check if wave already exists in Oracle."""
       query = "SELECT COUNT(*) FROM sh_ship_waves WHERE wave_id = :wave_id"
       cursor = self.connection.cursor()
       cursor.execute(query, {'wave_id': wave_id})
       count = cursor.fetchone()[0]
       return count > 0
   ```

4. **Error handling & logging**:
   - Log all INSERT statements
   - Capture Oracle errors (ORA-xxxxx codes)
   - Return detailed error messages to UI

**Deliverables**:
- ✅ Functional `OracleWriter` class (200-250 lines)
- ✅ Transaction management (commit/rollback)
- ✅ Batch insert optimization (executemany)
- ✅ Schema validation
- ✅ Duplicate prevention
- ✅ Error handling

**Success Criteria**:
- Writes to Oracle successfully
- Transactions rollback on error
- No data corruption
- Performance acceptable (batch inserts)

---

### Phase 4: Integration Tests (3-4 hours)

**Goal**: Validate Oracle integration end-to-end

**Dependencies**: Phase 2-3 complete

**Tasks**:

1. **Create `tests/integration/test_oracle_integration.py`**:
   ```python
   import pytest
   from liewood_wave_optimizer.integration import OracleReader, OracleWriter

   @pytest.fixture
   def qtest_password():
       """Get QTEST password from env or skip test."""
       password = os.getenv('ORACLE_QTEST_PASSWORD')
       if not password:
           pytest.skip("ORACLE_QTEST_PASSWORD not set")
       return password

   def test_oracle_reader_connection(qtest_password):
       """Test connection to QTEST."""
       reader = OracleReader('QTEST', qtest_password)
       assert reader.connection is not None
       reader.close()

   def test_oracle_reader_load_shipments(qtest_password):
       """Test loading shipments from Oracle."""
       reader = OracleReader('QTEST', qtest_password)
       shipments = reader.load_shipments()

       assert shipments is not None
       assert len(shipments.shipments_df) > 0
       assert 'shipment_id' in shipments.shipments_df.columns

       reader.close()

   def test_oracle_writer_transaction_rollback(qtest_password):
       """Test transaction rollback on error."""
       writer = OracleWriter('QTEST', qtest_password)

       # Create invalid wave data (missing required column)
       invalid_wave_df = pd.DataFrame({'invalid_column': [1, 2, 3]})

       # Write should fail and rollback
       success = writer.write_waves([invalid_wave_df])
       assert success == False

       # Verify no partial data inserted
       # ... check wave count before/after ...

       writer.close()

   def test_oracle_end_to_end(qtest_password):
       """Test full workflow: read → process → write."""
       # 1. Read data from Oracle
       reader = OracleReader('QTEST', qtest_password)
       shipments = reader.load_shipments()
       stock = reader.load_stock()

       # 2. Process (simplified wave planning)
       waves = create_test_waves(shipments, stock)

       # 3. Write results back
       writer = OracleWriter('QTEST', qtest_password)
       success = writer.write_waves(waves)
       assert success == True

       # 4. Verify data written
       # ... query Oracle to confirm ...

       # 5. Cleanup (delete test waves)
       # ... cleanup query ...

       reader.close()
       writer.close()
   ```

2. **Add mock Oracle tests** (unit tests without real DB):
   ```python
   # tests/unit/test_oracle_reader_mock.py
   from unittest.mock import Mock, patch

   @patch('oracledb.connect')
   def test_oracle_reader_mock(mock_connect):
       """Test OracleReader without real database."""
       mock_conn = Mock()
       mock_cursor = Mock()
       mock_cursor.fetchall.return_value = [(1, 'shipment1'), (2, 'shipment2')]
       mock_conn.cursor.return_value = mock_cursor
       mock_connect.return_value = mock_conn

       reader = OracleReader('QTEST', 'fake_password')
       shipments = reader.load_shipments()

       assert len(shipments.shipments_df) == 2
   ```

3. **Document test data requirements**:
   - Minimum shipments in QTEST for testing
   - Test wave_id format (avoid conflicts)
   - Cleanup procedures

**Deliverables**:
- ✅ Integration test suite (10+ tests)
- ✅ Mock unit tests (5+ tests)
- ✅ Test data documentation
- ✅ 80%+ coverage target

**Success Criteria**:
- All tests pass on QTEST
- No side effects (cleanup after tests)
- Mock tests work without DB connection

---

### Phase 5: UI Integration (2-3 hours)

**Goal**: Add Oracle data source selector to NiceGUI UI

**Dependencies**: Phase 2-4 complete

**Tasks**:

1. **Update `app/ui/pages/wave_page.py`**:
   ```python
   # Add data source selector
   with ui.row():
       ui.label('Data Source:')
       data_source = ui.select(
           options=['Excel Files', 'Oracle QTEST', 'Oracle QPROD'],
           value='Excel Files'
       ).classes('w-64')

   # Show connection status
   if data_source.value.startswith('Oracle'):
       env_name = 'QTEST' if 'QTEST' in data_source.value else 'QPROD'
       is_connected = app.storage.user.get('oracle_connected', {}).get(env_name, False)

       if is_connected:
           ui.badge('Connected', color='positive')
       else:
           ui.badge('Not Connected', color='negative')
           ui.button('Configure Oracle', on_click=lambda: ui.navigate.to('/oracle'))
   ```

2. **Handle Oracle connection errors gracefully**:
   ```python
   async def run_wave_planning():
       source_type = data_source.value

       if source_type == 'Excel Files':
           loader = ExcelDataLoader(data_dir)
       else:
           env_name = 'QTEST' if 'QTEST' in source_type else 'QPROD'
           password = get_oracle_password(env_name)

           if not password:
               ui.notify('Oracle password not set. Please configure connection.', type='warning')
               return

           try:
               loader = OracleReader(env_name, password)
           except Exception as e:
               ui.notify(f'Oracle connection failed: {e}', type='negative')
               return

       # Continue with wave planning...
   ```

3. **Add wave write confirmation dialog**:
   ```python
   async def write_waves_to_oracle():
       """Write wave results to Oracle with confirmation."""
       with ui.dialog() as dialog, ui.card():
           ui.label(f'Write {len(waves)} waves to Oracle {env_name}?')
           ui.label('This will insert data into staging tables.')

           with ui.row():
               ui.button('Cancel', on_click=dialog.close)
               ui.button('Confirm Write', on_click=lambda: perform_write(dialog))

       dialog.open()

   async def perform_write(dialog):
       writer = OracleWriter(env_name, password)

       ui.notify('Writing waves to Oracle...', type='info')
       success = await run.io_bound(writer.write_waves, waves)

       if success:
           ui.notify(f'Successfully wrote {len(waves)} waves to Oracle!', type='positive')
       else:
           ui.notify('Wave write failed. Check logs for details.', type='negative')

       writer.close()
       dialog.close()
   ```

4. **Display write success/failure messages**:
   - Success: "✅ Wrote 15 waves (237 shipments) to QTEST"
   - Failure: "❌ Write failed: ORA-00001 unique constraint violated"

**Deliverables**:
- ✅ Data source selector UI
- ✅ Oracle connection status indicator
- ✅ Write confirmation dialog
- ✅ Success/failure notifications

**Success Criteria**:
- User can switch between Excel/Oracle sources
- Connection errors shown clearly
- Write confirmation prevents accidental inserts
- Clear feedback on write success/failure

---

## Total Effort Estimate

| Phase | Tasks | Effort | Dependencies |
|-------|-------|--------|--------------|
| Phase 1 | Schema Discovery | 2-4 hours | QTEST password |
| Phase 2 | Oracle Reader | 4-6 hours | Phase 1 |
| Phase 3 | Oracle Writer | 4-6 hours | Phase 1 |
| Phase 4 | Integration Tests | 3-4 hours | Phase 2-3 |
| Phase 5 | UI Integration | 2-3 hours | Phase 2-4 |
| **TOTAL** | | **15-23 hours** | **3-4 days (1 developer)** |

**Additional Time**:
- Documentation: 2-3 hours
- Code review: 1-2 hours
- Deployment & validation: 1-2 hours
- **Grand Total: 19-30 hours** (4-6 days with buffer)

---

## Risks & Mitigations

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| **Oracle schema unknown** | HIGH | MEDIUM | Phase 1 - schema discovery first, no code until schema validated |
| **Excel→Oracle column mismatch** | HIGH | MEDIUM | Detailed schema mapping, validation layer before writes |
| **Connection failures** | MEDIUM | MEDIUM | Connection pooling, retry logic, graceful degradation to Excel |
| **Data corruption on write** | HIGH | LOW | Transaction rollback, schema validation, duplicate prevention |
| **Performance degradation** | MEDIUM | LOW | Batch inserts (executemany), connection pooling, query optimization |
| **Breaking Excel workflow** | HIGH | LOW | Dual mode support, Excel as fallback, config flag for source |
| **QTEST/QPROD schema differences** | MEDIUM | LOW | Test on QTEST first, schema comparison before QPROD deployment |
| **Missing test data in QTEST** | MEDIUM | MEDIUM | Document minimum data requirements, create test fixtures |

---

## Hand-offs to Other Agents

### @database-review (CRITICAL - Phase 1 & 3)

**Phase 1 Tasks**:
- [ ] Validate Oracle table schema discovery queries
- [ ] Review column mapping (Excel → Oracle)
- [ ] Check primary key / foreign key constraints
- [ ] Verify data type compatibility

**Phase 3 Tasks**:
- [ ] Review transaction management strategy (BEGIN/COMMIT/ROLLBACK)
- [ ] Optimize batch insert performance (executemany vs individual inserts)
- [ ] Review connection pooling configuration
- [ ] Validate SQL injection prevention
- [ ] Check transaction isolation levels

**Files**: `oracle_reader.py`, `oracle_writer.py`, `oracle-schema.md`

---

### @test-agent (Phase 4)

**Tasks**:
- [ ] Create integration test suite for Oracle (10+ tests)
- [ ] Add mock Oracle tests for unit testing (5+ tests)
- [ ] Target: 80%+ coverage for Oracle modules
- [ ] Document test data requirements for QTEST

**Files**: `tests/integration/test_oracle_integration.py`, `tests/unit/test_oracle_reader_mock.py`

---

### @security-review (Phase 3 & 5)

**Tasks**:
- [ ] Review SQL injection prevention in OracleReader queries
- [ ] Validate password handling (session storage only, not disk)
- [ ] Check transaction isolation levels (prevent race conditions)
- [ ] Review error messages (don't leak sensitive info)

**Files**: `oracle_reader.py`, `oracle_writer.py`, `oracle_page.py`

---

### @code-review (Phase 5 - Final Review)

**Tasks**:
- [ ] Review overall code quality
- [ ] Verify Repository Pattern implementation
- [ ] Check error handling completeness
- [ ] Validate backward compatibility with Excel workflow

**Files**: All Oracle-related files

---

## User Approval Required

Before proceeding with implementation, please confirm:

### 1. Proceed with Oracle Integration? ✅ / ❌
- [ ] **YES** - Implement full 5-phase plan
- [ ] **NO** - Keep Excel-only workflow

### 2. Phase 1 Prerequisites
- [ ] **QTEST password available** for schema discovery?
- [ ] **Access to Oracle tables** confirmed? (WMS_USER permissions)
- [ ] **Approve table schema discovery** on QTEST? (read-only queries)

### 3. Implementation Approach
- [ ] **Dual mode approach** (Excel + Oracle) acceptable?
- [ ] **Excel as fallback** acceptable?
- [ ] **Config flag** for data source selection acceptable?

### 4. Testing Strategy
- [ ] **Integration tests on QTEST** acceptable? (requires test data)
- [ ] **80%+ coverage target** acceptable?
- [ ] **Mock tests** for unit testing acceptable?

### 5. Timeline
- [ ] **3-4 days** (1 developer) timeline acceptable?
- [ ] **Phase-by-phase approval** preferred? (review after each phase)
- [ ] **All phases at once** preferred?

---

## Next Steps (Awaiting User Decision)

**If Approved**:
1. ⏸️ **Phase 1 START**: Schema discovery on QTEST (requires password)
2. Document input/output table schemas
3. Create column mapping (Excel → Oracle)
4. Proceed to Phase 2 (Oracle Reader implementation)

**If Deferred**:
- Keep Excel workflow as-is
- Revisit Oracle integration in future sprint

**If Partial Approval**:
- Implement Oracle Reader only (read from Oracle, still export to Excel)
- OR implement Oracle Writer only (keep Excel upload, write to Oracle)

---

**Status**: ⏸️ **Planning Complete - Awaiting User Approval**

**Date**: 2025-12-29
**Created by**: Tech Lead Agent (Claude Code)
**Next Session**: Start from this document

---

## References

**Code Files**:
- `app/services/oracle_service.py` - Existing Oracle infrastructure
- `app/ui/pages/oracle_page.py` - NiceGUI Oracle setup page
- `src/liewood_wave_optimizer/integration/oracle_writer.py` - Placeholder to implement
- `src/liewood_wave_optimizer/wave_planning/data_loader.py` - ExcelDataLoader (reference implementation)

**Documentation**:
- `docs/02-specifications/features/FEAT-011-oracle-integration.md` - Outdated spec (needs update)
- `config/database_config.yaml` - QTEST/QPROD connection configs

**Git Commits**:
- `a9385cb` (2025-12-12): Oracle Database Setup tab creation
- `a0c5a7c`: NiceGUI migration completion
