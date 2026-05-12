"""Маршрутизация HTTP: точное совпадение method + path."""
class Router:
    def __init__(self):
        self._routes = []

    def register(self, method, path, handler):
        self._routes.append((method, path, handler))

    def match(self, method, path):
        for m, p, h in self._routes:
            if m == method and p == path:
                return h
        return None
