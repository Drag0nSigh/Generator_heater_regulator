"""Маршруты страницы реле обогрева платы (плюс канальные API через channel_routes)."""
import sys

from app.runtime.memory_debug import memory_tracker
from app.web.handlers.channel_routes import register_channel_routes
from app.web.response import send_html_parts

BASE = "board_heating_relay"
URL = "/" + BASE


@memory_tracker("get_html_board_heating_relay_page")
def _html_page(renderer, state, clock):
    try:
        current_time = clock.now_ms()
        replacements = {
            "TEMPERATURE": str(round(state.temperature, 1)),
            "HUMIDITY": str(round(state.humidity, 1)),
            "SERVER_TIME": str(current_time),
            "LAST_UPDATE_TIME": str(state.last_update),
            "RELAY_BASE_URL": URL,
        }
        html = renderer.render(BASE, replacements)
        if html:
            return html
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]
    except Exception as e:
        print("Ошибка в _html_page (board_heating_relay): {}".format(e))
        try:
            sys.print_exception(e)
        except Exception:
            pass
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]


def register(router, ctx):
    channel = ctx["bh_channel"]
    cycle = ctx["bh_cycle"]
    renderer = ctx["renderer"]
    state = ctx["state"]
    clock = ctx["clock"]

    def handle_page(sock, addr, request_str):
        parts = _html_page(renderer, state, clock)
        send_html_parts(sock, parts)

    router.register("GET", URL, handle_page)
    register_channel_routes(router, BASE, channel, cycle, BASE)
