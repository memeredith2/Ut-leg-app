
import math
import streamlit as st
import matplotlib.pyplot as plt

# ----------------------------
# Presets
# ----------------------------
MATERIALS = {
    "Carbon Steel (S-wave≈3230 m/s, L≈5900)": {"Vs": 3230.0, "Vl": 5900.0},
    "Stainless (S-wave≈3000, L≈5790)": {"Vs": 3000.0, "Vl": 5790.0},
    "Aluminum (S≈3100, L≈6320)": {"Vs": 3100.0, "Vl": 6320.0},
    "Titanium (S≈3100, L≈6100)": {"Vs": 3100.0, "Vl": 6100.0},
}

WEDGE = {
    "Rexolite/Perspex (L≈2330)": 2330.0,
    "Acrylic (L≈2730)": 2730.0,
    "Custom...": None,
}

# ----------------------------
# Geometry / Math
# ----------------------------
def first_leg_surface_distance(thickness_mm: float, angle_deg: float) -> float:
    beta = math.radians(angle_deg)
    return thickness_mm * math.tan(beta)

def skip_distance(thickness_mm: float, angle_deg: float) -> float:
    return 2.0 * first_leg_surface_distance(thickness_mm, angle_deg)

def path_length_one_leg(thickness_mm: float, angle_deg: float) -> float:
    beta = math.radians(angle_deg)
    return thickness_mm / math.cos(beta)

def segments_for_ray(thickness_mm: float, angle_deg: float, index_x_mm: float, legs: int = 2):
    beta = math.radians(angle_deg)
    x1 = first_leg_surface_distance(thickness_mm, angle_deg)
    segs = []
    # 1st leg
    segs.append(((index_x_mm, 0.0), (index_x_mm + x1, thickness_mm)))
    if legs >= 2:
        segs.append(((index_x_mm + x1, thickness_mm), (index_x_mm + 2*x1, 0.0)))
    if legs >= 3:
        segs.append(((index_x_mm + 2*x1, 0.0), (index_x_mm + 3*x1, thickness_mm)))
    return segs

def snell_refracted_shear(wedge_incident_deg: float, Vlw: float, Vs_steel: float):
    """Compute refracted shear angle in test piece from wedge longitudinal incidence using Snell's law:
       sin(alpha)/Vlw = sin(beta)/Vs
       alpha = wedge_incident_deg, Vlw = wedge longitudinal velocity, Vs = shear in workpiece
    """
    alpha = math.radians(wedge_incident_deg)
    s = (math.sin(alpha) * Vs_steel) / Vlw
    # clamp for safety
    s = min(max(s, -1.0), 1.0)
    beta = math.asin(s)
    return math.degrees(beta)

def draw_v_groove(ax, center_x, thickness_mm, bevel_deg=30.0, root_open=2.0, root_face=0.0, cap_height=0.0):
    """Simple symmetric single-V groove outline with optional cap."""
    # Groove depth assumed full thickness (no root face by default)
    bevel = math.radians(bevel_deg)
    # Intersection at center; compute top x-offset where face meets surface
    # tan(bevel) = (thickness - root_face) / x_offset  -> x_offset = (thickness-root_face)/tan
    effective = max(thickness_mm - root_face, 1e-6)
    x_off = effective / math.tan(bevel)
    # Left/right face lines
    ax.plot([center_x - x_off, center_x], [0, thickness_mm - root_face], linewidth=1)
    ax.plot([center_x + x_off, center_x], [0, thickness_mm - root_face], linewidth=1)
    # Root opening at surface (simplified representation across top)
    if root_open > 0:
        ax.plot([center_x - root_open/2, center_x + root_open/2], [0, 0], linewidth=3, alpha=0.3)
    # Optional cap (simple triangle)
    if cap_height > 0:
        cap_half = cap_height / math.tan(bevel)
        ax.plot([center_x - cap_half, center_x, center_x + cap_half], [0, -cap_height, 0], linewidth=1)

def draw_beam_spread(ax, thickness_mm, angle_deg, index_x_mm, spread_deg=5.0, legs=2):
    """Draw two boundary rays with +/- spread_deg around refracted angle."""
    for delta in (-spread_deg, spread_deg):
        segs = segments_for_ray(thickness_mm, angle_deg + delta, index_x_mm, legs=legs)
        for (x0,z0),(x1,z1) in segs:
            ax.plot([x0,x1],[z0,z1], linewidth=1, alpha=0.6)

# ----------------------------
# UI
# ----------------------------
st.set_page_config(page_title="UT Weld Legs Visualizer+", page_icon="📐", layout="wide")
st.title("Ultrasonic Weld Inspection – Legs, Weld Overlay, & (optional) Beam Spread")

with st.sidebar:
    st.header("Workpiece & Angle")
    mat = st.selectbox("Workpiece material", list(MATERIALS.keys()), index=0)
    Vs = MATERIALS[mat]["Vs"]
    Vl = MATERIALS[mat]["Vl"]
    thickness = st.number_input("Thickness (mm)", min_value=5.0, max_value=500.0, value=25.0, step=0.5, format="%.1f")

    st.divider()
    use_snell = st.checkbox("Compute refracted angle from wedge (Snell)", value=False)
    if use_snell:
        wedge_name = st.selectbox("Wedge material", list(WEDGE.keys()), index=0)
        Vlw = WEDGE[wedge_name]
        if Vlw is None:
            Vlw = st.number_input("Custom wedge longitudinal velocity (m/s)", min_value=1000.0, max_value=4000.0, value=2330.0, step=10.0)
        alpha_in = st.slider("Wedge incident angle α (deg)", min_value=10, max_value=90, value=36, step=1)
        beta = snell_refracted_shear(alpha_in, Vlw, Vs)
        angle = st.slider("Refracted shear angle β (deg)", min_value=30, max_value=80, value=int(round(beta)), step=1)
        st.caption(f"Computed β≈{beta:.1f}° from Snell's law; adjust slider if needed.")
    else:
        angle = st.slider("Refracted shear angle β (deg)", min_value=30, max_value=80, value=60, step=1)

    st.divider()
    st.header("Probe & Display")
    index_x = st.slider("Probe index X (mm)", min_value=-600, max_value=600, value=-50, step=1)
    legs = st.radio("Legs to show", [2,3], index=0, horizontal=True)
    show_spread = st.checkbox("Show beam spread (±°)", value=False)
    spread_deg = st.slider("± spread angle (deg)", min_value=1, max_value=15, value=5, step=1, disabled=not show_spread)

    st.divider()
    st.header("Weld Overlay")
    show_weld = st.checkbox("Show V-groove overlay", value=True)
    bevel = st.slider("V-bevel (per side) (deg)", min_value=10, max_value=45, value=30, step=1, disabled=not show_weld)
    root_open = st.number_input("Root opening (mm)", min_value=0.0, max_value=10.0, value=2.0, step=0.5, format="%.1f", disabled=not show_weld)
    root_face = st.number_input("Root face (mm)", min_value=0.0, max_value=10.0, value=0.0, step=0.5, format="%.1f", disabled=not show_weld)
    cap_height = st.number_input("Cap height (mm)", min_value=0.0, max_value=10.0, value=0.0, step=0.5, format="%.1f", disabled=not show_weld)

# Derived values
x1 = first_leg_surface_distance(thickness, angle)
S = skip_distance(thickness, angle)
L1 = path_length_one_leg(thickness, angle)

# Plot
fig, ax = plt.subplots(figsize=(10, 5))

# Plate
pad = max(100.0, 0.7 * S + 60)
xmin, xmax = -pad, pad
ax.plot([xmin, xmax], [0, 0], linewidth=2)                # top surface
ax.plot([xmin, xmax], [thickness, thickness], linewidth=2)  # backwall

# Weld centerline
ax.axvline(0.0, linestyle="--", linewidth=1)

# Weld overlay
if show_weld:
    draw_v_groove(ax, 0.0, thickness, bevel_deg=bevel, root_open=root_open, root_face=root_face, cap_height=cap_height)

# Beam path
segs = segments_for_ray(thickness, angle, index_x, legs=legs)
for i, ((x0,z0),(x1p,z1p)) in enumerate(segs, start=1):
    ax.plot([x0, x1p], [z0, z1p], linewidth=2)
    ax.text((x0+x1p)/2, (z0+z1p)/2, f"{i}ᵗʰ leg", fontsize=9, ha="center", va="bottom")

# Optional beam spread
if show_spread:
    draw_beam_spread(ax, thickness, angle, index_x, spread_deg=spread_deg, legs=legs)

# Index & skip markers
ax.plot(index_x, 0, marker="^", markersize=10)
ax.text(index_x, -3, "Index", ha="center", va="top", fontsize=9)
ax.plot([index_x + S/2, index_x + S], [0, 0], marker="o", linestyle="None")
ax.text(index_x + S/2, -3, "½ Skip", ha="center", va="top", fontsize=9)
ax.text(index_x + S, -3, "Skip", ha="center", va="top", fontsize=9)

# View
ax.set_aspect('equal', adjustable='box')
ax.set_xlim(xmin, xmax)
ax.set_ylim(thickness + 12, -15)
ax.set_xlabel("Surface Distance X (mm)")
ax.set_ylabel("Depth Z (mm)")
ax.grid(True, which="both", linewidth=0.5, alpha=0.4)
st.pyplot(fig, clear_figure=True)

# Readouts
col1, col2, col3 = st.columns(3)
col1.metric("First-leg distance (mm)", f"{x1:.1f}")
col2.metric("Skip distance S (mm)", f"{S:.1f}")
col3.metric("One-leg length L₁ (mm)", f"{L1:.1f}")

st.caption("MVP model for training/visualization. Geometry only; no mode conversion, attenuation, or sizing algorithms. β is the refracted shear angle in the workpiece.")

