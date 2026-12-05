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

- **Reversible & Drop-In Compatible:** Reuses the stock subwoofer mounting holes (no drilling) and blinks in sync with the cabinet's bass signal on boot, so stock MK6/R21 setups continue working out of the box.
- **Zero-Support 3D-Printed Mounts:** Modular interlocking LED rings and adjustable standoffs designed to fit small print beds and handle cabinet-to-cabinet screw-hole tolerances.
- **Custom WLED ESP32 Firmware:** Adds instant optically isolated bass gating, independent left/right subwoofer control over HTTP and UDP, live theme-color and BPM syncing, and timed celebration animations for ITGMania / Simply Love / score servers. Firmware source lives in [`navaroli/WLED`](https://github.com/navaroli/WLED).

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

| Qty | Part | Notes |
| --- | --- | --- |
| 1 | **GLEDOPTO `GL-C-016WL-D`** | 24V ESP32 WLED controller (ships with WLED preinstalled for easy OTA flashing). |
| 2 | **24V `WS2814` COB RGBW LED Strips** | **10 mm wide**, **~852 mm (~33.5 in) per sub** (12 cuttable IC segments around the ring). |
| 1 | **`PC817` 1-Channel Optocoupler Module** | 3.6–30V input rated; isolates the cabinet's 12V JAMMA neon signal from the ESP32. |
| 1 | **24V DC Power Supply (≥ 2.5A)** | Rated for your cabinet's mains voltage to power the controller and both LED strips. |
| 2 *(optional)* | **3-Pin LED Extension Cables** | Makes routing from the controller to each sub much cleaner (**6 ft** extension cables worked well). |
| 1 *(optional)* | **IEC C14 → 3-Outlet US Power Strip** *(110–120V US cabs only)* | Reversible alternative to wiring into the cabinet's 120V bus: e.g. **`Conntek Power Strip 125V 7-1/2-Inch Housing IEC C14 to U.S 3 Prong Power Strip 3 Outlets with AC Adapter Space, Black`**. **Strictly for 110–120V US circuits — do NOT use on 220–240V cabinets (such as most PIU cabs).** |
| 6 | **M4×16 Screws** *(or stock neon screws)* | Mounts the standoffs and clamping bars into the stock woofer-box holes (3 per sub). |
| 6+ | **Small Zip Ties (2.5–3.6 mm wide)** | Locks the ring tabs onto the standoffs through each standoff's zip-tie tunnel. |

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

> [!TIP]
> **Strongly Recommended:** Flash the firmware, upload presets, and bench-test your controller + LED strips **outside the cabinet first** (see [Bench-Test Before Installing](#bench-test-before-installing)) before disconnecting stock hardware or routing wires inside the cabinet.

```mermaid
flowchart LR
    PSU["24V DC PSU (>= 2.5A)<br/>Switched 110-120V Bus or<br/>125V C14 Strip (US 120V Only)"] -->|"24V / GND"| CTRL["GLEDOPTO GL-C-016WL-D<br/>(ESP32 WLED + itg_subs)"]
    CTRL -->|"Output 1: GPIO 16<br/>(12 ICs, Left / CCW)"| L["Left Sub Strip<br/>24V WS2814 RGBW"]
    CTRL -->|"Output 2: GPIO 2<br/>(12 ICs, Right / CW)"| R["Right Sub Strip<br/>24V WS2814 RGBW"]
    IO["JAMMA<br/>12V Neon Signal"] -->|"INPUT +/-"| OPTO["PC817 1CH<br/>Optocoupler Module"]
    OPTO -->|"OUT -> IO33<br/>GND -> GND"| CTRL
```

1. **Disconnect stock neon power first:** Unplug cabinet mains, confirm power is off, and reversibly disconnect + cap the AC feed going into the stock high-voltage neon transformer.
2. **Isolate the 12V bass neon signal via `PC817`:**
   - **Input side (12V cab side):** Tap the JAMMA 12V neon output to `PC817 INPUT +` / `INPUT -`. *(Verify the PC817's onboard indicator LED blinks when the game drives the bass neon output.)*
   - **Output side (ESP32 side):** Connect `OUT` → `IO33` and `GND` → `GND` on the `GL-C-016WL-D`. *(In my setup, connecting `VCC` to `3.3V` on the PC817 module was not needed—the ESP32's internal pull-up on `IO33` holds the line HIGH while the PC817 pulls `IO33` LOW when the 12V neon signal is ON, matching `activeLow = true` in WLED. If your specific PC817 breakout requires a pull-up rail, connect `VCC` to `3.3V`.)*
3. **LED strips & 24V power:** Connect the Left sub strip to **Output 1 (`GPIO 16`)**, the Right sub strip to **Output 2 (`GPIO 2`)** (using optional 6 ft extension cables if needed), and power the `GL-C-016WL-D` from your 24V DC PSU.

---

## Firmware Flashing & WLED Setup

### 1. Flash the Custom Firmware (Manual OTA)

The prebuilt production OTA binary is included in [`firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin`](firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin) (verify against [`firmware/SHA256SUMS`](firmware/SHA256SUMS)):

1. Power on your `GL-C-016WL-D` and join its stock WLED Wi-Fi AP (`WLED-AP`), then configure your LAN Wi-Fi under **Config → WiFi Setup**.
2. Open the controller's web UI (`http://<wled-ip>`) and go to **Config → Security & Updates → Manual OTA Update**.
3. Upload `firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin` and wait for the ESP32 to reboot.

*(Want to compile from source? See [`navaroli/WLED` branch `itg-subs-16.0.1`](https://github.com/navaroli/WLED/tree/itg-subs-16.0.1) and run `pio run -e itg_subs_esp32`.)*

### 2. Configure WLED Hardware Settings

Configure these settings manually in the WLED web UI:

- **Config → LED Preferences:**
  - **Maximum Current:** Set based on your 24V power adapter's rating (for example, `2000 mA` for a 2.5A supply, leaving headroom below the adapter's max output)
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
3. Reboot the ESP32 and verify it boots into `stock_itg` (`io_toggle: true`).

---

## Bench-Test Before Installing

> [!IMPORTANT]
> **Test everything end-to-end on a desk before mounting anything in your cabinet.** Verifying power, strip color order, left/right direction, presets, and API control outside the cab makes troubleshooting dramatically easier and safer.

1. Connect the 24V PSU, `GL-C-016WL-D`, and both WS2814 LED strips on a workbench.
2. **Test the hardware bass gate in software (no PC817 needed yet):** In WLED, open **Config → Usermods → ITGSubs → IO33 Simulation** and toggle **Manual On/Off** or set a **BPM Cycle** (e.g. `140 BPM`) to confirm both strips blink cleanly without relay clicking *(automatically resets to OFF on reboot)*.
3. **Test the `PC817` optocoupler end-to-end with a 9V battery:**
   - **Verify output voltage first (before connecting to `IO33`):** Touch a standard **9V battery** to `PC817 INPUT +` / `INPUT -` (observing polarity) and measure `OUT` to `GND` with a multimeter to confirm the output is isolated and **never exceeds `3.3V`** (ESP32 GPIOs are strictly 3.3V max—feeding 9V/12V into `IO33` from a reversed board or bridged jumper will permanently fry the controller). With `VCC` unconnected, `OUT`–`GND` should show `0V` (and pull to `GND`/continuity only while 9V is applied); if your module uses `VCC → 3.3V`, `OUT`–`GND` should read `≤ 3.3V` idle and drop to `~0V` when 9V is applied.
   - Once verified, turn **IO33 Simulation** back OFF, wire `PC817` output (`OUT → IO33`, `GND → GND`) to the controller, put the lights in `stock_itg` (`io_toggle: true`), and briefly touch the **9V battery** to `INPUT +` / `INPUT -`. The PC817's onboard indicator LED should light up and both LED strips should immediately turn **ON** while connected and **OFF** when released—proving the full hardware bass-gate path before touching your cabinet.
4. **Test visuals & animations with `curl`** (replace `<wled-ip>` with your controller's IP):

```bash
# 1. Inspect current itg_subs state
curl -s http://<wled-ip>/json/state | jq .itg_subs

# 2. Switch both subs to menu animation with a custom theme color
curl -X POST http://<wled-ip>/json/state \
  -H 'Content-Type: application/json' \
  -d '{"itg_subs":{"preset":"music_select","io_toggle":false,"col":"#FF3B8B"}}'

# 3. Trigger a timed per-side celebration (left = FC, right = FFC for 6 seconds)
curl -X POST http://<wled-ip>/json/state \
  -H 'Content-Type: application/json' \
  -d '{"itg_subs":{"left":{"game_event":"FC","sec":6},"right":{"game_event":"FFC","sec":6}}}'

# 4. Return both subs to stock ITG bass-gated gameplay mode
curl -X POST http://<wled-ip>/json/state \
  -H 'Content-Type: application/json' \
  -d '{"itg_subs":{"preset":"stock_itg","io_toggle":true}}'
```

5. Confirm red, green, blue, and gold (`FEC`) render accurately (not swapped channels)—if colors look off, double-check **Color Order (`BRG` + `Swap: W & G`)** in WLED LED Preferences before mounting the strips to the rings.

---

## Theme & Score Server API

See **[API.md](API.md)** for the full HTTP (`POST /json/state`) and low-latency **UDP port `21327`** JSON API reference, all 14 preset IDs/names, WS2814 color calibration options, and Simply Love / score server integration examples.

---

## License

- **3D models (`.stl` / `.3mf`), Python CAD generators, WLED presets/palettes, and documentation:** [MIT License](LICENSE)
- **Prebuilt WLED firmware binary (`firmware/WLED_16.0.1_ESP32_ITG_SUBS.bin`):** Built from [`navaroli/WLED` (`itg-subs-16.0.1`)](https://github.com/navaroli/WLED/tree/itg-subs-16.0.1), licensed under **EUPL v1.2** (matching upstream WLED `v16.0.1`).
