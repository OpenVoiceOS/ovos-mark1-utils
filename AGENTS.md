# AGENTS.md: ovos-mark1-utils

A Python library for the faceplate and the eyes of the Mycroft Mark 1. It sends commands on the OVOS messagebus, or writes to the `mark1-faceplate` kernel driver.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_mark1/__init__.py` | `Mark1EnclosureAPI` and `enclosure_api(bus)`, which selects the backend |
| `ovos_mark1/sysfs.py` | `Mark1SysfsAPI`, the kernel driver backend |
| `ovos_mark1/faceplate/__init__.py` | `FaceplateGrid`, `FacePlateAnimation`, `BlackScreen` |
| `ovos_mark1/faceplate/icons.py` | Ready icons, as text pictures or firmware strings |
| `ovos_mark1/faceplate/animations.py` | Ready animations |
| `ovos_mark1/faceplate/cellular_automaton.py` | Game of Life, Langton's ant, elementary automata |
| `ovos_mark1/eyes/__init__.py` | `Eyes`, `Eye`, `EyePixel`. Imports `lingua_franca`. |
| `ovos_mark1/version.py` | The version that `setup.py` reads |
| `setup.py`, `requirements.txt` | Packaging and runtime dependencies |
| `tests/test_sysfs.py` | Tests of the kernel driver backend |
| `examples/` | Scripts that import `ovos_utils.enclosure`, which `ovos-utils` does not ship. They do not run. |
| `demo/` | Photo and videos of the hardware |
| `docs/` | User documentation. Start at `docs/index.md`. |

## Tests

`.github/workflows/tests.yml` runs on pull requests to `dev`. Locally:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest
.venv/bin/python -m pytest -q tests
```

The repository has no lint workflow. `python3 docs/check_examples.py` compares the documentation with the source. No workflow runs it.

## Rules

- `Mark1SysfsAPI` has the public methods of `EnclosureAPI`, with the same parameter names, except `set_bus` and `set_id`. A test enforces this.
- The tests compare the bytes that the sysfs backend writes with the values that the kernel driver accepts.
- `Mark1SysfsAPI` raises `NotImplementedError` for a method that needs OVOS services.
- Each class that takes a `bus` calls `enclosure_api(bus)`, so that both backends work.
- A new subpackage needs an entry in `packages` in `setup.py`.
- `.github/workflows/publish_pypi.yml` publishes from `dev` when a person starts it.
