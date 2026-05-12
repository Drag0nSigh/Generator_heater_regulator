"""BME280 как IClimateSensor."""
try:
    from lib import bme280
except ImportError:
    import bme280

from app.interfaces import IClimateSensor


class Bme280Sensor(IClimateSensor):
    def __init__(self, i2c):
        self._bme = bme280.BME280(i2c=i2c)

    def read(self):
        temperature, pressure, humidity = self._bme.read_compensated_data()
        pressure_hpa = pressure / 100.0
        return temperature, humidity, pressure_hpa
