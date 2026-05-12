"""Главный цикл: BME280 → канал обогрева платы, MAX31855 → канал антифриза.

Каждый канал имеет независимую паузу опроса (CycleManager): пауза одного
канала никак не влияет на опрос датчика другого канала.
"""
import time


class SensorLoop:
    def __init__(
        self,
        climate_sensor,
        thermo_sensor,
        bh_auto,
        bh_cycle,
        af_auto,
        af_cycle,
        state,
        clock,
        interval_s=5,
    ):
        self._climate = climate_sensor
        self._thermo = thermo_sensor
        self._bh_auto = bh_auto
        self._bh_cycle = bh_cycle
        self._af_auto = af_auto
        self._af_cycle = af_cycle
        self._state = state
        self._clock = clock
        self._interval = interval_s

    def _poll_climate(self):
        if self._climate is None:
            print("Датчик BME280 не инициализирован")
            return
        if self._bh_cycle.is_sensor_polling_paused():
            return
        try:
            temperature, humidity, pressure = self._climate.read()
            pressure_hpa = pressure / 100.0
            self._state.temperature = temperature
            self._state.humidity = humidity
            self._state.last_update = self._clock.now_ms()
            if self._bh_cycle.cycle_phase == "temp_check":
                try:
                    self._bh_cycle.after_temp_check_poll(temperature)
                except Exception as e:
                    print(
                        "Ошибка after_temp_check_poll (обогрев платы): {}".format(e)
                    )
            else:
                try:
                    self._bh_auto.check(temperature)
                except Exception as e:
                    print(
                        "Ошибка автоматического управления реле обогрева платы: {}".format(
                            e
                        )
                    )
            print("=== BME280 ===")
            print("Температура: {:.1f} °C".format(temperature))
            print("Влажность: {:.1f} %".format(humidity))
            print("Давление: {:.1f} гПа".format(pressure_hpa))
        except Exception as e:
            print("Ошибка чтения BME280: {}".format(e))

    def _poll_thermocouple(self):
        if self._thermo is None:
            print("Датчик MAX31855 не инициализирован")
            return
        if self._af_cycle.is_sensor_polling_paused():
            return
        try:
            temp_tc, fault_str = self._thermo.read()
            if temp_tc is not None:
                self._state.temperature_thermocouple = temp_tc
                self._state.last_update_thermocouple = self._clock.now_ms()
                if self._af_cycle.cycle_phase == "temp_check":
                    try:
                        self._af_cycle.after_temp_check_poll(temp_tc)
                    except Exception as e:
                        print(
                            "Ошибка after_temp_check_poll (антифриз): {}".format(e)
                        )
                else:
                    try:
                        self._af_auto.check(temp_tc)
                    except Exception as e:
                        print(
                            "Ошибка автоматического управления реле антифриза: {}".format(
                                e
                            )
                        )
            print("=== MAX31855 ===")
            if temp_tc is not None:
                print("Температура термопары: {:.2f} °C".format(temp_tc))
            else:
                print("Температура термопары: ОШИБКА")
            if fault_str:
                print("Ошибка: {}".format(fault_str))
        except Exception as e:
            print("Ошибка чтения MAX31855: {}".format(e))

    def _ntp_tick(self):
        if not hasattr(self._clock, "maybe_sync"):
            return
        try:
            self._clock.maybe_sync()
        except Exception as e:
            print("Ошибка NTP maybe_sync: {}".format(e))

    def run(self):
        print(
            "\nНачало чтения данных датчиков (каждые {} сек)...".format(self._interval)
        )
        print("-" * 40)
        while True:
            try:
                self._poll_climate()
                self._poll_thermocouple()
                print("-" * 40)
            except Exception as e:
                print("Ошибка при чтении данных: {}".format(e))
            time.sleep(self._interval)