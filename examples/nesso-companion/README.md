# Nesso N1 Companion

The reference app of the `balsick:nesso_companion` brick. It registers everything
the brick can do with an **Arduino Nesso N1** and mirrors it on a web page.

![The web page of the app, with a Nesso N1 streaming](assets/img/webui.png)

## Run it

1. Flash the Nesso as described in the README of the brick.
2. Start the app and open `http://<board-ip>:7000`.
3. Pick the board on the Nesso's screen. The page turns green and the values
   start to move.

Run one companion app at a time: they all use port 8077.

## What it registers

| | |
| --- | --- |
| Sensors | accelerometer and gyroscope at 20 Hz, pitch and roll at 10 Hz, battery level and voltage at 1 Hz |
| Buttons | `button_1` and `button_2`, all actions |
| Modulinos | `knob/press`, `knob/rotate`, all `buttons` and `movement` events, `distance` in mm |
| Modulino output | Pixels, driven by Distance as a proximity bar, from the Nesso's screen or from the web page |
| Screen widgets | `board`, `uptime`, `browsers`, `ping`, `stream`, `brightness`, `slide` and the controls of the LEDs |

The page has four panels: the **handshake** the board sent, live **motion**, a
mirror of the **Nesso screen** and an **event log**.

## Good to know

- Without Modulinos their callbacks stay quiet. Plug one in and it is picked up
  within about 3 seconds.
- `GET /api/state` returns the state of the link, with the last value of every
  sensor.
- `GET /api/pixels/test` runs a sweep over the LEDs of a Modulino Pixels.
