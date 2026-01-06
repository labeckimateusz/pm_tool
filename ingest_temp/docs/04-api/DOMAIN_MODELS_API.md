# Domain Models API Reference

## Overview
This document provides an API reference for the core domain models (value objects) used in the Picker Optimization project. These objects are immutable and contain built-in validation to ensure data integrity and encapsulate business logic.

## Location Class

The `Location` class is an immutable value object representing a physical warehouse location. It ensures that all location data is valid upon creation.

### Constructor

Creates a new `Location` object.

**Signature:**
```python
Location(row: int, place: int, level: str, center_cm: float)
```

**Parameters:**
- `row` (int): The row number in the warehouse (must be between 1 and 24).
- `place` (int): The place number within the row (must be between 1 and 85).
- `level` (str): The storage level. Must be one of `{'A', 'A0', 'A1', 'A4', 'B', 'C', 'D', 'E'}`.
- `center_cm` (float): The physical center position of the location in centimeters from the start of the aisle (must be non-negative).

**Example:**
```python
# Create a valid Location object
loc = Location(row=3, place=42, level='A', center_cm=1250.5)

print(loc.row)
# Output: 3
```

### Class Methods

#### `parse(cls, location_str: str, center_cm: float = 0.0) -> "Location"`

Parses a warehouse location string to create a `Location` object. This method can handle both full (`WW1-03-A-042`) and compact (`03A042`) formats.

**Parameters:**
- `location_str` (str): The location string to parse.
- `center_cm` (float, optional): The physical center position. Defaults to `0.0`.

**Returns:**
A new `Location` object.

**Raises:**
- `ValueError`: If the location string format is invalid.

**Examples:**
```python
# Parse from full format
loc1 = Location.parse("WW1-03-A-042", center_cm=1250.5)
print(loc1)
# Output: WW1-03-A-042

# Parse from compact format
loc2 = Location.parse("03A042", center_cm=1250.5)
print(loc2)
# Output: WW1-03-A-042

# Parse a stacked location
loc3 = Location.parse("WW1-03-A0-042", center_cm=500.0)
print(loc3.level)
# Output: 'A0'
```

### Properties

#### `sp_nr` -> `str`
Returns the location in the standard `SP_NR` string format (e.g., "WW1-03-A-042"). This is an alias for `str(location_object)`.

**Example:**
```python
loc = Location(row=3, place=42, level='A', center_cm=1250.5)
print(loc.sp_nr)
# Output: "WW1-03-A-042"
```

#### `is_ground_level` -> `bool`
Returns `True` if the location is at ground level (level 'A').

#### `is_stacked` -> `bool`
Returns `True` if the location is a stacked level ('A0', 'A1', 'A4').

#### `is_side_position` -> `bool`
Returns `True` if the location is a side position ('B', 'C', 'D', 'E').

**Example:**
```python
ground = Location(row=3, place=42, level='A', center_cm=1250.5)
print(ground.is_ground_level) # True
print(ground.is_stacked)     # False

stacked = Location(row=3, place=42, level='A0', center_cm=1250.5)
print(stacked.is_ground_level) # False
print(stacked.is_stacked)     # True
```

### Validation Rules

The `Location` object enforces the following rules at creation time, raising a `ValueError` if any rule is violated:
- `row` must be between 1 and 24.
- `place` must be between 1 and 85.
- `level` must be a valid, known level code.
- `center_cm` must not be negative.
- The object is immutable; its attributes cannot be changed after creation.

**Example of Invalid Data:**
```python
# This will raise a ValueError
try:
    invalid_loc = Location(row=99, place=1, level='A', center_cm=100.0)
except ValueError as e:
    print(e)
    # Output: Row must be 1-24, got 99
```

---

## Module Class

The `Module` class is an immutable value object representing a storage module configuration. It validates module dimensions and capabilities based on business rules.

### Constructor

Creates a new `Module` object.

**Signature:**
```python
Module(name: str, width_cm: int, places_per_module: int, type: str, pairing: bool, stacking: bool)
```

**Parameters:**
- `name` (str): The descriptive name of the module type (e.g., "LIE ZBIORKA KARTONOWE").
- `width_cm` (int): The width of a single place in the module (must be positive).
- `places_per_module` (int): The number of places that fit in one module (must be positive).
- `type` (str): A classification for the module type (e.g., "cardboard", "half_pallet").
- `pairing` (bool): `True` if locations in this module can be paired horizontally.
- `stacking` (bool): `True` if locations in this module can be stacked vertically.

**Example:**
```python
# A module for cardboard boxes that can be paired but not stacked
cardboard_module = Module(
    name="LIE ZBIORKA KARTONOWE",
    width_cm=45,
    places_per_module=5,
    type="cardboard",
    pairing=True,
    stacking=False
)
print(cardboard_module)
# Output: LIE ZBIORKA KARTONOWE: 5x45cm (paired, non-stackable)
```

### Properties

#### `total_width_cm` -> `int`
Calculates the total width occupied by the module (`width_cm * places_per_module`).

#### `is_cardboard` -> `bool`
Returns `True` if the module is for cardboard items ('KARTONOWE').

#### `is_half_pallet` -> `bool`
Returns `True` if the module is for half-pallets ('POLOWKOWE').

#### `is_full_pallet` -> `bool`
Returns `True` if the module is for full pallets.

**Example:**
```python
half_pallet_module = Module(
    name="LIE ZBIORKA POLOWKOWE",
    width_cm=80,
    places_per_module=3,
    type="half_pallet",
    pairing=False,
    stacking=True
)
print(half_pallet_module.is_half_pallet) # True
print(half_pallet_module.total_width_cm) # 240
```

### Validation Rules

The `Module` object enforces the following rules at creation time, raising a `ValueError` if any rule is violated:
- `width_cm` must be positive.
- `places_per_module` must be positive.
- The total width (`width_cm * places_per_module`) cannot exceed the usable module capacity of **260cm**.
- The object is immutable.

**Example of Invalid Data:**
```python
# This configuration is too wide and will raise a ValueError
try:
    invalid_module = Module(
        name="Too Wide",
        width_cm=100,
        places_per_module=3, # 3 * 100cm = 300cm > 260cm
        type="test",
        pairing=False,
        stacking=False
    )
except ValueError as e:
    print(e)
    # Output: Module configuration invalid: 3 × 100cm = 300cm exceeds module capacity 260cm
```

### Real Warehouse Configurations

Here are some examples of valid, real-world module configurations used in the warehouse:

```python
# Cardboard boxes: 5 places * 45cm each = 225cm total width
kartonowe = Module(
    name="LIE ZBIORKA KARTONOWE",
    width_cm=45,
    places_per_module=5,
    type="cardboard",
    pairing=True,
    stacking=False
)

# Half-pallets: 3 places * 80cm each = 240cm total width
polowkowe = Module(
    name="LIE ZBIORKA POLOWKOWE",
    width_cm=80,
    places_per_module=3,
    type="half_pallet",
    pairing=False,
    stacking=True
)

# Full pallets: 3 places * 80cm each = 240cm total width
palety = Module(
    name="LIE ZBIORKA PALETY",
    width_cm=80,
    places_per_module=3,
    type="full_pallet",
    pairing=False,
    stacking=False
)
```

---

## Integration Examples

Using `Location` and `Module` objects together allows for powerful, validated domain logic.

```python
# Define our modules
cardboard_module = Module("LIE ZBIORKA KARTONOWE", 45, 5, "cardboard", True, False)
half_pallet_module = Module("LIE ZBIORKA POLOWKOWE", 80, 3, "half_pallet", False, True)

# Create a location
loc = Location.parse("WW1-10-A-005", center_cm=225.0)

# Check business rules based on location and module type
if loc.is_ground_level and cardboard_module.pairing:
    print(f"Location {loc} is on the ground and can be paired.")
    # -> Location WW1-10-A-005 is on the ground and can be paired.

if loc.is_stacked and half_pallet_module.stacking:
    print(f"Location {loc} is stacked and can be stacked.")
    # (This would not print, as loc.is_stacked is False)
```
