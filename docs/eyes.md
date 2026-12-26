# Control the eyes
<!-- agent-hint
covers: the Eyes class, single pixels, single eyes and the known limits
source: ovos_mark1/eyes/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: connection.md
-->

This page shows how to set colours and move the eyes. Each eye is a ring of 12 LEDs.

## Example

Install the colour library with this package:

```bash
uv pip install ovos-mark1-utils ovos-lingua-franca
```

On the messagebus, `Eyes` also needs a prerelease of `ovos-PHAL-plugin-mk1`. See [Connect to the faceplate](connection.md).

```python
from lingua_franca.util.colors import Color
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.eyes import Eyes

eyes = Eyes(get_mycroft_bus())
eyes.change_color(Color.from_rgb(0, 0, 255))     # both eyes
eyes[0].change_color(Color.from_rgb(255, 0, 0))  # one pixel
eyes.look_left()
eyes.blink_once()
```

`change_color` needs a `Color` object. A colour name such as `"blue"` raises `AttributeError` ([issue 21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)).

`Eyes(bus=None, color=None)` reads the current colours when you create it, and writes them back to the pixels. Pass a `Color` as `color` to set both eyes after that.

## Pixels and single eyes

`eyes[0]` to `eyes[23]` are the pixels. `eyes.left` holds pixels 0 to 11 and `eyes.right` holds pixels 12 to 23. The firmware uses pixels 0 to 11 for the right eye. So the colour methods of `eyes.left` act on the right eye, and `eyes.left.blink_once()` blinks the left eye. `eyes.right` has the opposite fault ([issue 23](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/23)).

A single eye has `change_color`, `set_hue`, `set_saturation`, `set_luminance`, `on`, `off`, `blink_once`, `blink` and the three spin methods. Its `on()` and `off()` set the luminance of its pixels to 1 and 0.

## One command

<!-- table: eyes-once -->
| Method | Effect |
| :--- | :--- |
| `change_color(name)` | Sets both eyes to a `Color` |
| `sync_color()` | Reads the colours from the enclosure into the pixel objects |
| `update_color()` | Sends the colour of each pixel object |
| `set_hue(hue)` | Changes the hue of each pixel |
| `set_brightness(level)` | Sets the brightness, 1 to 30 |
| `on()` | Shows the eyes |
| `off()` | Hides the eyes |
| `reset()` | Restores the default state of the eyes |
| `narrow()` | Narrows the eyes |
| `look(side)` | Looks to `'r'`, `'l'`, `'u'`, `'d'` or `'c'` (crossed) |
| `look_right()` | Looks right |
| `look_left()` | Looks left |
| `look_up()` | Looks up |
| `look_down()` | Looks down |
| `cross()` | Crosses the eyes |
| `blink_once(side='b')` | Blinks `'r'`, `'l'` or `'b'` (both) |
| `blink_right_once()` | Blinks the right eye |
| `blink_left_once()` | Blinks the left eye |
| `spin()` | Rolls the eyes |
| `timed_spin(length)` | Rolls the eyes for `length` milliseconds |
| `fill_once(percent)` | Shows progress from 0 to 100 |

## Loops that do not return

Each method in this table is a loop. It runs until you stop the program or until it fails. To do other work at the same time, call it in a thread.

<!-- table: eyes-loops -->
| Method | Effect |
| :--- | :--- |
| `saturation_spin(speed=0.05)` | Turns a saturation gradient around the rings |
| `luminance_spin(speed=0.05)` | Turns a luminance gradient around the rings |
| `hue_spin(speed=0.05)` | Sets a hue gradient, then fails with `AttributeError` ([issue 22](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/22)). `eyes.left.hue_spin()` and `eyes.right.hue_spin()` do not have this fault. |
| `flash(speed=0.2)` | Switches the eyes on and off |
| `rainbow_flash(speed=0.2)` | Fails: it passes a colour name ([issue 21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)) |
| `beacon(speed=0.1)` | Changes the brightness up and down |
| `rainbow_beacon(speed=0.1)` | Fails after the first brightness cycle ([issue 21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)) |
| `blink(speed=0.5)` | Blinks both eyes |
| `blink_right(speed=0.5)` | Blinks the right eye |
| `blink_left(speed=0.5)` | Blinks the left eye |
| `blink_alternate(speed=0.5)` | Blinks one eye and then the other |
| `up_down(speed=0.8)` | Looks up and down |
| `left_right(speed=0.8)` | Looks left and right |
| `fill(speed=0.1)` | Fills the progress display up and down |
| `rainbow_fill(speed=0.1)` | Fails when the progress first reaches 100 ([issue 21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)) |

---
[← Prev](animations.md) · [Home](index.md) · [Next →](sysfs-backend.md)
