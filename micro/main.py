"""
Точка входа: Wi-Fi, веб-сервер в потоке, опрос датчиков (composition root).
"""
import gc
import time

from machine import I2C, Pin, SPI

import config
from app.domain.auto_temperature_controller import AutoTemperatureController
from app.domain.channel_controller import ChannelController
from app.domain.cycle_manager import CycleManager
from app.hardware.bme280_sensor import Bme280Sensor
from app.hardware.clock import NtpClock
from app.hardware.gpio_relay import GpioRelay
from app.hardware.thermocouple_sensor import ThermocoupleSensor
from app.network.reset_button import ResetButton
from app.network.wifi_manager import WifiManager
from app.runtime.memory_debug import debug_memory
from app.runtime.sensor_loop import SensorLoop
from app.runtime.sensor_state import SensorState
from app.storage.json_config_store import JsonConfigStore
from app.storage.relay_config_repository import RelayConfigRepository
from app.storage.wifi_config_repository import WifiConfigRepository
from app.web.handlers import antifreeze as antifreeze_h
from app.web.handlers import board_heating_relay as board_heating_relay_h
from app.web.handlers import system as system_h
from app.web.handlers import wifi as wifi_h
from app.web.http_server import HttpServer
from app.web.router import Router
from app.web.template_renderer import StreamingTemplateRenderer


def _build_channel(pin, settings, save_callback, label):
    relay = GpioRelay(pin, active_low=True)
    pin_label = "GPIO{}".format(pin)
    channel = ChannelController(relay, settings, save_callback, label, pin_label)
    channel.init_hardware()
    return channel


def main():
    gc.collect()
    clock = NtpClock()

    wifi_store = JsonConfigStore(config.WIFI_CONFIG_PATH)
    wifi_repo = WifiConfigRepository(wifi_store)
    wifi = WifiManager(wifi_repo)
    reset_btn = ResetButton(wifi_repo=wifi_repo)

    debug_memory("до init_wifi")
    print("\nИнициализация Wi-Fi...")
    reset_btn.check_boot_long_press()
    wifi.start(on_fail_start_ap=True)
    time.sleep(2)
    debug_memory("после init_wifi")

    if not wifi.wlan_ap.active():
        print("\nПервичная синхронизация времени по NTP...")
        try:
            clock.sync()
        except Exception as e:
            print("Ошибка первичной NTP-синхронизации: {}".format(e))
    else:
        print(
            "\nAP-режим: пропуск NTP-синхронизации (нет интернета). "
            "Синхронизация будет выполнена после подключения к Wi-Fi."
        )

    relay_store = JsonConfigStore(config.RELAY_CONFIG_PATH)
    relay_repo = RelayConfigRepository(relay_store)
    settings = relay_repo.load()

    def save_relays():
        relay_repo.save(settings)

    bh_channel = _build_channel(
        config.BOARD_HEATING_RELAY_PIN,
        settings.board_heating,
        save_relays,
        "обогрева платы",
    )
    af_channel = _build_channel(
        config.ANTIFREEZE_RELAY_PIN,
        settings.antifreeze,
        save_relays,
        "антифриза",
    )

    bh_cycle = CycleManager(clock, bh_channel)
    bh_auto = AutoTemperatureController(bh_channel, bh_cycle)
    af_cycle = CycleManager(clock, af_channel)
    af_auto = AutoTemperatureController(af_channel, af_cycle)

    state = SensorState()
    renderer = StreamingTemplateRenderer()
    router = Router()
    ctx = {
        "wifi": wifi,
        "wifi_repo": wifi_repo,
        "bh_channel": bh_channel,
        "bh_cycle": bh_cycle,
        "bh_auto": bh_auto,
        "af_channel": af_channel,
        "af_cycle": af_cycle,
        "af_auto": af_auto,
        "state": state,
        "renderer": renderer,
        "clock": clock,
    }
    system_h.register(router, ctx)
    wifi_h.register(router, ctx)
    board_heating_relay_h.register(router, ctx)
    antifreeze_h.register(router, ctx)

    http = HttpServer(router, wifi, reset_btn)
    http.start_in_thread()

    print("\nИнициализация I2C шины........")
    i2c = I2C(
        0,
        scl=Pin(config.I2C_SCL, Pin.OPEN_DRAIN, Pin.PULL_UP),
        sda=Pin(config.I2C_SDA, Pin.OPEN_DRAIN, Pin.PULL_UP),
        freq=100000,
    )
    print("Поиск устройств на I2C шине:", [hex(d) for d in i2c.scan()])

    climate = None
    try:
        climate = Bme280Sensor(i2c)
        print("Датчик BME280 инициализирован успешно")
    except Exception as e:
        print("Ошибка инициализации датчика: {}".format(e))
        print("Продолжаем работу без датчика...")

    time.sleep(2)
    debug_memory("до SPI")

    print("\nИнициализация SPI шины для MAX31855...")
    spi = SPI(
        1,
        baudrate=5000000,
        polarity=0,
        phase=0,
        sck=Pin(config.SPI_SCK),
        miso=Pin(config.SPI_MISO),
    )
    thermo = None
    try:
        thermo = ThermocoupleSensor(spi, config.SPI_CS)
        print("Датчик MAX31855 инициализирован успешно")
        print(
            "Пины SPI: SCK=GPIO{}, MISO=GPIO{}, CS=GPIO{}".format(
                config.SPI_SCK, config.SPI_MISO, config.SPI_CS
            )
        )
    except Exception as e:
        print("Ошибка инициализации датчика MAX31855: {}".format(e))
        print("Продолжаем работу без датчика MAX31855...")

    time.sleep(2)
    debug_memory("после SPI")

    loop = SensorLoop(
        climate,
        thermo,
        bh_auto,
        bh_cycle,
        af_auto,
        af_cycle,
        state,
        clock,
        interval_s=50,
    )
    loop.run()


if __name__ == "__main__":
    main()
