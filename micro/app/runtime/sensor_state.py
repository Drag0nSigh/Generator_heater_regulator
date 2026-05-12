"""Состояние датчиков для веб-интерфейса и JSON API."""


class SensorState:
    def __init__(self):
        self.temperature = 0.0
        self.humidity = 0.0
        self.last_update = 0
        self.temperature_thermocouple = 0.0
        self.last_update_thermocouple = 0
