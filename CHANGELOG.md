# Changelog

All notable changes to this fork are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/) on top of the upstream version line.

## [Unreleased]

## [6.4.0] - 2026-12-20

First stable release of the v3 rewrite (async `pyatrea` 0.11, coordinator,
per-function entities). Replaces the 6.2.0-rc / 6.3.0-rc / 6.4.0-rc builds.

### Added
- Transport choice: local HTTP API or Modbus TCP, switchable via reconfigure.
- Entities: fan (speed), operating-mode / program / season / zone selects,
  target supply temperature number, night-precooling switch, firmware update,
  temperature / efficiency / fan drive / fan hours sensors, active warnings and
  alerts text sensors, filter / warning / alert / heating / cooling / defrost
  binary sensors.
- `atrea.apply` service: program, mode, power and target temperature in one
  atomic commit.
- "Confirm filter change" button (coil `C10007`, as the unit's web UI does).
- Ported from upstream JurajNyiri/HomeAssistant-Atrea (up to 57c5ef0): "Reset
  alerts" button (`C10005`), IN1/IN2 voltage and SA1 output sensors, D1–D4 input
  and heat-pump defrost binary sensors, constant-flow airflow sensors, local
  brand assets. Optional entities are created only when the unit reports them.
- Config entry diagnostics, reconfigure and reauth flows, repair issue for a
  prolonged unreachable unit, strict typing, quality scale Platinum.

### Changed
- The climate entity is deprecated in favour of the per-function entities and
  hidden by default.
- On Home Assistant 2026.11+ the climate entity uses the `native_*`
  temperature members (the old names are removed in 2027.11).

### Fixed
- Efficiency needs a ≥ 3 K indoor/outdoor gradient and is clamped to 0–100 %
  (no more ±1000 % spikes).
- Zone select writes the command register H10711, not its read twin.
- Coordinator keeps last-good registers on a partial poll; the static cache is
  invalidated after a firmware install; the transport is closed on unload.

[Unreleased]: https://github.com/hoky24/HomeAssistant-Atrea/compare/6.4.0...HEAD
[6.4.0]: https://github.com/hoky24/HomeAssistant-Atrea/compare/6.1.9.2...6.4.0
