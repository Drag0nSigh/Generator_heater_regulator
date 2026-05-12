"""Маршруты: /, /index.html, /sensor, /system/time, /system/ntp_sync."""
import sys

from app.runtime.memory_debug import memory_tracker
from app.web.response import send_html_parts, send_json_response


def _json_escape(s):
    s = str(s)
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    return s


@memory_tracker("get_html_config_page")
def _html_config(renderer):
    html = renderer.render("wifi_settings", None)
    if html:
        return html
    return renderer.render("error", None) or [
        "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
    ]


@memory_tracker("get_html_main_page")
def _html_main(renderer, state, clock):
    try:
        current_time = clock.now_ms()
        replacements = {
            "TEMPERATURE": str(round(state.temperature, 1)),
            "HUMIDITY": str(round(state.humidity, 1)),
            "SERVER_TIME": str(current_time),
            "LAST_UPDATE_TIME": str(state.last_update),
            "TZ_OFFSET_S": str(getattr(clock, "tz_offset_s", 0)),
        }
        html = renderer.render("home", replacements)
        if html:
            return html
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]
    except Exception as e:
        print("Ошибка в get_html_main_page: {}".format(e))
        try:
            sys.print_exception(e)
        except Exception:
            pass
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]


def register(router, ctx):
    wifi = ctx["wifi"]
    renderer = ctx["renderer"]
    state = ctx["state"]
    clock = ctx["clock"]

    def handle_index(sock, addr, request_str):
        if wifi.wlan_ap.active():
            html_parts = _html_config(renderer)
        else:
            html_parts = _html_main(renderer, state, clock)
        send_html_parts(sock, html_parts)

    def handle_sensor(sock, addr, request_str):
        json_data = (
            '{"temperature":'
            + str(round(state.temperature, 1))
            + ',"humidity":'
            + str(round(state.humidity, 1))
            + ',"lastUpdate":'
            + str(state.last_update)
            + "}"
        )
        send_json_response(sock, json_data)

    def _time_payload():
        synced = bool(getattr(clock, "is_synced", lambda: False)())
        now_s = clock.now_s()
        last_sync = getattr(clock, "last_sync_epoch_s", lambda: 0)()
        tz = getattr(clock, "tz_offset_s", 0)
        err = getattr(clock, "last_error", lambda: "")()
        fmt = getattr(
            clock,
            "format_local",
            lambda t=None: "—",
        )
        return (
            '{"synced":' + ("true" if synced else "false")
            + ',"now":"' + _json_escape(fmt(now_s)) + '"'
            + ',"lastSync":"' + _json_escape(fmt(last_sync) if last_sync else "—") + '"'
            + ',"epochSec":' + str(int(now_s))
            + ',"lastSyncSec":' + str(int(last_sync))
            + ',"tzOffsetSec":' + str(int(tz))
            + ',"error":"' + _json_escape(err or "") + '"'
            + "}"
        )

    def handle_time(sock, addr, request_str):
        send_json_response(sock, _time_payload())

    def handle_ntp_sync(sock, addr, request_str):
        if not hasattr(clock, "sync"):
            response = (
                "HTTP/1.1 501 Not Implemented\r\n"
                "Content-Type: application/json; charset=utf-8\r\n\r\n"
                '{"success":false,"error":"NTP не поддерживается этим устройством"}'
            )
            sock.send(response.encode("utf-8"))
            return
        ok = False
        try:
            ok = clock.sync()
        except Exception as e:
            print("Ошибка ручной NTP-синхронизации: {}".format(e))
            try:
                sys.print_exception(e)
            except Exception:
                pass
        payload = _time_payload()
        # Добавим поле success в начало результата.
        payload = '{"success":' + ("true" if ok else "false") + "," + payload[1:]
        send_json_response(sock, payload)

    router.register("GET", "/", handle_index)
    router.register("GET", "/index.html", handle_index)
    router.register("GET", "/sensor", handle_sensor)
    router.register("GET", "/system/time", handle_time)
    router.register("POST", "/system/ntp_sync", handle_ntp_sync)
