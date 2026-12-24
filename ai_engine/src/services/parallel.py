from concurrent.futures import ThreadPoolExecutor


def parallel_map(function, items, workers=4):
    items = list(items)
    if len(items) < 2:
        return [function(item) for item in items]
    with ThreadPoolExecutor(max_workers=min(workers, len(items))) as pool:
        return list(pool.map(function, items))
