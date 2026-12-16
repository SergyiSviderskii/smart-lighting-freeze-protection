# smart-lighting-freeze-protection
Advanced Home Assistant lighting ecosystem (Zigbee & ESPHome) with a unique 3-layer protective mechanism against motion sensor hardware freezes.

# Smart Lighting with Motion Sensor Freeze Protection (Zigbee & ESPHome)

Welcome to the advanced, field-tested domestic lighting ecosystem managed by Home Assistant. This repository contains complete automation scripts and hardware configurations that solve one of the most frustrating smart home issues: **hardware freeze states in battery-powered or wireless motion sensors (stuck in 'on' state)**.

---

## 📂 Repository Structure

The project is divided into dedicated ecosystems based on your deployment needs:

*   **`lighting_Zigbee/`**
    *   Contains pure Home Assistant monolithic automation configurations.
    *   Designed for wireless Zigbee motion sensors and door contact sensors (ZHA/Zigbee2MQTT) operating in places like kitchens or basements.
*   **`lighting_ESPHome/`**
    *   Contains asynchronous ESP8266/ESP32 configuration files (`.yaml`) alongside corresponding Home Assistant control scripts.
    *   Designed for hybrid deployments (e.g., bathrooms) where multiple presence zones (Main PIR, Shower, Toilet) offload physical timing loops directly to microcontrollers.
*   **`python_scripts/`**
    *   Houses `set_state.py`, a small but crucial script used by Home Assistant to surgically force state resets on unresponsive entities via the backend.
*   **`photo/`**
    *   Contains high-resolution reference photos of the hardware-modified Zigbee PIR sensor PCBs (`TY_ZIGBEE_PIR_V1` and `IHSENO V9`).

---

## 🧠 The 3-Layer Empirical Freeze Protection

Instead of relying on external timers, this project introduces a nested, single-flow `if-then-else` structure integrated directly into the lighting loop. It monitors sensor behavior empirically based on "life signatures":

1.  **Natural Reset:** When a user leaves the area and the sensor naturally transitions from `on` to `off`, the failure cycle counter instantly wipes to `0`.
2.  **Activity-Driven Reset:** If a secondary zone trips (e.g., a door opens or an auxiliary shower sensor detects motion) while the main sensor is active, the system detects a human presence signature, identifies the sensor as healthy, and resets empirical doubt.
3.  **Surgical Reset (Forced Python Override):** In conditions of total silence where all auxiliary sensors are quiet, if the main sensor holds an `on` state for `X` consecutive finished lighting cycles, the automation diagnoses a hardware freeze. It calls `python_script.set_state` to forcefully push an `off` state, successfully re-animating the device.

---

## 🔧 Hardware Insights & Zigbee PIR Revisions

While the 3-layer algorithm handles any stock sensor out of the box, hardware modifications can drastically improve sensor response times and allow tighter counter calibration:

### 1. Resistor-Timed Revision (`TS0202` / `_TZ3000_lf56vpxj`)
*   **Hardware Mod:** Follow the guide by [Victor (pvvx) — TS0202_TZ3000](https://github.io). Removing the timing resistor eliminates the default 30+ second "blind time" and switches the sensor to **short 4–5 second pulses**.
*   **Updated Automation Logic:** Following this hardware mod and the transition to a **5-second timing interval**, the Home Assistant automations were completely redesigned and field-tested. In practice, this updated logic delivers significantly faster responsiveness, higher stability, and much better overall lighting control efficiency, allowing the freeze protection counter threshold to be tightened to just **2 cycles** (triggering the forced reset on the **3rd cycle**).

### 2. Multi-Variant MOSFET Revisions (`TS0202` / `_TZ3000_o4mkahkc` & similar)
*   **Hardware Mod:** These boards use unmarked MOSFET cascades to control hold time (`Pin 6` / `ONTIME`) and sensitivity (`Pin 1` / `SENS`) of the 6-pin digital PIR element.
*   **What Was Done:** Since the exact SMD resistor markings were unreadable, I removed the high-value pull-up resistors feeding these cascades and tied the corresponding PIR inputs directly to **GND (ground)** so they never float. Everything is clearly visible on the photos below (click any image to zoom in):

<img width="3024" height="4032" alt="IMG_2143" src="./photo/IMG_2143.jpeg" />

*Board Variant 1 (`TY_ZIGBEE_PIR_V1` / `ZTU` module): High-value pull-up resistors removed and PIR inputs tied to GND.*

<img width="4032" height="3024" alt="IMG_2142" src="./photo/IMG_2142.jpeg" />

*Board Variant 2 (`IHSENO V9` / `ZTU` module): Same modification — pull-up resistors removed and corresponding PIR inputs tied directly to GND.*

This short-pulse modification, paired with the updated 5-second automation logic, completely resolves the issue of the Zigbee sensor getting stuck while letting you fine-tune timing characteristics for each specific room.

---

## ☀️ Solar Elevation Modeling

Both setups feature an automated template calculating seasonal solar alignment. Instead of hardcoding static offsets, a dynamic template models sun angles mathematically:
*   **Winter Mode:** Offsets higher (`+7.0°`), turning on lights earlier during dark winter days.
*   **Summer Mode:** Offsets lower (`+3.0°`), adapting to late sunsets.

The automation uses safe floating-point filters (`| float(5.5)`) to continuously contrast actual telemetry against these changing targets.

---

## 🚀 Setup & Calibration

1.  **Secrets Configuration:** Populate the provided `secrets.yaml` framework with your specific Wi-Fi routing paths and access tokens.
2.  **Deploy Python Script:** Place `set_state.py` into your Home Assistant `/python_scripts/` directory.
3.  **Calibrate the Counter:** Create a local `counter` entity in Home Assistant for the target room:
    *   For **stock unmodded sensors** (30s–90s hold time), start with a conservative threshold (e.g., `above: 5` cycles) to observe real-time lockup recovery.
    *   For **hardware-modded short-pulse sensors** (4–5s hold time), you can safely tighten the threshold to `2` (resetting on the 3rd cycle).

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### Note on Configuration & Flashing

The configuration of the header files and the firmware flashing process are identical across all my repositories. You can find a detailed step-by-step guide in my [Thermostat HY02B05 Repository](https://github.com/SergyiSviderskii/THERMOSTAT-HY02B05-TYUA-PROTOCOL---VERSION-1-ESPHOME-HOMEASSISTANT).

Additionally, hardware connection and flashing details for all devices listed here can be found in the official [ESPHome Documentation](https://esphome.io). All device names provided correspond to the actual manufacturer model names.

---

## 🎛️ Centralized Presence & Zone Control (`switch.activation`)

Each ESPHome node includes a template switch named **`Presence activation`** (`id: activation`), which acts as a centralized master toggle for automated lighting control in a given zone or room:

* **When `ON` (Occupied / Active Mode):** Automated motion-based lighting is enabled. Lights turn on automatically when motion or door triggers occur (within the calculated sun elevation window) and are managed by the device's internal timers.
* **When `OFF` (Vacant / Away Mode):** Automated motion activation is disabled, and all active lights on that node are **immediately turned off**.
* **Connection Recovery Failsafe:** In real-world setups, external presence automations (not included in this repository) set this switch to `OFF` when everyone leaves the zone, or if the device temporarily drops offline while someone was inside and later reconnects after the area has been vacated—ensuring lights never stay stuck on unnecessarily.

---
### Alternative: Remote Installation via GitHub Packages (No Manual File Copying)

Instead of manually copying folders to `/config/esphome/`, you can pull the configuration and custom component directly from this GitHub repository. 

Create a new device in ESPHome, make sure all required keys from `secrets.yaml` are added to your local `/config/esphome/secrets.yaml`, and paste the following configuration:

```yaml
# tywe3s_1

# Simply omitting a value in the firmware’s "passport" (configuration/metadata) does not 
# eliminate the empty value—even empty quotation marks still act as a "passport" entry.
# To get rid of it completely, you need to comment it out in the code itself.        
substitutions:
  hostname: "lighting-house-bathroom"           # device name
  friendly_name: "💡 Osveshchenie"              # custom device name
  password_ota: " "                             # set the device profile via an over-the-air (OTA) firmware update
  #key_api: " "
  installation_area: "dom - vannaia"            # location zone
  timer_switch: "300000"                        # active duration when activated manually
  timer_button: "60000"                         # timing for automatic lighting activation

packages:
  lighting-house-bathroom:
    url: https://github.com/SergyiSviderskii/smart-lighting-freeze-protection.git
    ref: main
    files:
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/tywe3s_1.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/general.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/general.yaml
      - lighting_ESPHome/device/lighting/general.yaml
    refresh: 1d                                                                # Use 'never' to lock the version, or '1d' to check for updates daily
```
```yaml
# tywe3s 

# Simply omitting a value in the firmware’s "passport" (configuration/metadata) does not 
# eliminate the empty value—even empty quotation marks still act as a "passport" entry.
# To get rid of it completely, you need to comment it out in the code itself.        
substitutions:
  hostname: "lighting-house-garage-center"      # device name
  friendly_name: "💡 Osveshchenie"              # custom device name
  password_ota: " "                             # set the device profile via an over-the-air (OTA) firmware update
  #key_api: " "
  installation_area: "dom - garazh"             # location zone
  title_device_1: "Summer kitchen entrance"
  title_device_2: "Center"
  title_device_3: "Street entrance"
  title_device_4: "Main / All"
  timer_switch: "180000"                        # active duration when activated manually
  timer_button: "30000"                         # timing for automatic lighting activation
  device_1: "outlet_summer_kitchen"
  device_2: "center"
  device_3: "entrance_street"
  device_4: "general"  

packages:
  lighting-house-garage-center:
    url: https://github.com/SergyiSviderskii/smart-lighting-freeze-protection.git
    ref: main
    files:
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/four.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/general.yaml
      - lighting_ESPHome/device/lighting/general.yaml  
    refresh: 1d                                                                 # Use 'never' to lock the version, or '1d' to check for updates daily
```
```yaml
# tywe3s 

# Simply omitting a value in the firmware’s "passport" (configuration/metadata) does not 
# eliminate the empty value—even empty quotation marks still act as a "passport" entry.
# To get rid of it completely, you need to comment it out in the code itself.        
substitutions:
  hostname: "lighting-house-garage-left"        # device name
  friendly_name: "💡 Osveshchenie"              # custom device name
  password_ota: ""                              # set the device profile via an over-the-air (OTA) firmware update
  #key_api: ""
  installation_area: "dom - garazh sleva"       # location zone
  timer_switch: "180000"                        # active duration when activated manually
  timer_button: "30000"                         # timing for automatic lighting activation


packages:
  lighting-house-garage-left:
    url: https://github.com/SergyiSviderskii/smart-lighting-freeze-protection.git
    ref: main
    files:
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/tywe3s.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/general.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/general.yaml
      - lighting_ESPHome/device/lighting/general.yaml
    refresh: 1d                                                                 # Use 'never' to lock the version, or '1d' to check for updates daily
```
```yaml
# tywe3s 
substitutions:
  hostname: "lighting-house-garage-right"       # device name
  friendly_name: "💡 Osveshchenie"              # custom device name
  password_ota: ""                              # set the device profile via an over-the-air (OTA) firmware update
  #key_api: "" 
  installation_area: "dom - garazh sprava"      # location zone
  timer_switch: "180000"                        # active duration when activated manually
  timer_button: "30000"                         # timing for automatic lighting activation

  
packages:
  lighting-house-garage-right:
    url: https://github.com/SergyiSviderskii/smart-lighting-freeze-protection.git
    ref: main
    files:
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/tywe3s.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/single/general.yaml
      - lighting_ESPHome/device/common/function/lighting/switch_tywe3s/general.yaml
      - lighting_ESPHome/device/lighting/general.yaml
    refresh: 1d                                                                 # Use 'never' to lock the version, or '1d' to check for updates daily
```

---

### 🌐 Note on Entity Naming & Transliteration

Since my primary setup originally used Cyrillic names, I transliterated the device and entity names (`installation_area`, `friendly_name`, etc.) using Home Assistant's standard transliteration rules and kept them directly in the firmware configurations so that the existing automation code works without breaking.

In other words, for the automations provided in this repository to work out of the box, make sure that your configured area (`installation_area`) and device names (`friendly_name`) in Home Assistant match the entity IDs used in the automations—or simply update the entity IDs inside the automation YAML files to match your own naming scheme.

---

### 💡 Why Trigger on Both Rising and Falling Edges Across Multiple Sensors?

A frequent question from those reviewing these automations for the first time is why the lighting timer resets on **both the rising (`off` → `on`) and falling (`on` → `off`) edges** of signals, and across **all sensors** in the zone rather than isolating a single sensor.

The core philosophy is simple: **nothing should ever compromise lighting reliability—the lights must never turn off on a person while they are still in the room.** 

As long as signal transitions are occurring—regardless of which sensor generates them or in which direction—it is proof of active movement and life in the zone. Therefore, the system continuously extends the light and resets the watchdog counter. The "stuck-sensor" (latching) detection logic only begins counting once all activity stops and signal transitions completely cease.
