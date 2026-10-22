"""metatrap: a slow-wave metamaterial trap for neutral polar molecules.

In vacuum a travelling electromagnetic wave carries E = c B, so for a polar,
paramagnetic molecule the electric-dipole coupling d*E exceeds the
magnetic-dipole coupling mu_B*B by the factor d c / mu_B (about 108 for one
Debye and one Bohr magneton).  A metamaterial that slows the wave to a phase
velocity v_p = c / n_eff changes the field ratio to E = v_p B, so at
n_eff = n* = c d_eff / mu_eff the electric and magnetic couplings become equal.

The package models a specific realisation: a vacuum slot between two
superconducting capacitive metasurfaces that guides a TE surface wave with
n_eff ~ 100-300.  Molecules sit in the slot, in vacuum, at the field minimum
of a blue-detuned trap formed jointly by the AC Stark shift of the N=0 -> 1
rotational transition and the AC Zeeman shift of the electron-spin transition.

Modules
-------
constants    SI constants
molecules    molecular data and the critical index n*
metasurface  sheet-impedance model, resonator design, TE slot-mode dispersion
fields       mode fields and power normalisation
potentials   dressed-state AC Stark and AC Zeeman potentials
trap         assembled trap: fields -> potentials -> depth, frequencies, power
design       worked CaF design, figures and results JSON (python -m metatrap.design)
"""

from .constants import *  # noqa: F401,F403
from .molecules import Molecule, MOLECULES, critical_index  # noqa: F401
from .metasurface import SeriesLCSheet, SlotGuide, SlotMode  # noqa: F401
from .fields import slot_mode_fields, guided_power_per_width  # noqa: F401
from .potentials import dressed_shift, stark_potential, zeeman_potential  # noqa: F401
from .trap import TrapDesign, vacuum_comparison  # noqa: F401
