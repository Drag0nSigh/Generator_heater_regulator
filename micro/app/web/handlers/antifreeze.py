"""Маршруты страницы «Обогрев антифриза» (плюс канальные API через channel_routes)."""
from app.runtime.memory_debug import memory_tracker
from app.web.handlers.channel_routes import register_channel_routes
from app.web.response import send_html_parts, send_json_response

BASE = "relay_antifreeze"
URL = "/" + BASE


@memory_tracker("get_html_relay_antifreeze_page")
def _html_page(renderer, state, clock):
    try:
        current_time = clock.now_ms()
        replacements = {
            "TEMPERATURE": str(round(state.temperature_thermocouple, 2)),
            "SERVER_TIME": str(current_time),
            "LAST_UPDATE_TIME": str(state.last_update_thermocouple),
            "RELAY_BASE_URL": URL,
        }
        html = renderer.render(BASE, replacements)
        if html:
            return html
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]
    except Exception as e:
        print("Ошибка в _html_page (relay_antifreeze): {}".format(e))
        return renderer.render("error", None) or [
            "<h1>Ошибка</h1><p>Не удалось загрузить шаблоны</p>"
        ]


def register(router, ctx):
    channel = ctx["af_channel"]
    cycle = ctx["af_cycle"]
    renderer = ctx["renderer"]
    state = ctx["state"]
    clock = ctx["clock"]

    def handle_page(sock, addr, request_str):
        parts = _html_page(renderer, state, clock)
        send_html_parts(sock, parts)

    def handle_sensor(sock, addr, request_str):
        json_data = (
            '{"temperature":'
            + str(round(state.temperature_thermocouple, 2))
            + ',"lastUpdate":'
            + str(state.last_update_thermocouple)
            + "}"
        )
        send_json_response(sock, json_data)

    router.register("GET", URL, handle_page)
    router.register("GET", "/relay2", handle_page)
    router.register("GET", URL + "/sensor", handle_sensor)
    register_channel_routes(router, BASE, channel, cycle, BASE)
