"""Маршруты: /wifi, POST /save, POST /reboot."""
import sys
import time

import machine

from app.runtime.memory_debug import memory_tracker
from app.web.form_parser import parse_form_data
from app.web.response import send_html_parts


@memory_tracker("get_html_wifi_page")
def _html_wifi(wifi, wifi_repo, renderer):
    try:
        ip = (
            wifi.wlan_sta.ifconfig()[0]
            if wifi.wlan_sta.isconnected()
            else "не подключено"
        )
        ssid = "неизвестно"
        try:
            if wifi.wlan_sta.isconnected():
                config_ssid, _ = wifi_repo.load()
                if config_ssid:
                    ssid = config_ssid
                else:
                    try:
                        ssid = wifi.wlan_sta.config("essid")
                    except Exception:
                        ssid = "неизвестно"
        except Exception:
            ssid = "неизвестно"
        replacements = {"SSID": ssid, "IP": ip}
        html = renderer.render("wifi", replacements)
        if html:
            return html
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]
    except Exception as e:
        print("Ошибка в get_html_wifi_page: {}".format(e))
        try:
            sys.print_exception(e)
        except Exception:
            pass
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]


def register(router, ctx):
    wifi = ctx["wifi"]
    wifi_repo = ctx["wifi_repo"]
    renderer = ctx["renderer"]

    def handle_wifi_get(sock, addr, request_str):
        parts = _html_wifi(wifi, wifi_repo, renderer)
        send_html_parts(sock, parts)

    def handle_save(sock, addr, request_str):
        form_data = parse_form_data(request_str)
        ssid = form_data.get("ssid", "")
        password = form_data.get("password", "")
        if ssid:
            if wifi_repo.save(ssid, password):
                response = "HTTP/1.1 200 OK\r\n"
                response += "Content-Type: text/plain; charset=utf-8\r\n\r\n"
                response += "Настройки успешно сохранены!"
            else:
                response = "HTTP/1.1 500 Internal Server Error\r\n"
                response += "Content-Type: text/plain; charset=utf-8\r\n\r\n"
                response += "Ошибка сохранения настроек"
        else:
            response = "HTTP/1.1 400 Bad Request\r\n"
            response += "Content-Type: text/plain; charset=utf-8\r\n\r\n"
            response += "SSID не может быть пустым"
        sock.send(response.encode("utf-8"))

    def handle_reboot(sock, addr, request_str):
        response_body = "Перезагрузка..."
        response = "HTTP/1.1 200 OK\r\n"
        response += "Content-Type: text/plain; charset=utf-8\r\n"
        response += "Connection: close\r\n"
        response += "Content-Length: {}\r\n\r\n".format(len(response_body))
        response += response_body
        try:
            response_bytes = response.encode("utf-8")
            sent = 0
            while sent < len(response_bytes):
                chunk = sock.send(response_bytes[sent:])
                if chunk == 0:
                    break
                sent += chunk
            time.sleep(0.5)
            sock.close()
        except Exception as e:
            print("Ошибка при отправке ответа: {}".format(e))
            try:
                sys.print_exception(e)
            except Exception:
                pass
            try:
                sock.close()
            except Exception:
                pass
        time.sleep(0.5)
        try:
            machine.reset()
        except Exception as e:
            print("Ошибка при вызове machine.reset(): {}".format(e))
            try:
                sys.print_exception(e)
            except Exception:
                pass
            try:
                machine.soft_reset()
            except Exception:
                pass

    router.register("GET", "/wifi", handle_wifi_get)
    router.register("POST", "/save", handle_save)
    router.register("POST", "/reboot", handle_reboot)
