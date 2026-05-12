"""Реле на GPIO (IRelay, active-low по умолчанию)."""
from machine import Pin

from app.interfaces import IRelay


class GpioRelay(IRelay):
    def __init__(self, pin_num, active_low=True):
        self._pin = Pin(pin_num, Pin.OUT)
        self._active_low = active_low
        self._on = False

    def turn_on(self):
        self._on = True
        if self._active_low:
            self._pin.value(0)
        else:
            self._pin.value(1)

    def turn_off(self):
        self._on = False
        if self._active_low:
            self._pin.value(1)
        else:
            self._pin.value(0)

    def is_on(self):
        return self._on

    def apply_state(self, on):
        """Восстановить состояние из конфига (как init_relay)."""
        if on:
            self.turn_on()
        else:
            self.turn_off()
