"""Canonical 118-element primary anchor roster, companion/target nuclides, and reaction specs.

Zero IEEE-754 floating-point literals or operations appear in this module.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ElementSpec:
    z: int
    symbol: str
    name: str
    anchor_a: int
    period: int
    anchor_role: str
    native_coupling_note: str
    ext_spectroscopic_tag: str


@dataclass(frozen=True)
class CompanionIsotopeSpec:
    isotope_id: str
    z: int
    symbol: str
    name: str
    mass_a: int
    n_12: int
    record_role: str
    native_note: str
    qext_gate: str


@dataclass(frozen=True)
class ReactionSpec:
    reaction_id: str
    label: str
    lhs_terms: tuple[tuple[int, str, int, int, int], ...]
    rhs_terms: tuple[tuple[int, str, int, int, int], ...]
    weak_beta_minus_count: int
    shed_channel: str
    native_note: str


# Primary 118-element anchor roster (Z = 1..118), with Z=84 anchored at Po-210 (RC-052)
# and Z=114 anchored at Fl-289 (with predicted Fl-298 in COMPANION_ISOTOPES).
ELEMENTS_1_118: tuple[ElementSpec, ...] = (
    # Period 1 (Z = 1..2)
    ElementSpec(1, "H", "Hydrogen", 1, 1, "minimal_baseline", "Minimal S1 shell baseline; Lyman 2->1 delta P^D_hat = 3/4", "1s1"),
    ElementSpec(2, "He", "Helium", 4, 1, "closed_alpha_core", "Closed Duad-paired alpha core (2,2,2); null chiral propagation", "1s2"),
    # Period 2 (Z = 3..10)
    ElementSpec(3, "Li", "Lithium", 7, 2, "alkali_open_seat", "Outer 1:2 carrier on open E2 seat above K closure", "[He] 2s1"),
    ElementSpec(4, "Be", "Beryllium", 9, 2, "odd_34_beat", "Active core-shell beat from unpaired 3:4 hinge (n_34=5)", "[He] 2s2"),
    ElementSpec(5, "B", "Boron", 11, 2, "hexon_entry", "First C6 hexon sub-enclosure entry; asymmetric Q4 incidence", "[He] 2s2 2p1"),
    ElementSpec(6, "C", "Carbon", 12, 2, "tri_alpha_closure", "Tri-alpha 3x(2,2,2) core closure; filled Coord-0 C6 spine", "[He] 2s2 2p2"),
    ElementSpec(7, "N", "Nitrogen", 14, 2, "odd_odd_half_hexon", "Odd-odd (1,1,1) parity; 3-channel C6 half-occupancy", "[He] 2s2 2p3"),
    ElementSpec(8, "O", "Oxygen", 16, 2, "tetra_alpha_core", "Tetra-alpha 4x(2,2,2) balanced core; paired n_34=8", "[He] 2s2 2p4"),
    ElementSpec(9, "F", "Fluorine", 19, 2, "single_hole_hexon", "Single open seat in L-tier C6 sub-enclosure", "[He] 2s2 2p5"),
    ElementSpec(10, "Ne", "Neon", 20, 2, "l_tier_closure", "Complete L-tier (E2+C6=8) closure; zero valence handoff", "[He] 2s2 2p6"),
    # Period 3 (Z = 11..18)
    ElementSpec(11, "Na", "Sodium", 23, 3, "alkali_open_seat", "Single outer 1:2 return above closed L-tier", "[Ne] 3s1"),
    ElementSpec(12, "Mg", "Magnesium", 24, 3, "hexa_alpha_core", "Hexa-alpha 6x(2,2,2) core; paired E2 outer sub-seat", "[Ne] 3s2"),
    ElementSpec(13, "Al", "Aluminium", 27, 3, "hexon_entry", "Period-3 C6 sub-enclosure entry; boundary impedance step", "[Ne] 3s2 3p1"),
    ElementSpec(14, "Si", "Silicon", 28, 3, "hepta_alpha_spine", "Hepta-alpha 7x(2,2,2) core; filled Coord-0 C8 octon spine", "[Ne] 3s2 3p2"),
    ElementSpec(15, "P", "Phosphorus", 31, 3, "half_hexon_balance", "3-channel C6 directional balance on Coord-0 C10 entry", "[Ne] 3s2 3p3"),
    ElementSpec(16, "S", "Sulfur", 32, 3, "octa_alpha_core", "Octa-alpha 8x(2,2,2) core; paired n_34=16 standing load", "[Ne] 3s2 3p4"),
    ElementSpec(17, "Cl", "Chlorine", 35, 3, "single_hole_hexon", "Single open seat in Period-3 C6 sub-enclosure", "[Ne] 3s2 3p5"),
    ElementSpec(18, "Ar", "Argon", 40, 3, "p3_noble_gate", "Period-3 (E2+C6) boundary gate closure; excess n_34-n_33=4", "[Ne] 3s2 3p6"),
    # Period 4 (Z = 19..36)
    ElementSpec(19, "K", "Potassium", 39, 4, "alkali_open_seat", "Period-4 E2 outer 1:2 carrier; expanded radial window", "[Ar] 4s1"),
    ElementSpec(20, "Ca", "Calcium", 40, 4, "deca_alpha_anchor", "Deca-alpha 10x(2,2,2) symmetric core (Z=20, N=20)", "[Ar] 4s2 | magic Z=20,N=20"),
    ElementSpec(21, "Sc", "Scandium", 45, 4, "decon_entry", "Initiates C10 decon inner-tier reflection ladder", "[Ar] 3d1 4s2"),
    ElementSpec(22, "Ti", "Titanium", 48, 4, "period_rung", "Dual-seat C10 inner support; paired n_34=26", "[Ar] 3d2 4s2"),
    ElementSpec(23, "V", "Vanadium", 51, 4, "period_rung", "3-seat C10 inner support; odd-Z paired-N core", "[Ar] 3d3 4s2"),
    ElementSpec(24, "Cr", "Chromium", 52, 4, "decon_half_bypass", "Filled Coord-0 C10 spine (Gamma_5=24); half-decon bypass", "[Ar] 3d5 4s1"),
    ElementSpec(25, "Mn", "Manganese", 55, 4, "period_rung", "5-seat C10 isotropic inner support; paired n_34=30", "[Ar] 3d5 4s2"),
    ElementSpec(26, "Fe", "Iron", 56, 4, "nuclear_peak_binding_ref", "Nuclear contact-equilibrium reference (X_shedding=0, N-Z=4)", "[Ar] 3d6 4s2 | peak binding ref"),
    ElementSpec(27, "Co", "Cobalt", 59, 4, "period_rung", "7-seat C10 inner current; unpaired 3:3/1:2 channels", "[Ar] 3d7 4s2"),
    ElementSpec(28, "Ni", "Nickel", 58, 4, "closed_proton_subcore", "Tightly bound Z=28 core; N-Z=2 minimal excess", "[Ar] 3d8 4s2 | magic Z=28"),
    ElementSpec(29, "Cu", "Copper", 63, 4, "closed_decon_bypass", "Full C10 inner decon with single open E2 conduction seat", "[Ar] 3d10 4s1"),
    ElementSpec(30, "Zn", "Zinc", 64, 4, "decon_subclosure", "Closed C10 + E2 sub-tier; paired (0,0,0) parity", "[Ar] 3d10 4s2"),
    ElementSpec(31, "Ga", "Gallium", 69, 4, "hexon_entry", "Re-opens Period-4 outer C6 boundary channel", "[Ar] 3d10 4s2 4p1"),
    ElementSpec(32, "Ge", "Germanium", 74, 4, "period_rung", "4-valence tetrahedral lattice contact balance", "[Ar] 3d10 4s2 4p2"),
    ElementSpec(33, "As", "Arsenic", 75, 4, "period_rung", "Half-filled outer C6 3-channel contact impedance", "[Ar] 3d10 4s2 4p3"),
    ElementSpec(34, "Se", "Selenium", 80, 4, "period_rung", "Paired outer C6 chain-forming interface", "[Ar] 3d10 4s2 4p4"),
    ElementSpec(35, "Br", "Bromine", 79, 4, "single_hole_hexon", "Single outer C6 vacancy; high boundary receptivity", "[Ar] 3d10 4s2 4p5"),
    ElementSpec(36, "Kr", "Krypton", 84, 4, "p4_noble_gate", "Filled Coord-0 C12 spine (Gamma_6=36) & Period-4 gate closure", "[Ar] 3d10 4s2 4p6"),
    # Period 5 (Z = 37..54)
    ElementSpec(37, "Rb", "Rubidium", 85, 5, "alkali_open_seat", "Period-5 E2 outer 1:2 carrier above Gamma_6=36", "[Kr] 5s1"),
    ElementSpec(38, "Sr", "Strontium", 88, 5, "closed_neutron_core", "Paired E2 outer shell on N=50 Tetratrion core", "[Kr] 5s2 | magic N=50"),
    ElementSpec(39, "Y", "Yttrium", 89, 5, "decon_entry", "Initiates Period-5 C10 decon ladder on N=50 core", "[Kr] 4d1 5s2 | magic N=50"),
    ElementSpec(40, "Zr", "Zirconium", 90, 5, "closed_neutron_core", "Paired (0,0,0) refractory core at N=50", "[Kr] 4d2 5s2 | magic N=50"),
    ElementSpec(41, "Nb", "Niobium", 93, 5, "period_rung", "Cooperative C10-E2 boundary conduction seating", "[Kr] 4d4 5s1"),
    ElementSpec(42, "Mo", "Molybdenum", 98, 5, "period_rung", "Half-seated C10 + E2 high-cohesion core", "[Kr] 4d5 5s1"),
    ElementSpec(43, "Tc", "Technetium", 98, 5, "no_stable_ground_closure", "Odd-odd (1,1,1) unresolvable hinge mismatch; continuous shedding", "[Kr] 4d5 5s2 | no stable isotope"),
    ElementSpec(44, "Ru", "Ruthenium", 102, 5, "period_rung", "Multi-seat C10 catalytic boundary interface", "[Kr] 4d7 5s1"),
    ElementSpec(45, "Rh", "Rhodium", 103, 5, "period_rung", "High-density C10 boundary return channel", "[Kr] 4d8 5s1"),
    ElementSpec(46, "Pd", "Palladium", 106, 5, "closed_decon_drawn", "Fully drawn inner C10 decon closure with empty outer E2", "[Kr] 4d10"),
    ElementSpec(47, "Ag", "Silver", 107, 5, "closed_decon_bypass", "Closed C10 decon + single free 1:2 conduction seat", "[Kr] 4d10 5s1"),
    ElementSpec(48, "Cd", "Cadmium", 114, 5, "decon_subclosure", "Closed Period-5 C10 + E2 sub-tier; paired (0,0,0)", "[Kr] 4d10 5s2"),
    ElementSpec(49, "In", "Indium", 115, 5, "hexon_entry", "Period-5 outer C6 boundary entry", "[Kr] 4d10 5s2 5p1"),
    ElementSpec(50, "Sn", "Tin", 120, 5, "magic_z50_proton_shell", "Filled Coord-0 C14 spine (Gamma_7=50); maximal stable closure family", "[Kr] 4d10 5s2 5p2 | magic Z=50"),
    ElementSpec(51, "Sb", "Antimony", 121, 5, "period_rung", "Half-filled outer C6 directional contact bridge", "[Kr] 4d10 5s2 5p3"),
    ElementSpec(52, "Te", "Tellurium", 130, 5, "period_rung", "Paired outer C6 chalcogenide interface (N-Z=26)", "[Kr] 4d10 5s2 5p4"),
    ElementSpec(53, "I", "Iodine", 127, 5, "single_hole_hexon", "Single outer C6 vacancy; large polarizable boundary", "[Kr] 4d10 5s2 5p5"),
    ElementSpec(54, "Xe", "Xenon", 132, 5, "p5_noble_gate", "Period-5 gate closure (Z=54) on Coord-0 C16 (4/16)", "[Kr] 4d10 5s2 5p6"),
    # Period 6 (Z = 55..86)
    ElementSpec(55, "Cs", "Caesium", 133, 6, "primary_metrological_anchor", "Ground hyperfine (1,0,1) nuclear-lepton beat binds SI clock anchor", "[Xe] 6s1 | BIPM Cs-133 anchor"),
    ElementSpec(56, "Ba", "Barium", 138, 6, "closed_neutron_core", "Paired E2 shell on N=82 Tetratrion core", "[Xe] 6s2 | magic N=82"),
    ElementSpec(57, "La", "Lanthanum", 139, 6, "tetradec_entry", "Initiates C14 inner-fold series on N=82 core", "[Xe] 5d1 6s2 | magic N=82"),
    ElementSpec(58, "Ce", "Cerium", 140, 6, "closed_neutron_core", "Multi-tier C14/C10 seating on paired N=82 core", "[Xe] 4f1 5d1 6s2 | magic N=82"),
    ElementSpec(59, "Pr", "Praseodymium", 141, 6, "closed_neutron_core", "3-seat C14 inner fold on N=82 backbone", "[Xe] 4f3 6s2 | magic N=82"),
    ElementSpec(60, "Nd", "Neodymium", 142, 6, "closed_neutron_core", "4-seat C14 polarized inner array on N=82 core", "[Xe] 4f4 6s2 | magic N=82"),
    ElementSpec(61, "Pm", "Promethium", 145, 6, "no_stable_isotope_fold", "Unfavorable inner-fold core packing; mandatory beta-shedding", "[Xe] 4f5 6s2 | no stable isotope"),
    ElementSpec(62, "Sm", "Samarium", 152, 6, "period_rung", "6-seat C14 multi-channel chiral seating", "[Xe] 4f6 6s2"),
    ElementSpec(63, "Eu", "Europium", 153, 6, "half_tetradec_fold", "Half-filled 7-seat C14 inner fold + closed E2", "[Xe] 4f7 6s2"),
    ElementSpec(64, "Gd", "Gadolinium", 158, 6, "half_tetradec_fold", "7-seat C14 + 1-seat C10 multi-tier alignment", "[Xe] 4f7 5d1 6s2"),
    ElementSpec(65, "Tb", "Terbium", 159, 6, "period_rung", "9-seat C14 inner fold; strong boundary strain coupling", "[Xe] 4f9 6s2"),
    ElementSpec(66, "Dy", "Dysprosium", 164, 6, "coord0_c16_spine", "Filled Coord-0 C16 spine (Gamma_8=66); asymmetric inner field", "[Xe] 4f10 6s2"),
    ElementSpec(67, "Ho", "Holmium", 165, 6, "period_rung", "11-seat C14 high-moment inner fold above Gamma_8=66", "[Xe] 4f11 6s2"),
    ElementSpec(68, "Er", "Erbium", 166, 6, "period_rung", "12-seat C14 resonant duad window (2/18 on Coord-0 C18)", "[Xe] 4f12 6s2 | 1.5 um telecom"),
    ElementSpec(69, "Tm", "Thulium", 169, 6, "period_rung", "Single vacancy in 14-seat C14 inner manifold", "[Xe] 4f13 6s2"),
    ElementSpec(70, "Yb", "Ytterbium", 174, 6, "isotope_benchmark_anchor", "RC-052 FRG clock shell (s=4/18, sigma=1/35, zero odd-3:4 beat)", "[Xe] 4f14 6s2 | Yb-174/176 ref"),
    ElementSpec(71, "Lu", "Lutetium", 175, 6, "tetradec_complete", "Completed 14-seat C14 fold; resumes Period-6 C10 decon", "[Xe] 4f14 5d1 6s2"),
    ElementSpec(72, "Hf", "Hafnium", 180, 6, "period_rung", "Rigid 2-seat C10 post-fold core; high 3:4 capture cross-section", "[Xe] 4f14 5d2 6s2"),
    ElementSpec(73, "Ta", "Tantalum", 181, 6, "period_rung", "3-seat C10 refractory boundary core", "[Xe] 4f14 5d3 6s2"),
    ElementSpec(74, "W", "Tungsten", 184, 6, "period_rung", "Peak inter-boundary cohesive lock on C10 ladder", "[Xe] 4f14 5d4 6s2"),
    ElementSpec(75, "Re", "Rhenium", 187, 6, "period_rung", "Balanced 5-seat C10 half-decon core", "[Xe] 4f14 5d5 6s2"),
    ElementSpec(76, "Os", "Osmium", 192, 6, "period_rung", "Maximal mass-density boundary packing (s=10/18 on C18)", "[Xe] 4f14 5d6 6s2"),
    ElementSpec(77, "Ir", "Iridium", 193, 6, "period_rung", "High-impedance boundary closure resistance", "[Xe] 4f14 5d7 6s2"),
    ElementSpec(78, "Pt", "Platinum", 195, 6, "odd_34_beat", "Active odd-n_34 (117) core-shell beat; catalytic interface", "[Xe] 4f14 5d9 6s1"),
    ElementSpec(79, "Au", "Gold", 197, 6, "closed_decon_bypass", "Closed C10 decon + contracted outer E2 single channel", "[Xe] 4f14 5d10 6s1 | rel. contraction"),
    ElementSpec(80, "Hg", "Mercury", 202, 6, "decon_subclosure", "Closed C10 + E2 sub-tier; weak inter-atomic contact", "[Xe] 4f14 5d10 6s2"),
    ElementSpec(81, "Tl", "Thallium", 205, 6, "hexon_entry", "Period-6 outer C6 entry (s=15/18 on Coord-0 C18)", "[Xe] 4f14 5d10 6s2 6p1"),
    ElementSpec(82, "Pb", "Lead", 208, 6, "doubly_magic_super_anchor", "RC-052 doubly-paired FRG sink (s=16/18, delta_close=-132, X=0)", "[Xe] 4f14 5d10 6s2 6p2 | magic Z=82,N=126"),
    ElementSpec(83, "Bi", "Bismuth", 209, 6, "stability_edge", "Quasi-stable N=126 boundary edge (s=17/18, 1 open C18 gate)", "[Xe] 4f14 5d10 6s2 6p3"),
    ElementSpec(84, "Po", "Polonium", 210, 6, "alpha_ceiling_anchor", "RC-052 Gamma_9=84 C18 ceiling saturation (X_shed=342, Expose_top)", "[Xe] 4f14 5d10 6s2 6p4 | alpha balance"),
    ElementSpec(85, "At", "Astatine", 210, 6, "odd_odd_instability", "Odd-odd (1,1,1) parity entering Coord-0 C20 (1/20)", "[Xe] 4f14 5d10 6s2 6p5"),
    ElementSpec(86, "Rn", "Radon", 222, 6, "p6_noble_gate", "Period-6 gate closure (Z=86); uncontained alpha-shedding core", "[Xe] 4f14 5d10 6s2 6p6"),
    # Period 7 (Z = 87..118)
    ElementSpec(87, "Fr", "Francium", 223, 7, "alkali_open_seat", "Period-7 E2 outer 1:2 seat; high excess-3:4 burden", "[Rn] 7s1"),
    ElementSpec(88, "Ra", "Radium", 226, 7, "period_rung", "Paired E2 alkaline-earth alpha-shedding core", "[Rn] 7s2"),
    ElementSpec(89, "Ac", "Actinium", 227, 7, "tetradec_entry", "Initiates Period-7 C14 actinide inner-fold series", "[Rn] 6d1 7s2"),
    ElementSpec(90, "Th", "Thorium", 232, 7, "primordial_actinide", "Long-lived paired (0,0,0) actinide fold (N-Z=52)", "[Rn] 6d2 7s2"),
    ElementSpec(91, "Pa", "Protactinium", 231, 7, "period_rung", "Mixed C14-C10 actinide hinge seating", "[Rn] 5f2 6d1 7s2"),
    ElementSpec(92, "U", "Uranium", 238, 7, "primordial_actinide", "Primordial alpha parent (92,146,92); fissile companion at N=143", "[Rn] 5f3 6d1 7s2"),
    ElementSpec(93, "Np", "Neptunium", 237, 7, "period_rung", "Transuranic 5-seat C14/C10 core", "[Rn] 5f4 6d1 7s2"),
    ElementSpec(94, "Pu", "Plutonium", 244, 7, "actinide_anchor", "Heavy actinide (94,150,94); high alpha-shedding load", "[Rn] 5f6 7s2"),
    ElementSpec(95, "Am", "Americium", 243, 7, "half_tetradec_fold", "Half-filled 7-seat Period-7 C14 fold + closed E2", "[Rn] 5f7 7s2"),
    ElementSpec(96, "Cm", "Curium", 247, 7, "odd_34_beat", "Active odd-n_34 (151) beat on high-burden actinide core", "[Rn] 5f7 6d1 7s2"),
    ElementSpec(97, "Bk", "Berkelium", 247, 7, "period_rung", "9-seat Period-7 C14 fold; paired n_34=150", "[Rn] 5f9 7s2"),
    ElementSpec(98, "Cf", "Californium", 251, 7, "spontaneous_fission_split", "Odd-n_34 (153) core; multi-fragment sheddic fission channel", "[Rn] 5f10 7s2"),
    ElementSpec(99, "Es", "Einsteinium", 252, 7, "odd_odd_instability", "Odd-odd (1,1,1) high-order actinide fold (n_34=153)", "[Rn] 5f11 7s2"),
    ElementSpec(100, "Fm", "Fermium", 257, 7, "neutron_capture_limit", "Terminal 3:4-capture synthesis rung (n_34=157)", "[Rn] 5f12 7s2"),
    ElementSpec(101, "Md", "Mendelevium", 258, 7, "odd_odd_instability", "Odd-odd (1,1,1) single-atom synthesis regime", "[Rn] 5f13 7s2"),
    ElementSpec(102, "No", "Nobelium", 259, 7, "tetradec_complete", "Complete 14-seat Period-7 C14 actinide sub-closure", "[Rn] 5f14 7s2"),
    ElementSpec(103, "Lr", "Lawrencium", 266, 7, "odd_odd_instability", "Final actinide rung (19/20 on Coord-0 C20); odd-odd (1,1,1)", "[Rn] 5f14 7s2 7p1"),
    ElementSpec(104, "Rf", "Rutherfordium", 267, 7, "coord0_c20_ceiling", "Gamma_10=104 C20 ceiling saturation (20/20, X_shed=390); starts C10", "[Rn] 5f14 6d2 7s2"),
    ElementSpec(105, "Db", "Dubnium", 268, 7, "odd_odd_instability", "Enters Coord-0 C22 (1/22); odd-odd (1,1,1) fission-barrier rung", "[Rn] 5f14 6d3 7s2"),
    ElementSpec(106, "Sg", "Seaborgium", 269, 7, "odd_34_beat", "4-seat Period-7 C10 core; odd n_34=163", "[Rn] 5f14 6d4 7s2 | deformed N=162"),
    ElementSpec(107, "Bh", "Bohrium", 270, 7, "odd_odd_instability", "Odd-odd (1,1,1) rapid alpha-shedding chain", "[Rn] 5f14 6d5 7s2"),
    ElementSpec(108, "Hs", "Hassium", 277, 7, "odd_34_beat", "Deformed superheavy core; odd n_34=169", "[Rn] 5f14 6d6 7s2"),
    ElementSpec(109, "Mt", "Meitnerium", 278, 7, "odd_odd_instability", "Odd-odd (1,1,1) short-window transactinide", "[Rn] 5f14 6d7 7s2"),
    ElementSpec(110, "Ds", "Darmstadtium", 281, 7, "odd_34_beat", "8-seat Period-7 C10 homologue; odd n_34=171", "[Rn] 5f14 6d8 7s2"),
    ElementSpec(111, "Rg", "Roentgenium", 282, 7, "odd_odd_instability", "Odd-odd (1,1,1) heavy Group-11 boundary", "[Rn] 5f14 6d9 7s2"),
    ElementSpec(112, "Cn", "Copernicium", 285, 7, "decon_subclosure", "Closed Period-7 C10 + E2 sub-tier; volatile boundary", "[Rn] 5f14 6d10 7s2"),
    ElementSpec(113, "Nh", "Nihonium", 286, 7, "hexon_entry", "Initiates terminal Q-tier C6 hexon (s=9/22 on Coord-0 C22)", "[Rn] 5f14 6d10 7s2 7p1"),
    ElementSpec(114, "Fl", "Flerovium", 289, 7, "island_of_stability_anchor", "Superheavy Z=114 anchor (114,175,114); companion target (114,184,114)", "[Rn] 5f14 6d10 7s2 7p2 | target N=184"),
    ElementSpec(115, "Mc", "Moscovium", 290, 7, "odd_odd_instability", "Odd-odd (1,1,1) half-filled Q-tier C6 rung", "[Rn] 5f14 6d10 7s2 7p3"),
    ElementSpec(116, "Lv", "Livermorium", 293, 7, "odd_34_beat", "Paired-Z odd-N (0,1,0) heavy chalcogen rung", "[Rn] 5f14 6d10 7s2 7p4"),
    ElementSpec(117, "Ts", "Tennessine", 294, 7, "odd_odd_instability", "Single Q-tier C6 hole; odd-odd (1,1,1) parity", "[Rn] 5f14 6d10 7s2 7p5 | spin-orbit split"),
    ElementSpec(118, "Og", "Oganesson", 294, 7, "terminal_table_closure", "Terminal Z=118 Q-tier closure (s=14/22 on Coord-0 C22); paired (0,0,0)", "[Rn] 5f14 6d10 7s2 7p6 | Dirac-Fock smearing"),
)


COMPANION_ISOTOPES: tuple[CompanionIsotopeSpec, ...] = (
    CompanionIsotopeSpec(
        "H-2", 1, "H", "Deuterium", 2, 1,
        "executed_binary_fuse_companion",
        "RC-049/RC-050 binary-fuse core (1,1,1), RD_core=99, odd n_34=1",
        "AME2020_AND_WINELAND1972_SHARED_H_REF",
    ),
    CompanionIsotopeSpec(
        "H-3", 1, "H", "Tritium", 3, 1,
        "executed_beta_parent_companion",
        "RC-049/RC-050 conditional-chain core (1,2,1), even n_34=2, beta- parent",
        "AME2020_AND_KRAMIDA2010_RESCALED",
    ),
    CompanionIsotopeSpec(
        "Ni-62", 28, "Ni", "Nickel-62", 62, 28,
        "nuclear_binding_companion",
        "Paired (0,0,0) Z=28 core with N=34; companion to Fe-56 contact reference",
        "AME2020_PEAK_KEV_PER_A",
    ),
    CompanionIsotopeSpec(
        "Yb-171", 70, "Yb", "Ytterbium-171", 171, 70,
        "executed_frg_hyperfine_companion",
        "RC-052 odd-n_34 (101) clock companion; hyperfine contrast 1233/327040",
        "AME2020_NUBASE2020_AND_HOLD_CLOCK_HZ",
    ),
    CompanionIsotopeSpec(
        "Yb-176", 70, "Yb", "Ytterbium-176", 176, 70,
        "isotope_shift_benchmark_companion",
        "Paired (0,0,0) n_34=106 benchmark partner to Yb-174 (zero odd-3:4 beat)",
        "HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION",
    ),
    CompanionIsotopeSpec(
        "Pb-206", 82, "Pb", "Lead-206", 206, 82,
        "alpha_daughter_companion",
        "Radiogenic alpha-decay daughter of Po-210: (84,126,84)-(2,2,0)-(0,0,2)",
        "AME2020_NUBASE2020_VERIFIED",
    ),
    CompanionIsotopeSpec(
        "Pb-207", 82, "Pb", "Lead-207", 207, 82,
        "executed_frg_hyperfine_companion",
        "RC-052 odd-n_34 (125) companion to Pb-208; hyperfine contrast 3699/383104",
        "AME2020_NUBASE2020_VERIFIED",
    ),
    CompanionIsotopeSpec(
        "Po-209", 84, "Po", "Polonium-209", 209, 84,
        "longest_lived_companion",
        "Odd-n_34 (125) longest-lived Polonium nuclide at Gamma_9=84 C18 ceiling",
        "AME2020_NUBASE2020_VERIFIED",
    ),
    CompanionIsotopeSpec(
        "U-235", 92, "U", "Uranium-235", 235, 92,
        "fissile_odd_34_companion",
        "Odd-n_34 (143) fissile actinide companion to primordial U-238 (92,146,92)",
        "AME2020_NUBASE2020_VERIFIED",
    ),
    CompanionIsotopeSpec(
        "Fl-298", 114, "Fl", "Flerovium-298", 298, 114,
        "predicted_spherical_target",
        "Predicted Island-of-Stability target (114,184,114); paired (0,0,0), N-Z=70",
        "HOLD_NOT_IN_AME2020_OR_NUBASE2020",
    ),
)


# Deterministic carrier reaction balances: (coeff, label, n_33, n_34, n_12)
REACTION_SPECS: tuple[ReactionSpec, ...] = (
    ReactionSpec(
        "R01_tetratrion_beta_decay",
        "3:4 -> 3:3 + 1:2 + E2^0",
        ((1, "n_34", 0, 1, 0),),
        ((1, "H-1", 1, 0, 1),),
        1,
        "E2^0 (open_duon: dPi=34, dRD=67, 31/50 exo)",
        "RC-050 weak hinge conversion conserving B=1 and net charge 0",
    ),
    ReactionSpec(
        "R02_tritium_beta_decay",
        "H-3 -> He-3 + E2^0",
        ((1, "H-3", 1, 2, 1),),
        ((1, "He-3", 2, 1, 2),),
        1,
        "E2^0 (open_duon: dPi=34, dRD=67)",
        "Bound 3-baryon weak transmutation conserving B=3 and n_33=n_12",
    ),
    ReactionSpec(
        "R03_carbon12_tri_alpha",
        "3 He-4 -> C-12",
        ((3, "He-4", 2, 2, 2),),
        ((1, "C-12", 6, 6, 6),),
        0,
        "E2^+- (seated_duad gamma)",
        "Exact tri-alpha carrier closure onto Coord-0 C6 spine",
    ),
    ReactionSpec(
        "R04_oxygen16_tetra_alpha",
        "C-12 + He-4 -> O-16",
        ((1, "C-12", 6, 6, 6), (1, "He-4", 2, 2, 2)),
        ((1, "O-16", 8, 8, 8),),
        0,
        "E2^+- (seated_duad gamma)",
        "Exact tetra-alpha carrier closure onto paired C8 octon rung",
    ),
    ReactionSpec(
        "R05_calcium40_deca_alpha",
        "10 He-4 -> Ca-40",
        ((10, "He-4", 2, 2, 2),),
        ((1, "Ca-40", 20, 20, 20),),
        0,
        "E2^+- (seated_duad gamma)",
        "Symmetric 10-alpha closure (Z=N=20)",
    ),
    ReactionSpec(
        "R06_po210_alpha_emission",
        "Po-210 -> Pb-206 + alpha^2+ + 2(1:2)",
        ((1, "Po-210", 84, 126, 84),),
        ((1, "Pb-206", 82, 124, 82), (1, "alpha^2+", 2, 2, 0), (2, "1:2_lepton", 0, 0, 1)),
        0,
        "C18 -> C18 + alpha + 2x(1:2) re-seating",
        "Gamma_9=84 C18 ceiling saturation relief into FRG-stabilized Pb-206",
    ),
    ReactionSpec(
        "R07_u238_to_pb206_chain",
        "U-238 -> Pb-206 + 8 He-4 (via 6 beta-)",
        ((1, "U-238", 92, 146, 92),),
        ((1, "Pb-206", 82, 124, 82), (8, "He-4", 2, 2, 2)),
        6,
        "8x alpha + 6x(3:4->3:3+1:2+E2^0)",
        "Complete primordial radium-series sink into Pb-206 (B=238 conserved)",
    ),
    ReactionSpec(
        "R08_og294_terminal_alpha",
        "Og-294 -> Lv-290 + alpha^2+ + 2(1:2)",
        ((1, "Og-294", 118, 176, 118),),
        ((1, "Lv-290", 116, 174, 116), (1, "alpha^2+", 2, 2, 0), (2, "1:2_lepton", 0, 0, 1)),
        0,
        "C22 outer alpha shedding",
        "Terminal Z=118 table-closure alpha balance",
    ),
)
