# Nesso N1 Companion API

```python
from balsick.nesso_companion import NessoCompanion
```

The package also exports `Device`, the groups of standard names
(`ACCELEROMETER`, `GYROSCOPE`, `ORIENTATION`, `BATTERY`, `SENSOR_NAMES`,
`BUTTON_NAMES`, `BUTTON_ACTIONS`), `DEFAULT_PORT` and `PROTOCOL_VERSION`.

## Constructor

```python
NessoCompanion(
    port=None, name=None, host="0.0.0.0", default_rate_hz=None,
    screen_idle_s=None, autoflash=None, firmware_dir=None,
)
```

| Argument | Default | Meaning |
| --- | --- | --- |
| `port` | `NESSO_PORT` env, else `8077` | TCP port of the WebSocket server. The brick exposes 8077 itself; on any other port, add it to `app.yaml` under `ports:`. |
| `name` | `NESSO_NAME` env, else the app folder | Shown on the Nesso screen and in its board picker. |
| `host` | `0.0.0.0` | Bind address. |
| `default_rate_hz` | `NESSO_DEFAULT_RATE_HZ` env, else `10` | Rate for sensors registered without `rate_hz`. |
| `screen_idle_s` | `NESSO_SCREEN_IDLE_S` env, else `60` | Seconds before the Nesso blanks its screen; `0` keeps it lit. Never applies during Wi-Fi setup. |
| `autoflash` | `NESSO_AUTOFLASH` env, else `False` | Check a Nesso attached over USB at start-up, and update it if its firmware differs. |
| `firmware_dir` | the images in the brick | Folder with the images autoflash writes, and their `version.txt`. |

The class is decorated with `@brick`, so instantiating it before `App.run()` is
enough — the framework calls `start()` and `stop()` for you.

## Asking the Nesso for things

```python
companion.on(name, callback=None, *, rate_hz=None)
```

Subscribes to a **standard value** or a **button**. Usable as a decorator when
`callback` is omitted.

Standard value names:

| Group | Names | Unit |
| --- | --- | --- |
| Accelerometer | `accelerometerX`, `accelerometerY`, `accelerometerZ` | g |
| Gyroscope | `gyroscopeX`, `gyroscopeY`, `gyroscopeZ` | °/s |
| Orientation | `pitch`, `roll` | degrees, derived from gravity |
| Battery | `batteryLevel`, `batteryVoltage` | %, V |

Sensor callbacks receive `(value)`, and optionally `(value, name, timestamp_ms)`
— you take as many arguments as you want and the rest are dropped.

Button names are `button_1` (KEY1) and `button_2` (KEY2). Button callbacks
receive `(action)`, optionally `(action, name, timestamp_ms)`, where action is
one of `press`, `release`, `click`, `double_click`, `long_press`.

```python
companion.on_modulino(spec, callback=None)
```

Subscribes to a Modulino plugged into the Nesso's Qwiic connector. `spec` is
`'<kind>/<event>'` (`'knob/press'`) or just `'<kind>'` for every event of that
Modulino. Callbacks receive `(value)`, optionally `(value, event, kind)`.

Known kinds on the Nesso side: `knob` (`rotate`, `press`, `release`),
`buttons` (`a`, `b`, `c`), `movement` (`x`, `y`, `z`), `distance` (`mm`, and
`None` when nothing is in range), `pixels` (output only).

`companion.modulinos` returns `{kind: present}` for everything the app
subscribed to, as reported by the Nesso, and updates when one is plugged in
mid-session. That is how you tell "this App never asked for a Knob" apart from
"it asked, and there is no Knob attached".

## Widgets on the Nesso screen

```python
companion.add_value(name, kind="read-only", label=None, **options)
companion.on_value(name, kind, callback=None, label=None, **options)
```

`add_value` declares something the Nesso only displays. `on_value` declares
something it displays **and** lets the user change, calling back with the new
value.

| kind | Drawn as | Options | Reports |
| --- | --- | --- | --- |
| `read-only` / `value` | label + value | `unit` | — |
| `button` | full-width tappable button | — | `True` on tap |
| `switch` | toggle pill | `value` | `True` / `False` |
| `slider` | track with a filled bar | `min`, `max`, `step`, `value` | the number |
| `stepper` | `-  value  +` | `min`, `max`, `step`, `value` | the number |

## Pushing values out

```python
companion.send_value(name, value)        # one widget
companion.send_values({name: value})     # several, one frame
companion.send_modulino(kind, value)     # e.g. ("pixels", [(255,0,0)] * 8)
```

All three return `True` when the frame reached a connected Nesso. Sending to an
unregistered widget logs a warning and returns `False`.

## More than one Nesso

Several remotes can connect at once — to the **same port**, since one WebSocket
server accepts many clients. Each gets its own `Device`:

```python
companion.devices                 # everything connected, oldest first
companion.device                  # the longest-connected one, or None
companion.device_by_id("48:F6:…") # by the id it sent in its hello

device.name, device.id, device.address, device.firmware
device.values                     # this remote's readings
device.modulinos                  # what is plugged into this remote
device.send_value("slide", 3)     # to this remote alone
device.send_modulino("pixels", bar)
```

**Every callback receives the sending device as its last argument**, and
handlers that do not declare it never see it:

```python
@companion.on("button_1")
def next_slide(action, name, ts, device):
    log(f"{device.name} pressed next")

@companion.on("button_1")
def also_fine(action):        # still works, untouched
    ...
```

Two brick-level properties merge across devices, which is right for one remote
and worth knowing about for several:

| | |
| --- | --- |
| `companion.values` | merged key by key, **last writer wins** — two remotes streaming `pitch` overwrite each other, so read `device.values` instead |
| `companion.modulinos` | "is one attached **anywhere**" — for "does *that* remote have one", read `device.modulinos` |

Screen widgets are deliberately **not** per-device: they are declared by the app
and every connected Nesso draws the same ones, so a tap on one is a change for
all. The device argument tells you who did it.

## Link lifecycle and state

```python
companion.on_connect(cb)      # cb(device_info)
companion.on_disconnect(cb)   # cb(device_info)

companion.connected           # bool
companion.device              # the longest-connected Device, or None
companion.devices             # every connected Device
companion.values              # {name: last value} for every subscribed sensor
companion.widget_values       # {widget id: current value}
companion.url                 # ws://<board ip>:<port>
companion.describe()          # the whole picture as plain data, for a UI
```

Callbacks run in a worker thread, not on the brick's asyncio loop, so a handler
that blocks — a `Bridge.call`, a Web UI emit, a slow HTTP request — cannot stall
the socket.

Registering more callbacks after a Nesso has already connected is fine: the
config is versioned, and a changed registration set is re-sent on the next frame
the Nesso delivers.

## Discovery and the wire protocol

The Nesso finds the board by browsing mDNS for `_arduino._tcp`, which every
Q-family board advertises. That service points at port 80, not at this brick, so
the Nesso then makes a plain HTTP request to `http://<board>:<port>/info` on the
companion port. The brick answers without upgrading to a WebSocket:

```json
{"service":"nesso-companion","proto":1,"app":"Nesso N1 Companion","port":8077,"connected":false}
```

That is what lets the Nesso's picker mark which of the boards on the network are
actually running a companion app.

The socket itself carries one JSON object per frame, each with a `t` type key.
[`protocol.py`](../src/balsick/nesso_companion/protocol.py) documents every frame; the short version:

| Direction | `t` | Carries |
| --- | --- | --- |
| Nesso → board | `hello` | protocol version, device id, capabilities |
| board → Nesso | `config` | the handshake: sensors + rates, buttons, Modulinos, widgets |
| Nesso → board | `data` | a batch of `{name: value}` for everything that came due |
| Nesso → board | `event` | a button action |
| Nesso → board | `ui` | the user changed a widget on the screen |
| Nesso → board | `modulino` | a Modulino event |
| Nesso → board | `status` | which subscribed Modulinos are actually attached |
| Nesso → board | `log` | a line for the app log |
| board → Nesso | `value` | new value(s) for widget(s) |
| board → Nesso | `modulino` | data for an output Modulino |
