"""Reproducible accuracy grid and batched collision-query timing."""
import csv
import json
import platform
import statistics
from pathlib import Path
from time import perf_counter_ns
from physics import Box, discrete_hit, swept_aabb
from test_physics import exact_oracle


def cases():
    for speed in (300, 900, 1800, 3600, 7200):
        for thickness in (2, 8, 24):
            for hz in (120, 60, 30, 10):
                dt = 1 / hz
                for phase in (0.1, 0.3, 0.5, 0.7, 0.9):
                    for direction in (1, -1):
                        for crossing in (True, False):
                            distance = speed * dt
                            a = Box(0, 0, 20, 20)
                            gap = distance * phase
                            x = 20 + gap if direction == 1 else -gap - thickness
                            b = Box(x, -5 if crossing else 50, thickness, 30)
                            yield dict(speed=speed, thickness=thickness, hz=hz, dt=dt,
                                       phase=phase, direction=direction, crossing=crossing), a, (direction * distance, 0), b


def run(output='results'):
    dest = Path(output)
    dest.mkdir(exist_ok=True, parents=True)
    inputs = list(cases())
    rows = []
    for meta, a, delta, b in inputs:
        ref = exact_oracle(a, delta, b)
        d = discrete_hit(a, delta, b)
        s = swept_aabb(a, delta, b)
        rows.append(dict(meta, expected=ref is not None, discrete=d, swept=s is not None,
                         toi='' if s is None else s.time))
    totals = {}
    for name in ('discrete', 'swept'):
        totals[name] = dict(
            missed=sum(r['expected'] and not r[name] for r in rows),
            false_positive=sum(not r['expected'] and r[name] for r in rows),
            correct=sum(r['expected'] == r[name] for r in rows))
    # Each timing sample is one whole batch, not one noisy timer call.
    # Same geometry/order/repetitions; includes result object allocation.
    timing = {'discrete': [], 'swept': []}
    functions = {'discrete': discrete_hit, 'swept': swept_aabb}
    for round_index in range(9):
        order = ('discrete', 'swept') if round_index % 2 == 0 else ('swept', 'discrete')
        for name in order:
            start = perf_counter_ns()
            for _ in range(30):
                for _, a, delta, b in inputs:
                    functions[name](a, delta, b)
            elapsed = perf_counter_ns() - start
            if round_index:  # First round is warm-up.
                timing[name].append(elapsed / (30 * len(inputs)))
    summary = dict(total=len(rows), positives=sum(r['expected'] for r in rows),
                   negatives=sum(not r['expected'] for r in rows), totals=totals,
                   median_ns_per_query={k:round(statistics.median(v), 1) for k,v in timing.items()},
                   timing_samples_ns=timing,
                   environment=dict(python=platform.python_version(), platform=platform.platform(), machine=platform.machine()),
                   methodology='1200 single-update cases; 8 measured batches after 1 warm-up; 36000 queries per batch; rendering excluded')
    with (dest/'accuracy.csv').open('w', newline='', encoding='utf-8') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    (dest/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    run()
