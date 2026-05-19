def min_thickness(pressure_pa, diameter_m, yield_stress_pa=250e6, safety=2.0):
    return pressure_pa * diameter_m / (2 * yield_stress_pa / safety)
