from ovos_bus_client.apis.enclosure import EnclosureAPI

from ovos_mark1.sysfs import Mark1SysfsAPI


class Mark1EnclosureAPI(EnclosureAPI):
    """ Mark1 enclosure, messagebus API"""


def enclosure_api(bus):
    """The API for a messagebus client, or ``bus`` itself when it is a ``Mark1SysfsAPI``."""
    return bus if isinstance(bus, Mark1SysfsAPI) else Mark1EnclosureAPI(bus)
