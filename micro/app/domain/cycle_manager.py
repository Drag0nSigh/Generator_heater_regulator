"""Фазы цикла охлаждения/нагрева одного канала + пауза опроса его датчика."""
import time


class CycleManager:
    def __init__(self, clock, channel):
        self._clock = clock
        self._channel = channel
        self.cycle_phase = "normal"
        self.phase_ends_at = 0
        self.sensor_poll_paused_until = 0

    def _settings(self):
        return self._channel.settings

    @property
    def label(self):
        return self._channel.label

    def pause_sensor_polling(self, minutes):
        if minutes <= 0:
            self.sensor_poll_paused_until = 0
            return False
        self.sensor_poll_paused_until = time.time() + minutes * 60
        print(
            "[Сенсор/{}] Опрос приостановлен на {} мин до {}".format(
                self.label, minutes, self.sensor_poll_paused_until
            )
        )
        return True

    def resume_sensor_polling(self):
        self.sensor_poll_paused_until = 0
        print("[Сенсор/{}] Опрос возобновлён".format(self.label))
        return True

    def start_first_cooling(self):
        s = self._settings()
        if s.time_first_cool <= 0:
            return False
        self.cycle_phase = "first_cooling"
        self.phase_ends_at = time.time() + s.time_first_cool * 60
        self.sensor_poll_paused_until = self.phase_ends_at
        print(
            "[Цикл/{}] Фаза «Первого охлаждения» на {} мин до {}".format(
                self.label, s.time_first_cool, self.phase_ends_at
            )
        )
        return True

    def start_main_cooling(self):
        s = self._settings()
        if s.time_main_cool <= 0:
            return False
        self.cycle_phase = "main_cooling"
        self.phase_ends_at = time.time() + s.time_main_cool * 60
        self.sensor_poll_paused_until = self.phase_ends_at
        print(
            "[Цикл/{}] Фаза «Основного охлаждения» на {} мин до {}".format(
                self.label, s.time_main_cool, self.phase_ends_at
            )
        )
        return True

    def transition_to_temp_check(self):
        s = self._settings()
        self.cycle_phase = "temp_check"
        self.phase_ends_at = time.time() + s.time_heat * 60
        self._channel.set_state(True, manual=False)
        if s.time_heat * 60 > 5:
            self.sensor_poll_paused_until = self.phase_ends_at - 5
        else:
            self.sensor_poll_paused_until = 0
        print(
            "[Цикл/{}] Фаза «Проверки температуры» на {} мин, реле {} вкл".format(
                self.label, s.time_heat, self.label
            )
        )

    def after_temp_check_poll(self, temperature):
        s = self._settings()
        if self.cycle_phase != "temp_check":
            print(
                "[Цикл/{}] after_temp_check_poll пропущен: текущая фаза '{}'".format(
                    self.label, self.cycle_phase
                )
            )
            return
        print(
            "[Цикл/{}] Решение после 'Проверки температуры': t={:.2f} °C, пороги on<={}, off>={}".format(
                self.label, temperature, s.temp_on, s.temp_off
            )
        )
        if temperature > s.temp_on:
            print(
                "[Цикл/{}] t={:.2f} > temp_on={} -> запускаем 'Основное охлаждение'".format(
                    self.label, temperature, s.temp_on
                )
            )
            self.start_main_cooling()
        else:
            self.cycle_phase = "normal"
            self.sensor_poll_paused_until = 0
            print(
                "[Цикл/{}] t={:.2f} <= temp_on={} -> переход в обычный режим".format(
                    self.label, temperature, s.temp_on
                )
            )

    def is_sensor_polling_paused(self):
        now = time.time()
        s = self._settings()
        if self.cycle_phase == "first_cooling" or self.cycle_phase == "main_cooling":
            if now >= self.phase_ends_at:
                self.transition_to_temp_check()
            return True
        if self.cycle_phase == "temp_check":
            if s.time_heat * 60 <= 5:
                return False
            if now < self.phase_ends_at - 5:
                return True
            return False
        if self.sensor_poll_paused_until <= 0:
            return False
        if now >= self.sensor_poll_paused_until:
            self.sensor_poll_paused_until = 0
            print("[Сенсор/{}] Пауза опроса истекла, опрос возобновлён".format(self.label))
            return False
        return True
