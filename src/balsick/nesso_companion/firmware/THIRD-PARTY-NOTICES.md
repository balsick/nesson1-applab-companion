# Third-party notices

`firmware.bin` is built from the sketch in `../sketch/NessoCompanion/`, which is
MIT licensed. The images in this folder also contain the software below, which
keeps its own license.

| Software | License | Source |
| --- | --- | --- |
| Arduino core for ESP32 3.3.11 (with `bootloader.bin` and `boot_app0.bin`) | LGPL-2.1-or-later | https://github.com/espressif/arduino-esp32 |
| ESP-IDF 5.5 | Apache-2.0, with components under other licenses | https://github.com/espressif/esp-idf |
| WebSockets | LGPL-2.1-or-later | https://github.com/Links2004/arduinoWebSockets |
| Arduino_Nesso_N1 | LGPL-2.1-or-later | https://github.com/arduino-libraries/Arduino_Nesso_N1 |
| Arduino_BMI270_BMM150 | LGPL-2.1-or-later | https://github.com/arduino-libraries/Arduino_BMI270_BMM150 |
| Arduino_Modulino, and the libraries it depends on | MPL-2.0; LGPL-2.1-or-later, BSD-3-Clause and MIT | https://github.com/arduino-libraries/Arduino_Modulino |
| M5GFX | MIT, with parts under other licenses | https://github.com/m5stack/M5GFX |
| ArduinoJson | MIT | https://github.com/bblanchon/ArduinoJson |

The sketch sources and `../sketch/README.md` are what you need to rebuild the
images with a modified version of any of these libraries.
