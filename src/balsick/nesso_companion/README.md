# Nesso N1 Companion

Turns an **Arduino Nesso N1** into a wireless companion for your app: a second
screen, a remote control and a set of sensors, over your Wi-Fi network.

## Overview

The app declares what it wants, and the Nesso does only that. Registering
`companion.on("accelerometerX", callback)` is what makes the Nesso turn its
accelerometer on; a sensor nobody asked for stays asleep. The same goes for
buttons, Modulinos and the widgets drawn on its screen, so one firmware serves
every app and you never write code for the Nesso.

The brick runs a WebSocket server in your app. The Nesso finds the board over
mDNS, connects and receives the list of what the app registered.

## Features

- Sensors: accelerometer, gyroscope, pitch and roll, battery, each at its own rate
- Buttons: press, release, click, double click and long press of both keys
- Dashboard on the Nesso's screen: values, buttons, switches, sliders and steppers
- Modulinos on the Nesso's Qwiic connector: Knob, Buttons, Movement, Distance and Pixels
- Several Nessos connected to the same app
- Nesso firmware included, ready to flash, with its sketch sources
- Optional update of a Nesso attached to the board over USB

## Prerequisites

- Arduino App CLI 0.15 or later
- An Arduino Nesso N1 with the companion firmware, see [Prepare the Nesso](#prepare-the-nesso)
- The board and the Nesso on the same Wi-Fi network, with mDNS allowed
- An internet connection the first time the app starts, to install the Python
  packages `websockets` and `esptool`

## Prepare the Nesso

1. Download the [repository](https://github.com/balsick/nesson1-applab-companion) and connect the Nesso to your computer over USB.
2. Install [esptool](https://docs.espressif.com/projects/esptool/) 5
   (`pip install "esptool>=5,<6"`) and flash the images in
   `src/balsick/nesso_companion/firmware/`:

   ```bash
   cd src/balsick/nesso_companion/firmware
   esptool --chip esp32c6 --port /dev/ttyACM0 --baud 921600 write-flash \
       --flash-mode dio --flash-freq 80m --flash-size 16MB \
       0x0 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 firmware.bin
   ```

   Replace `/dev/ttyACM0` with the port of the Nesso: `COM5` on Windows,
   `/dev/cu.usbmodem…` on macOS.
3. Start your app. At first boot the Nesso shows a QR code that joins its
   `Nesso-N1-Setup` access point: open `http://192.168.4.1` and choose the
   Wi-Fi network of the board.
4. Pick the board on the Nesso's screen. Boards running a companion app have a
   green dot.

To build the firmware yourself, see the
[sketch README](https://github.com/balsick/nesson1-applab-companion/blob/main/src/balsick/nesso_companion/sketch/README.md).

## Code example and usage

```python
from arduino.app_utils import App
from balsick.nesso_companion import NessoCompanion

companion = NessoCompanion()

companion.on("accelerometerX", lambda value: print("ax", value))
companion.on("button_1", lambda action: print("main button", action))
companion.on_modulino("knob/press", lambda value: print("knob pressed"))

companion.add_value("slide", "read-only", label="Slide")
companion.on_value("next", "button", lambda value: print("next!"), label="Next")

companion.send_value("slide", "3 / 10")

App.run()
```

Two examples come with the brick:

- **Nesso N1 Companion** registers everything the brick can do and mirrors it on a web page.
- **Nesso Presenter** drives a slide deck: the keys change slide and tilting the Nesso moves a pointer.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `NESSO_PORT` | `8077` | TCP port of the WebSocket server |
| `NESSO_NAME` | `Nesso Companion` | Name of the app shown on the Nesso |
| `NESSO_DEFAULT_RATE_HZ` | `10` | Rate of the sensors registered without `rate_hz` |
| `NESSO_SCREEN_IDLE_S` | `60` | Seconds before the Nesso blanks its screen, `0` keeps it lit |
| `NESSO_AUTOFLASH` | `false` | Update a Nesso attached to the board over USB, see below |

The brick exposes port 8077 itself. Do not list it in the `ports` of
`app.yaml`: a port declared twice stops the app from starting. Any other port
does go there.

### Update a Nesso from the board

With `NESSO_AUTOFLASH` set to `true`, at start-up the brick reads the firmware
version of a Nesso attached to the board over USB and, if it is not the one
shipped with the brick, writes it with `esptool`.

Attach the Nesso **before starting the app**: the app gets access to the USB
serial ports when it starts, so a Nesso attached later may not be reachable.

It is off by default because it **resets the device on the port**. The USB
identifiers say "an Espressif device", not "a Nesso N1": another ESP32 attached
to the board would be reset and overwritten.

### Network access

The server accepts any device on the local network and does not encrypt or
authenticate the connection. Use it on networks you trust.

## Methods

| Method | Description |
| --- | --- |
| `on(name, callback, rate_hz=None)` | Subscribes to a sensor value or a button |
| `on_modulino(spec, callback)` | Subscribes to a Modulino, like `"knob/press"` |
| `add_value(name, kind="read-only", label=None)` | Shows a value on the Nesso's screen |
| `on_value(name, kind, callback, label=None)` | Shows a `button`, `switch`, `slider` or `stepper` and handles its input |
| `send_value(name, value)`, `send_values(values)` | Updates widgets on the screen |
| `send_modulino(kind, value)` | Writes to a Modulino, like the LEDs of Pixels |
| `on_connect(callback)`, `on_disconnect(callback)` | Follows the Nessos that come and go |
| `connected`, `devices`, `device`, `values`, `modulinos` | State of the link |

Names, options and the wire protocol are in the
[API reference](https://github.com/balsick/nesson1-applab-companion/blob/main/docs/API.md).

## Errors

- `ValueError`: unknown widget kind, an interactive kind passed to `add_value`,
  or a widget registered twice with different kinds.
- `TypeError`: a callback that is not callable.
- `send_value`, `send_values` and `send_modulino` do not raise: they return
  `False` when no Nesso received the update.
- `port 8077 is declared by multiple sources` when the app starts: remove 8077
  from the `ports` of `app.yaml`.
- The Nesso does not list the board: check that both are on the same network and
  that the network lets mDNS through.

## Authors

Enrico Balsamo ([@balsick](https://github.com/balsick)) and
Pierluigi Vona ([@pierluisvona](https://github.com/pierluisvona)).

Questions and bugs: [open an issue](https://github.com/balsick/nesson1-applab-companion/issues).

## License

MIT. The images in `firmware/` also contain third-party libraries under their
own licenses, listed in `firmware/THIRD-PARTY-NOTICES.md`.
