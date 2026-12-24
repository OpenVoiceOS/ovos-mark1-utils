# Draw on the mouth
<!-- agent-hint
covers: the pixel grid, custom icons, the FaceplateGrid methods and the ready icons
source: ovos_mark1/faceplate/__init__.py, ovos_mark1/faceplate/icons.py
generated: no
verify: python3 docs/check_examples.py
see: animations.md, connection.md
-->

This page shows how to make a picture for the mouth and how to show it. The mouth is a grid of 8 rows and 32 columns.

## Your own icon

Write the picture as text, one line for each row. Subclass `BlackScreen` to draw lit pixels with spaces on a field of `X`.

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate import BlackScreen


class PlusSign(BlackScreen):
    str_grid = """
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
XXXXXXXXXXXXXXX   XXXXXXXXXXXXXX
XXXXXXXXXXXXXXX   XXXXXXXXXXXXXX
XXXXXXXXXXXXX       XXXXXXXXXXXX
XXXXXXXXXXXXX       XXXXXXXXXXXX
XXXXXXXXXXXXX       XXXXXXXXXXXX
XXXXXXXXXXXXXXX   XXXXXXXXXXXXXX
XXXXXXXXXXXXXXX   XXXXXXXXXXXXXX
"""


icon = PlusSign(bus=get_mycroft_bus())
icon.print()                 # preview in the terminal
icon.display(clear="True")   # show on the Mark 1
```

The base class sets which characters light up under `display()`:

| Base class | Lit pixels |
| :--- | :--- |
| `BlackScreen` | Spaces |
| `FaceplateGrid` | Each character that is not a space |

A dot marks padding. The library also pads a row that is shorter than 32 characters. `display()` lights the padding with both base classes, so make each row 32 characters long.

Give a picture 5 to 8 rows. The encoder sends a wrong image for 4 rows or fewer.

## Pixel values

A grid holds 0 or 1 for each pixel. `grid[row][column]` reads or writes one pixel.

| Call | The pixel that lights |
| :--- | :--- |
| `display()` | value 0 |
| `display(invert=False)` | value 1 |

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate import FaceplateGrid

grid = FaceplateGrid(bus=get_mycroft_bus())  # all pixels are 0
grid[3][5] = 1
grid.display(invert=False, clear="True")     # one lit pixel
```

`print()` draws the value 0 as `X` and the value 1 as a space. `print(invert=True)` draws the value 1 as `X`.

## Methods

The arguments `clear`, `x_offset` and `y_offset` of `display()` go to the enclosure with the image. `clear` asks the enclosure to clear the mouth before it draws. On the messagebus, pass `"True"` or `"False"` as a string ([plugin issue 70](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/70)).

<!-- table: grid-methods -->
| Member | Effect |
| :--- | :--- |
| `height` | Number of rows |
| `width` | Length of the longest row |
| `display(invert=True, clear=True, x_offset=0, y_offset=0)` | Encodes the grid and shows it |
| `print(draw_padding=True, invert=False)` | Draws the grid in the terminal |
| `encode(invert=False)` | Returns the image string of the firmware |
| `decode(encoded, invert=False, pad=True)` | Loads an image string that has 8 rows |
| `from_string(str_grid)` | Loads a text picture |
| `to_string(draw_padding=False, invert=False)` | Returns the grid as text |
| `invert()` | Swaps the values 0 and 1 |
| `clear()` | Sets each pixel to 0 |
| `is_empty` | True when no pixel has the value 1 |
| `randomize(n=200)` | Writes a random value to a random pixel, `n` times |
| `insert(index, value)` | Inserts a row at position `index - 1` |

## Ready icons

The icons are in `ovos_mark1.faceplate.icons`. Show each one with the call in the last column. On the messagebus, add `clear="True"`.

<!-- table: icons -->
| Class | Base class | Show with |
| :--- | :--- | :--- |
| `MusicIcon` | `BlackScreen` | `display()` |
| `PlusIcon` | `BlackScreen` | `display()` |
| `HeartIcon` | `FaceplateGrid` | `display()` |
| `HollowHeartIcon` | `FaceplateGrid` | `display()` |
| `SkullIcon` | `FaceplateGrid` | `display()` |
| `DeadFishIcon` | `FaceplateGrid` | `display()` |
| `InfoIcon` | `BlackScreen` | `display()` |
| `ArrowLeftIcon` | `BlackScreen` | `display()` |
| `WarningIcon` | `BlackScreen` | `display()` |
| `CrossIcon` | `BlackScreen` | `display()` |
| `JarbasAI` | `BlackScreen` | `display()` |
| `SpaceInvader1` | `BlackScreen` | `display()` |
| `SpaceInvader2` | `BlackScreen` | `display()` |
| `SpaceInvader3` | `BlackScreen` | `display()` |
| `SpaceInvader4` | `BlackScreen` | `display()` |
| `Boat` | `BlackScreen` | `display()` |
| `SunnyIcon` | `FaceplateGrid` | `display(invert=False)` |
| `PartlyCloudyIcon` | `FaceplateGrid` | `display(invert=False)` |
| `CloudyIcon` | `FaceplateGrid` | `display(invert=False)` |
| `LightRainIcon` | `FaceplateGrid` | `display(invert=False)` |
| `RainIcon` | `FaceplateGrid` | `display(invert=False)` |
| `StormIcon` | `FaceplateGrid` | `display(invert=False)` |
| `SnowIcon` | `FaceplateGrid` | `display(invert=False)` |
| `WindIcon` | `FaceplateGrid` | `display(invert=False)` |

---
[← Prev](connection.md) · [Home](index.md) · [Next →](animations.md)
