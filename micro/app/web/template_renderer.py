"""Потоковый рендер HTML-шаблонов (совместимость с прежним render_template_smart)."""
import gc

from app.interfaces import ITemplateRenderer
from app.runtime.memory_debug import memory_tracker


class StreamingTemplateRenderer(ITemplateRenderer):
    @memory_tracker("render_template_smart")
    def render(self, template_name, replacements=None):
        try:
            gc.collect()
            print("[WEB] Загрузка: {}".format(template_name))
            template_path = "templates/{}.html".format(template_name)
            try:
                import os

                stat = os.stat(template_path)
                template_size = stat[6] if len(stat) > 6 else 0
            except (IndexError, OSError, AttributeError):
                template_size = 0
            print("[WEB] Размер шаблона: {} байт".format(template_size))
            if template_size > 20000:
                print("[WEB] ВНИМАНИЕ: большой шаблон!")
            CHUNK_SIZE = 512
            result_parts = []
            buffer = ""
            with open(template_path, "r") as f:
                while True:
                    chunk = f.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    buffer += chunk
                    while len(buffer) > CHUNK_SIZE or "}" in buffer:
                        end_pos = buffer.find("}")
                        if end_pos == -1:
                            break
                        start_pos = buffer.rfind("{", 0, end_pos)
                        if start_pos == -1:
                            result_parts.append(buffer[: end_pos + 1])
                            buffer = buffer[end_pos + 1 :]
                            continue
                        placeholder = buffer[start_pos : end_pos + 1]
                        result_parts.append(buffer[:start_pos])
                        placeholder_key = placeholder[1:-1]
                        if placeholder_key.startswith("INCLUDE:"):
                            component_name = placeholder_key[8:]
                            gc.collect()
                            component_path = "templates/components/{}.html".format(
                                component_name
                            )
                            try:
                                import os

                                with open(component_path, "r") as comp_f:
                                    comp_buffer = ""
                                    parts_count = 0
                                    while True:
                                        comp_chunk = comp_f.read(128)
                                        if not comp_chunk:
                                            break
                                        comp_buffer += comp_chunk
                                        while "}" in comp_buffer:
                                            ph_end = comp_buffer.find("}")
                                            ph_start = comp_buffer.rfind("{", 0, ph_end)
                                            if ph_start == -1:
                                                result_parts.append(
                                                    comp_buffer[: ph_end + 1]
                                                )
                                                parts_count += 1
                                                comp_buffer = comp_buffer[ph_end + 1 :]
                                                continue
                                            if ph_start > 0:
                                                result_parts.append(comp_buffer[:ph_start])
                                                parts_count += 1
                                            ph_key = comp_buffer[ph_start + 1 : ph_end]
                                            if replacements and ph_key in replacements:
                                                result_parts.append(str(replacements[ph_key]))
                                            else:
                                                result_parts.append(
                                                    comp_buffer[ph_start : ph_end + 1]
                                                )
                                            parts_count += 1
                                            comp_buffer = comp_buffer[ph_end + 1 :]
                                            if parts_count % 15 == 0:
                                                gc.collect()
                                    if comp_buffer:
                                        result_parts.append(comp_buffer)
                                gc.collect()
                            except Exception as e:
                                print(
                                    "Ошибка загрузки компонента {}: {}".format(
                                        component_name, e
                                    )
                                )
                                result_parts.append(placeholder)
                            gc.collect()
                        elif replacements and placeholder_key in replacements:
                            result_parts.append(str(replacements[placeholder_key]))
                        else:
                            result_parts.append(placeholder)
                        buffer = buffer[end_pos + 1 :]
                        if len(result_parts) % 10 == 0:
                            gc.collect()
                    del chunk
                    gc.collect()
            if buffer:
                result_parts.append(buffer)
            result_parts = [p for p in result_parts if p]
            total_size = sum(len(part) for part in result_parts)
            print(
                "[WEB] Рендеринг завершен. Части: {} шт, общий размер: {} байт".format(
                    len(result_parts), total_size
                )
            )
            print("[MEM] Свободно памяти: {} байт".format(gc.mem_free()))
            return result_parts
        except Exception as e:
            print("[WEB] Ошибка render_template_smart: {}".format(e))
            import sys

            try:
                sys.print_exception(e)
            except Exception:
                pass
            return None
