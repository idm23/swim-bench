"""How hard the stack lands, and what the landing pad has to be.

The pad is modelled as a linear spring of stiffness k under a falling weight W dropped
from a height h above first contact. Energy balance at the deepest point, d:

    W (h + d) = k d^2 / 2   =>   F_peak = k d = W (1 + sqrt(1 + 2 h k / W))

With h = 0 (weight set down suddenly) that gives the classic 2W. Solving the same
relation for k gives the stiffest pad that keeps the peak under an allowed force.

A real pad is stiffer as it compresses, and rubber is far stiffer than foam, so these
numbers are a guide for choosing a pad, which should then be checked with a squeeze test.
"""

import math
from dataclasses import dataclass

from swim_bench.section import ChannelSection

GRAVITY = 386.09  # in/s^2


def landing_peak_force(weight: float, drop_height: float, pad_stiffness: float) -> float:
    """Peak force of a weight landing on a linear pad, from the module's energy balance.

    Parameters
    ----------
    weight : float
        Falling weight, lb.
    drop_height : float
        Free fall before first contact, in.
    pad_stiffness : float
        Spring stiffness of the pad, lb/in.

    Returns
    -------
    float
        Peak force on the pad, lb. Never less than twice the weight.
    """
    return weight * (1.0 + math.sqrt(1.0 + 2.0 * drop_height * pad_stiffness / weight))


def peak_compression(weight: float, drop_height: float, pad_stiffness: float) -> float:
    """How far a linear pad is squashed at the landing's peak.

    Parameters
    ----------
    weight : float
        Falling weight, lb.
    drop_height : float
        Free fall before first contact, in.
    pad_stiffness : float
        Spring stiffness of the pad, lb/in.

    Returns
    -------
    float
        Compression at the deepest point, in.
    """
    return landing_peak_force(weight, drop_height, pad_stiffness) / pad_stiffness


def equivalent_drop_height(speed: float) -> float:
    """Free-fall height that reaches a given landing speed.

    Parameters
    ----------
    speed : float
        Speed at first contact, in/s.

    Returns
    -------
    float
        Drop height, in.
    """
    return speed**2 / (2.0 * GRAVITY)


@dataclass(frozen=True)
class PadRequirement:
    max_stiffness: float  # lb/in
    compression: float  # in, at the peak, for a pad exactly that stiff


@dataclass(frozen=True)
class PadImpossible:
    reason: str


PadResult = PadRequirement | PadImpossible


def pad_requirement(weight: float, drop_height: float, allowable_force: float) -> PadResult:
    """Stiffest linear pad that keeps the landing peak at or under an allowed force.

    Parameters
    ----------
    weight : float
        Falling weight, lb.
    drop_height : float
        Free fall before first contact, in.
    allowable_force : float
        Largest force the landing may reach, lb.

    Returns
    -------
    PadResult
        The stiffest pad that works and its compression, or why no linear pad can: every sudden landing peaks at twice
        the weight or more.
    """
    if allowable_force <= 2.0 * weight:
        return PadImpossible(f"any sudden landing peaks at 2W = {2 * weight:.0f} lb, over {allowable_force:.0f} lb")
    if drop_height <= 0.0:
        return PadRequirement(math.inf, 0.0)
    k = ((allowable_force / weight - 1.0) ** 2 - 1.0) * weight / (2.0 * drop_height)
    return PadRequirement(k, allowable_force / k)


def rail_allowable_load(section: ChannelSection, span: float, load_from_support: float) -> float:
    """Largest point load on a simply supported rail, from its allowable bending moment.

    M = P a b / L at the load, with a and b its distances to the two supports.

    Parameters
    ----------
    section : ChannelSection
        Cross-section of the rail.
    span : float
        Distance between the supports, in.
    load_from_support : float
        Distance from one support to the load, in, strictly inside the span.

    Returns
    -------
    float
        Allowable load, lb.
    """
    a, b = load_from_support, span - load_from_support
    return section.allowable_moment * span / (a * b)
