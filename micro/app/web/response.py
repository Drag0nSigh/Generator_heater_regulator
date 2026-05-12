"""Отправка HTTP-ответов (HTML по частям, JSON, текст)."""
import gc


def send_html_parts(client_socket, html_parts):
    try:
        html_bytes_parts = []
        for part in html_parts:
            html_bytes_parts.append(part.encode("utf-8"))
            if len(html_bytes_parts) % 10 == 0:
                gc.collect()
        total_length = sum(len(b) for b in html_bytes_parts)
        headers = "HTTP/1.1 200 OK\r\n"
        headers += "Content-Type: text/html; charset=utf-8\r\n"
        headers += "Cache-Control: no-cache, no-store, must-revalidate\r\n"
        headers += "Pragma: no-cache\r\n"
        headers += "Expires: 0\r\n"
        headers += "Content-Length: {}\r\n\r\n".format(total_length)
        headers_bytes = headers.encode("utf-8")
        sent_headers = 0
        while sent_headers < len(headers_bytes):
            try:
                chunk = client_socket.send(headers_bytes[sent_headers:])
                if chunk == 0:
                    return False
                sent_headers += chunk
            except Exception as e:
                print("Ошибка при отправке заголовков: {}".format(e))
                return False
        for byte_part in html_bytes_parts:
            sent = 0
            while sent < len(byte_part):
                try:
                    chunk = client_socket.send(byte_part[sent:])
                    if chunk == 0:
                        return False
                    sent += chunk
                except Exception as e:
                    print("Ошибка при отправке HTML части: {}".format(e))
                    return False
            gc.collect()
        return True
    except Exception as e:
        print("Ошибка в send_html_parts: {}".format(e))
        return False


def send_json_response(client_socket, json_data):
    try:
        response = "HTTP/1.1 200 OK\r\n"
        response += "Content-Type: application/json\r\n"
        response += "Cache-Control: no-cache\r\n"
        response += "Content-Length: {}\r\n\r\n".format(len(json_data))
        response += json_data
        response_bytes = response.encode("utf-8")
        sent = 0
        while sent < len(response_bytes):
            try:
                chunk = client_socket.send(response_bytes[sent:])
                if chunk == 0:
                    return False
                sent += chunk
            except (OSError, Exception) as e:
                error_str = str(e)
                if any(
                    code in error_str
                    for code in ["113", "128", "116", "ECONNABORTED", "ENOTCONN", "ETIMEDOUT"]
                ):
                    return False
                return False
        return True
    except (OSError, Exception):
        return False


def send_raw_text(client_socket, text_bytes):
    sent = 0
    while sent < len(text_bytes):
        try:
            chunk = client_socket.send(text_bytes[sent:])
            if chunk == 0:
                return False
            sent += chunk
        except Exception:
            return False
    return True
