# Project architecture
- Keep the touchscreen prototype entirely in React memory; no persistence, authentication services, network AI or hardware calls, because this is a design-only rehearsal.
- Keep prototype rules and the hand-rebuild token inventory in src/lib/meddispense.ts and test numeric/state boundaries with Bun tests, so the demonstration is repeatable.
- Use fixed device layouts with shared semantic CSS tokens and the existing Button component; keep demo navigation and design documentation outside the device.
- Compute simulated overdue alerts from scheduled dose times and per-patient dose states using the external demo clock; exclude taken and unscheduled doses so alert previews remain deterministic without timers or services.
