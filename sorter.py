PLACE_NAMES = {1: "1s", 10: "10s", 100: "100s", 1000: "1000s"}


def get_place_str(exp: int) -> str:
    return PLACE_NAMES.get(exp, f"{exp}s")


def radix_steps(initial_data: list[int]):

    arr     = list(initial_data)
    max_num = max(arr)
    exp     = 1
    pass_num = 0

    while max_num // exp > 0:
        pass_num += 1
        place_str = get_place_str(exp)

        yield {
            "kind":      "pass_start",
            "pass":      pass_num,
            "place_str": place_str,
            "exp":       exp,
        }

        buckets = [[] for _ in range(10)]
        for src_idx, val in enumerate(arr):
            digit = (val // exp) % 10
            buckets[digit].append(val)
            yield {
                "kind":    "distribute",
                "src_idx": src_idx,
                "val":     val,
                "digit":   digit,
                "exp":     exp,
                "buckets": [list(b) for b in buckets],
            }
        write   = 0
        placed  = []
        for digit, bucket in enumerate(buckets):
            for val in bucket:
                arr[write] = val
                placed.append(write)
                yield {
                    "kind":    "collect",
                    "dst_idx": write,
                    "val":     val,
                    "digit":   digit,
                    "exp":     exp,
                    "buckets": [list(b) for b in buckets],
                    "placed":  list(placed),
                    "arr":     list(arr),
                }
                write += 1

        yield {"kind": "pass_end", "arr": list(arr)}
        exp *= 10

    yield {"kind": "done", "arr": list(arr)}
