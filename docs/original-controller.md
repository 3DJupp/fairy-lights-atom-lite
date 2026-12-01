# The original controller

USB-A stick that came with the ZWOOS DCYQ10-66 fairy lights (10 m, 66 LEDs). Controlled with the "iDeal LED" app (Bluetooth) or a 24-key IR remote. No Wi-Fi, no way to talk to it from Home Assistant without Bluetooth hacks.

## Photos

| | |
|---|---|
| ![closed](images/controller-closed.jpg) | Closed controller with the "iDeal LED / Bluetooth" label |
| ![front](images/controller-pcb-front.jpg) | PCB front: IR receiver, controller chip, button S1, microphone MK1 |
| ![chip](images/controller-pcb-chip.jpg) | The chip: JieLi (JL logo), SOP16 |
| ![back](images/controller-pcb-back.jpg) | PCB back: the three wires of the chain are soldered here, marked +, D (data) and - |

## What is on the board

- PCB marking `TR2203H137-08`, date code 2022-11-09
- Controller chip with JieLi logo (SOP16), Bluetooth
- 3-pin IR receiver at the cable end, plus a push button (S1) and a microphone (MK1)
- USB-A plug, 5 V in, the chain is powered from it

## The chain

Three wires: 5 V, GND and data. It behaves like a WS2812 chain, colour order BGR (blue and red swapped compared to RGB).

## Not done

- IR receiver pins were not mapped, so the IR remote is not used with the ESP32 yet.
- The Android app (APK) was not analysed, since the controller is replaced anyway.
