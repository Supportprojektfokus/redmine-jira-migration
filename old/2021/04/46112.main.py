""" Calculation of the sun intensity using the galex data

"""
# the wavelength used for the calculation in Angstrom
# wavelength is the central wavelength of the galex NUV filter
wave = 2301

# the AB magnitude of the sun in the galex NUV band
# the magnitude is apparent AB magnitude
# this magnitude is obatined from the paper
# https://iopscience.iop.org/article/10.3847/1538-4365/aabfdf/pdf

mag = -21.41

# Bandwigth in Angstrom
BW = 800

# conversion of AB magnitude into Jansky
Flux_jansky = 3631*10**(-0.4*mag)
# Flux_jansky = 1330534833546.283

# conversion of Jansky into ergs/cm2/s/A
Flux_ergs = (3.0 *Flux_jansky*10**-5)/(wave**2)
# Flux_ergs = 7.539009078566731

# conversion of flux ergs into watts/cm2/A
Flux_watts = Flux_ergs*10**-7
# Flux_watts = 7.53900907856673e-07

# Flux in the entire waveband 800 Angstrom
# Flux as watts/cm2/
Flux_bw = Flux_watts*BW
# Flux_bw = 0.0006031207262853385

# Converting the flux into m2
flux = Flux_bw*10000
# flux = 6.031207262853385


