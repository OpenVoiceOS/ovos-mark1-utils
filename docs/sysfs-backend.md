# Kernel driver backend
<!-- agent-hint
covers: Mark1SysfsAPI, the backend that writes to the mark1-faceplate kernel driver
source: ovos_mark1/sysfs.py, ovos_mark1/__init__.py, tests/test_sysfs.py
generated: no
verify: python3 docs/check_examples.py
see: connection.md
-->

`Mark1SysfsAPI` writes the faceplate through the sysfs attributes of the `mark1-faceplate` kernel driver. It needs no OVOS messagebus. Use it for a script that runs on the Mark 1 itself.

## Install

The PyPI release 0.0.1 does not contain this backend. It is in the `dev` branch of the source:

```bash
git clone -b dev https://github.com/OpenVoiceOS/ovos-mark1-utils
uv pip install ./ovos-mark1-utils
```

## Use

Pass a `Mark1SysfsAPI` object where the library takes a `bus`. `Eyes`, `FaceplateGrid` and the animations accept it.

```python
from time import sleep

from ovos_mark1.sysfs import Mark1SysfsAPI
from ovos_mark1.faceplate.animations import ParticleBox

api = Mark1SysfsAPI()
api.eyes_color(0, 0, 255)

for frame in ParticleBox(bus=api):
    frame.display(invert=False)
    sleep(0.5)
```

To move a script from the messagebus, replace `get_mycroft_bus()` with `Mark1SysfsAPI()` and remove `clear="True"`. This backend raises `ValueError` for a string there.

`Mark1SysfsAPI(root="/sys")` takes the root of the sysfs tree. A test can point it at a fake tree.

The object has the public methods of `Mark1EnclosureAPI`, with the same parameters, except `set_bus` and `set_id`.

## Requirements

- The driver from [mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) is bound. The device is the first directory that matches `/sys/bus/serial/drivers/mark1-faceplate/serial*-0`. When no directory matches, the constructor raises `Mark1DriverNotFound`, a `FileNotFoundError` that names this path.
- Your user can write the attributes. The udev rule of the driver gives the group `gpio` write access. Add your user to `gpio`, then log in again. Without write access, a call raises `PermissionError` that names the group.
- `Eyes` also needs `ovos-lingua-franca`.

## Differences from the messagebus

These methods need OVOS services and raise `NotImplementedError`:

<!-- list: sysfs-unsupported -->
- `register`
- `system_mute`
- `system_unmute`
- `mouth_viseme`
- `mouth_display_png`
- `weather_display`
- `activate_mouth_events`
- `deactivate_mouth_events`

Values have these limits:

<!-- table: sysfs-limits -->
| Constant | Value | Effect |
| :--- | :--- | :--- |
| `MOUTH_TEXT_MAX` | 52 | A longer `mouth_text` raises `ValueError` |
| `LEVEL_MAX` | 30 | `eyes_brightness` limits the level to this value |
| `VOLUME_MAX` | 11 | `eyes_volume` limits the volume to this value |
| `SPIN_MAX_MS` | 600000 | `eyes_timed_spin` limits the time to this value |

- The driver accepts printable ASCII text only. An empty `mouth_text` resets the mouth.
- A colour value outside 0 to 255 raises `ValueError`.
- `eyes_timed_spin` with a length of `0` or `None` spins until the next eye command.
- `eyes_fill` limits the percentage to 0 to 100. The messagebus API raises `ValueError` for a value outside this range.
- `get_eyes_color` and `get_eyes_pixel_color` return the colours that this object wrote. They do not read the device. At the start, each pixel has the `pattern_color` of the driver.

## Use with OpenVoiceOS

The plugin `ovos-PHAL-plugin-mk1` writes to the same faceplate. Nothing coordinates two writers, so the last write wins. The plugin changes the mouth when it listens and when OpenVoiceOS speaks. Stop OpenVoiceOS, or stop the plugin, when a script must keep the faceplate.

---
[← Prev](eyes.md) · [Home](index.md)
