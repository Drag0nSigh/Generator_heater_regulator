"""Парсинг первой строки HTTP и тела."""


def parse_request(request_bytes):
    try:
        request_str = request_bytes.decode("utf-8")
        lines = request_str.split("\n")
        if len(lines) > 0:
            first_line = lines[0].strip().split()
            if len(first_line) >= 2:
                method = first_line[0]
                path = first_line[1]
                return method, path, request_str
    except Exception:
        pass
    return None, None, None
