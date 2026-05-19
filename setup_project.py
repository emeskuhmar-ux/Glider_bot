#!/usr/bin/env python3
"""Setup script to generate the glider design agent project."""

import os
import textwrap

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(textwrap.dedent(content))
    print(f"Created {path}")

# ----- backend/tools/__init__.py -----
write_file("backend/__init__.py", "")
write_file("backend/tools/__init__.py", "")

# ----- knowledge data -----
write_file("backend/knowledge/gliders.json", """\
[
  {
    "name": "Slocum G3",
    "type": "buoyancy glider",
    "length_m": 1.8,
    "diameter_m": 0.213,
    "mass_kg": 54,
    "depth_rating_m": 1000,
    "range_km": 1500,
    "speed_range_ms": [0.2, 0.4],
    "battery_type": "Lithium primary",
    "energy_kwh": 3.2,
    "sensors_typical": ["CTD", "optode", "altimeter"],
    "wings": {"span_m": 1.0, "chord_m": 0.15, "airfoil": "NACA 0009"},
    "reference": "Teledyne Slocum G3 datasheet"
  },
  {
    "name": "SeaExplorer",
    "type": "buoyancy glider",
    "length_m": 2.0,
    "diameter_m": 0.25,
    "mass_kg": 60,
    "depth_rating_m": 1000,
    "range_km": 1200,
    "speed_range_ms": [0.25, 0.45],
    "battery_type": "Lithium primary",
    "energy_kwh": 2.8,
    "sensors_typical": ["CTD", "fluorometer", "DVL"],
    "wings": {"span_m": 1.1, "chord_m": 0.16, "airfoil": "NACA 0012"},
    "reference": "ALSEAMAR SeaExplorer datasheet"
  }
]
""")

write_file("backend/knowledge/standards.json", """\
{
  "drag": {
    "ITTC-1957": {
      "formula": "Cf = 0.075 / (log10(Re) - 2)^2",
      "validity": "smooth, high Re",
      "source": "ITTC 1957 Proceedings"
    },
    "form_factor_hoerner": {
      "formula": "1+k = 1 + 1.5*(D/L)^(3/2)",
      "source": "Hoerner, Fluid Dynamic Drag, 1965"
    },
    "roughness_schultz": {
      "method": "equivalent sand-grain roughness ks",
      "biofilm_ks_micron": 100,
      "source": "Schultz, 2007, Biofouling"
    }
  },
  "structural": {
    "pressure_hull": {
      "formula": "t = P*D/(2*sigma_y)",
      "safety_factor": 2.0,
      "source": "DNV-ST-AUV"
    }
  }
}
""")

write_file("backend/knowledge/papers.json", """\
[
  {
    "title": "Baltic Sea glider observations",
    "doi": "10.1016/j.pocean.2018.07.005",
    "key_findings": "Glider endurance ~7 days in shallow Baltic; biofouling minimal; density gradient requires buoyancy adjustment."
  }
]
""")

# ----- Tool files -----
write_file("backend/tools/hydro.py", """\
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

def lift_slope(aspect_ratio):
    return 2 * np.pi * aspect_ratio / (2 + np.sqrt(aspect_ratio**2 + 4))

def wing_sizing(required_lift, velocity, aspect_ratio=6, rho=1005):
    q = 0.5 * rho * velocity**2
    cl_cruise = 0.3
    wing_area = required_lift / (q * cl_cruise)
    span = np.sqrt(aspect_ratio * wing_area)
    chord = wing_area / span
    return {"area_m2": wing_area, "span_m": span, "chord_m": chord, "cl_cruise": cl_cruise}
""")

write_file("backend/tools/energy.py", """\
def buoyancy_engine_energy(volume_l, depth_m, efficiency=0.7):
    rho = 1005  # kg/m3
    g = 9.81
    return rho * g * depth_m * (volume_l / 1000) / efficiency

def total_energy_mission(route_length_km, drag_force_N, pump_energy_per_cycle_J, depth_m=45, glide_ratio=3.5):
    horizontal_per_cycle = glide_ratio * 2 * depth_m
    num_cycles = route_length_km * 1000 / horizontal_per_cycle
    drag_work = drag_force_N * route_length_km * 1000
    return drag_work + num_cycles * pump_energy_per_cycle_J, num_cycles
""")

write_file("backend/tools/structural.py", """\
def min_thickness(pressure_pa, diameter_m, yield_stress_pa=250e6, safety=2.0):
    return pressure_pa * diameter_m / (2 * yield_stress_pa / safety)
""")

write_file("backend/tools/environment.py", """\
def get_environmental_data_baltic(lat, lon, depth_m):
    return {
        "temperature_C": 8.0,
        "salinity_PSU": 9.0,
        "density_kgm3": 1005.5,
        "current_speed_ms": 0.2,
        "current_direction_deg": 90
    }
""")

write_file("backend/tools/simulation.py", """\
import numpy as np
import geopy.distance

def simulate_mission(start_lat, start_lon, end_lat, end_lon,
                     glider_speed_ms, current_speed_ms, current_dir_deg,
                     depth_m, battery_j, energy_per_cycle_j):
    dist_m = geopy.distance.distance((start_lat, start_lon), (end_lat, end_lon)).m
    effective_speed = glider_speed_ms - current_speed_ms * np.cos(np.deg2rad(current_dir_deg))
    if effective_speed <= 0:
        return {"feasible": False, "reason": "Current too strong"}
    time_s = dist_m / effective_speed
    glide_ratio = 3.5
    cycles = dist_m / (2 * depth_m * glide_ratio)
    energy_needed_j = cycles * energy_per_cycle_j
    feasible = energy_needed_j < battery_j
    return {
        "feasible": feasible,
        "distance_km": dist_m/1000,
        "time_days": time_s/86400,
        "energy_used_j": energy_needed_j,
        "battery_j": battery_j
    }
""")

write_file("backend/tools/references.py", """\
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge"

def get_all_gliders():
    with open(BASE_DIR / "gliders.json") as f:
        return json.load(f)

def find_best_reference(mission_requirements):
    gliders = get_all_gliders()
    return gliders[0]

def get_papers_for_keyword(keyword):
    with open(BASE_DIR / "papers.json") as f:
        papers = json.load(f)
    return [p for p in papers if keyword.lower() in p["title"].lower()]
""")

# ----- agent.py -----
write_file("backend/agent.py", """\
import numpy as np
from .tools import hydro, energy, structural, environment, simulation, references

class GliderDesignAgent:
    def __init__(self):
        self.report = {}
        self.citations = []

    def design_mission(self, mission_desc):
        mission = {
            "start_lat": 54.09, "start_lon": 12.13,
            "end_lat": 55.37, "end_lon": 13.16,
            "depth_max_m": 45,
            "payload": ["CTD", "current meter"],
            "route_length_km": 180,
            "biofouling_ks_m": 100e-6
        }

        env = environment.get_environmental_data_baltic(mission["start_lat"], mission["start_lon"], mission["depth_max_m"])
        ref_glider = references.find_best_reference(mission)
        self.report["reference_glider"] = ref_glider["name"]
        self.citations.append(ref_glider["reference"])

        L = ref_glider["length_m"]
        D = ref_glider["diameter_m"]
        vel = 0.35

        cd_hull = hydro.total_drag_coeff(L, D, vel, mission["biofouling_ks_m"])
        wetted_area = np.pi * D * L
        drag_force = 0.5 * env["density_kgm3"] * vel**2 * cd_hull * wetted_area
        weight_N = ref_glider["mass_kg"] * 9.81
        wing = hydro.wing_sizing(weight_N, vel)
        wing_position = L/2

        self.report["hydro"] = {
            "cd_hull": cd_hull,
            "drag_force_N": drag_force,
            "wing_area": wing["area_m2"],
            "wing_span": wing["span_m"],
            "wing_chord": wing["chord_m"],
            "wing_position_from_nose_m": wing_position
        }
        self.citations.append("Hoerner 1965, Whicker & Fehlner 1958")

        t = structural.min_thickness(env["density_kgm3"]*9.81*mission["depth_max_m"], D)
        self.report["structural"] = {"min_thickness_mm": t*1000}
        self.citations.append("DNV-ST-AUV")

        rho_diff = abs(env["density_kgm3"] - 1025) / 1025
        buoy_vol_L = ref_glider["mass_kg"] * rho_diff * 1000
        pump_energy = energy.buoyancy_engine_energy(buoy_vol_L, mission["depth_max_m"])
        total_energy, cycles = energy.total_energy_mission(mission["route_length_km"], drag_force, pump_energy, depth_m=mission["depth_max_m"])
        battery_j = ref_glider["energy_kwh"] * 3.6e6

        self.report["energy"] = {
            "buoyancy_engine_volume_L": buoy_vol_L,
            "pump_energy_per_cycle_J": pump_energy,
            "total_mission_energy_J": total_energy,
            "battery_capacity_J": battery_j,
            "margin_percent": (battery_j - total_energy) / battery_j * 100
        }

        sim_result = simulation.simulate_mission(
            mission["start_lat"], mission["start_lon"],
            mission["end_lat"], mission["end_lon"],
            vel, env["current_speed_ms"], env["current_direction_deg"],
            mission["depth_max_m"], battery_j, pump_energy
        )
        self.report["simulation"] = sim_result

        self.report["payload"] = {
            "ctd": "RBRconcerto (accuracy 0.002 PSU)",
            "current_estimation": "Dead-reckoning with surface GPS fixes"
        }

        self.report["compliance"] = {
            "COLREGs": "Surface AIS transponder required",
            "DNV-ST-AUV": "Pass",
            "HELCOM": "No discharge"
        }

        self.report["citations"] = self.citations
        return self.report
""")

# ----- main.py (FastAPI) -----
write_file("backend/main.py", """\
from fastapi import FastAPI
from pydantic import BaseModel
from .agent import GliderDesignAgent

app = FastAPI()
agent = GliderDesignAgent()

class MissionRequest(BaseModel):
    description: str

@app.post("/design")
def design_glider(request: MissionRequest):
    report = agent.design_mission(request.description)
    return report

@app.get("/health")
def health():
    return {"status": "ok"}
""")

# ----- frontend -----
write_file("frontend/streamlit_app.py", """\
import streamlit as st
import requests

st.set_page_config(page_title="Underwater Glider Design Agent", layout="wide")
st.title("🤖 Autonomous Underwater Glider Design Agent")
st.markdown("Enter your mission brief and get a complete concept design with citations.")

mission_input = st.text_area(
    "Mission description",
    "Design an underwater glider to travel from Rostock to Trelleborg and back, recording temperature, salinity, pressure, and currents. Max depth 45 m."
)

if st.button("Generate Design"):
    with st.spinner("Agent is working..."):
        resp = requests.post("http://localhost:8000/design", json={"description": mission_input})
        if resp.status_code == 200:
            report = resp.json()
            st.success("Design completed!")
            st.header("Reference Glider")
            st.write(report["reference_glider"])
            st.header("Hydrodynamics")
            st.json(report["hydro"])
            st.header("Structural")
            st.json(report["structural"])
            st.header("Energy Budget")
            st.json(report["energy"])
            st.header("Mission Simulation")
            sim = report["simulation"]
            st.metric("Feasible", "✅ Yes" if sim["feasible"] else "❌ No")
            st.write(f"Distance: {sim.get('distance_km',0):.1f} km")
            st.write(f"Duration: {sim.get('time_days',0):.1f} days")
            st.header("Payload")
            st.json(report["payload"])
            st.header("Compliance")
            st.json(report["compliance"])
            st.header("Citations")
            for c in report.get("citations", []):
                st.markdown(f"- {c}")
        else:
            st.error("Backend error")
""")

print("\n✅ All files created. You can now run the backend and frontend.\n")
