# Data Branding Studio

Data Branding Studio is a Streamlit app for building a small visual identity kit for data applications.  
It lets you tune application theme colors, edit visualization palettes,   
preview those choices across Plotly and Altair examples, and export the finished palette for reuse.

![Data Branding Studio](data_branding_studio.png)

## Features

- Theme controls for app background, text, borders, buttons, and sidebar colors.
- Preset light, dark, and warm theme starting points.
- Editable sequential, gradient, and divergence visualization palettes.
- Live Altair palette previews and Plotly chart examples.
- Optimized/cached chart generation for a smoother Streamlit experience.
- Human-readable Excel export plus JSON export for developer workflows.

## Project Structure

```text
.
├── src/app.py                  # Streamlit entrypoint
├── src/plotly_examples.py      # Plotly example gallery
├── src/colormap_preview.py     # Palette editor previews
├── src/palette_exports.py      # Excel and JSON export helpers
├── uv.lock                     # locked uv environment
├── requirements.txt            # pip requirements exported from uv
├── Dockerfile                  # Optional container runtime
└── data_branding_studio.png    # README screenshot
```

## Run Locally

With `uv`:

```bash
uv sync
uv run streamlit run src/app.py
```

With `pip`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py
```

The app starts at `http://localhost:8501`.

## Run With Docker

```bash
docker build -t data-branding-studio .
docker run --rm -p 8501:8501 data-branding-studio
```

Open `http://localhost:8501` after the container starts.

## Update Requirements

`requirements.txt` is exported from the uv lockfile:

```bash
uv export --format requirements-txt --no-hashes --output-file requirements.txt
```

Commit `requirements.txt` with app changes so pip-based deploy targets, including
the Dockerfile in this repo, can install the same dependency set.

## Publish On Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to Streamlit Community Cloud and choose **Create app**.
3. Select the GitHub repository and branch.
4. Set the app entrypoint to `src/app.py`.
5. Use a Python version compatible with this project, ideally the same version
   used locally.
6. Deploy the app.

Community Cloud runs apps from the repository root. This repository includes
`uv.lock` for uv-based installs and `requirements.txt` for pip-based installs.
Keep local assets such as `src/finland-postal-codes.geojson` committed, and test
locally from the root with:

```bash
streamlit run src/app.py
```

Official deployment references:

- [Deploy your app on Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app)
- [App dependencies for Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
