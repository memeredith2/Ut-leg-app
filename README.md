
# UT Weld Legs Visualizer+

A tiny Streamlit app to visualize ultrasonic angled-beam inspection geometry:
- Move the **probe index** and see **1st/2nd (and optional 3rd) legs**
- Optional **Snell's law** to compute refracted shear angle from wedge
- Simple **V-groove weld overlay**
- Optional **beam spread** fan (±deg)

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Use on iPad (no coding)
You can't run Streamlit *on* iPad directly, but you can **deploy to the cloud** and open it in Safari like a normal website.

### Option A — Streamlit Community Cloud (free)
1. Create a GitHub account and new repo; upload `app.py` and `requirements.txt`.
2. Go to https://share.streamlit.io, sign in with GitHub, and choose your repo + `app.py`.
3. Wait ~1–3 minutes for build, then open the URL on your iPad.

### Option B — Hugging Face Spaces (free tier)
1. Create a Space → type **Streamlit**.
2. Upload `app.py` and `requirements.txt`.
3. Open the Space URL on your iPad.

### Option C — Your own server
Deploy on Render/Railway/fly.io or any VM. Run `streamlit run app.py --server.port 8501 --server.address 0.0.0.0` and open the public URL.

## Notes
- Angles are **refracted shear** in the workpiece when entered directly.
- Snell mode computes β from wedge incidence and velocities.
- Geometry only (no TCG/DAC, no mode conversions).

## Next ideas
- Weld presets (double-V, fillet), fusion-face line, probe index offset, unit toggle, image export.
- Material library persistence (JSON).
- Simple DAC/TCG scaffolding and scan annotation.
