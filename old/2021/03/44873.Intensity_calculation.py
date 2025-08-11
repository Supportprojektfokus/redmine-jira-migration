# ful well capacity in electrons
fw = 155000

# % of fullwell allowed to fill is 60. Hence the allowed signal level in a pixel
allowed_fw = 0.60*fw
# allowed_fw = 93000.0

# assuming the coating is T2 and incident wavelength is 250nm the
# quantum efficiency qe is
qe = 0.80

# The number photon incident on the pixel is
photons_pix = allowed_fw/qe
# photons_pix = 116250.0

# the exposure time is 11s , the photons per s is
photons_s = photons_pix/11

# photons_s = 10568.18

# the area of one pix in cm2

area_pix = 9.5*10**(-4)*9.5*10**(-4)
# area_pix = 9.025e-07

# The number of photons per s per cm2 is

photon_density = photons_s/area_pix

# photon_density = 11709896751.45

# assuming the bandwidth of the light source as 1nm 0r 10 A
# ie the light comprises of wavelength 249. 5 nm to 250.5 nm
# the photons per one angstrom of wavelength is

photon_density_A = photon_density/10

# photon_density_A = 1170989675.1447997


# wavelengt in angstrom is
wave = 2500

# converting photons into Jansky
photon_energy_Jy = 6.63*10**(-4)* wave*photon_density_A

# photon_energy_Jy = 1940915386.55
# converting Jansky into watts/m2 /Hz
photon_energy_watts =  photon_energy_Jy* 10**(-26)

# photon_energy_watts = 1.94e-17

# converting into watts/cm2/Hz
Energy =  photon_energy_watts/10000

print(Energy)

# Energy = 1.9409153865525058e-21