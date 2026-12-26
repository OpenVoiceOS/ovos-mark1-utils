# ovos-mark1-utils
<!-- agent-hint
covers: what the library does, how to install it, a first example and the page list
source: setup.py, requirements.txt, ovos_mark1/faceplate/__init__.py, ovos_mark1/faceplate/icons.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This Python library draws on the face of the Mycroft Mark 1. The face has a mouth of 32x8 LEDs and two eye rings of 12 LEDs each. The library gives you pixel control, ready icons and animations. It sends its commands on the [OpenVoiceOS](https://github.com/OpenVoiceOS) messagebus. The import name is `ovos_mark1`.

![Mark 1 faceplate that shows the text JarbasAI on the mouth, with both eye rings lit](demo/86788719_10157996735085818_3139665318654246912_n.jpg)

## Install

```bash
uv pip install ovos-mark1-utils
```

The eye classes also need `ovos-lingua-franca`, which this package does not install ([issue 20](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/20)).

## Quickstart

Preview a ready icon in the terminal. This needs no Mark 1.

```python
from ovos_utils.fakebus import FakeBus
from ovos_mark1.faceplate.icons import MusicIcon

icon = MusicIcon(bus=FakeBus())
icon.print()  # each X is a pixel that display() lights
```

Show the same icon on a Mark 1 that runs OpenVoiceOS with [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1). Use plugin 0.1.6a1 or later, which is a prerelease. The stable release 0.1.3 does not load with `ovos-utils` 0.8.5 or later.

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate.icons import MusicIcon

icon = MusicIcon(bus=get_mycroft_bus())
icon.display(clear="True")
```

Pass `clear` as a string on the messagebus. The plugin fails on a boolean ([plugin issue 70](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/70)). [Connect to the faceplate](docs/connection.md) lists other limits of the plugin.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Connect to the faceplate](docs/connection.md) | The messagebus, the plugin versions that you need, and the enclosure API |
| [Draw on the mouth](docs/faceplate.md) | The pixel grid, your own icons and the ready icons |
| [Animations](docs/animations.md) | Your own frames, the ready animations and the cellular automata |
| [Control the eyes](docs/eyes.md) | Colours, looks, blinks and spins |
| [Kernel driver backend](docs/sysfs-backend.md) | Use without a messagebus, from the source of the `dev` branch |
| [OVOS technical manual: Mark 1](https://openvoiceos.github.io/beta-technical-manual/mark1/) | The Mark 1 in OpenVoiceOS |

## Related projects

- [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) receives the messages and drives the hardware.
- [mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) is a Linux kernel driver for the faceplate.
- [PHAL Mark 1 message specification](https://openvoiceos.github.io/message_spec/phal_mk1/) lists the bus messages.

## License

Apache License 2.0. See [LICENSE](LICENSE).
