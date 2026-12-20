"""Basic geometry and unit conversion helpers."""

from __future__ import annotations

import math
from typing import Any, Dict


class GeometryEngine:
    """Calculates areas, perimeters, and common unit conversions."""

    def rectangle_area(self, length: float, width: float) -> float:
        return round(length * width, 6)

    def circle_area(self, radius: float) -> float:
        return round(math.pi * radius * radius, 6)

    def triangle_area(self, base: float, height: float) -> float:
        return round(0.5 * base * height, 6)

    def convert_unit(self, value: float, from_unit: str, to_unit: str) -> Dict[str, Any]:
        fu = from_unit.lower()
        tu = to_unit.lower()
        length_to_m = {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0, "inch": 0.0254, "ft": 0.3048, "mile": 1609.344}
        mass_to_kg = {"g": 0.001, "kg": 1.0, "lb": 0.45359237}

        if fu in length_to_m and tu in length_to_m:
            meters = value * length_to_m[fu]
            return {"ok": True, "result": round(meters / length_to_m[tu], 6), "unit": tu}
        if fu in mass_to_kg and tu in mass_to_kg:
            kg = value * mass_to_kg[fu]
            return {"ok": True, "result": round(kg / mass_to_kg[tu], 6), "unit": tu}
        if fu == "c" and tu == "f":
            return {"ok": True, "result": round((value * 9 / 5) + 32, 4), "unit": "f"}
        if fu == "f" and tu == "c":
            return {"ok": True, "result": round((value - 32) * 5 / 9, 4), "unit": "c"}
        return {"ok": False, "error": f"Unsupported conversion: {from_unit} -> {to_unit}"}
