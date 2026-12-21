# Smart fairy lights with ESP32: ESPHome, WLED and Home Assistant

<p align="center">
  <img src="docs/assets/fairy-lights-overview.png" alt="Smart Christmas fairy lights with M5Stack Atom Lite, 3D-printed enclosure and WAGO connectors" width="100%">
</p>

Replace the dumb Bluetooth/IR controller of a cheap 10 m / 66 LED USB fairy light chain with an ESP32.
The chain is a normal WS2812-style addressable LED string, so it runs with **ESPHome** (config in this repo) or **WLED** (same hardware, see below) and shows up in **Home Assistant**.
Includes a small 3D-printable case with cable strain relief for the WAGO clamps that hold the splice.

> Status: work in progress. The ESPHome config (v1.1.2) is validated with `esphome config` but not yet confirmed on the device after the latest changes. The case is being test-printed, fit is not confirmed yet. Please open an issue if something does not fit.

## At a glance

This project combines a tiny **M5Stack Atom Lite**, three **WAGO 221-2411** lever connectors and a compact 3D-printed enclosure with cable strain relief and a sliding lid.

| | |
|---|---|
| Light chain | ZWOOS 10 m / 66 LED USB fairy lights, model DCYQ10-66, [Amazon](https://link.amazon/B0gSoE0SN) (6.99 EUR when bought) |
| Original controller | USB-A stick with Bluetooth ("iDeal LED" app) and IR remote only, replaced here. Details in [docs/original-controller.md](docs/original-controller.md) |
| New controller | M5Stack Atom Lite (ESP32), any ESP32 works |
| Power | 5 V via USB-C into the Atom Lite |
| Splice | 3x WAGO 221-2411 lever clamps (5 V, GND, data) |

The chain has three wires: 5 V, GND and one data line. Colour order of this chain is **BGR**.

## Wiring

| Chain | Atom Lite |
|---|---|
| + (5 V) | 5 V |
| - (GND) | GND |
| D (data) | G26 (GPIO26) |

A 100 to 220 ohm resistor in the data line is recommended. Keep the wires between the clamps and the Atom short.
Double check the pin labels against your own board before powering the chain.

## ESPHome

File: [esphome/atom-lite-lichterkette.yaml](esphome/atom-lite-lichterkette.yaml)

1. Copy `esphome/secrets.example.yaml` to `secrets.yaml` and fill in your Wi-Fi.
2. Fill in Wi-Fi, `api_encryption_key` (`openssl rand -base64 32`) and `ap_fallback_password` in `secrets.yaml` (the OTA password uses the API key).
3. Flash the first time over USB, afterwards OTA: `esphome run esphome/atom-lite-lichterkette.yaml`.

Features:

- Light entity with brightness limit applied at the output (the slider in Home Assistant keeps meaning "percent of the limit")
- Settings that survive a reboot: **max brightness**, **effect speed**, **start behaviour** (off / on / last state), **auto-off** (1, 2, 4, 8 h)
- Calm effects that look like real fairy lights: candle light, soft warm white twinkle, slow breathing, classic multicolour (each bulb glows on its own) and a rainbow that moves up the tree (LED 0 = bottom)
- Bluetooth proxy for Home Assistant, restart button, Wi-Fi signal, node status, push button of the Atom Lite: short press turns the light on with a random effect or switches to another random effect, long press (1 s) turns it off
- Config style with substitutions, so name, pin, LED count and colour order are changed in one place

Entity and effect names are German, change them to taste.

Notes:

- If the colours are swapped on your chain, change `led_color_order`.
- The ESPHome "Firmware" update entity in Home Assistant is disabled by default. Enable it in the entity settings if you want it, and hide it if it is too noisy.
- The old IR receiver is not used yet. Pin mapping of the old board is not documented, so the `remote_receiver` block stays commented out.

## WLED instead of ESPHome

The hardware does not care about the firmware. If you prefer WLED (more built-in effects, its own app and web UI, Home Assistant integration included), flash WLED to the same ESP32 and use these LED preferences:

- LED type: WS281x (WS2812)
- GPIO: 26
- Length: 66
- Colour order: BGR

I have not tested the WLED variant with this exact build yet. The case and wiring are identical.

## Case

![Case section views](case/case-sections.png)

Files in [case/](case/):

| File | |
|---|---|
| `case-base.stl` | Base with Atom Lite pocket, three WAGO pockets and cable-tie strain relief |
| `case-sliding-lid.stl` | Sliding lid with detent and a rounded square opening for the Atom button |
| `gen_case.py` | Parametric generator (Python, trimesh + manifold3d + shapely), edit the parameters at the top |
| `case-sections.png` | Section views |

Outer size about 32.4 x 85.2 x 17.6 mm.

- The cable tie goes around the chain cable in front of the clamps. Slots (4 mm long) are on both sides of the cable, the tie returns through a groove in the underside.
- The WAGO clamps snap in: each end stop has a lower bump that grips the clamp body and an upper bump that hooks over it below the lever tips, so a clamp stays put when you open its lever. Insert a clamp at an angle, one end first. The middle clamp is also held by clamping strips on the divider ribs.
- USB-C and Grove share one U-shaped cutout in the rear wall, closed from above by the lid. The Grove cable loops behind the case and returns under a thin bar below the Grove socket, runs through a closed channel in the floor under the Atom and fans out to the three clamps.
- The lid slides in from the USB end, rests on the Atom and is meant to click into place with two small detent bumps. No screws.
- Printing: base floor down, lid flat. Designed to print without supports.
- Tolerances per side: 0.2 mm for the Atom Lite (`CLEAR`), 0.25 mm across and 0.1 mm along the WAGO pockets (`W_CLEAR`, `L_CLEAR`), 0.15 mm for the sliding lid (`LID_SIDE`). Snap strength: `NUB_IN`, `HOOK_IN`, `PAD_P`. Adjust these in `gen_case.py` if something is too tight or too loose on your printer.
- The cable entry is 6 x 2 mm for the flat ribbon cable of the chain. Change `CABLE_W` and `CABLE_H` for other cables. The lid opening is set by `BTN_W` and `BTN_R`.
- Dimensions of the WAGO 221-2411 are taken from WAGO's STEP model (body 35.3 x 7.9 x 8.6 mm, 35.7 mm over the lever tips).
- USB-C plugs with a thick grip (more than about 5.5 mm) can touch the lid.

Case files: CC BY-SA 4.0. Code: MIT, see [LICENSE](LICENSE).

## Credits and prior art

- [8none1/idealLED](https://github.com/8none1/idealLED), a Home Assistant integration that talks to the original controller over Bluetooth. If you want to keep the stock controller, look there. Replacing it with an ESP32 gives you local control, effects and no Bluetooth range problems.
- [ESPHome](https://esphome.io), [WLED](https://kno.wled.ge), [Home Assistant](https://www.home-assistant.io)
