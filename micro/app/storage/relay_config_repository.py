"""Настройки реле и каналов автоматики (по одному набору на каждый канал)."""


class ChannelSettings:
    """Настройки одного реле-канала: состояние, авто-режим, пороги, циклы."""

    __slots__ = (
        "relay_on",
        "auto_mode",
        "temp_on",
        "temp_off",
        "time_first_cool",
        "time_main_cool",
        "time_heat",
    )

    def __init__(self, temp_on=28.5, temp_off=31.0):
        self.relay_on = False
        self.auto_mode = False
        self.temp_on = temp_on
        self.temp_off = temp_off
        self.time_first_cool = 0
        self.time_main_cool = 0
        self.time_heat = 0

    def to_dict(self):
        return {
            "state": self.relay_on,
            "autoMode": self.auto_mode,
            "tempOn": self.temp_on,
            "tempOff": self.temp_off,
            "timeFirstCool": self.time_first_cool,
            "timeMainCool": self.time_main_cool,
            "timeHeat": self.time_heat,
        }

    @classmethod
    def from_dict(cls, data, default_temp_on=28.5, default_temp_off=31.0):
        s = cls(default_temp_on, default_temp_off)
        if not isinstance(data, dict):
            return s
        s.relay_on = data.get("state", False)
        s.auto_mode = data.get("autoMode", False)
        s.temp_on = data.get("tempOn", default_temp_on)
        s.temp_off = data.get("tempOff", default_temp_off)
        s.time_first_cool = data.get("timeFirstCool", 0)
        s.time_main_cool = data.get("timeMainCool", 0)
        s.time_heat = data.get("timeHeat", 0)
        return s


class RelaySettings:
    """Корневой контейнер: два независимых канала."""

    __slots__ = ("board_heating", "antifreeze")

    def __init__(self):
        self.board_heating = ChannelSettings(temp_on=28.5, temp_off=31.0)
        self.antifreeze = ChannelSettings(temp_on=28.5, temp_off=31.0)

    def to_dict(self):
        return {
            "boardHeatingRelay": self.board_heating.to_dict(),
            "antifreezeRelay": self.antifreeze.to_dict(),
        }

    @classmethod
    def from_dict(cls, data):
        s = cls()
        s.board_heating = ChannelSettings.from_dict(
            data.get("boardHeatingRelay"), 28.5, 31.0
        )
        s.antifreeze = ChannelSettings.from_dict(
            data.get("antifreezeRelay"), 28.5, 31.0
        )
        return s


class RelayConfigRepository:
    def __init__(self, store):
        self._store = store

    def load(self):
        data = self._store.read()
        if not data:
            print("Конфигурация реле не найдена, используются значения по умолчанию")
            return RelaySettings()
        try:
            s = RelaySettings.from_dict(data)
            bh = s.board_heating
            af = s.antifreeze
            print(
                "Конфигурация реле загружена:\n"
                "  boardHeating: state={}, autoMode={}, tempOn={}, tempOff={}, timeFirstCool={}, timeMainCool={}, timeHeat={}\n"
                "  antifreeze:   state={}, autoMode={}, tempOn={}, tempOff={}, timeFirstCool={}, timeMainCool={}, timeHeat={}".format(
                    bh.relay_on,
                    bh.auto_mode,
                    bh.temp_on,
                    bh.temp_off,
                    bh.time_first_cool,
                    bh.time_main_cool,
                    bh.time_heat,
                    af.relay_on,
                    af.auto_mode,
                    af.temp_on,
                    af.temp_off,
                    af.time_first_cool,
                    af.time_main_cool,
                    af.time_heat,
                )
            )
            return s
        except Exception as e:
            print("Ошибка загрузки конфигурации реле: {}".format(e))
            return RelaySettings()

    def save(self, settings):
        try:
            data = settings.to_dict()
            bh = data.get("boardHeatingRelay", {})
            af = data.get("antifreezeRelay", {})
            print(
                "[Сохранение] relay_config.json:\n"
                "  boardHeating: keys={}, payload={}\n"
                "  antifreeze:   keys={}, payload={}".format(
                    sorted(bh.keys()), bh, sorted(af.keys()), af
                )
            )
            self._store.write(data)
            return True
        except Exception as e:
            print("Ошибка сохранения конфигурации реле: {}".format(e))
            import sys

            try:
                sys.print_exception(e)
            except Exception:
                pass
            return False
