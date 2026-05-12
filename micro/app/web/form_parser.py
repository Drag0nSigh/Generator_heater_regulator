"""URL-decode и парсинг application/x-www-form-urlencoded."""
def url_decode(s):
    if not isinstance(s, str):
        s = str(s)
    s = s.replace("+", " ")
    result = ""
    i = 0
    while i < len(s):
        if s[i] == "%" and i + 2 < len(s):
            try:
                hex_val = s[i + 1 : i + 3]
                char_code = int(hex_val, 16)
                result += chr(char_code)
                i += 3
            except Exception:
                result += s[i]
                i += 1
        else:
            result += s[i]
            i += 1
    return result


def parse_form_data(request_str):
    data = {}
    try:
        if isinstance(request_str, bytes):
            request_str = request_str.decode("utf-8", errors="ignore")
        elif not isinstance(request_str, str):
            request_str = str(request_str)
        body_start = request_str.find("\r\n\r\n")
        if body_start == -1:
            body_start = request_str.find("\n\n")
        if body_start != -1:
            body_start += 4 if "\r\n\r\n" in request_str else 2
            form_data = request_str[body_start:].strip()
            pairs = form_data.split("&")
            for pair in pairs:
                if not pair:
                    continue
                if "=" in pair:
                    eq_pos = pair.find("=")
                    key_raw = pair[:eq_pos]
                    value_raw = pair[eq_pos + 1 :]
                    key = url_decode(key_raw)
                    value = url_decode(value_raw)
                    key = str(key) if not isinstance(key, str) else key
                    value = str(value) if not isinstance(value, str) else value
                    data[key] = value
    except Exception as e:
        print("Ошибка парсинга формы: {}".format(e))
        import sys

        try:
            sys.print_exception(e)
        except Exception:
            pass
    return data
