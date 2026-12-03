"""Zero-float Stage 2 reference engine for AOD Manual Volume II (Matter I: Elements 1-118)."""

from .calculus import (
    PRIMITIVE_CLAUSES,
    SHELL_TIERS_M1,
    compute_companion_ledger,
    compute_coord0_ladder,
    compute_element_row,
    compute_elements_1_118,
    compute_frg_showcase_rows,
    compute_primitives_table,
    compute_reaction_balances,
    compute_shell_tier_table,
    format_rat,
)
from .roster_1_118 import COMPANION_ISOTOPES, ELEMENTS_1_118, REACTION_SPECS

__all__ = [
    "COMPANION_ISOTOPES",
    "ELEMENTS_1_118",
    "PRIMITIVE_CLAUSES",
    "REACTION_SPECS",
    "SHELL_TIERS_M1",
    "compute_companion_ledger",
    "compute_coord0_ladder",
    "compute_element_row",
    "compute_elements_1_118",
    "compute_frg_showcase_rows",
    "compute_primitives_table",
    "compute_reaction_balances",
    "compute_shell_tier_table",
    "format_rat",
]
