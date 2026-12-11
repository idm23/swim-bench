import math

from swim_bench.impact import (
    PadImpossible,
    PadRequirement,
    equivalent_drop_height,
    landing_peak_force,
    pad_requirement,
    peak_compression,
    rail_allowable_load,
)
from swim_bench.section import ChannelSection
from swim_bench.statics import Force, HandPull, LoadCase, analyse, convex_hull, edge_margins
from swim_bench.tower import PlanPoint, TowerGeometry, centre_of_mass, total_weight
from swim_bench.vectors import DOWN, Vec3


def close(a: float, b: float, rel: float = 1e-9) -> bool:
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-12)


SQUARE = (PlanPoint(-1.0, -1.0), PlanPoint(1.0, -1.0), PlanPoint(1.0, 1.0), PlanPoint(-1.0, 1.0))


def test_section_matches_catalogue() -> None:
    s = ChannelSection()
    assert close(s.area, 0.555, 0.02)
    assert close(s.second_moment, 0.185, 0.05)
    assert close(s.section_modulus, 0.202, 0.05)
    assert close(12 * s.weight_per_inch, 1.90, 0.02)


def test_hull_drops_interior_points() -> None:
    hull = convex_hull([*SQUARE, PlanPoint(0.0, 0.0), PlanPoint(0.5, -0.2)])
    assert set(hull) == set(SQUARE)


def test_weight_at_centre_is_stable_everywhere() -> None:
    margins = edge_margins([Force("w", Vec3(0.0, 5.0, 0.0), DOWN.scale(10.0))], SQUARE)
    assert all(m.overturning == 0.0 and close(m.stabilizing, 10.0) for m in margins)


def test_push_against_block_matches_hand_calculation() -> None:
    # 10 lb weight at the centre of a 2 x 2 base, pushed sideways by 4 lb at height 3:
    # about the far edge, overturning 4 * 3 = 12, stabilizing 10 * 1 = 10.
    forces = [Force("w", Vec3(0.0, 1.0, 0.0), DOWN.scale(10.0)), Force("push", Vec3(0.0, 3.0, 0.0), Vec3(4.0, 0, 0))]
    worst = min(edge_margins(forces, SQUARE), key=lambda m: m.safety_factor)
    assert worst.start.x == worst.end.x == 1.0
    assert close(worst.safety_factor, 10.0 / 12.0)


def test_forward_tip_limit_matches_closed_form() -> None:
    # Level pull, no frame weight: FS = (eta^3 + eta^4)(x_front - x_stack) / y_line about the front feet.
    tower = TowerGeometry()
    eta, h = 0.95, 24.0
    result = analyse(tower, LoadCase(h, HandPull(1.0)), include_frame_weight=False)
    front = [e for e in result.edges if e.start.x == e.end.x == tower.front_foot_x]
    assert len(front) == 1
    y_line = h + tower.exit_pulley_rise - tower.sheave_radius
    expected = (eta**3 + eta**4) * (tower.front_foot_x - tower.stack_x) / y_line
    assert close(front[0].safety_factor, expected)


def test_frame_weight_only_helps() -> None:
    tower = TowerGeometry()
    case = LoadCase(36.0, HandPull(25.0, 20.0, 25.0))
    with_weight = analyse(tower, case).worst_edge.safety_factor
    without = analyse(tower, case, include_frame_weight=False).worst_edge.safety_factor
    assert with_weight > without


def test_frame_weight_is_plausible() -> None:
    parts = TowerGeometry().frame_parts(24.0)
    assert 45.0 < total_weight(parts) < 75.0
    assert abs(centre_of_mass(parts).z) < 1e-9


def test_sudden_load_doubles_the_weight() -> None:
    assert close(landing_peak_force(50.0, 0.0, 1000.0), 100.0)


def test_pad_requirement_inverts_peak_force() -> None:
    req = pad_requirement(50.0, 15.5, 600.0)
    assert isinstance(req, PadRequirement)
    assert close(landing_peak_force(50.0, 15.5, req.max_stiffness), 600.0)
    assert close(peak_compression(50.0, 15.5, req.max_stiffness), req.compression)


def test_pad_impossible_below_twice_the_weight() -> None:
    assert isinstance(pad_requirement(50.0, 1.0, 90.0), PadImpossible)


def test_energy_balance_at_peak() -> None:
    w, h, k = 40.0, 10.0, 300.0
    d = peak_compression(w, h, k)
    assert close(w * (h + d), k * d**2 / 2)


def test_drop_height_from_speed() -> None:
    assert close(equivalent_drop_height(math.sqrt(2 * 386.09 * 12.0)), 12.0)


def test_rail_allowable_load_midspan() -> None:
    s = ChannelSection()
    assert close(rail_allowable_load(s, 20.0, 10.0), 4 * s.allowable_moment / 20.0)
