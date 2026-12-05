# `itg_subs` JSON API Reference

Integration guide for controlling the custom WLED `v16.0.1` + `itg_subs` subwoofer LED firmware from **ITGMania (Simply Love)**, a score server, or any LAN automation script.

---

## 1. Transport Endpoints

| Transport | Endpoint | Notes |
| --- | --- | --- |
| **HTTP State Write** | `POST http://<wled-ip>/json/state` (`Content-Type: application/json`) | Standard WLED JSON endpoint accepting a top-level `"itg_subs"` object. |
| **HTTP State Read** | `GET http://<wled-ip>/json/state` | Inspects active `itg_subs` state (`bri`, `io`, `bass`, `cal`, `left`, `right`, `rem_ms`). |
| **Low-Latency UDP Control** | `UDP <wled-ip>:21327` (`ITG_SUBS_CTRL_UDP_PORT`) | Accepts the identical `{"itg_subs": ...}` JSON payload plus optional `"seq"` / `"gen"` (`uint32`), deduplicates retries/stale packets, applies state directly in RAM, and replies with a ~20-byte UDP ACK `{"ok":1,"seq":<seq>}`. |
| **Verify Installed Presets** | `GET http://<wled-ip>/presets.json` | Lists all installed presets on the controller. |

### Segment & Hardware Mapping

- `"left"` → WLED Segment `0` (**P1 / Left Sub**, `GPIO 16`, 12 ICs, mounted CCW)
- `"right"` → WLED Segment `1` (**P2 / Right Sub**, `GPIO 2`, 12 ICs, mounted CW)
- **Hardware Bass Gate (`IO33`):** BrokeIO / JAMMA 12V neon output → `PC817` optocoupler → ESP32 `IO33`. When `io_toggle: true` (and no `game_event` is active), `itg_subs` instantaneously (`<5 ms`) blacks out/restores pixels in sync with the game's bass neon signal with zero relay clicking.

---

## 2. Included WLED Presets (`wled_config/presets.json`)

`itg_subs` resolves preset names **case-insensitively** from `/presets.json` (prefer names over numeric IDs).

| ID | Name | Typical `io_toggle` | Default Timing (`sec` / `tt_in` / `tt_out`) | Notes |
| :---: | --- | :---: | :---: | --- |
| 1 | `stock_itg` | `true` | — | Boot default (MK6 + R21 compatible) & standard gameplay. Pass `col` for theme-colored gameplay; omit `col` for classic ITG blue. |
| 2 | `music_select` | `false` | — | Song select / menus. Uses custom palette `~ Custom 0 ~` (`/palette0.json`) when `col` is omitted; switches to symmetric color gradient in RAM when `col` is passed. |
| 3 | `eval` | `false` | — | Evaluation screen. Uses custom palette `~ Custom 1 ~` (`/palette1.json`) by default. |
| 4 | `song_start` | *(event)* | caller `sec` | Timed `game_event` orbit (`Two Dots`) when launching a song; supports `bpm` (default `1` beat/orbit) + `next_preset` / `next_io_toggle` / `next_col` / `next_bpm`. |
| 5 | `FC` | *(event)* | caller `sec` | Full Combo celebration (green `Tri Wipe`, per-side `game_event`). |
| 6 | `FEC` | *(event)* | caller `sec` | Full Excellent Combo celebration (calibrated WS2814 gold checkerboard `Chase 2`, per-side `game_event`). |
| 7 | `FFC` | *(event)* | caller `sec` | Full Fantastic Combo celebration (fast cyan-white checkerboard `Chase 2`, per-side `game_event`). |
| 8 | `thumbs_up` | *(event)* | caller `sec` | Green bottom→top 1s one-shot fill (`ITG Ring Fill`, `fx: 142`). |
| 9 | `thumbs_down` | *(event)* | caller `sec` | Red top→bottom 1s one-shot fill (`ITG Ring Fill`, `fx: 142`). |
| 10 | `boss_song` | `true` | — | Red↔purple alternating checkerboard (`ITG Boss Checker`, `fx: 169`). Pass `bpm` (and optional `beats`, default `4`) to lock swaps to song tempo; omit `col` to keep its saved Red↔Purple morph. |
| 11 | `brightness_preview` | `false` | — | Smooth rainbow `Colorloop` (`fx: 8`, always ignores `IO33`). Ideal while adjusting a theme brightness option. |
| 12 | `toasty` | *(event)* | `2s` / `150ms` / `450ms` | Warm amber-gold radial burst (`ITG Toasty Burst`, `fx: 170`). |
| 13 | `personal_best` | *(event)* | `6s` / `200ms` / `1000ms` | Emerald/cyan/ice-white `Glitter` (`fx: 87`). |
| 14 | `machine_record` | *(event)* | `8s` / `200ms` / `1000ms` | Golden prestige crown animation (`ITG Crown Prestige`, `fx: 171`). |

---

## 3. Complete `itg_subs` JSON Field Reference

### Core Rules & Guarantees

- **100% RAM-only:** Every API call below writes **zero** bytes to ESP32 flash (safe to call on every screen change, option scroll, brightness change, or song event).
- **Independent sides:** Put fields directly inside `"itg_subs"` to target **both** subs, OR nest under `"left"` (P1) and/or `"right"` (P2) to target one side without disturbing the other.
- **Idempotent:** Re-sending the same `preset` + `col` is a complete no-op (no animation restart, no flash read).
- **Never send raw WLED `"seg"` or `"ps"` keys** from your game/server integration — always use `"itg_subs"` (plus optional `"bri"`) so strip bounds, CCW/CW orientation, `io_toggle`, and `game_event` recovery remain intact.

### Field Reference

| Field | Scope | Type | Behavior |
| --- | --- | --- | --- |
| `preset` | both / side | `string \| int` | Sets active base preset (case-insensitive name or numeric ID). Cancels any active `game_event` on that side. **Omitting `col` clears any prior color override**, restoring the preset's saved default colors/palette. |
| `io_toggle` | both / side | `bool` | `true` = hardware `IO33` gates the strip on/off to bass; `false` = stays continuously lit. Toggling `io_toggle` alone preserves `baseColor`. |
| `col` | both / side | color, array of 1–3 colors, or `null` | Optional RAM color override (see **Color Formats & WS2814 Calibration** below). Sending `col` **without** `preset` or `io_toggle` updates `baseColor` and live-crossfades without restarting the animation or interrupting an active `game_event`. Sending `null` or `[]` clears the override. |
| `bpm` | both / side | `number \| null` | Optional RAM tempo override (`30..300`, clamped; `0` or `null` clears back to preset's saved speed). Silently ignored on static/unsupported effects (`stock_itg`, `thumbs_up`, `thumbs_down`). Omitting `bpm` on a preset switch restores the preset's saved speed. Sending `bpm`/`beats` without `preset`/`io_toggle` updates speed in place without resetting animation. |
| `beats` | both / side | `number \| null` | Optional beats per animation cycle (`0.25..32`, clamped; `0` or `null` = effect default: `1` beat/orbit for `song_start` / `Two Dots`, `4` beats/swap for `boss_song` / `ITG Boss Checker`). |
| `game_event` | both / side | `string \| int` | Starts a timed overlay preset. Ignores `IO33` while running. Uses the event's own saved colors/speed unless `col`/`bpm` are explicitly included. Re-triggering while active restarts cleanly in RAM with zero flash reads. |
| `sec` | both / side | `number > 0` | Duration of `game_event` in seconds (required except for `toasty`, `personal_best`, and `machine_record`, which have firmware fallback defaults). |
| `next_preset` | both / side | `string \| int` | Optional. On `game_event` expiry, transitions to this new `basePreset` instead of returning to the prior one. |
| `next_io_toggle` | both / side | `bool` | Optional. On `game_event` expiry, updates `baseIoToggle`. |
| `next_col` | both / side | color, array of 1–3 colors, or `null` | Optional (paired with `next_preset`). Sets `baseColor` when transitioning to `next_preset`. If `next_preset` is set without `next_col`, `baseColor` is cleared. If `next_preset` is omitted, the side's **prior `basePreset` and prior `baseColor`** are both automatically restored on expiry. |
| `next_bpm` / `next_beats` | both / side | `number \| null` | Optional (paired with `next_preset`). Sets `baseBpm` / `beats` when transitioning to `next_preset` (strictly separate from the `game_event`'s `bpm`/`beats`). |
| `tt` | both / side | `int` (ms) | Transition duration in ms (default `0`). Applies to preset loads, live `col` crossfades, `itg_subs.bri`, and acts as fallback for `tt_in`. |
| `tt_in` / `tt_out` | both / side | `int` (ms) | Optional intro / outro transition durations in ms for `game_event` (default `0`). |
| `bri` | `itg_subs` or top-level | `int` (`0..255`) | Sets master brightness in RAM without restarting animations. Persists across all preset/event changes. `0` turns lights & `GPIO 12` relay OFF; `1..255` turns them back ON automatically. Resets to WLED's saved Default Brightness on reboot. |
| `cal` | `itg_subs` | `[r, g, b]` (`0..255`) | Live RAM-only RGB gain calibration for incoming API `col`/`next_col` overrides (default `[255, 145, 200]` on ESP32 WS2814 strips). Saved presets without `col` are unaffected. Persist via **Config → Usermods → ITGSubs**. |
| `col_norm` | `itg_subs` | `bool` | Live RAM-only toggle (default `true`): peak-normalizes primary RGB API `col` overrides (slot 0, `W == 0`) to `max = 255` before calibration so dim sRGB theme colors like `#8200A1` match full strip brightness. |
| `col_gamma` | `itg_subs` | `number \| null` | Live RAM-only target effective color gamma for API `col` overrides (default `2.0`, clamped `0.5..3.0`; `0` or `null` disables). Compensates for WLED's global `gamma = 2.8` so mid-range channels (Indigo, Magenta, Orange) aren't crushed. |
| `seq` / `gen` | top-level (UDP `21327`) | `uint32` | Optional monotonic sequence / generation counters for UDP retry deduplication and stale-packet rejection; echoed in UDP ACK `{"ok":1,"seq":<seq>}`. |

### Color Formats (`col` and `next_col`)

- **Single RGB / RGBW array:** `[255, 59, 139]` or `[255, 59, 139, 0]` *(when `W` is omitted, `W = 0` so the WS2814 white channel doesn't wash out saturated colors)*
- **Single hex string:** `"#FF3B8B"`, `"FF3B8B"`, or 8-char `"#RRGGBBWW"`
- **Array of 1–3 colors (Primary, Secondary, Tertiary):** `["#FF3B8B", "#8C1EDC", "#28003C"]` or `[[255, 59, 139], [140, 30, 220], [40, 0, 60]]`
- **Clear override:** `null` or `[]`

### How `col` Interacts with WLED Palettes & WS2814 Calibration

- **No `col` passed:** Preset plays 100% verbatim with its saved colors and palette (`~ Custom 0 ~`, stock blue, `FEC`, `boss_song`, etc. — never altered by `cal`/`col_norm`/`col_gamma`).
- **WS2814 API color calibration (applied to incoming `col`/`next_col` only):**
  1. **Peak normalization (`col_norm`, default `true`):** Normalizes slot 0 (`W == 0`) to `max = 255` so dim sRGB theme colors retain full brightness and PWM resolution; explicit dark slots 1–2 in multi-color arrays are preserved.
  2. **Same-hue dark shadow:** For 1-color palette presets (`music_select`, `eval`), a ~10% dark shadow is computed at the exact same HSV hue in sRGB space before hardware calibration.
  3. **Target gamma + RGB balance (`col_gamma = 2.0`, `cal = [255, 145, 200]`):** Compensates for WS2814 green/blue channel efficiency and WLED's global `gamma = 2.8` while leaving `W` untouched. `GET /json/state` continues to report the canonical uncalibrated input color in `left.col` / `right.col`.
- **Palette-driven presets (`pal >= 2`, e.g., `music_select` & `eval`):**
  - **1 color passed:** Switches `pal` in RAM to `4` (`* Color Gradient`) with `[primary, darkShadow, primary]` so circular waves and breathing fades wrap seamlessly.
  - **2 colors passed:** Switches `pal` in RAM to `4` with `[col[0], col[1], col[0]]`.
  - **3 colors passed:** Switches `pal` in RAM to `4` with your exact 3 colors.
- **Direct-color presets (`pal == 0`, e.g., `stock_itg`):** Replaces only the supplied `col[0..N-1]` slots, preserving untouched slots and `pal = 0`.
- **Live color crossfade:** Sending `col` while staying on the same `preset` updates colors in place without resetting animation phase or touching flash.

---

## 4. Payload Examples

### Screen Select / Menus (Themed to Simply Love)

Single theme color (auto-shaded seamless gradient):
```json
{
  "itg_subs": {
    "preset": "music_select",
    "io_toggle": false,
    "col": "#FF3B8B"
  }
}
```

Default `music_select` (uses saved `~ Custom 0 ~` palette):
```json
{
  "itg_subs": {
    "preset": "music_select",
    "io_toggle": false
  }
}
```

### Live Theme Color Crossfade (Options Menu)

```json
{
  "itg_subs": {
    "col": "#00D4FF",
    "tt": 250
  }
}
```

### Master Brightness Setting Toggle

Suggested theme levels: `Off = 0`, `Dim = 64`, `Medium = 128`, `Bright = 192`, `Max = 255`.
```json
{
  "itg_subs": {
    "bri": 128,
    "tt": 200
  }
}
```

### Starting a Non-Boss Song (BPM-Synced `song_start` → Themed Bass Gameplay)

```json
{
  "itg_subs": {
    "game_event": "song_start",
    "sec": 4,
    "bpm": 160,
    "next_preset": "stock_itg",
    "next_io_toggle": true,
    "next_col": "#28E678"
  }
}
```

### Starting a Boss Song (BPM-Synced `song_start` → BPM-Synced `boss_song`)

```json
{
  "itg_subs": {
    "game_event": "song_start",
    "sec": 4,
    "bpm": 180,
    "next_preset": "boss_song",
    "next_io_toggle": true,
    "next_bpm": 180
  }
}
```

### Per-Player Timed Events (`left` = P1, `right` = P2)

P1 celebrates `FEC` for 6s while P2 keeps playing untouched:
```json
{
  "itg_subs": {
    "left": {
      "game_event": "FEC",
      "sec": 6
    }
  }
}
```

Simultaneous P1 `FC` + P2 `FFC` in one request:
```json
{
  "itg_subs": {
    "left":  { "game_event": "FC",  "sec": 6 },
    "right": { "game_event": "FFC", "sec": 6 }
  }
}
```

Low-latency UDP `21327` packet with sequence number (returns `{"ok":1,"seq":42}`):
```json
{
  "seq": 42,
  "itg_subs": {
    "left": { "game_event": "toasty" }
  }
}
```

### Reading Current State (`GET http://<wled-ip>/json/state`)

```json
{
  "itg_subs": {
    "bri": 128,
    "io": false,
    "sim": false,
    "bass": false,
    "sim_bpm": 0,
    "pin": 33,
    "cal": [255, 145, 200],
    "col_norm": true,
    "col_gamma": 2.0,
    "left": {
      "preset": "stock_itg",
      "io_toggle": true,
      "col": [[40, 230, 120]],
      "bpm": null,
      "beats": null,
      "game_event": null,
      "rem_ms": 0
    },
    "right": {
      "preset": "stock_itg",
      "io_toggle": true,
      "col": [[40, 230, 120]],
      "bpm": null,
      "beats": null,
      "game_event": null,
      "rem_ms": 0
    }
  }
}
```

---

## 5. Integration Tips (ITGMania / Simply Love / Score Servers)

1. **Never block ITGMania's render thread:** Keep all HTTP/UDP calls asynchronous with short timeouts (`1–2s` for HTTP; rapid retry with `seq` for UDP `21327`) and fail silently if the ESP32 is offline.
2. **Simply Love Theme Color Extraction:** Pass `GetHexColor(ThemePrefs.Get("SimplyLoveColor"))` directly into `"col"` (accepts `"#RRGGBB"` natively), or pass adjacent `SL.Colors` wheel entries as a 2–3 color array for multi-color menu gradients.
3. **Debounce Options Scrolling:** When updating `"col"` or `"bri"` live while scrolling in Options, debounce rapid presses by ~100–150 ms so the ESP32 isn't flooded.
4. **Standalone Fallback:** If no game or score server talks to the ESP32 (e.g., when running stock MK6 + R21), it stays in `stock_itg` + `io_toggle: true` automatically.
