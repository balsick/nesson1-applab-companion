"""Nesso N1 Companion - use an Arduino Nesso N1 as a companion for this App.

Import the brick from the app's ``python/main.py``::

    from balsick.nesso_companion import NessoCompanion

    companion = NessoCompanion()
    companion.on("accelerometerX", my_callback)

See ``docs/API.md`` in the repository for the full API and the wire protocol.
"""

from .companion import Device, NessoCompanion
from .protocol import (
    ACCELEROMETER,
    BATTERY,
    BUTTON_ACTIONS,
    BUTTON_NAMES,
    DEFAULT_PORT,
    GYROSCOPE,
    ORIENTATION,
    PROTOCOL_VERSION,
    SENSOR_NAMES,
)

__all__ = [
    "ACCELEROMETER",
    "BATTERY",
    "BUTTON_ACTIONS",
    "BUTTON_NAMES",
    "DEFAULT_PORT",
    "GYROSCOPE",
    "ORIENTATION",
    "PROTOCOL_VERSION",
    "SENSOR_NAMES",
    "Device",
    "NessoCompanion",
]
