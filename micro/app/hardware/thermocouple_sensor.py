"""MAX31855 как ITemperatureSensor."""
try:
    from lib.max31855 import MAX31855
except ImportError:
    from max31855 import MAX31855

from app.interfaces import ITemperatureSensor


class ThermocoupleSensor(ITemperatureSensor):
    def __init__(self, spi, cs_pin):
        self._chip = MAX31855(spi, cs_pin)

    def read(self):
        temp_tc, _temp_int, _fault, fault_str = self._chip.read()
        return temp_tc, fault_str
