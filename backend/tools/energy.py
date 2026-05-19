def buoyancy_engine_energy(volume_m3, depth_m, density=1005, efficiency=0.7):
    """Energy (J) to displace a volume at depth."""
    g = 9.81
    return (volume_m3 * density * g * depth_m) / efficiency

def mission_energy_estimate(distance_m, glide_ratio, depth_m, delta_volume_m3, density, hotel_load_W, mission_time_s):
    """
    Returns:
        total_energy_J, pump_energy_J, hotel_energy_J, num_cycles
    """
    horizontal_per_cycle = glide_ratio * 2 * depth_m  # m per cycle
    num_cycles = distance_m / horizontal_per_cycle
    pump_energy = num_cycles * buoyancy_engine_energy(delta_volume_m3, depth_m, density)
    hotel_energy = hotel_load_W * mission_time_s
    total = pump_energy + hotel_energy
    return total, pump_energy, hotel_energy, num_cycles