"""ChannelController — один реле-канал и его настройки (авто/пороги/циклы)."""


class ChannelController:
    """Бизнес-операции над одним реле-каналом.

    Зависимости: IRelay, ChannelSettings, save-callback. Channel ничего не знает
    про второй канал и про корневой RelaySettings.
    """

    def __init__(self, relay, settings, save_callback, label, pin_label=""):
        self._relay = relay
        self.settings = settings
        self._save = save_callback
        self._label = label
        self._pin_label = pin_label

    @property
    def label(self):
        return self._label

    def init_hardware(self):
        try:
            self._relay.apply_state(self.settings.relay_on)
            print(
                "Реле {} ({}): {}".format(
                    self._label,
                    self._pin_label,
                    "включено" if self.settings.relay_on else "выключено",
                )
            )
            return True
        except Exception as e:
            print("Ошибка инициализации реле {}: {}".format(self._label, e))
            return False

    def set_state(self, state, manual=True):
        try:
            if manual and self.settings.auto_mode:
                print(
                    "Ручное управление реле {} заблокировано: включен автоматический режим".format(
                        self._label
                    )
                )
                return False
            if state:
                self._relay.turn_on()
            else:
                self._relay.turn_off()
            self.settings.relay_on = state
            if manual:
                self.settings.auto_mode = False
                print(
                    "Реле {} {} вручную ({}), автоматический режим отключен".format(
                        self._label,
                        "включено" if state else "выключено",
                        self._pin_label,
                    )
                )
            else:
                print(
                    "Реле {} {} автоматически ({})".format(
                        self._label,
                        "включено" if state else "выключено",
                        self._pin_label,
                    )
                )
            self._save()
            return True
        except Exception as e:
            print("Ошибка управления реле {}: {}".format(self._label, e))
            return False

    def is_on(self):
        return self.settings.relay_on

    def set_auto_mode(self, enabled):
        self.settings.auto_mode = enabled
        print(
            "Автоматический режим реле {}: {}".format(
                self._label, "включен" if enabled else "выключен"
            )
        )
        self._save()
        return True

    def set_temp_settings(self, temp_on, temp_off):
        try:
            temp_on = float(temp_on)
            temp_off = float(temp_off)
            if temp_on >= temp_off:
                print(
                    "Ошибка: температура включения должна быть меньше температуры выключения"
                )
                return False
            self.settings.temp_on = temp_on
            self.settings.temp_off = temp_off
            print(
                "Настройки температуры реле {} обновлены: включение <= {}, выключение >= {}".format(
                    self._label, temp_on, temp_off
                )
            )
            self._save()
            return True
        except Exception as e:
            print("Ошибка установки настроек температуры: {}".format(e))
            return False

    def set_time_cycles(self, time_first, time_main, time_heat_min):
        try:
            t1 = float(time_first)
            t2 = float(time_main)
            t3 = float(time_heat_min)
            if t1 < 0 or t2 < 0 or t3 < 0:
                print("Ошибка: время циклов должно быть >= 0")
                return False
            self.settings.time_first_cool = t1
            self.settings.time_main_cool = t2
            self.settings.time_heat = t3
            self._save()
            print(
                "Время циклов реле {} обновлено: firstCool={}, mainCool={}, heat={} мин".format(
                    self._label, t1, t2, t3
                )
            )
            return True
        except (ValueError, TypeError):
            return False

    def auto_status(self):
        return {
            "autoMode": self.settings.auto_mode,
            "tempOn": self.settings.temp_on,
            "tempOff": self.settings.temp_off,
        }

    def time_cycles_status(self):
        return {
            "timeFirstCool": self.settings.time_first_cool,
            "timeMainCool": self.settings.time_main_cool,
            "timeHeat": self.settings.time_heat,
        }
