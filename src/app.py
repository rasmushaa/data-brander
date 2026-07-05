import streamlit as st

from colormap_preview import render_colormap_row
from palette_exports import export_colormaps_excel, export_colormaps_json
from plotly_examples import render_plotly_examples
from theme_overrides import (
    THEME_PRESETS,
    THEME_COLOR_SETTINGS,
    inject_app_overrides,
    theme_color_controls,
    theme_preset_buttons,
)


DEFAULT_COLORMAPS = {
    "quantitative": ["#1c83e1", "#21c354", "#faca2b", "#ea4bff", "#55b8fa", "#ff3d3d"],
    "gradient": ["#f4f6f5", "#52a0e8", "#4473D8", "#1B49AC", "#17377A", "#0F2147"],
    "divergence": ["#1c83e1", "#f4f6f5", "#ff4b4b"],
}
CACHE_MAX_ENTRIES = 128


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def cached_excel_export(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
) -> bytes:
    return export_colormaps_excel(app_colors, colormaps)


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def cached_json_export(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
) -> str:
    return export_colormaps_json(app_colors, colormaps)


st.set_page_config(layout="wide")

# Sidebar UI for application-level theme overrides
with st.sidebar:
    st.title("Application Theme")
    theme_preset_buttons(st, THEME_PRESETS)
    colors = theme_color_controls(st, THEME_COLOR_SETTINGS)
    inject_app_overrides(colors)

grid_color = colors["borderColor"]


st.title("Data Branding Studio")
with st.container():
    current_colormaps = {
        name: st.session_state.get(f"{name}_colors", default_colors)
        for name, default_colors in DEFAULT_COLORMAPS.items()
    }
    intro_col, export_col = st.columns([4, 1], vertical_alignment="bottom")
    intro_col.markdown(
        """
        1. Choose the application theme, or create your own
        2. Personalize the color palette for your taste
        3. Visualize your colors with an example data
        4. Export your custom color palette for use in your own applications
        """
    )
    with export_col.container(horizontal=True, horizontal_alignment="right"):
        st.download_button(
            "Download Excel",
            cached_excel_export(colors, current_colormaps),
            file_name="data_branding_colors.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        st.download_button(
            "Download JSON",
            cached_json_export(colors, current_colormaps),
            file_name="data_branding_colors.json",
            mime="application/json",
        )


def render_palette_rows() -> None:
    """Render the visualization color map rows.

    Returns
    -------
    None
        Renders three Streamlit rows for palette editing and preview.
    """
    render_colormap_row(
        "Sequential color palette",
        "quantitative_colors",
        DEFAULT_COLORMAPS["quantitative"],
        smooth=False,
        grid_color=grid_color,
    )
    render_colormap_row(
        "Color gradient",
        "gradient_colors",
        DEFAULT_COLORMAPS["gradient"],
        smooth=True,
        grid_color=grid_color,
    )
    render_colormap_row(
        "Divergence map",
        "divergence_colors",
        DEFAULT_COLORMAPS["divergence"],
        smooth=True,
        grid_color=grid_color,
    )


render_palette_rows()

plotly_palettes = {
    "quantitative": st.session_state.get("quantitative_colors", []),
    "gradient": st.session_state.get("gradient_colors", []),
    "divergence": st.session_state.get("divergence_colors", []),
}
render_plotly_examples(plotly_palettes, grid_color, colors["backgroundColor"])
