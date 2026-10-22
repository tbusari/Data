"""SI constants (CODATA 2018)."""

import math

c = 299_792_458.0                 # m/s
mu0 = 1.256_637_062_12e-6         # H/m
eps0 = 1.0 / (mu0 * c**2)         # F/m
Z0 = mu0 * c                      # ohm, vacuum wave impedance (376.73)
h = 6.626_070_15e-34              # J s
hbar = h / (2 * math.pi)
kB = 1.380_649e-23                # J/K
muB = 9.274_010_078e-24           # J/T, Bohr magneton
e = 1.602_176_634e-19             # C
amu = 1.660_539_066_60e-27        # kg
debye = 1e-21 / c                 # C m  (3.33564e-30); note debye * c = 1e-21 J/T exactly
g_s = 2.002_319_304               # free-electron g-factor

__all__ = ["c", "mu0", "eps0", "Z0", "h", "hbar", "kB", "muB", "e", "amu", "debye", "g_s"]
