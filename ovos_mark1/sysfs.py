"""Direct backend for the ``mark1-faceplate`` kernel driver, without a messagebus."""
import os
import time
from glob import glob

DRIVER_PATH = "bus/serial/drivers/mark1-faceplate"
DEVICE_GLOB = "serial*-0"
EYE_PIXELS = 24
MOUTH_TEXT_MAX = 52
LEVEL_MAX = 30
VOLUME_MAX = 11
FILL_MAX = 23
SPIN_MAX_MS = 600000


def _hex(r, g, b):
    if not all(0 <= v <= 255 for v in (r, g, b)):
        raise ValueError(f"colour values must be between 0-255: {(r, g, b)}")
    return f"{r:02x}{g:02x}{b:02x}"


class Mark1DriverNotFound(FileNotFoundError):
    """The ``mark1-faceplate`` driver is not bound to a serial device."""


class Mark1SysfsAPI:
    """Same public methods as ``Mark1EnclosureAPI``; writes the driver's sysfs attributes.

    Pass an instance as the ``bus`` argument of ``Eyes``, ``FaceplateGrid``
    and the animations to run them without a messagebus.
    """

    def __init__(self, root="/sys"):
        pattern = os.path.join(root, DRIVER_PATH, DEVICE_GLOB)
        devices = sorted(p for p in glob(pattern) if os.path.isdir(p))
        if not devices:
            raise Mark1DriverNotFound(
                f"mark1-faceplate driver not found: no directory matches {pattern}")
        self.device_dir = devices[0]
        self._pixels = [self._read_color()] * EYE_PIXELS

    def _read_color(self):
        with open(os.path.join(self.device_dir, "pattern_color")) as f:
            value = int(f.read().strip(), 16)
        return value >> 16, value >> 8 & 255, value & 255

    def _set(self, attribute, value):
        path = os.path.join(self.device_dir, attribute)
        try:
            with open(path, "w") as f:
                f.write(f"{value}\n")
        except PermissionError as e:
            raise PermissionError(
                f"cannot write {path}: add the user to the group gpio "
                "(the udev rule of the driver gives it write access)") from e

    @staticmethod
    def _unsupported(name):
        raise NotImplementedError(f"{name} needs the OVOS messagebus and PHAL plugin")

    # general
    def register(self, skill_id=""):
        self._unsupported("register")

    def reset(self):
        self.eyes_reset()
        self.mouth_reset()

    def system_reset(self):
        self._set("reset", 1)

    def system_mute(self):
        self._unsupported("system_mute")

    def system_unmute(self):
        self._unsupported("system_unmute")

    def system_blink(self, times):
        for _ in range(int(times)):
            self._set("eyes", "blink b")
            time.sleep(0.4)

    # eyes
    def eyes_on(self):
        self._set("pattern", "solid")

    def eyes_off(self):
        self._set("pattern", "off")

    def eyes_blink(self, side):
        self._set("eyes", f"blink {side}")

    def eyes_narrow(self):
        self._set("eyes", "narrow")

    def eyes_look(self, side):
        self._set("eyes", f"look {side}")

    def eyes_color(self, r=255, g=255, b=255):
        self._set("pattern_color", _hex(r, g, b))
        self._set("pattern", "solid")
        self._pixels = [(r, g, b)] * EYE_PIXELS

    def eyes_setpixel(self, idx, r=255, g=255, b=255):
        if not 0 <= idx < EYE_PIXELS:
            raise ValueError(f"idx ({idx}) must be between 0-{EYE_PIXELS - 1}")
        self._set("pixel", f"{idx} {_hex(r, g, b)}")
        self._pixels[idx] = (r, g, b)

    def eyes_fill(self, percentage):
        amount = round(FILL_MAX * min(max(percentage, 0), 100) / 100)
        self._set("eyes", f"fill {amount}")

    def eyes_brightness(self, level=30):
        level = min(max(int(level), 0), LEVEL_MAX)
        self._set("pattern_brightness", round(level * 255 / LEVEL_MAX))

    def eyes_reset(self):
        self._set("pattern", "solid")

    def eyes_spin(self):
        self._set("eyes", "spin")

    def eyes_timed_spin(self, length):
        # the driver refuses "spin 0"; a bare "spin" turns until the next eye command
        self._set("eyes", f"spin {min(int(length), SPIN_MAX_MS)}" if length else "spin")

    def eyes_volume(self, volume):
        self._set("eyes", f"volume {min(max(int(volume), 0), VOLUME_MAX)}")

    def get_eyes_color(self):
        """The colours this object wrote last; the driver cannot read single pixels."""
        return list(self._pixels)

    def get_eyes_pixel_color(self, idx):
        if not 0 <= idx < EYE_PIXELS:
            raise ValueError(f"idx ({idx}) must be between 0-{EYE_PIXELS - 1}")
        return self._pixels[idx]

    # mouth
    def mouth_reset(self):
        self._set("mouth", "reset")

    def mouth_talk(self):
        self._set("mouth", "talk")

    def mouth_think(self):
        self._set("mouth", "think")

    def mouth_listen(self):
        self._set("mouth", "listen")

    def mouth_smile(self):
        self._set("mouth", "smile")

    def mouth_text(self, text=""):
        if not text:  # the driver refuses an empty text
            self.mouth_reset()
            return
        if len(text) > MOUTH_TEXT_MAX:
            raise ValueError(f"text is longer than {MOUTH_TEXT_MAX} characters")
        self._set("mouth_text", text)

    def mouth_display(self, img_code="", x=0, y=0, refresh=True):
        self._set("mouth_icon", f"x={x},y={y},cP={int(refresh)},{img_code}")

    def mouth_viseme(self, start, viseme_pairs):
        self._unsupported("mouth_viseme")

    def mouth_display_png(self, image_absolute_path, invert=False, x=0, y=0, refresh=True):
        self._unsupported("mouth_display_png")

    def weather_display(self, img_code, temp):
        self._unsupported("weather_display")

    def activate_mouth_events(self):
        self._unsupported("activate_mouth_events")

    def deactivate_mouth_events(self):
        self._unsupported("deactivate_mouth_events")
