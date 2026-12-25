# Tasks

## Active

- [ ] **Portable dual-band Wi-Fi channel analyzer with CSI** - replaces the M5 Stick Wi-Fi strength app
  - Goal: handheld screen showing all nearby networks by channel on 2.4 and 5 GHz, with overlap, so the router can be repositioned, signals blocked, or reflective surfaces (mirrors) removed
  - Hardware: ESP32-C5 (XIAO ESP32-C5 or ESP32-C5-DevKitC-1) + ILI9341 display, battery and case for portability
  - Phase 1: channel analyzer, start from Chen Liang's Arduino_GFX ESP32C5WiFiAnalyzer example
  - Phase 2: CSI (Channel State Information) mode using Espressif esp-csi, csi_recv_router example; draw subcarrier amplitude profile on-device for before/after mirror comparisons
  - Known limits: no 6 GHz (Wi-Fi 6E/7) on any ESP32; CSI shows channel stability, not reflection direction
  - iPhone/iPad ruled out: iOS exposes no Wi-Fi signal strength to apps
  - Next: order hardware; share the original M5 Stick code so the display layout can match it

## Waiting On

## Someday

## Done
