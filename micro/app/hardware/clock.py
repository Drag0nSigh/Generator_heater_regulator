"""Системные часы (IClock).

SystemClock — голый time.time() (uptime/MP-эпоха без синхронизации).
NtpClock   — RTC, синхронизируемый по NTP. По умолчанию TZ = Москва (UTC+3).
"""
import time

try:
    import ntptime
except ImportError:
    ntptime = None

try:
    import _thread
    _make_lock = _thread.allocate_lock
except (ImportError, AttributeError):
    class _NoopLock:
        def acquire(self, *a, **kw):
            return True

        def release(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def _make_lock():
        return _NoopLock()

from app.interfaces import IClock


MOSCOW_TZ_OFFSET_S = 3 * 3600  # UTC+3, без DST


class SystemClock(IClock):
    def now_s(self):
        return time.time()

    def now_ms(self):
        return int(time.time() * 1000)


class NtpClock(IClock):
    """Часы с периодической синхронизацией по NTP.

    Хранит RTC устройства в UTC, локальное время = UTC + tz_offset_s.
    Синхронизируется по списку NTP-серверов с фолбэком.
    Интервал авто-синхронизации — 6 часов; кроме того есть metod sync()
    для ручной/принудительной синхронизации.
    """

    DEFAULT_HOSTS = ("pool.ntp.org", "time.google.com", "time.cloudflare.com")
    SYNC_INTERVAL_S = 6 * 3600
    FAIL_BACKOFF_MS = 60_000

    def __init__(self, tz_offset_s=MOSCOW_TZ_OFFSET_S, hosts=None):
        self._tz = int(tz_offset_s)
        self._hosts = tuple(hosts) if hosts else self.DEFAULT_HOSTS
        self._synced = False
        self._last_sync_epoch_s = 0
        self._last_attempt_ticks_ms = 0
        self._last_error = ""
        self._lock = _make_lock()

    def now_s(self):
        return time.time()

    def now_ms(self):
        return int(time.time() * 1000)

    @property
    def tz_offset_s(self):
        return self._tz

    def is_synced(self):
        return self._synced

    def last_sync_epoch_s(self):
        return self._last_sync_epoch_s

    def last_error(self):
        return self._last_error

    def format_local(self, t_s=None):
        if t_s is None or t_s <= 0:
            t_s = time.time()
        if t_s <= 0:
            return "—"
        try:
            tup = time.localtime(t_s + self._tz)
        except Exception:
            return "—"
        return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
            tup[0], tup[1], tup[2], tup[3], tup[4], tup[5]
        )

    def sync(self):
        """Принудительная синхронизация. True/False, ошибка — в last_error()."""
        with self._lock:
            self._last_attempt_ticks_ms = time.ticks_ms()
            if ntptime is None:
                self._last_error = "Модуль ntptime недоступен"
                print("[NTP] {}".format(self._last_error))
                return False
            for host in self._hosts:
                try:
                    ntptime.host = host
                    print("[NTP] Синхронизация с {}...".format(host))
                    ntptime.settime()
                    self._synced = True
                    self._last_sync_epoch_s = time.time()
                    self._last_error = ""
                    print(
                        "[NTP] Синхронизация успешна. Локальное время: {}".format(
                            self.format_local(self._last_sync_epoch_s)
                        )
                    )
                    return True
                except Exception as e:
                    self._last_error = "{}: {}".format(host, e)
                    print("[NTP] Ошибка с {}: {}".format(host, e))
            print("[NTP] Все NTP-серверы недоступны")
            return False

    def maybe_sync(self):
        """Синхронизировать, если интервал истёк или синка ещё не было.
        Возвращает True/False/None (None — не надо было пытаться сейчас)."""
        now_ticks = time.ticks_ms()
        if not self._synced:
            if (
                self._last_attempt_ticks_ms != 0
                and time.ticks_diff(now_ticks, self._last_attempt_ticks_ms)
                < self.FAIL_BACKOFF_MS
            ):
                return None
            return self.sync()
        if time.time() - self._last_sync_epoch_s >= self.SYNC_INTERVAL_S:
            return self.sync()
        return None
