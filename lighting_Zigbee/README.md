# Wireless Zigbee Lighting Automation

This folder contains monolithic Home Assistant automation configurations for managing lighting via Zigbee devices.

## ⚙️ Core Architecture & Helpers
All auxiliary logic components are handled directly within the Home Assistant core backend:
* **Timers:** Used to precisely track light duration state machines (distinguishing between automatic and manual modes).
* **Input Booleans:** Utilized as logical flip-flops to manage operational states.
* **Counters & Python Scripts:** Work together as a watchdog mechanism to detect and forcefully reset frozen or unresponsive PIR motion sensors.
* **Dynamic Sun Elevation Sensor:** Adjusts the light activation threshold smoothly throughout the year based on seasonal daylight changes.

## ⚠️ Important Note on External Dependencies & Real-World Setup
The sensors and entity IDs provided in these examples are taken from a real-world residential setup (`dom_kukhnia`, etc.), so you will need to map them to your own devices.

Additionally, this automation relies on an external perimeter/presence boundary helper:
`input_boolean.vspomogatelnyi_avtomatizatsii_voshli_vyshli_v_zonu_upravleniia_elektrichestvom`

* **Customization:** If you are deploying this configuration in your own smart home, simply create a local `input_boolean` helper with the same name (or replace it with your own home/away or power-zone entity).
* **Support:** If you need assistance understanding the dual-loop architecture of this external component or adapting the logic, feel free to open an issue or reach out—I will gladly explain how it is set up!
