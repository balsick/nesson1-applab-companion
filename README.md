# Nesso N1 Companion

An App Lab brick that turns an **Arduino Nesso N1** into a wireless companion for
your app: a second screen, a remote control and a set of sensors. The app says
what it wants, and the Nesso does only that, with one firmware for every app.

![The reference app's web page, with a real Nesso N1 streaming](examples/nesso-companion/assets/img/webui.png)

<p>
  <img src="examples/nesso-companion/assets/img/nesso-setup-qr.png" width="135" alt="Setup screen on the Nesso with a QR code that joins its Wi-Fi access point">
  <img src="examples/nesso-companion/assets/img/nesso-picker.png" width="135" alt="Board picker on the Nesso: boards running a companion app are marked with a green dot">
  <img src="examples/nesso-companion/assets/img/nesso-dashboard.png" width="135" alt="Dashboard generated on the Nesso from the widgets the app registered">
</p>

## Use it

The brick is `balsick:nesso_companion`, packaged for the
[Arduino Brick Registry](https://github.com/arduino/arduino-brick-registry).
With Arduino App CLI 0.15 or later, add it to the `app.yaml` of your app:

```yaml
bricks:
  - balsick:nesso_companion
```

```python
from arduino.app_utils import App
from balsick.nesso_companion import NessoCompanion

companion = NessoCompanion()
companion.on("button_1", lambda action: print("main button", action))
companion.add_value("slide", "read-only", label="Slide")

App.run()
```

The [brick README](src/balsick/nesso_companion/README.md) explains how to flash
and pair the Nesso, and [docs/API.md](docs/API.md) is the full reference.

### Coming from the custom brick

Before version 1.0.0 the brick was a folder to copy into the app. To move to the
registry one, delete `bricks/nesso_companion/` from your app and rename the brick:

| | Before | Now |
| --- | --- | --- |
| `app.yaml` | `nesso_companion` | `balsick:nesso_companion` |
| Python | `from nesso_companion import …` | `from balsick.nesso_companion import …` |

The firmware on the Nesso does not change.

### Changing the Wi-Fi network

Three ways, depending on what you have to hand:

| | |
| --- | --- |
| On the device | In the board picker, **hold KEY2**. Setup re-opens with the QR code, and the stored network is kept until you save a new one. |
| Over USB | `python3 tools/nesso_console.py portal` to re-open setup, or `"wifi <ssid> <password>"` to switch straight over. |
| Start clean | `python3 tools/nesso_console.py forget`, or hold **both keys while powering on**, which wipes the stored network entirely. |

## Layout

```
├── src/balsick/nesso_companion/   # the brick
│   ├── firmware/                  #   Nesso images, ready to flash
│   └── sketch/                    #   the sketch they are built from
├── examples/
│   ├── nesso-companion/           # the reference app: everything the brick can do
│   └── nesso-presenter/           # a slide deck driven from the Nesso
├── docs/API.md                    # API reference and wire protocol
└── tools/                         # simulator, serial console, screenshots, test index
```

## Try it without a Nesso

`tools/fake_nesso.py` speaks the same protocol as the sketch. Run it from any
computer on the network with `websockets` installed:

```bash
python3 tools/fake_nesso.py ws://<board-ip>:8077/nesso
```

It prints the handshake the app sent, then drives every callback.

## Serial tools

With the Nesso attached over USB to a Linux computer or to the board:

| | |
| --- | --- |
| `python3 tools/nesso_console.py status` | Sends a command to the Nesso and prints its log |
| `python3 tools/nesso_screenshot.py shot.png` | Saves what is on the Nesso's screen |

## Publish a version

1. Try the commit on a board with `python3 tools/dev_index.py <ip-of-this-computer>`,
   which serves it as an index of its own.
2. Set `version` in `src/balsick/nesso_companion/brick_config.yaml`, commit and push.
3. Publish a GitHub release whose tag is that version, without a `v`. The release
   workflow attaches the zip and adds the submission link to the notes.
4. Open the link and create the issue in the registry.

Keep published releases as they are: App Lab downloads the brick from them.

## Authors

Enrico Balsamo ([@balsick](https://github.com/balsick)) and
Pierluigi Vona ([@pierluisvona](https://github.com/pierluisvona)).

## License

MIT, see [LICENSE](LICENSE). The firmware images also contain third-party
libraries under their own licenses, see the
[notices](src/balsick/nesso_companion/firmware/THIRD-PARTY-NOTICES.md).
