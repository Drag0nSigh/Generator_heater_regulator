"""Общая регистрация HTTP-маршрутов для одного реле-канала.

Используется и для board_heating_relay, и для relay_antifreeze — оба канала
имеют одинаковый API (status/on/off, auto/*, time_cycles, test_temp_check).
"""
from app.web.form_parser import parse_form_data
from app.web.response import send_json_response


def _plain_text(body, status="200 OK"):
    response = "HTTP/1.1 {}\r\n".format(status)
    response += "Content-Type: text/plain; charset=utf-8\r\n\r\n"
    response += body
    return response.encode("utf-8")


def register_channel_routes(router, prefix, channel, cycle, api_log_label):
    """Регистрирует стандартный набор маршрутов под /{prefix}/...
    api_log_label — что писать в логи API (например, board_heating_relay)."""

    def handle_status(sock, addr, request_str):
        json_data = '{"state":' + ("true" if channel.is_on() else "false") + "}"
        send_json_response(sock, json_data)

    def handle_on(sock, addr, request_str):
        if channel.settings.auto_mode:
            sock.send(
                _plain_text(
                    "Ручное управление заблокировано: включен автоматический режим",
                    "403 Forbidden",
                )
            )
            return
        if channel.set_state(True, manual=True):
            sock.send(_plain_text("OK"))
        else:
            sock.send(
                _plain_text(
                    "Ошибка включения реле {}".format(channel.label),
                    "500 Internal Server Error",
                )
            )

    def handle_off(sock, addr, request_str):
        if channel.settings.auto_mode:
            sock.send(
                _plain_text(
                    "Ручное управление заблокировано: включен автоматический режим",
                    "403 Forbidden",
                )
            )
            return
        if channel.set_state(False, manual=True):
            sock.send(_plain_text("OK"))
        else:
            sock.send(
                _plain_text(
                    "Ошибка выключения реле {}".format(channel.label),
                    "500 Internal Server Error",
                )
            )

    def handle_auto_status(sock, addr, request_str):
        status = channel.auto_status()
        json_data = (
            '{"autoMode":'
            + ("true" if status["autoMode"] else "false")
            + ',"tempOn":'
            + str(status["tempOn"])
            + ',"tempOff":'
            + str(status["tempOff"])
            + "}"
        )
        print("[API] /{}/auto/status: {}".format(api_log_label, json_data))
        send_json_response(sock, json_data)

    def handle_auto_enable(sock, addr, request_str):
        if channel.set_auto_mode(True):
            sock.send(_plain_text("OK"))
        else:
            sock.send(
                _plain_text(
                    "Ошибка включения автоматического режима",
                    "500 Internal Server Error",
                )
            )

    def handle_auto_disable(sock, addr, request_str):
        if channel.set_auto_mode(False):
            sock.send(_plain_text("OK"))
        else:
            sock.send(
                _plain_text(
                    "Ошибка выключения автоматического режима",
                    "500 Internal Server Error",
                )
            )

    def handle_auto_settings(sock, addr, request_str):
        form_data = parse_form_data(request_str)
        temp_on = form_data.get("tempOn", "")
        temp_off = form_data.get("tempOff", "")
        if not temp_on or not temp_off:
            sock.send(_plain_text("Не указаны значения температуры", "400 Bad Request"))
            return
        try:
            temp_on_f = float(temp_on)
            temp_off_f = float(temp_off)
        except ValueError:
            sock.send(_plain_text("Неверный формат данных", "400 Bad Request"))
            return
        if channel.set_temp_settings(temp_on_f, temp_off_f):
            sock.send(_plain_text("OK"))
        else:
            sock.send(_plain_text("Неверные значения температуры", "400 Bad Request"))

    def handle_time_cycles_get(sock, addr, request_str):
        tc = channel.time_cycles_status()
        json_data = (
            '{"timeFirstCool":'
            + str(tc["timeFirstCool"])
            + ',"timeMainCool":'
            + str(tc["timeMainCool"])
            + ',"timeHeat":'
            + str(tc["timeHeat"])
            + "}"
        )
        send_json_response(sock, json_data)

    def handle_time_cycles_post(sock, addr, request_str):
        form_data = parse_form_data(request_str)
        t1 = form_data.get("timeFirstCool", "")
        t2 = form_data.get("timeMainCool", "")
        t3 = form_data.get("timeHeat", "")
        if t1 == "" and t2 == "" and t3 == "":
            sock.send(
                _plain_text("Не указаны значения времени циклов", "400 Bad Request")
            )
            return
        t1 = t1 if t1 != "" else "0"
        t2 = t2 if t2 != "" else "0"
        t3 = t3 if t3 != "" else "0"
        if channel.set_time_cycles(t1, t2, t3):
            sock.send(_plain_text("OK"))
        else:
            sock.send(
                _plain_text(
                    "Неверные значения (должны быть >= 0)", "400 Bad Request"
                )
            )

    def handle_test_temp_check(sock, addr, request_str):
        cycle.transition_to_temp_check()
        sock.send(_plain_text("temp_check запущен"))

    base = "/{}".format(prefix)
    router.register("GET", base + "/status", handle_status)
    router.register("POST", base + "/on", handle_on)
    router.register("POST", base + "/off", handle_off)
    router.register("GET", base + "/auto/status", handle_auto_status)
    router.register("POST", base + "/auto/enable", handle_auto_enable)
    router.register("POST", base + "/auto/disable", handle_auto_disable)
    router.register("POST", base + "/auto/settings", handle_auto_settings)
    router.register("GET", base + "/time_cycles", handle_time_cycles_get)
    router.register("POST", base + "/time_cycles", handle_time_cycles_post)
    router.register("GET", base + "/test_temp_check", handle_test_temp_check)
