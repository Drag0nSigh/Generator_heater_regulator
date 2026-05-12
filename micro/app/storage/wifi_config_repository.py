"""Репозиторий Wi-Fi credentials."""
class WifiCredentials:
    __slots__ = ("ssid", "password")

    def __init__(self, ssid, password):
        self.ssid = ssid
        self.password = password


class WifiConfigRepository:
    def __init__(self, store):
        self._store = store

    def load(self):
        data = self._store.read()
        if not data:
            return None, None
        return data.get("ssid"), data.get("password")

    def save(self, ssid, password):
        try:
            self._store.write({"ssid": ssid, "password": password})
            return True
        except Exception as e:
            print("Ошибка сохранения конфигурации: {}".format(e))
            return False

    def delete(self):
        return self._store.delete()
