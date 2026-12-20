from __future__ import annotations

from pyatrea import AtreaMode, AtreaStatus
from pyatrea.parser import translate

_TEMP_SENTINEL = 126.0  # raw 1260 (/10) = sensor not wired


def mode_display_name(mode: AtreaMode) -> str:
    """Render an ``AtreaMode`` as a human-readable display label.

    VENTILATION -> "Ventilation", AUTOMATIC -> "Automatic",
    CIRCULATION_AND_VENTILATION -> "Circulation And Ventilation".

    The translation ``state`` keys depend on this exact output, so it must
    stay stable for every ``AtreaMode`` member.
    """
    return mode.name.replace("_", " ").title()


def temp(status: AtreaStatus | None, key: str) -> float | None:
    if status is None:
        return None
    value = status.value(key)
    if value is None or float(value) >= _TEMP_SENTINEL:
        return None
    return float(value)


def efficiency(status: AtreaStatus | None) -> float | None:
    if status is None:
        return None
    supply = temp(status, "I10212")
    outside = temp(status, "I10211")
    extract = temp(status, "I10213")
    if supply is None or outside is None or extract is None:
        return None
    denom = extract - outside
    # Recovery efficiency is only meaningful with a real outdoor/indoor gradient.
    # Near outside≈indoor the ratio explodes (±1000 %), so require a minimum 3 K
    # spread and clamp to the physical 0..100 % range; anything outside is a
    # transient artefact and is reported as unknown rather than a wild value.
    if abs(denom) < 3:
        return None
    value = (supply - outside) / denom * 100
    if not 0 <= value <= 100:
        return None
    return round(value, 1)


def fan_hours(status: AtreaStatus | None, low: str, high: str) -> int | None:
    if status is None or low not in status.registers:
        return None
    lo = int(status.registers[low])
    hi = int(status.registers.get(high, "0"))
    return lo + hi * 65536


def fan_drive(status: AtreaStatus | None, key: str) -> int | None:
    if status is None or key not in status.registers:
        return None
    return int(status.registers[key]) // 100


def scaled(status: AtreaStatus | None, key: str, factor: float = 1.0) -> float | None:
    """Raw register value times ``factor``; None when the register is absent."""
    if status is None or key not in status.registers:
        return None
    try:
        return int(status.registers[key]) * factor
    except ValueError:
        return None


def has(status: AtreaStatus | None, key: str) -> bool:
    return status is not None and key in status.registers


def constant_flow(status: AtreaStatus | None) -> bool:
    """True when the unit runs constant-flow fan control (H10510 == 1)."""
    return status is not None and status.registers.get("H10510") == "1"


def active_flags(
    status: AtreaStatus | None,
    register_ids: list[str],
    translations: dict[str, dict[str, object]],
) -> list[str]:
    if status is None:
        return []
    out: list[str] = []
    for rid in register_ids:
        if status.registers.get(rid) == "1":
            out.append(translate(translations, rid))
    return out
