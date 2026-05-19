import numpy as np

def reynolds_number(length, velocity, nu=1.05e-6):
    return velocity * length / nu

def ittc57_cf(re):
    return 0.075 / (np.log10(re) - 2)**2

def rough_cf(cf_smooth, ks, velocity, nu):
    u_tau = velocity * np.sqrt(cf_smooth / 2)
    ks_plus = ks * u_tau / nu
    if ks_plus < 5:
        return cf_smooth
    delta_u_plus = 2.5 * np.log(ks_plus) - 3.0
    return cf_smooth * (1 + max(0, delta_u_plus) / 10)

def form_factor(L, D):
    return 1 + 1.5 * (D / L) ** 1.5

def total_drag_coeff(L, D, velocity, roughness_ks=100e-6, nu=1.05e-6):
    re = reynolds_number(L, velocity, nu)
    cf_smooth = ittc57_cf(re)
    cf = rough_cf(cf_smooth, roughness_ks, velocity, nu)
    k = form_factor(L, D)
    cd_hull = k * cf
    return cd_hull

def compute_wetted_area(L, D):
    # Approximate wetted area of a streamlined body (cylinder + nose/tail cones)
    # Using simplified formula: pi * D * L (good enough for a cigar shape)
    return np.pi * D * L

def lift_drag_ratio_from_glide_angle(glide_angle_deg):
    return 1 / np.tan(np.radians(glide_angle_deg))