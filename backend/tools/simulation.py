import numpy as np
import geopy.distance

def simulate_mission(start_lat, start_lon, end_lat, end_lon,
                     glider_speed_ms, current_speed_ms, current_dir_deg,
                     depth_m, delta_volume_m3, density,
                     glide_ratio, hotel_load_W, battery_j):
    dist_m = geopy.distance.distance((start_lat, start_lon), (end_lat, end_lon)).m
    # Effective speed with current
    current_effect = current_speed_ms * np.cos(np.deg2rad(current_dir_deg))
    effective_speed = max(0.01, glider_speed_ms - current_effect)  # avoid division by zero
    time_s = dist_m / effective_speed
    # Energy calculation
    horizontal_per_cycle = glide_ratio * 2 * depth_m
    num_cycles = dist_m / horizontal_per_cycle
    pump_energy = num_cycles * (delta_volume_m3 * density * 9.81 * depth_m) / 0.7
    hotel_energy = hotel_load_W * time_s
    total_energy_j = pump_energy + hotel_energy
    feasible = total_energy_j < battery_j
    return {
        "feasible": bool(feasible),  # <-- convert np.bool_ to bool
        "distance_km": float(round(dist_m/1000, 1)),
        "time_days": float(round(time_s/86400, 1)),
        "pump_energy_kj": float(round(pump_energy/1000, 1)),
        "hotel_energy_kj": float(round(hotel_energy/1000, 1)),
        "total_energy_kj": float(round(total_energy_j/1000, 1)),
        "battery_kj": float(round(battery_j/1000, 1)),
        "margin_percent": float(round((battery_j - total_energy_j)/battery_j * 100, 1))
    }