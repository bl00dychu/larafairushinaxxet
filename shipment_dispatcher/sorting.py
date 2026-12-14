"""Сортировка id по полям записей и бинарный поиск."""

KEYS = {"id", "date", "product", "volume", "destination", "transport", "status"}

def sort_ids(reg, ids, key="date", reverse=False):
    if key not in KEYS:
        raise ValueError(f"неизвестный ключ сортировки: {key!r}")
    return sorted(ids, key=lambda sid: reg.records[sid][key], reverse=reverse)

def sort_by_keys(reg, ids, *keys, reverse=False):
    """Сортировка по нескольким полям, id — последний тай-брейк(располож эл-тов). (ключ — кортеж(тапл-упорядожен послед-ность,неизмен) значений)
    чтобы при равных первых ключах порядок был детерминированным и после перезапуска. 
    Все ключи проверяются ДО начала сортировки."""
    for k in keys:
        if k not in KEYS:
            raise ValueError(f"неизвестный ключ сортировки: {k!r}")
    keys = list(keys)
    if "id" not in keys:
        keys.append("id")
    return sorted(ids, key=lambda sid: tuple(reg.records[sid][k] for k in keys),
                  reverse=reverse)

def binary_search(reg, sorted_ids, key, target):
    """Точный поиск в списке id (за O(log n)), отсортированном по key по возрастанию.
    Сортировка дат: лесикограф порядок == хронологич при фикс формате(date_fmt('YYYY-MM-DD')).
    При 'DD.MM.YYYY' ломается, sort_ids не проверяе, тк только про создании записи.
    Поиск по подстроке: не работает, тк поиск по части строки(не по полному знач), а бинарный поиск ищет точное совпадение, а не подстроку.
    """
    lo, hi = 0, len(sorted_ids) - 1 #lo-левая граница поиска, hi-правая граница
    while lo <= hi:
        mid = (lo + hi) // 2 #середина списка, mid-индекс середины
        value = reg.records[sorted_ids[mid]][key]
        if value == target: 
            return sorted_ids[mid]
        if value < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return None