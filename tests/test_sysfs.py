"""Bytes written to a fake sysfs tree.

The expected values come from the attribute documentation and store functions of
driver/mark1-faceplate.c in OpenVoiceOS/mycroft-mark1-dkms: colours as
"RRGGBB", pixels as "<index> RRGGBB", eye commands as "<name> <argument>",
mouth modes by name, brightness 0-255.
"""
import inspect
import os

import pytest
from ovos_bus_client.apis.enclosure import EnclosureAPI

from ovos_mark1 import Mark1EnclosureAPI, enclosure_api
from ovos_mark1.faceplate import BlackScreen
from ovos_mark1.sysfs import Mark1DriverNotFound, Mark1SysfsAPI

ATTRIBUTES = ("pattern", "pattern_color", "pattern_brightness", "eyes", "pixel",
              "reset", "mouth", "mouth_text", "mouth_icon")


@pytest.fixture
def device(tmp_path):
    device = tmp_path / "bus/serial/drivers/mark1-faceplate/serial0-0"
    device.mkdir(parents=True)
    for name in ATTRIBUTES:
        (device / name).write_text("")
    (device / "pattern_color").write_text("102030\n")
    return device


@pytest.fixture
def api(device, tmp_path):
    return Mark1SysfsAPI(root=str(tmp_path))


def written(device, name):
    return (device / name).read_bytes()


def test_missing_driver_names_the_path(tmp_path):
    with pytest.raises(Mark1DriverNotFound) as e:
        Mark1SysfsAPI(root=str(tmp_path))
    assert f"{tmp_path}/bus/serial/drivers/mark1-faceplate/serial*-0" in str(e.value)


def test_missing_driver_is_a_file_not_found_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        Mark1SysfsAPI(root=str(tmp_path))


def test_same_public_methods_as_the_bus_api():
    bus_methods = {n for n, _ in inspect.getmembers(EnclosureAPI, inspect.isfunction)
                   if not n.startswith("_")}
    sysfs_methods = {n for n, _ in inspect.getmembers(Mark1SysfsAPI, inspect.isfunction)
                     if not n.startswith("_")}
    assert bus_methods - sysfs_methods == {"set_bus", "set_id"}
    for name in bus_methods & sysfs_methods:
        bus_params = list(inspect.signature(getattr(EnclosureAPI, name)).parameters)
        sysfs_params = list(inspect.signature(getattr(Mark1SysfsAPI, name)).parameters)
        assert bus_params == sysfs_params, name


def test_eyes_color(api, device):
    api.eyes_color(255, 0, 16)
    assert written(device, "pattern_color") == b"ff0010\n"
    assert written(device, "pattern") == b"solid\n"


def test_eyes_color_default_is_white(api, device):
    api.eyes_color()
    assert written(device, "pattern_color") == b"ffffff\n"


def test_eyes_on_off_reset(api, device):
    api.eyes_off()
    assert written(device, "pattern") == b"off\n"
    api.eyes_on()
    assert written(device, "pattern") == b"solid\n"
    api.eyes_off()
    api.eyes_reset()
    assert written(device, "pattern") == b"solid\n"


def test_setpixel(api, device):
    api.eyes_setpixel(13, 1, 2, 255)
    assert written(device, "pixel") == b"13 0102ff\n"


def test_setpixel_rejects_index_out_of_range(api):
    with pytest.raises(ValueError):
        api.eyes_setpixel(24, 0, 0, 0)


def test_eyes_animations(api, device):
    api.eyes_blink("r")
    assert written(device, "eyes") == b"blink r\n"
    api.eyes_narrow()
    assert written(device, "eyes") == b"narrow\n"
    api.eyes_look("u")
    assert written(device, "eyes") == b"look u\n"
    api.eyes_spin()
    assert written(device, "eyes") == b"spin\n"
    api.eyes_timed_spin(2500)
    assert written(device, "eyes") == b"spin 2500\n"


def test_timed_spin_is_capped_at_the_driver_maximum(api, device):
    api.eyes_timed_spin(10 ** 9)
    assert written(device, "eyes") == b"spin 600000\n"


def test_eyes_fill_maps_percent_to_pixels(api, device):
    api.eyes_fill(100)
    assert written(device, "eyes") == b"fill 23\n"
    api.eyes_fill(0)
    assert written(device, "eyes") == b"fill 0\n"
    api.eyes_fill(50)
    assert written(device, "eyes") == b"fill 12\n"


def test_eyes_volume_is_capped_at_11(api, device):
    api.eyes_volume(4)
    assert written(device, "eyes") == b"volume 4\n"
    api.eyes_volume(30)
    assert written(device, "eyes") == b"volume 11\n"


def test_brightness_scales_level_30_to_255(api, device):
    api.eyes_brightness(30)
    assert written(device, "pattern_brightness") == b"255\n"
    api.eyes_brightness(15)
    assert written(device, "pattern_brightness") == b"128\n"
    api.eyes_brightness(0)
    assert written(device, "pattern_brightness") == b"0\n"


def test_system_reset_and_blink(api, device, monkeypatch):
    monkeypatch.setattr("ovos_mark1.sysfs.time.sleep", lambda s: None)
    api.system_reset()
    assert written(device, "reset") == b"1\n"
    api.system_blink(2)
    assert written(device, "eyes") == b"blink b\n"


@pytest.mark.parametrize("method,mode", [
    ("mouth_reset", "reset"), ("mouth_talk", "talk"), ("mouth_think", "think"),
    ("mouth_listen", "listen"), ("mouth_smile", "smile")])
def test_mouth_modes(api, device, method, mode):
    getattr(api, method)()
    assert written(device, "mouth") == f"{mode}\n".encode()


def test_mouth_text(api, device):
    api.mouth_text("hello world")
    assert written(device, "mouth_text") == b"hello world\n"


def test_mouth_text_over_the_limit_is_refused(api, device):
    api.mouth_text("x" * 52)
    with pytest.raises(ValueError):
        api.mouth_text("x" * 53)
    assert written(device, "mouth_text") == b"x" * 52 + b"\n"


def test_mouth_display_builds_the_firmware_icon_string(api, device):
    api.mouth_display("IBAAAAAAAAAAAAAAAA", 4, 1, False)
    assert written(device, "mouth_icon") == b"x=4,y=1,cP=0,IBAAAAAAAAAAAAAAAA\n"
    api.mouth_display("IBAAAAAAAAAAAAAAAA")
    assert written(device, "mouth_icon") == b"x=0,y=0,cP=1,IBAAAAAAAAAAAAAAAA\n"


def test_reset_resets_eyes_and_mouth(api, device):
    api.eyes_off()
    api.mouth_talk()
    api.reset()
    assert written(device, "pattern") == b"solid\n"
    assert written(device, "mouth") == b"reset\n"


def test_eye_color_readback(api):
    assert api.get_eyes_color() == [(0x10, 0x20, 0x30)] * 24
    api.eyes_setpixel(2, 9, 8, 7)
    assert api.get_eyes_pixel_color(2) == (9, 8, 7)
    assert api.get_eyes_pixel_color(3) == (0x10, 0x20, 0x30)
    api.eyes_color(1, 2, 3)
    assert api.get_eyes_color() == [(1, 2, 3)] * 24


@pytest.mark.parametrize("call", [
    lambda a: a.mouth_viseme(0, [(1, 100)]),
    lambda a: a.mouth_display_png("/x.png"),
    lambda a: a.weather_display(0, 20),
    lambda a: a.system_mute(),
    lambda a: a.activate_mouth_events(),
])
def test_bus_only_methods_say_so(api, call):
    with pytest.raises(NotImplementedError, match="messagebus"):
        call(api)


def test_write_permission_error_names_the_group(api, device):
    (device / "mouth").chmod(0o444)
    assert os.geteuid() != 0, "root ignores file modes"
    with pytest.raises(PermissionError, match="group gpio"):
        api.mouth_talk()


def test_enclosure_api_passes_the_sysfs_backend_through(api):
    assert enclosure_api(api) is api


def test_enclosure_api_wraps_a_bus():
    class Bus:
        pass

    assert isinstance(enclosure_api(Bus()), Mark1EnclosureAPI)


def test_faceplate_grid_draws_through_the_sysfs_backend(api, device):
    class Dot(BlackScreen):
        str_grid = "X" * 32 + "\n" + "X" * 32 + "\n" + "\n".join(["X" * 32] * 6)

    Dot(bus=api).display(invert=False)
    icon = written(device, "mouth_icon").decode()
    assert icon.startswith("x=0,y=0,cP=1,")
    assert icon.endswith("\n")


@pytest.mark.parametrize("length", [0, None])
def test_timed_spin_without_a_length_spins_until_the_next_command(api, device, length):
    api.eyes_timed_spin(length)
    assert written(device, "eyes") == b"spin\n"


def test_empty_mouth_text_resets_the_mouth(api, device):
    api.mouth_text()
    assert written(device, "mouth") == b"reset\n"


def test_colour_out_of_range_is_refused(api):
    with pytest.raises(ValueError):
        api.eyes_color(256, 0, 0)
    with pytest.raises(ValueError):
        api.eyes_setpixel(0, 0, -1, 0)
