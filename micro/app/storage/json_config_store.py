"""JSON-хранилище на файле (IConfigStore)."""
import json


class JsonConfigStore:
    def __init__(self, path):
        self._path = path

    def read(self):
        try:
            with open(self._path, "r") as f:
                return json.load(f)
        except OSError:
            return None
        except Exception:
            return None

    def write(self, data):
        with open(self._path, "w") as f:
            json.dump(data, f)
        try:
            with open(self._path, "r") as rf:
                content = rf.read()
            print("[Сохранение] {} ({} байт): {}".format(self._path, len(content), content))
        except Exception as e:
            print("[Сохранение] Проверка чтения {} не удалась: {}".format(self._path, e))
        return True

    def delete(self):
        import gc
        import os
        import time

        try:
            try:
                with open(self._path, "r") as f:
                    pass
            except OSError:
                return True
            os.remove(self._path)
            gc.collect()
            time.sleep(0.1)
            try:
                with open(self._path, "r") as f:
                    return False
            except OSError:
                pass
            return True
        except Exception as e:
            print("Ошибка при удалении конфигурации: {}".format(e))
            return False
