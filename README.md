# ITG Dedicab Subwoofer LED Upgrade (`itg_subs`)

Non-destructive, 3D-printed addressable RGBW LED replacement for the stock high-voltage subwoofer neon tubes on an **In The Groove (ITG2) dedicated arcade cabinet**.

> [!CAUTION]
> **DISCLAIMER — PROCEED STRICTLY AT YOUR OWN RISK**
>
> Modifying an arcade cabinet involves **mains AC power (120V–240V)**, **lethal high-voltage components**, and custom electronics. All files, wiring diagrams, 3D models, firmware binaries, and instructions in this repository are provided **"AS IS" with no warranty of any kind**.
>
> **You proceed entirely at your own risk and are solely responsible for any personal injury, electric shock, fire, property damage, or irreversible damage to yourself, your arcade cabinet, PC, I/O hardware, or electronics.** If you are not comfortable working safely around mains AC and high-voltage arcade hardware, do **not** attempt this modification.
>
> **CABINET VARIATION NOTICE:**
> - While this design, wiring, and install process worked on my specific ITG dedicab, **your cabinet may differ**—especially on second-hand machines where previous owners may have installed aftermarket parts (e.g., replacement CRT/LCD monitors, different power supplies, modified wiring harnesses, or non-stock lighting/speakers). Always inspect and verify your own cabinet's physical clearances, wiring, and voltages before installing anything.
>
> **CRITICAL HIGH-VOLTAGE & MAINS AC HAZARDS:**
> - **Unplug the cabinet from wall power** before opening any rear or interior access panels.
> - **Internal CRT Hazard (if still installed):** Any internal CRT monitor (anode cap, HV lead, flyback transformer, yoke, and neck board) can retain a **lethal electrical charge even after the cabinet is unplugged**. Stay completely clear of the CRT assembly, and never service a CRT chassis without proper discharge procedures.
> - **Stock High-Voltage Neon Transformer Hazard:** Stock ITG cabinets house a **high-voltage electronic neon transformer** (e.g., `NEONLITE` or equivalent) feeding high-voltage leads to the subwoofer neon lights. Never touch the transformer outputs or HV leads while powered. When retiring the neon tubes, **reversibly disconnect and safely cap the AC mains input** to the neon transformer so it is never powered unloaded.
> - **110–120V AC (US) Assumption — NOT 220–240V:** The AC power wiring notes and optional US power strip listed in this guide assume a **US 110–120V AC** cabinet mains circuit — **not** 220–240V (such as many Pump It Up / non-US cabinets or step-up transformer circuits). Always verify your cabinet's AC voltage with a multimeter before connecting any power strip or power supply, and use properly voltage-rated hardware for your region and cabinet.

---

## Overview & Key Features

- **100% Reversible & MK6 + R21 Compatible:** Reuses the stock subwoofer neon screw holes (zero drilling) and boots straight into `stock_itg` with the hardware bass gate enabled (`IO33` via an optically isolated `PC817`), so even an original MK6 + R21 setup blinks the subs in sync with the game's bass channel out of the box.
- **Zero-Support 3D-Printed Hardware:**
  - Compact **290 mm OD** 6-piece sliding-dovetail LED ring (`3×` tabbed + `3×` plain arcs; all 6 arcs fit on a single Bambu Lab A1 Mini 180×180 mm plate).
  - **2D-adjustable standoffs (v3)** with a universal slotted clamping bar so you can dial each ring dead-center over the woofer despite cabinet-to-cabinet screw-hole tolerances.
- **Custom ESP32 WLED `v16.0.1` + `itg_subs` Firmware:**
  - Independent `left` (P1) / `right` (P2) segment control over HTTP (`POST /json/state`) and low-latency **UDP port `21327`**.
  - Instant `<5 ms` pixel blackout/restore gated by the cabinet's 12V neon signal (zero relay clicking, zero flash wear).
  - Live RAM-only theme colors (`col`), song-tempo BPM sync (`bpm`/`beats`), master brightness (`bri`), WS2814 color calibration (`cal`/`col_norm`/`col_gamma`), and timed `game_event` overlays (`song_start`, `FC`, `FEC`, `FFC`, `thumbs_up`, `thumbs_down`, `toasty`, `personal_best`, `machine_record`) with automatic restoration.
  - Firmware source lives in [`navaroli/WLED` (`itg-subs-16.0.1`)](https://github.com/navaroli/WLED/tree/itg-subs-16.0.1).

---

## Photos / Showcase

<!-- Add photos into docs/images/ and uncomment the lines below -->
> [!NOTE]
> *Photos coming soon — drop install shots into `docs/images/` (e.g. `finished_subs.jpg`, `ring_and_standoffs.jpg`, `wiring_layout.jpg`) and uncomment the image embeds in this section.*

<!--
![Finished Subwoofer LEDs](docs/images/finished_subs.jpg)
![3D-Printed Ring and 2D Standoffs](docs/images/ring_and_standoffs.jpg)
![Controller and PC817 Wiring Layout](docs/images/wiring_layout.jpg)
-->

---

## Bill of Materials (BOM)

| Qty | Part | Spec / Notes |
| --- | --- | --- |
| 1 | **GLEDOPTO `GL-C-016WL-D`** | ESP32 WLED controller (24V DC input, dual outputs on `GPIO 16` / `GPIO 2`, onboard relay on `GPIO 12`, onboard I2S mic, exposed `IO33` / `3.3V` / `GND`). Ships with WLED preinstalled for easy OTA flashing. |
| 2 | **24V `WS2814` COB RGBW LED Strips** | 10 mm strip width, `WRGB` physical channel order, **12 addressable IC segments per ring** (12 × 71 mm ≈ 852 mm around the ~911 mm ring circumference, leaving a clean ~59 mm wire-exit gap at 12 o'clock). |
| 1 | **`PC817` 1-Channel Optocoupler Isolation Module** | 3.6–30V input rated; optically isolates the cabinet's 12V neon signal from the ESP32's 3.3V `IO33` logic pin. |
| 1 | **24V DC Power Supply (≥ 2.5A)** | Rated for your cabinet's mains voltage (110–120V or universal 100–240V input) to power the `GL-C-016WL-D` and both 24V WS2814 strips. |
| 1 *(optional)* | **IEC C14 → 3-Outlet US Power Strip** *(110–120V US cabs only)* | Clean, reversible alternative to wiring into the cabinet's 120V barrier strip: e.g. **`Conntek Power Strip 125V 7-1/2-Inch Housing IEC C14 to U.S 3 Prong Power Strip 3 Outlets with AC Adapter Space, Black`**. **Strictly for 110–120V US wall/cabinet circuits — do NOT use on 220–240V cabinets (such as most PIU cabs).** |
| 6 | **M4×16 Screws** *(or stock neon screws)* | Secures the 2D-adjustable standoffs + clamping bars into the stock woofer-box screw holes (3 per speaker). |
| 6+ | **Small Zip Ties (2.5–3.6 mm wide)** | Threads through each standoff's horizontal zip-tie tunnel to lock the ring tabs firmly without crowding the LED strip. |

> [!WARNING]
> **Power Source Note:** Plug the 24V power adapter into your cabinet's switched AC mains bus (or a properly voltage-rated inline IEC C14 power strip on a 110–120V US cabinet). Do **not** power a grounded or higher-load 24V power brick from an ungrounded marquee E26 light-socket plug adapter.

---

## 3D-Printed Parts & Print Settings

All latest files are in [`3d_prints/`](3d_prints/). Everything prints **with zero supports**.

### Files & Quantities (Full 2-Speaker Cabinet)

| File | Role | Qty / Speaker | Total (2 Subs) |
| --- | --- | :---: | :---: |
| [`3d_prints/stl/itg2_bass_led_ring_290mm_arc_tab.stl`](3d_prints/stl/itg2_bass_led_ring_290mm_arc_tab.stl) | 60° ring arc with outward mounting tab (2, 6, 10 o'clock) | 3 | **6** |
| [`3d_prints/stl/itg2_bass_led_ring_290mm_arc_plain.stl`](3d_prints/stl/itg2_bass_led_ring_290mm_arc_plain.stl) | 60° plain ring arc (alternates between tabbed arcs) | 3 | **6** |
| [`3d_prints/stl/itg2_bass_led_standoff_2d_center.stl`](3d_prints/stl/itg2_bass_led_standoff_2d_center.stl) | Centered 2D-adjustable standoff (2 & 6 o'clock) | 2 | **4** |
| [`3d_prints/stl/itg2_bass_led_standoff_2d_offset_cw.stl`](3d_prints/stl/itg2_bass_led_standoff_2d_offset_cw.stl) | Offset CW 2D-adjustable standoff (10 o'clock) | 1 | **2** |
| [`3d_prints/stl/itg2_bass_led_standoff_2d_clamp_bar.stl`](3d_prints/stl/itg2_bass_led_standoff_2d_clamp_bar.stl) | Universal slotted clamping bar / washer (fits all 3 legs) | 3 | **6** *(+2 spares)* |

### Pre-Plated Bambu Studio Files (A1 Mini 180×180 mm)

- [`3d_prints/3mf/itg2_bass_led_ring_290mm_a1_mini.3mf`](3d_prints/3mf/itg2_bass_led_ring_290mm_a1_mini.3mf) — **1 complete speaker ring** (3× tabbed + 3× plain arcs). Print **2 plates** for both subwoofers.
- [`3d_prints/3mf/itg2_bass_led_standoffs_2d_v3_a1_mini.3mf`](3d_prints/3mf/itg2_bass_led_standoffs_2d_v3_a1_mini.3mf) — **Complete 2-speaker standoff kit** (4× centered, 2× offset CW, 8× universal clamping bars). Print **1 plate**.

### Recommended Slicer Settings

- **Material:** PLA+ or PETG (dark/black or cabinet-matched color; PETG recommended if your garage/cabinet runs warm)
- **Layer height:** `0.20 mm`
- **Walls:** `4` wall loops
- **Infill:** `20%` gyroid (ring arcs), `25%` gyroid (standoffs & clamping bars)
- **Supports:** **Off** (`0` supports needed; the standoff zip-tie tunnel is a clean 3.0 mm bridge)

### Assembly Tips

1. Alternate tabbed and plain arcs (`tab – plain – tab – plain – tab – plain`) and slide the vertical dovetail joints together (`0.20 mm/side` clearance).
2. Wrap the 10 mm 24V WS2814 strip along the outer `11.5 mm` smooth lane in front of the `0.8 mm` alignment lip, leaving the ~59 mm gap at 12 o'clock for wire exit:
   - **Left sub (P1 / Output 1 / `GPIO 16`):** mounted **counter-clockwise (CCW)**
   - **Right sub (P2 / Output 2 / `GPIO 2`):** mounted **clockwise (CW)**
3. Seat the 3 ring tabs onto the twin chamfered locking pegs of the standoffs (2 & 6 o'clock = `center`, 10 o'clock = `offset_cw`) and cinch a zip tie through each standoff's horizontal tunnel around the tab's outer bar.
4. Slide the universal clamping bar over each standoff's open 2D window, start the M4 screw into the stock cabinet hole, center the ring over the woofer, and tighten down.

### Parametric CAD Generators

If your cabinet dimensions differ slightly, edit the top-of-file constants in [`3d_prints/scripts/`](3d_prints/scripts/) and regenerate (standard Python 3, zero third-party dependencies):

```bash
python3 3d_prints/scripts/generate_bass_led_ring_290mm.py
python3 3d_prints/scripts/generate_standoffs_2d_v3.py
# Optional: pass --include-ccw if your cab needs a mirrored CCW offset standoff
```

---

## Wiring Overview

```mermaid
flowchart LR
    PSU["24V DC PSU (>= 2.5A)<br/>Switched 110-120V Bus or<br/>125V C14 Strip (US 120V Only)"] -->|"24V / GND"| CTRL["GLEDOPTO GL-C-016WL-D<br/>(ESP32 WLED + itg_subs)"]
    CTRL -->|"Output 1: GPIO 16<br/>(12 ICs, Left / CCW)"| L["Left Sub Strip<br/>24V WS2814 RGBW"]
    CTRL -->|"Output 2: GPIO 2<br/>(12 ICs, Right / CW)"| R["Right Sub Strip<br/>24V WS2814 RGBW"]
    IO["BrokeIO / JAMMA<br/>12V Neon Signal"] -->|"INPUT +/-"| OPTO["PC817 1CH<br/>Optocoupler Module"]
    OPTO -->|"VCC -> 3.3V<br/>OUT -> IO33<br/>GND -> GND"| CTRL
```

1. **Disconnect stock neon power first:** Unplug cabinet mains, confirm power is off, and reversibly disconnect + cap the AC feed going into the stock high-voltage neon transformer.
2. **Isolate the 12V bass neon signal via `PC817`:**
   - **Input side (12V cab side):** Tap the BrokeIO / JAMMA 12V neon output to `PC817 INPUT +` / `INPUT -`. *(Verify the PC817's onboard indicator LED blinks when the game drives the bass neon output.)*
   - **Output side (3.3V ESP32 side):** Connect `VCC` → `3.3V`, `OUT` → `IO33`, and `GND` → `GND` on the `GL-C-016WL-D`. *(The PC817 pulls `IO33` LOW when the 12V neon signal is ON, matching `activeLow = true` in WLED.)*
3. **LED strips & 24V power:** Connect the Left sub strip to **Output 1 (`GPIO 16`)**, the Right sub strip to **Output 2 (`GPIO 2`)**, and power the `GL-C-016WL-D` from your 24V DC PSU.

---

## Firmware Flashing & WLED Setup

### 1. Flash the Custom Firmware (Manual OTA)

The prebuilt production OTA binary is included in [`firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin`](firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin) (verify against [`firmware/SHA256SUMS`](firmware/SHA256SUMS)):

1. Power on your `GL-C-016WL-D` and join its stock WLED Wi-Fi AP (`WLED-AP`), then configure your LAN Wi-Fi under **Config → WiFi Setup**.
2. Open the controller's web UI (`http://<wled-ip>`) and go to **Config → Security & Updates → Manual OTA Update**.
3. Upload `firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin` and wait for the ESP32 to reboot.

*(Want to compile from source? See [`navaroli/WLED` branch `itg-subs-16.0.1`](https://github.com/navaroli/WLED/tree/itg-subs-16.0.1) and run `pio run -e itg_subs_esp32`.)*

### 2. Configure WLED Hardware Settings

Configure these settings manually in the WLED web UI (no `cfg.json` is shipped so you don't inherit someone else's Wi-Fi or LAN settings):

- **Config → LED Preferences:**
  - **Maximum Current:** `2000 mA` (auto brightness limiter)
  - **LED Output 1 (Left Sub):** Type `SK6812/WS2814 RGBW`, Color Order **`BRG`** + **`Swap: W & G`**, Length `12`, GPIO `16`
  - **LED Output 2 (Right Sub):** Type `SK6812/WS2814 RGBW`, Color Order **`BRG`** + **`Swap: W & G`**, Start `12`, Length `12`, GPIO `2`
  - **Relay GPIO:** `12` (**Invert** checked)
  - **Apply preset on boot:** `1` (`stock_itg`), Default brightness `128` (adjust to taste)
- **Config → Usermods → ITGSubs:**
  - **Enabled:** checked
  - **Pin:** `33`
  - **Active Low:** checked (`true` for PC817 pull-down)
  - **Debounce (ms):** `5`
  - **Default Preset:** `stock_itg`
  - **WS2814 Color Calibration (defaults pre-set in firmware):** `cal = [255, 145, 200]`, `colNorm = true`, `colGamma = 2.0` *(you can live-tune these for your specific strip batch)*
- **Config → Usermods → AudioReactive *(optional)*:**
  - Digital Mic Type: `Generic I2S`, Pins: `SD = 26`, `WS = 5`, `SCK = 21`

### 3. Upload Presets & Custom Palettes

1. In WLED web UI, go to **Config → Security & Updates → Restore presets** and upload [`wled_config/presets.json`](wled_config/presets.json) (installs all 14 calibrated presets `#1`–`#14`, including `stock_itg` segment bounds `left: 0–12` and `right: 12–24`).
2. Open `http://<wled-ip>/edit` (WLED's built-in file manager) and upload:
   - [`wled_config/palette0.json`](wled_config/palette0.json) (`~ Custom 0 ~`, used by `music_select`)
   - [`wled_config/palette1.json`](wled_config/palette1.json) (`~ Custom 1 ~`, used by `eval`)
3. Reboot the ESP32 and verify it boots into `stock_itg` (`io_toggle: true`). You can bench-test the bass gate without a cabinet using **Config → Usermods → ITGSubs → IO33 Simulation** (Manual On/Off or BPM oscillator; automatically resets to OFF on reboot).

---

## Theme & Score Server API

See **[API.md](API.md)** for the full HTTP (`POST /json/state`) and low-latency **UDP port `21327`** JSON API reference, all 14 preset IDs/names, WS2814 color calibration options, and Simply Love / score server integration examples.

---

## License

- **3D models (`.stl` / `.3mf`), Python CAD generators, WLED presets/palettes, and documentation:** [MIT License](LICENSE)
- **Prebuilt WLED firmware binary (`firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin`):** Built from [`navaroli/WLED` (`itg-subs-16.0.1`)](https://github.com/navaroli/WLED/tree/itg-subs-16.0.1), licensed under **EUPL v1.2** (matching upstream WLED `v16.0.1`).
