import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# the QE data from the socut.
# This data is used for QE against the wavelength.
# data
df_QE = pd.read_csv('./QE_Exp_estimation/scout_QE_data.csv')
# Wavelengths
wave_qe = df_QE['s1_T2_211_20_wave']
# QE values
qe = df_QE['s1_T2_211_20_qe']

# UV flux measured at the robot side using photodiode
df_flux = pd.read_csv('./QE_Exp_estimation/UV_flux.csv')
# LDLS light intensity.
meas_beam = df_flux['measurement_beam[A]']
# Wavelength of measurement
wave = df_flux['Wavelength[nm]']


# PTB calibration data
# This data is used to estimate the light flux
# wavelength of measuremnet
df_sens = pd.read_csv('./QE_Exp_estimation/Photodiode_sensitivity.csv')
wave_ptb = df_sens['Wavelength PTB [nm]']
# sensitivity measured
sensitivity = df_sens['Sensitivity  from PTB data (A/W)']

# Since the intensity, sensitivity, qe measurements are not done at same wavelength
# the data is interpolated to get same data points as of scout QE measurements.
# Interpolate the intensity values.
intrp_intensity = np.interp(wave_qe, wave, meas_beam)
# Interpolate the sensitivity values
intrp_sensitivity = np.interp(wave_qe, wave_ptb, sensitivity)
# Compute the flux from the measured photo diode current.
# Get the flux in Watts. Current multiplied by the sensitivity.
flux = np.divide(intrp_intensity, intrp_sensitivity)
# Calculate the flux density
# diameter of the beam spot in cm
d = 800*10**(-4)
# Area of the beam spot
beam_area = np.pi*(d/2)**2
# Calculate the beam flux density in W/cm2
light_flux_density = np.divide(flux, beam_area)

## half saturation of pixel intensity ##
# Energy required to fill half of the pixel full well capacity.
lg_hfw = 80000
hg_hfw = 8000

# Converting electrons into photons.
lg_photons = lg_hfw/qe
hg_photons = hg_hfw/qe

# Convert photons into energy
# Planks constant
h = 6.625 * 10**(-34)
# speed of light
c = 3 * 10**(8)
# wavelength in nm.
wave_nm = wave_qe*10**(-9)

# Photon energy
PE = h*c/wave_nm
# Calculate the total photon energy
total_pe_lg = lg_photons*PE
total_pe_hg = hg_photons*PE
# Convert this into photon flux density
# size of one pixel
Pixel_size = 9.5 * 10**(-4)
# pixel area in cm2
pixel_area = Pixel_size * Pixel_size

# Photon flux density
flux_density_lg = total_pe_lg/pixel_area
flux_density_hg = total_pe_hg/pixel_area

# Calculate the exposure time for both high and low gain channel.
Exp_hg = np.divide(flux_density_hg, light_flux_density)
Exp_lg = np.divide(flux_density_lg, light_flux_density)

# Plot the exposure time against the wavelength.
plt.scatter(wave_qe, Exp_lg, label='Low gain')
plt.scatter(wave_qe, Exp_hg, label='High gain')
plt.xlabel('Wavelength (nm)', fontsize=16)
plt.ylabel('Exposure time (s)', fontsize=16)
plt.legend()
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.yscale('log')
plt.show()

