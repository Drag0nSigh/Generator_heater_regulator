"""Кнопка сброса Wi-Fi (долгое удержание) и GPIO для опроса в цикле сервера."""
import time
import machine

from machine import Pin

import config


class ResetButton:
    def __init__(self, pin_num=None, wifi_repo=None, hold_s=None):
        pin_num = pin_num if pin_num is not None else config.RESET_BUTTON_PIN
        hold_s = hold_s if hold_s is not None else config.RESET_BUTTON_HOLD_TIME_S
        self._wifi_repo = wifi_repo
        self._hold_s = hold_s
        self.pin = Pin(pin_num, Pin.IN, Pin.PULL_UP)

    def check_boot_long_press(self):
        """При старте: удержание -> удалить Wi-Fi конфиг и перезагрузка."""
        if self.pin.value() != 0:
            return
        print(
            "Ожидание удержания {} сек для сброса конфигурации...".format(
                self._hold_s
            )
        )
        start_time = time.time()
        while self.pin.value() == 0:
            if time.time() - start_time >= self._hold_s:
                print("Сброс конфигурации Wi-Fi...")
                if self._wifi_repo:
                    self._wifi_repo.delete()
                time.sleep(1)
                print("Перезагрузка...")
                machine.reset()
            time.sleep(0.1)

    def is_pressed(self):
        return self.pin.value() == 0
