"""Автоматическое управление одним реле-каналом по температуре его датчика."""


class AutoTemperatureController:
    def __init__(self, channel, cycle_manager):
        self._channel = channel
        self._cycle = cycle_manager

    @property
    def label(self):
        return self._channel.label

    def check(self, sensor_temperature):
        s = self._channel.settings
        if not s.auto_mode:
            print(
                "[Авто/{}] Пропуск: автоматический режим выключен (t={:.2f} °C)".format(
                    self.label, sensor_temperature
                )
            )
            return
        if self._cycle.cycle_phase == "temp_check":
            print(
                "[Авто/{}] Пропуск: фаза 'temp_check' (t={:.2f} °C)".format(
                    self.label, sensor_temperature
                )
            )
            return
        relay_on = self._channel.is_on()
        print(
            "[Авто/{}] Проверка: t={:.2f} °C, реле={}, пороги: on<={}, off>={}".format(
                self.label,
                sensor_temperature,
                "включено" if relay_on else "выключено",
                s.temp_on,
                s.temp_off,
            )
        )
        if sensor_temperature <= s.temp_on and not relay_on:
            print(
                "[Авто/{}] t={:.2f} <= temp_on={} -> включаем реле".format(
                    self.label, sensor_temperature, s.temp_on
                )
            )
            self._channel.set_state(True, manual=False)
        elif sensor_temperature >= s.temp_off and relay_on:
            print(
                "[Авто/{}] t={:.2f} >= temp_off={} -> выключаем реле и запускаем 'Первое охлаждение'".format(
                    self.label, sensor_temperature, s.temp_off
                )
            )
            self._channel.set_state(False, manual=False)
            self._cycle.start_first_cooling()
        else:
            print(
                "[Авто/{}] Без изменений: температура в гистерезисе или состояние реле уже корректно".format(
                    self.label
                )
            )
