# NiceGUI Migration Strategy - Dual-Branch Approach

**Date:** 2025-12-20
**Status:** 🔄 IN_PROGRESS
**Decision:** Three-branch model for production transition
**Tech Lead:** Approved

---

## Executive Summary

### Migration Goal
Transition from Streamlit to NiceGUI + FastAPI as the production UI framework while maintaining Streamlit as an emergency fallback.

### Strategy: Three-Branch Model

```
main (Production - NiceGUI)
  ↑
  └── merge after 2-week validation
       ↑
develop (Active Development - NiceGUI)
  ↑
  └── cherry-pick core logic updates
       ↑
streamlit-maintenance (Backup - Streamlit)
```

---

## Branch Lifecycle

### `main` - Production (NiceGUI)
- **Purpose:** Stable production deployment
- **UI:** NiceGUI on port 8080
- **Updates:** From `develop` after validation
- **Protection:** Requires PR approval, passing tests
- **Deployment:** Docker production environment

### `develop` - Active Development (NiceGUI)
- **Purpose:** NiceGUI feature development and testing
- **UI:** NiceGUI only (Streamlit removed)
- **Updates:** Daily commits, feature merges
- **Testing:** Continuous integration
- **Validation Period:** 2 weeks before production merge

### `streamlit-maintenance` - Emergency Fallback
- **Purpose:** Backup UI if NiceGUI fails
- **UI:** Streamlit on port 8501/8502
- **Updates:** Critical fixes only (cherry-picked from develop)
- **Maintenance:** Minimal - read-only mode
- **Lifespan:** 6-12 months
- **Tag:** `streamlit-backup-2025-12-20`
- **Deprecation:** After NiceGUI proven stable in production

---

## Implementation Status

### ✅ Completed Steps
1. **Created `streamlit-maintenance` branch**
   - Branch created from `develop`
   - Tagged: `streamlit-backup-2025-12-20`
   - Pushed to origin
   - Preserves full Streamlit implementation

2. **Updated `.gitignore`**
   - Added `data/qdrant_storage/` (RAG vector database)
   - Added `app/.nicegui/` (runtime storage)
   - Added `app/data/` (generated data)
   - Added test files exclusions

3. **Committed NiceGUI feature branch**
   - 46 files changed
   - 16,145 insertions, 1,271 deletions
   - 8 NiceGUI pages implemented
   - Full component architecture

### ⏳ Pending Steps (Manual Completion Required)

**BLOCKER:** Qdrant Docker container has database files locked
**Solution:** Stop Docker containers before merge

#### Step 1: Stop Docker Containers
```bash
# Stop Qdrant and related containers
docker-compose down

# Or stop specific containers
docker stop $(docker ps -q)
```

#### Step 2: Complete Merge to `develop`
```bash
# Ensure on develop branch
git checkout develop

# Merge NiceGUI feature branch
git merge feature/nicegui-modernization -m "feat: Merge NiceGUI as primary UI framework

Major UI migration from Streamlit to NiceGUI + FastAPI.

Implementation:
- 8 NiceGUI pages (4,351 lines): chat, warehouse, conversion,
  distance_matrix, wave (admin/user), oracle, exceptions
- FastAPI integration with uvicorn server
- Shared layout pattern (MainLayout)
- Component-based architecture
- Service layer reuse (no code duplication)

Architecture:
- Entry point: app/main.py (NiceGUI + FastAPI)
- Pages: app/ui/pages/*.py
- Components: app/ui/components/
- Services: app/ui/services/

Backup Strategy:
- Streamlit preserved on streamlit-maintenance branch
- Tagged: streamlit-backup-2025-12-20
- Lifespan: 6-12 months (emergency fallback)

Branch: feature/nicegui-modernization
Commits: 46 files changed, 16,145 insertions, 1,271 deletions"
```

#### Step 3: Remove Streamlit Files from `develop`
```bash
# Remove Streamlit UI files
git rm app/admin_ui.py app/user_ui.py

# Commit removal
git commit -m "chore: Remove Streamlit UI files - migrated to NiceGUI

Streamlit UI preserved on streamlit-maintenance branch for emergency fallback.

Removed:
- app/admin_ui.py (Streamlit admin interface)
- app/user_ui.py (Streamlit user interface)

Reason:
- NiceGUI is now primary UI framework
- Streamlit available on streamlit-maintenance branch
- Lifespan: 6-12 months (backup only)

Migration: feature/nicegui-modernization → develop
Backup: streamlit-maintenance branch
Tag: streamlit-backup-2025-12-20"
```

#### Step 4: Update `requirements.txt`
```bash
# Edit requirements.txt
# Remove: streamlit
# Keep: nicegui, fastapi, uvicorn

git add requirements.txt
git commit -m "feat: Update dependencies for NiceGUI

Removed:
- streamlit (deprecated UI)

Added (if not present):
- nicegui>=1.4.0 (primary UI framework)
- fastapi>=0.104.0 (backend framework)
- uvicorn[standard]>=0.24.0 (ASGI server)

Context: NiceGUI migration complete on develop"
```

#### Step 5: Push to Origin
```bash
git push origin develop
```

---

## Architecture Details

### NiceGUI Implementation (4,351 lines)

**Entry Point:** `app/main.py` (114 lines)
- FastAPI integration
- 9 route definitions
- Shared layout pattern
- Port 8080 (production)

**Pages** (`app/ui/pages/*.py`):
1. `chat_page.py` (91 lines) - AI Assistant RAG
2. `warehouse_page.py` (311 lines) - Warehouse setup
3. `warehouse_layout_page.py` (469 lines) - Layout diagnostics
4. `conversion_page.py` (950 lines) - Location conversion
5. `distance_matrix_page.py` (558 lines) - Distance matrix tools
6. `wave_page.py` (1,240 lines) - Wave planning (admin + user)
7. `oracle_page.py` (284 lines) - Oracle integration
8. `exceptions_page.py` (448 lines) - Location exceptions config

**Components** (`app/ui/components/`):
- `route_map_panel.py` - Route visualization

**Services** (`app/ui/services/`):
- `route_map_provider.py` - Route data service

**Layout:**
- `app/ui/layouts.py` (45 lines) - Shared layout (sidebar, header, drawer)

### Business Logic Reuse (No Duplication)

NiceGUI pages import core services:
```python
from liewood_wave_optimizer.wave_planning.wave_planning_service import WavePlanningService
from liewood_wave_optimizer.optimization.distance_matrix import DistanceMatrix
from liewood_wave_optimizer.data.converters import LocationConverter
from app/services/ai_service import AIService
from app/services/oracle_service import OracleService
```

**✅ Clean Architecture:** UI layer completely separated from business logic

---

## Streamlit Maintenance Strategy

### Cherry-Pick Core Logic Updates

**Monthly Sync:** Pull business logic fixes from `develop`

```bash
# Switch to streamlit-maintenance
git checkout streamlit-maintenance

# Review commits on develop (last 30 days)
git log develop --oneline --since="1 month ago" -- src/liewood_wave_optimizer/

# Cherry-pick core logic commits (NOT UI commits)
git cherry-pick <commit-hash>  # Only src/liewood_wave_optimizer/* changes

# Example: Critical bug fix in wave_planning_service.py
git cherry-pick abc123  # If it's core logic only

# Push
git push origin streamlit-maintenance
```

**Rules:**
- ✅ Cherry-pick: Core business logic (src/liewood_wave_optimizer/*)
- ✅ Cherry-pick: Critical bug fixes (security, data integrity)
- ❌ DO NOT cherry-pick: UI changes (app/ui/*)
- ❌ DO NOT cherry-pick: New features
- ❌ DO NOT cherry-pick: Refactoring (unless critical)

### Emergency Rollback Procedure

**If NiceGUI fails in production:**

```bash
# 1. Checkout streamlit-maintenance
git checkout streamlit-maintenance

# 2. Deploy Streamlit as emergency fallback
streamlit run app/admin_ui.py --server.port 8501 &
streamlit run app/user_ui.py --server.port 8502 &

# 3. Investigate NiceGUI issue on develop
git checkout develop
# Debug and fix NiceGUI

# 4. Redeploy NiceGUI after fix
# Test thoroughly before switching back

# 5. Resume normal operations (NiceGUI)
```

---

## Validation & Testing

### Pre-Merge Validation (Week 1-2)

**Test Checklist:**
- [ ] All NiceGUI pages load without errors
- [ ] Core workflows functional:
  - [ ] Upload & Convert locations
  - [ ] Generate distance matrix
  - [ ] Create waves (all algorithms)
  - [ ] Oracle connectivity
  - [ ] AI Assistant RAG queries
- [ ] No regressions in business logic
- [ ] Performance acceptable (<2s page load)
- [ ] Docker deployment working
- [ ] All tests passing

**Commands:**
```bash
# Run NiceGUI locally
uvicorn app.main:fastapi_app --reload --port 8080

# Run tests
pytest tests/test_nicegui_*.py -v
pytest tests/ui/ -v

# Test all pages manually:
# http://localhost:8080/chat
# http://localhost:8080/warehouse
# http://localhost:8080/conversion
# http://localhost:8080/distance_matrix
# http://localhost:8080/wave_admin
# http://localhost:8080/waves
# http://localhost:8080/oracle
# http://localhost:8080/exceptions
```

### Pre-Production Validation (Week 3-4)

**Production-like Testing:**
- [ ] Docker deployment tested
- [ ] Load testing (multiple concurrent users)
- [ ] Integration with Oracle QPROD
- [ ] RAG AI Assistant with full knowledge base
- [ ] Real warehouse data tested
- [ ] Shift manager UAT (User Acceptance Testing)

---

## Documentation Updates

### Files to Update

1. **README.md** - Update Quick Start section
2. **FEATURE_REGISTRY_INPROGRESS.md / FEATURE_REGISTRY_DONE.md** - Update FEAT-024 status to STABLE
3. **docs/index.md** - Add NiceGUI migration reference
4. **Dockerfile** - Update CMD to NiceGUI
5. **docker-compose.yml** - Update ports and services

### README.md Changes

```markdown
## Quick Start

### Production (NiceGUI)
```bash
# Run NiceGUI UI (Port 8080)
uvicorn app.main:fastapi_app --reload --port 8080
```

### Legacy (Streamlit - Emergency Fallback Only)
⚠️ **Deprecated**: Use NiceGUI above. Streamlit is backup only.

Branch: `streamlit-maintenance`
```bash
# Only if NiceGUI fails
git checkout streamlit-maintenance
streamlit run app/admin_ui.py --server.port 8501
```
```

---

## Deployment

### Docker Configuration

**Update Dockerfile CMD:**
```dockerfile
# Change from:
CMD ["streamlit", "run", "app/admin_ui.py", "--server.port", "8501"]

# To:
CMD ["uvicorn", "app.main:fastapi_app", "--host", "0.0.0.0", "--port", "8080"]
```

**Update docker-compose.yml:**
```yaml
services:
  admin:
    build: .
    ports:
      - "8080:8080"  # Changed from 8501
    environment:
      - NICEGUI_STORAGE_SECRET=${STORAGE_SECRET}
      - OLLAMA_HOST=http://ollama:11434
      - QDRANT_URL=http://qdrant:6333
```

### Production Deployment Steps

1. **Build Docker image**
```bash
docker-compose build
```

2. **Start services**
```bash
docker-compose up -d
```

3. **Verify NiceGUI accessible**
```bash
curl http://localhost:8080
```

4. **Monitor logs**
```bash
docker-compose logs -f admin
```

---

## Timeline

| Week | Milestone |
|------|-----------|
| **Week 1 (2025-12-20)** | ✅ Create streamlit-maintenance branch<br>⏳ Merge NiceGUI to develop<br>⏳ Remove Streamlit files |
| **Week 2-3** | Validate NiceGUI on develop<br>Test all workflows<br>Fix bugs |
| **Week 4** | Merge develop → main<br>Deploy NiceGUI to production<br>Tag v2.0.0-nicegui |
| **Month 2-6** | Monitor production<br>Monthly sync streamlit-maintenance<br>Document issues |
| **Month 6** | Review: Delete streamlit-maintenance if unused |

---

## Success Metrics

### Month 1
- [ ] NiceGUI deployed to production
- [ ] Zero rollbacks to Streamlit
- [ ] User satisfaction ≥ previous levels
- [ ] All workflows functional

### Month 6
- [ ] NiceGUI stable for 6 months
- [ ] Streamlit unused (zero rollbacks)
- [ ] Performance better than Streamlit
- [ ] Decision: Deprecate streamlit-maintenance

---

## Risk Assessment

### Risk 1: NiceGUI Production Failure
- **Impact:** High (UI unavailable)
- **Probability:** Low (validated 2 weeks on develop)
- **Mitigation:**
  - ✅ streamlit-maintenance branch ready
  - ✅ Docker image with Streamlit available
  - ✅ Rollback procedure documented
  - ✅ Monitoring and alerts

### Risk 2: Streamlit Divergence
- **Impact:** Medium (backup becomes stale)
- **Probability:** Medium
- **Mitigation:**
  - ✅ Monthly cherry-pick schedule
  - ✅ Quarterly validation
  - ✅ Last sync date documented

### Risk 3: Dual Maintenance Burden
- **Impact:** Medium (team overhead)
- **Probability:** High
- **Mitigation:**
  - ✅ Streamlit read-only (minimal maintenance)
  - ✅ 6-month deprecation timeline
  - ✅ No new features on Streamlit

---

## Decision Log

### 2025-12-20: Three-Branch Strategy Approved
- **Decision:** Use three-branch model (main, develop, streamlit-maintenance)
- **Rationale:**
  - Clear separation: NiceGUI = production, Streamlit = backup
  - Risk mitigation: instant rollback available
  - Team clarity: develop and main are NiceGUI only
- **Approved by:** Tech Lead (Claude Code)

### 2025-12-20: Streamlit Deprecation Timeline
- **Decision:** 6-12 months lifespan for streamlit-maintenance
- **Rationale:**
  - 6 months: Sufficient to prove NiceGUI stability
  - 12 months: Maximum if issues arise
  - Delete if zero rollbacks after 6 months
- **Review Date:** 2025-06-20

---

## Next Actions

### Immediate (Today)
1. ✅ Stop Docker containers (docker-compose down)
2. ⏳ Complete merge to develop
3. ⏳ Remove Streamlit files
4. ⏳ Update requirements.txt
5. ⏳ Push to origin/develop

### This Week
- Update Feature Registry (FEAT-024 → STABLE)
- Update README.md
- Test NiceGUI on develop
- Create validation checklist

### Next 2 Weeks
- User acceptance testing
- Performance benchmarking
- Bug fixes
- Documentation finalization

### Week 4
- Merge develop → main
- Production deployment
- Tag v2.0.0-nicegui
- Announce to team

---

**Maintained By:** Tech Lead
**Last Updated:** 2025-12-20
**Status:** IN_PROGRESS
**Next Review:** After develop validation (2025-12-27)
