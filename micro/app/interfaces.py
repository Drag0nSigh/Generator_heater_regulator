"""Контракты (duck-typing) для инверсии зависимостей."""


class IRelay:
    def turn_on(self):
        raise NotImplementedError

    def turn_off(self):
        raise NotImplementedError

    def is_on(self):
        raise NotImplementedError


class IClimateSensor:
    def read(self):
        """(temperature_c, humidity_pct, pressure_hpa) или исключение."""
        raise NotImplementedError


class ITemperatureSensor:
    def read(self):
        """(temperature_c | None, fault_str | None) — термопара."""
        raise NotImplementedError


class IClock:
    def now_s(self):
        raise NotImplementedError

    def now_ms(self):
        raise NotImplementedError


class IConfigStore:
    def read(self):
        raise NotImplementedError

    def write(self, data):
        raise NotImplementedError

    def delete(self):
        raise NotImplementedError


class ITemplateRenderer:
    def render(self, name, replacements=None):
        raise NotImplementedError
