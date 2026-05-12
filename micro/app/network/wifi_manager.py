"""Управление STA/AP Wi-Fi."""
import network
import time

import config


class WifiManager:
    def __init__(self, wifi_repo):
        self._repo = wifi_repo
        self.wlan_sta = network.WLAN(network.STA_IF)
        self.wlan_ap = network.WLAN(network.AP_IF)

    def is_ap_active(self):
        return self.wlan_ap.active()

    def is_sta_connected(self):
        return self.wlan_sta.isconnected()

    def start_access_point(self):
        self.wlan_ap.active(True)
        self.wlan_ap.config(essid=config.AP_SSID, password=config.AP_PASSWORD)
        self.wlan_ap.ifconfig(("192.168.4.1", "255.255.255.0", "192.168.4.1", "8.8.8.8"))
        print("Точка доступа создана:")
        print("  Сеть Wi-Fi: {}".format(config.AP_SSID))
        print("  Пароль: {}".format(config.AP_PASSWORD))
        print("  IP адрес: 192.168.4.1")

    def connect_to_wifi(self, ssid, password, timeout=20):
        if not self.wlan_sta.isconnected():
            self.wlan_sta.active(True)
            self.wlan_sta.connect(ssid, password)
            print("Подключение к {}...".format(ssid))
            start_time = time.time()
            while not self.wlan_sta.isconnected() and (time.time() - start_time) < timeout:
                time.sleep(0.5)
                print(".", end="")
            print()
            if self.wlan_sta.isconnected():
                ip = self.wlan_sta.ifconfig()[0]
                print("Подключено!")
                print("=" * 50)
                print("Информация о подключении Wi-Fi:")
                print("  Сеть Wi-Fi: {}".format(ssid))
                print("  IP адрес: {}....".format(ip))
                print("=" * 50)
                return True
            print("Не удалось подключиться к {}".format(ssid))
            return False
        ip = self.wlan_sta.ifconfig()[0]
        print("Уже подключено к {}".format(ssid))
        print("  IP адрес: {}".format(ip))
        return True

    def start(self, on_fail_start_ap=True):
        """Загрузить конфиг, подключиться к STA или поднять AP."""
        print("=" * 50)
        print("ESP32 Wi-Fi настройка")
        print("=" * 50)
        ssid, password = self._repo.load()
        if ssid and password:
            print("Найдена сохраненная конфигурация для: {}".format(ssid))
            if self.connect_to_wifi(ssid, password):
                self.wlan_ap.active(False)
                return True
            if on_fail_start_ap:
                print("Не удалось подключиться. Запуск точки доступа...")
                self.start_access_point()
                return True
            return False
        print("Сохраненная конфигурация не найдена")
        self.start_access_point()
        return True

    def get_sta_ip(self):
        if self.wlan_sta.isconnected():
            return self.wlan_sta.ifconfig()[0]
        return None

    def get_bind_address(self):
        if self.wlan_ap.active():
            return "192.168.4.1"
        return self.get_sta_ip() or "0.0.0.0"
