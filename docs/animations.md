# Animations
<!-- agent-hint
covers: the animation base class, its movement methods, the ready animations and cellular automata
source: ovos_mark1/faceplate/__init__.py, ovos_mark1/faceplate/animations.py, ovos_mark1/faceplate/cellular_automaton.py
generated: no
verify: python3 docs/check_examples.py
see: faceplate.md
-->

This page shows how to make moving pictures on the mouth. An animation is a grid that changes itself one frame at a time.

## Your own animation

Subclass `FacePlateAnimation` and define `animate()`. A loop over the object calls `animate()` and then gives you the frame.

```python
from time import sleep

from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate import FacePlateAnimation


class Sweep(FacePlateAnimation):
    def __init__(self, bus=None):
        super().__init__(bus=bus)
        for row in self.grid:
            row[0] = 1

    def animate(self):
        self.scroll_right()


for frame in Sweep(bus=get_mycroft_bus()):
    frame.display(invert=False, clear="True")
    sleep(0.5)
```

The loop ends when the animation calls `stop()`. `Sweep` does not call it, so press Ctrl+C.

`run()` is the other way to drive an animation. It calls `animate()` and then your `callback` until `stop()`. A `delay` below 0.4 seconds becomes 0.4 seconds.

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate.animations import FallingDots

dots = FallingDots(bus=get_mycroft_bus())
dots.run(delay=0.5,
         callback=lambda frame: frame.display(invert=False, clear="True"))
```

Keep `daemonic=False`, the default. With `daemonic=True`, `run()` stops the animation as soon as it returns.

## Movement methods

| Methods | Content that leaves the grid |
| :--- | :--- |
| `scroll_up()`, `scroll_down()`, `scroll_left()`, `scroll_right()`, `move_right()` | Comes back on the other side |
| `move_up()`, `move_down()`, `move_left()` | Is lost, and zeros come in |

## Ready animations

These classes are in `ovos_mark1.faceplate.animations`. Each one also takes `bus`, and most take a start `grid`.

<!-- table: animations -->
| Class | What it does |
| :--- | :--- |
| `HorizontalScroll(direction='right')` | Scrolls the grid to one side. Base class. |
| `VerticalScroll(direction='up')` | Scrolls the grid up or down. Base class. |
| `LeftRight(direction='right', start='left')` | Moves the content from side to side. `start` has no effect. Base class. |
| `UpDown(direction='up')` | Moves the content up and down. Base class. |
| `CollisionBox(horizontal_direction=None, vertical_direction=None)` | Moves the content and turns it at the edges. With no direction, content away from the edges does not move. Base class. |
| `SquareWave(direction='r', frequency=3, amplitude=4)` | A square wave that scrolls. `amplitude` is 2, 4 or 6. Show it with `display(clear="True")`, without `invert=False`. |
| `StrayDot(start_x=None, start_y=None, horizontal_direction=None, vertical_direction=None)` | One dot that bounces. A start of 0 gives a random position. |
| `ParticleBox(n_particles=5)` | 1 to 10 particles that bounce and collide |
| `FallingDots(n=10)` | Dots that fall. `n` is 1 to 31 and limits the number of dots. Each frame adds one dot at most, so the mouth shows 8 dots at most. |
| `StraightParticleShooter(period=None)` | A moving emitter that shoots dots to the right |

The base classes that bounce read the content differently. `UpDown` and `CollisionBox` move pixels of value 1 on a field of 0. `LeftRight` moves pixels of value 0 on a `FaceplateGrid`. To move a ready icon, put the icon class first and the movement second. `HorizontalScroll` and `VerticalScroll` move every ready icon. `LeftRight` moves only `HeartIcon`, `HollowHeartIcon`, `SkullIcon` and `DeadFishIcon`. The background of each other icon touches both side edges, so `LeftRight` does not move it. `UpDown` moves only `CloudyIcon` and `SnowIcon`. `CollisionBox` moves only the 8 weather icons, from `SunnyIcon` to `WindIcon`. Give it a `horizontal_direction` to move all of them.

```python
from time import sleep

from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate.animations import LeftRight
from ovos_mark1.faceplate.icons import HeartIcon


class MovingHeart(HeartIcon, LeftRight):
    pass


for frame in MovingHeart(bus=get_mycroft_bus()):
    frame.display(clear="True")
    sleep(0.5)
```

## Cellular automata

These classes are in `ovos_mark1.faceplate.cellular_automaton`. They include Conway's Game of Life (`GoL`), Langton's ant and one-dimension automata.

<!-- table: automata -->
| Class | What it does |
| :--- | :--- |
| `GoL(entropy=0)` | Game of Life. An empty grid starts with random pixels. `entropy` random pixels get a random value in each frame. |
| `LangtonsAnt(ants=1, continuous=True, gen_reverse=False)` | Langton's ant. With `continuous`, an ant wraps at an edge. |
| `SpaceInvader` | Game of Life with a start picture |
| `LangtonsLineDisplacer(x=None, y=None, continuous=True)` | One ant that starts in the row above a line |
| `LangtonsAntsOscillator(x=None, y=None)` | Two ants |
| `LangtonsAntsOscillator2(x=None, y=None)` | Two ants, other start directions |
| `LangtonsAntsOscillator3(x=None, y=None)` | Two ants, other start directions |
| `LangtonsAntsOscillator4(x=None, y=None)` | Two ants, other start directions |
| `LangtonsAntsOscillator5(x=None, y=None)` | Two ants, other start directions |
| `LangtonsAntTrail(x=None, y=None)` | An ant and a reverse ant |
| `LangtonsAntDotTransporter(x=None, y=None)` | An ant and a reverse ant with two start dots. Give `x` from 0 to 30. Without `x`, the class takes a random column from 0 to 31, and column 31 raises `IndexError` ([issue 24](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/24)). |
| `ElementarAutomata(direction='u', idx=0, seed=None)` | One-dimension automaton. Base class: define `rule()`. |
| `SierpinskiTriangle(direction='u', seed=None)` | Draws a Sierpinski triangle |
| `Rule110(direction='u', seed=None)` | Elementary automaton rule 110 |

`GoL` stops when the picture is empty, or when it does not change and `entropy` is 0.

```python
from time import sleep

from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate.cellular_automaton import Rule110

for frame in Rule110(bus=get_mycroft_bus()):
    frame.display(invert=False, clear="True")
    sleep(0.5)
```

---
[← Prev](faceplate.md) · [Home](index.md) · [Next →](eyes.md)
