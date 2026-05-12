"""Отладка памяти (кнопка BOOT в цикле accept)."""
import gc


def print_memory_info():
    gc.collect()
    alloc = gc.mem_alloc()
    free = gc.mem_free()
    total_heap = alloc + free
    print("")
    print("=" * 50)
    print("Данные по памяти (кнопка BOOT/GPIO0 на ESP32-S3)")
    print("=" * 50)
    print("  Heap MicroPython:")
    print("    Всего:    {} байт ({:.2f} КБ)".format(total_heap, total_heap / 1024))
    print("    Занято:   {} байт ({:.2f} КБ)".format(alloc, alloc / 1024))
    print("    Свободно: {} байт ({:.2f} КБ)".format(free, free / 1024))
    try:
        import esp32

        print("  Heap ESP-IDF (регионы):")
        for i, (total, free_bytes, largest, min_free) in enumerate(
            esp32.idf_heap_info(esp32.HEAP_DATA)
        ):
            used = total - free_bytes
            print(
                "    Регион {}: всего {} байт, занято {}, свободно {}, макс. блок {}".format(
                    i, total, used, free_bytes, largest
                )
            )
    except Exception:
        pass
    print("=" * 50)
    print("")


def memory_tracker(label=""):
    def decorator(func):
        def wrapper(*args, **kwargs):
            gc.collect()
            free_before = gc.mem_free()
            allocated_before = gc.mem_alloc()
            result = func(*args, **kwargs)
            gc.collect()
            free_after = gc.mem_free()
            allocated_after = gc.mem_alloc()
            delta_free = free_before - free_after
            delta_allocated = allocated_after - allocated_before
            print(
                "[MEM {}] Before: {} free, {} allocated".format(
                    label, free_before, allocated_before
                )
            )
            print(
                "[MEM {}] After:  {} free, {} allocated".format(
                    label, free_after, allocated_after
                )
            )
            print(
                "[MEM {}] Delta:  {} bytes used (free: -{}, allocated: +{})".format(
                    label, delta_free, delta_free, delta_allocated
                )
            )
            return result

        return wrapper

    return decorator


def debug_memory(label):
    gc.collect()
    alloc = gc.mem_alloc()
    free = gc.mem_free()
    total = alloc + free
    print(
        "[MEM {}] alloc={} ({:.1f} KB) free={} ({:.1f} KB) total={} ({:.1f} KB)".format(
            label, alloc, alloc / 1024, free, free / 1024, total, total / 1024
        )
    )
