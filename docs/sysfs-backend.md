# Direct backend for the kernel driver

`Mark1SysfsAPI` writes the faceplate through the sysfs attributes of the `mark1-faceplate` kernel driver. It has the same public methods as `Mark1EnclosureAPI`, but it needs no OVOS messagebus.

## When to use it

- A Python script runs on the Mark 1 without OVOS.
- A script needs no bus latency. Each call is one file write.

Use the default bus backend when OVOS runs on the device and other services also drive the faceplate.

## Use

Pass a `Mark1SysfsAPI` object where the library takes a `bus`. The classes `Eyes`, `FaceplateGrid` and all animations accept it.

```python
from ovos_mark1.sysfs import Mark1SysfsAPI
from ovos_mark1.faceplate.animations import ParticleBox

api = Mark1SysfsAPI()
api.eyes_color(0, 0, 255)
api.mouth_text("hello")

for faceplate in ParticleBox(bus=api):
    faceplate.display(invert=False)
```

To change an existing script, replace `get_mycroft_bus()` with `Mark1SysfsAPI()`.

`Mark1SysfsAPI(root="/sys")` takes the root of the sysfs tree. A test can point it at a fake tree.

## Requirements

- The driver `mark1-faceplate` from [mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) is bound. The device is the first directory that matches `/sys/bus/serial/drivers/mark1-faceplate/serial*-0`. When no directory matches, the constructor raises `Mark1DriverNotFound`, a `FileNotFoundError` that names this path.
- The user can write the attributes. The udev rule of the driver gives the group `gpio` write access. Add the user to `gpio`, then log in again. Without write access a call raises `PermissionError` that names the group.

## Limits

- Methods that need OVOS services raise `NotImplementedError`: `register`, `system_mute`, `system_unmute`, `mouth_viseme`, `mouth_display_png`, `weather_display`, `activate_mouth_events` and `deactivate_mouth_events`.
- `mouth_text` accepts up to 52 printable ASCII characters. A longer text raises `ValueError`. An empty text resets the mouth.
- A colour value outside 0 to 255 raises `ValueError`.
- `eyes_timed_spin` with a length of `0` or `None` spins until the next eye command.
- `eyes_fill` limits the percentage to 0 to 100. The bus API raises `ValueError` for a value above 100.
- The driver cannot read single pixels. `get_eyes_color` and `get_eyes_pixel_color` return the colours that the object wrote. At start, all pixels have the `pattern_color` of the driver.
- `Eyes` imports `lingua_franca`, which the package does not list as a dependency. Install it to use `Eyes`.

## Use with OVOS

The PHAL plugin `ovos-PHAL-plugin-mk1` writes the same attributes. Each write is atomic, but nothing coordinates two writers, so the last write wins. When OVOS runs, the plugin changes the eyes and the mouth for wake word, listening, speech and idle, and so it overwrites a script that runs at the same time. Stop OVOS, or stop the plugin, when a script must keep the faceplate.
