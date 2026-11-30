# High Speed Collision Detection in 2D Games

SWCON211 Project 2 · ZHENG DACHENG · 2024100232

A Pygame demonstration of discrete AABB versus Swept AABB. The project computes a translating rectangle's first inward contact with a static axis-aligned wall, then stops it at that position. Collision logic is implemented directly in `physics.py`; Pygame provides rendering and input.

## Run the Windows executable

1. Extract `dist/HighSpeedCollision_Windows.zip` completely.
2. Open the extracted folder and double-click `HighSpeedCollision.exe`.
3. Keep the `runtime` folder beside the executable and Python files. No Python installation is required for this Windows x64 bundle.

The bundle uses a small native launcher and a local Python/Pygame runtime. It is a folder distribution, so moving the EXE alone will not work. Python and Pygame license notices are included with the runtime.

## Run the source

Use Python 3.10 or later:

```console
python -m pip install -r requirements.txt
python main.py
```

The interactive application only needs Pygame. `record_avi.py` additionally needs Pillow when creating a new execution video; the provided video is already rendered.

## Controls

| Key | Action |
| --- | --- |
| 1-6 | Select a scenario |
| Space | Pause or resume |
| N | Pause and advance one physics update |
| R | Restart the current configuration |
| A | Automatically cycle scenarios |
| Up / Down | Increase / decrease speed |
| Left / Right | Decrease / increase wall thickness |
| [ / ] | Decrease / increase physics dt |
| Esc | Exit |

The display deliberately advances a physics update every 0.22 seconds to make tunneling visible. The physical displacement is still `velocity * physics_dt`, using the dt shown on screen. Display playback speed and physics dt are different quantities.

## Scenarios

1. Fast object and thin wall: discrete AABB misses; Swept AABB stops at contact.
2. Slower displacement per update: both methods detect; discrete response can stop inside the wall.
3. Clear path below the wall: neither method reports a collision.
4. Negative x movement: the swept method handles the opposite direction.
5. Diagonal movement: both axes contribute to the overlap interval.
6. Thicker wall: endpoint overlap catches a collision that thin-wall sampling missed.

## Reproduce validation

```console
python -m unittest -v test_physics
python benchmark.py
python main.py --smoke
```

`test_physics.py` has 17 test methods, including 6,000 seeded cases checked against an exact-rational inequality solver. `benchmark.py` produces a 1,200-case CSV and a JSON summary. Its accuracy grid has 600 positive and 600 negative cases. In the included run, the discrete baseline missed 222 positives; the swept method missed none and neither method produced a false positive. These results concern the tested cases, not every possible game scene.

Timing uses identical inputs, alternating method order, one warm-up batch and eight measured batches of 36,000 queries. Rendering and the reference oracle are excluded. Python call and return-object costs remain included. See `results/summary.json` for measured values and environment.

## Files

| File | Purpose |
| --- | --- |
| `physics.py` | Float AABB state, overlap, discrete baseline, swept detection and stop response |
| `main.py` | Interactive comparison and six scenarios |
| `test_physics.py` | Boundary tests and independent rational reference |
| `benchmark.py` | Reproducible accuracy and timing experiment |
| `docs/Project2_Report.pdf` | Four-page Korean report |
| `docs/Report_editable.html` | Editable report with embedded comparison image |
| `media/execution_demo.avi` | 36-second execution video rendered from actual Pygame frames |
| `dist/HighSpeedCollision_Windows.zip` | Standalone Windows x64 folder bundle |
| `EXPLAIN_CN.md` | Chinese explanation and presentation preparation |

## Contact convention and limits

AABB overlap requires positive area. Swept detection reports an inward contact at normalized time 0 or 1, but excludes parallel edge sliding and isolated corner grazing. Initial positive-area overlap is reported at t=0 with normal `(0, 0)` and is not corrected. An exact corner entry chooses the x normal deterministically.

The model uses linear translation of nonrotating boxes against static walls. It does not implement rotation, acceleration within an update, a general rigid-body solver, bounce, friction, sliding response, or dynamic-body collision. The optional `first_hit` utility scans multiple walls linearly; no broad-phase acceleration is claimed.

## References

- Pygame Rect documentation: https://www.pygame.org/docs/ref/rect.html
- Box2D collision concepts and time of impact: https://box2d.org/documentation/md_collision.html
- Python timing: https://docs.python.org/3/library/time.html

Box2D is a conceptual reference and is not imported or bundled.
