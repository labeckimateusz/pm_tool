# UI Design System - Claude-Inspired Dark Theme

**Last Updated**: 2025-12-31
**Status**: ✅ Active
**Applied To**: AI Assistant page (chat_page.py)

---

## 🎯 Design Philosophy

**Inspired by Claude.ai and ChatGPT:**
- **Simple**: Only 2-3 background colors (no color chaos)
- **Clean**: White text, subtle grays, minimal colored elements
- **Consistent**: Same styling patterns across all pages
- **Readable**: High contrast, clear hierarchy

---

## 🎨 Color Palette

### Backgrounds (Only 3!)

| Color | Usage | Tailwind | Hex |
|-------|-------|----------|-----|
| **App Background** | Main background | `bg-grey-10` | `#1a1a1a` |
| **Surface** | Cards, panels | `bg-grey-9` | `#262626` |
| **Elevated** | Inputs, hover | `bg-grey-8` | `#333333` |

### Text

| Color | Usage | Tailwind | Hex |
|-------|-------|----------|-----|
| **Primary** | Main content | `text-white` | `#ffffff` |
| **Secondary** | Labels, captions | `text-grey-6` | `#a3a3a3` |
| **Tertiary** | Disabled, timestamps | `text-grey-7` | `#737373` |

### Borders

| Color | Usage | Tailwind | Hex |
|-------|-------|----------|-----|
| **Subtle** | Light dividers | `border-grey-8` | `#404040` |
| **Default** | Standard borders | `border-grey-7` | `#525252` |

### Semantic Colors (Icons & Accents Only!)

| Type | Light (Icon) | Usage |
|------|--------------|-------|
| **Primary** | `blue-400` | Primary actions, links |
| **Success** | `green-400` | Success states |
| **Warning** | `amber-400` | Warnings |
| **Error** | `red-400` | Errors |
| **Info** | `cyan-400` | Info messages |

**❌ DON'T use these for text or backgrounds!**
**✅ DO use them for icons and borders only**

---

## 📦 Using the Theme System

### Import

```python
from app.ui.theme import Theme
```

### Standard Card

```python
# Simple card
with ui.card().classes(Theme.card()):
    ui.label('Content').classes(Theme.text())
    ui.label('Description').classes(Theme.text(secondary=True))

# Elevated card (for inputs, controls)
with ui.card().classes(Theme.card(elevated=True)):
    ui.input('Name').classes(Theme.input_field()).props('dark')
```

### Semantic Messages

```python
# Info message (no colored background!)
with ui.card().classes(Theme.info_card()):
    Theme.info_message('Configuration loaded successfully')

# Warning
with ui.card().classes(Theme.warning_card()):
    Theme.warning_message('Port already in use')

# Error
with ui.card().classes(Theme.error_card()):
    Theme.error_message('Connection failed')

# Success
with ui.card().classes(Theme.success_card()):
    Theme.success_message('Data saved')
```

### Buttons

```python
# Primary action
ui.button('Save', on_click=save).props(Theme.button_primary())

# Secondary action
ui.button('Cancel', on_click=cancel).props(Theme.button_secondary())
```

### Inputs

```python
ui.input('Name').classes(Theme.input_field()).props('dark outlined')
```

### Page Layout

```python
with ui.column().classes(Theme.page_container()):
    # Page header
    ui.label('Configuration').classes(Theme.section_header())
    ui.label('Manage system settings').classes(Theme.section_description())

    # Divider
    ui.separator().classes(Theme.divider())

    # Content
    with ui.card().classes(Theme.card()):
        # Content here
        pass
```

---

## 🚫 What NOT to Do

### ❌ DON'T Use Colored Backgrounds

```python
# ❌ BAD (light mode colors in dark mode)
with ui.card().classes('bg-blue-50 border-l-4 border-blue-500'):
    ui.label('Info message').classes('text-blue-700')

# ✅ GOOD (border only, muted colors)
with ui.card().classes(Theme.info_card()):
    Theme.info_message('Info message')
```

### ❌ DON'T Use Bright Text Colors

```python
# ❌ BAD (too bright, harsh)
ui.label('Error').classes('text-red-600')
ui.label('Warning').classes('text-yellow-600')
ui.label('Success').classes('text-green-600')

# ✅ GOOD (muted, with icon)
with ui.row().classes('items-center gap-2'):
    ui.icon('error', color='red-400')
    ui.label('Error').classes('text-white')
```

### ❌ DON'T Mix Multiple Background Shades

```python
# ❌ BAD (inconsistent)
with ui.card().classes('bg-grey-9'):
    with ui.card().classes('bg-grey-8'):  # Different shade randomly
        pass

# ✅ GOOD (consistent usage)
with ui.card().classes(Theme.card()):              # Standard
    with ui.card().classes(Theme.card(elevated=True)):  # Intentionally elevated
        pass
```

---

## 🔄 Migration Guide

### Step 1: Replace Colored Backgrounds

**Find:**
```python
'bg-blue-50'
'bg-red-50'
'bg-yellow-50'
'bg-green-50'
```

**Replace with:**
```python
Theme.info_card()      # For bg-blue-50
Theme.error_card()     # For bg-red-50
Theme.warning_card()   # For bg-yellow-50
Theme.success_card()   # For bg-green-50
```

### Step 2: Mute Bright Text Colors

**Find:**
```python
'text-red-600'
'text-red-700'
'text-blue-600'
'text-blue-700'
'text-green-600'
```

**Replace with icons:**
```python
# Instead of colored text:
ui.label('Error').classes('text-red-600')

# Use icon + white text:
with ui.row().classes('items-center gap-2'):
    ui.icon('error', color='red-400')
    ui.label('Error').classes('text-white')
```

### Step 3: Standardize Cards

**Find:**
```python
# Random background choices
'bg-grey-9'
'bg-grey-8'
```

**Replace with:**
```python
Theme.card()              # Standard card
Theme.card(elevated=True)  # Elevated (for inputs/controls)
```

---

## 📊 Before & After

### Before (Inconsistent)

```python
# Too many colors, inconsistent
with ui.card().classes('bg-blue-50 border-l-4 border-blue-500'):
    ui.label('Info').classes('text-blue-700 font-bold')
    ui.label('Description').classes('text-grey-600')

with ui.card().classes('bg-grey-9'):
    ui.input('Name').classes('bg-grey-8')

with ui.card().classes('bg-red-50'):
    ui.label('Error!').classes('text-red-600')
```

### After (Clean)

```python
# Simple, consistent, readable
with ui.card().classes(Theme.info_card()):
    Theme.info_message('Info')
    ui.label('Description').classes(Theme.text(secondary=True))

with ui.card().classes(Theme.card()):
    ui.input('Name').classes(Theme.input_field()).props('dark')

with ui.card().classes(Theme.error_card()):
    Theme.error_message('Error!')
```

---

## 🎯 Examples by Use Case

### Data Display

```python
with ui.card().classes(Theme.card()):
    ui.label('Project Statistics').classes(Theme.section_header())

    with ui.grid(columns=3).classes('gap-4'):
        for stat in stats:
            with ui.card().classes(Theme.card(elevated=True)):
                ui.label(stat.name).classes(Theme.text(secondary=True))
                ui.label(stat.value).classes('text-2xl font-bold text-white')
```

### Forms

```python
with ui.card().classes(Theme.card()):
    ui.label('Configuration').classes(Theme.section_header())
    ui.label('Update system settings').classes(Theme.section_description())

    ui.separator().classes(Theme.divider())

    ui.input('Project Name').classes(Theme.input_field()).props('dark outlined')
    ui.input('Email').classes(Theme.input_field()).props('dark outlined')

    with ui.row().classes('gap-2 mt-4'):
        ui.button('Save').props(Theme.button_primary())
        ui.button('Cancel').props(Theme.button_secondary())
```

### Alerts

```python
# Info
with ui.card().classes(Theme.info_card()):
    Theme.info_message('Configuration loaded successfully')

# Warning
with ui.card().classes(Theme.warning_card()):
    Theme.warning_message('Some features are disabled')

# Error
with ui.card().classes(Theme.error_card()):
    Theme.error_message('Failed to connect to database')
```

---

## 📝 Checklist for New Pages

- [ ] Import `from app.ui.theme import Theme`
- [ ] Use `Theme.card()` for all cards
- [ ] Use `Theme.text()` for all text colors
- [ ] Use `Theme.section_header()` for page titles
- [ ] Use `Theme.info_card()` / `warning_card()` / `error_card()` for messages
- [ ] Use `Theme.input_field()` for all inputs
- [ ] Use `Theme.button_primary()` / `button_secondary()` for buttons
- [ ] Avoid `bg-blue-50`, `bg-red-50`, etc.
- [ ] Avoid `text-red-600`, `text-blue-600`, etc.
- [ ] Use icons for semantic meaning (not colored text)

---

## 🔗 Reference

**Theme Module**: `app/ui/theme.py`
**Applied Pages**:
- ✅ AI Assistant (`app/ui/pages/chat_page.py`)
- ⏳ Data Source (pending)
- ⏳ Warehouse Setup (pending)
- ⏳ Wave Planning (pending)

**Need Help?** Check `app/ui/theme.py` for complete API documentation.
