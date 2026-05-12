"""Блокирующий HTTP-сервер в потоке (_thread)."""
import errno
import gc
import socket
import time

import config

from app.runtime.memory_debug import debug_memory
from app.web.request import parse_request


class HttpServer:
    def __init__(self, router, wifi_manager, reset_button):
        self._router = router
        self._wifi = wifi_manager
        self._reset = reset_button

    def _handle_request(self, client_socket, addr):
        import sys

        socket_closed = False
        try:
            request = b""
            client_socket.settimeout(1.0)
            while True:
                try:
                    chunk = client_socket.recv(1024)
                    if not chunk:
                        break
                    request += chunk
                    if len(chunk) < 1024:
                        break
                except Exception:
                    break
            method, path, request_str = parse_request(request)
            if method is None:
                return
            print("Запрос: {} {} от {}".format(method, path, addr[0]))
            if isinstance(request_str, bytes):
                request_str = request_str.decode("utf-8", errors="ignore")
            handler = self._router.match(method, path)
            if handler:
                handler(client_socket, addr, request_str)
            else:
                if method == "GET" or method == "POST":
                    response = "HTTP/1.1 404 Not Found\r\n\r\n"
                    client_socket.send(response.encode("utf-8"))
                else:
                    response = "HTTP/1.1 405 Method Not Allowed\r\n\r\n"
                    client_socket.send(response.encode("utf-8"))
        except Exception as e:
            error_msg = str(e)
            if (
                "ECONNABORTED" in error_msg
                or "ENOTCONN" in error_msg
                or "ETIMEDOUT" in error_msg
            ):
                pass
            else:
                if len(error_msg) > 200:
                    error_msg = error_msg[:200] + "..."
                print("Ошибка обработки запроса: {}".format(error_msg))
                try:
                    sys.print_exception(e)
                except Exception:
                    pass
            if not socket_closed:
                try:
                    client_socket.close()
                    socket_closed = True
                except Exception:
                    pass
        finally:
            if not socket_closed:
                try:
                    client_socket.close()
                except Exception:
                    pass

    def run(self):
        from app.runtime.memory_debug import print_memory_info

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        bind_ip = self._wifi.get_bind_address()
        server_socket.bind((bind_ip, config.HTTP_PORT))
        if self._wifi.wlan_ap.active():
            print("Веб-сервер запущен на http://192.168.4.1")
        else:
            print("Веб-сервер запущен на http://{}".format(bind_ip))
        server_socket.listen(5)
        server_socket.settimeout(0.5)
        button_was_pressed = False
        while True:
            try:
                client_socket, addr = server_socket.accept()
                client_socket.settimeout(None)
                self._handle_request(client_socket, addr)
            except OSError as e:
                if e.args[0] in (errno.EAGAIN, errno.ETIMEDOUT):
                    if self._reset.is_pressed():
                        if not button_was_pressed:
                            print_memory_info()
                            button_was_pressed = True
                        while self._reset.is_pressed():
                            time.sleep(0.1)
                    else:
                        button_was_pressed = False
                else:
                    error_msg = str(e)
                    if (
                        "ENOTCONN" not in error_msg
                        and "ECONNABORTED" not in error_msg
                        and "ETIMEDOUT" not in error_msg
                    ):
                        print("Ошибка сервера: {}".format(error_msg))
                time.sleep(0.05)
            except Exception as e:
                error_msg = str(e)
                if (
                    "ENOTCONN" not in error_msg
                    and "ECONNABORTED" not in error_msg
                    and "ETIMEDOUT" not in error_msg
                ):
                    print("Ошибка сервера: {}".format(error_msg))
                time.sleep(0.1)

    def start_in_thread(self):
        try:
            print("Сборка мусора до импорта _thread")
            gc.collect()
            print("Импортируем _thread")
            import _thread

            try:
                _thread.stack_size(16384)
                print("Стек потока: 16384 байт")
            except (AttributeError, OSError) as e:
                print("Ошибка при установке стека потока: {}".format(e))
            print("Запускаем веб-сервер в отдельном потоке")
            debug_memory("перед start_new_thread")
            _thread.start_new_thread(self.run, ())
            debug_memory("после start_new_thread")
            time.sleep(0.5)
            return True
        except Exception as e:
            print("Ошибка запуска веб-сервера в потоке: {}".format(e))
            return False
