import streamlit as st


WARM_COLOR_SETTINGS = [
    {
        "label": "App background",
        "key": "backgroundColor",
        "default": "#f4f6f5",
    },
    {
        "label": "Button color",
        "key": "secondaryBackgroundColor",
        "default": "#F4F1ED",
    },
    {
        "label": "Line color",
        "key": "borderColor",
        "default": "#d3d2ca",
    },
    {
        "label": "Text color",
        "key": "textColor",
        "default": "#3d3a2a",
    },
    {
        "label": "Sidebar background",
        "key": "sidebar.backgroundColor",
        "default": "#f0f0ec",
    },
    {
        "label": "Sidebar text color",
        "key": "sidebar.textColor",
        "default": "#3d3a2a",
    },
]

LIGHT_THEME_COLOR_SETTINGS = [
    {
        "label": "App background",
        "key": "backgroundColor",
        "default": "#ffffff",
    },
    {
        "label": "Button color",
        "key": "secondaryBackgroundColor",
        "default": "#ffffff",
    },
    {
        "label": "Line color",
        "key": "borderColor",
        "default": "#e2e2e2",
    },
    {
        "label": "Text color",
        "key": "textColor",
        "default": "#1a1a18",
    },
    {
        "label": "Sidebar background",
        "key": "sidebar.backgroundColor",
        "default": "#f3f3f3",
    },
    {
        "label": "Sidebar text color",
        "key": "sidebar.textColor",
        "default": "#272724",
    },
]

DARK_THEME_COLOR_SETTINGS = [
    {
        "label": "App background",
        "key": "backgroundColor",
        "default": "#000000",
    },
    {
        "label": "Button color",
        "key": "secondaryBackgroundColor",
        "default": "#1C1C1C",
    },
    {
        "label": "Line color",
        "key": "borderColor",
        "default": "#202020",
    },
    {
        "label": "Text color",
        "key": "textColor",
        "default": "#e1e1e1",
    },
    {
        "label": "Sidebar background",
        "key": "sidebar.backgroundColor",
        "default": "#141414",
    },
    {
        "label": "Sidebar text color",
        "key": "sidebar.textColor",
        "default": "#e1e1e1",
    },
]


THEME_COLOR_SETTINGS = WARM_COLOR_SETTINGS
THEME_PRESETS = {
    "Warm": WARM_COLOR_SETTINGS,
    "Light": LIGHT_THEME_COLOR_SETTINGS,
    "Dark": DARK_THEME_COLOR_SETTINGS,
}


def theme_preset_buttons(
    container,
    presets: dict[str, list[dict[str, str]]],
    key_prefix: str = "theme",
) -> None:
    """Render buttons that apply predefined theme colors.

    Parameters
    ----------
    container : streamlit.delta_generator.DeltaGenerator
        Streamlit container that receives the preset buttons.
    presets : dict[str, list[dict[str, str]]]
        Theme presets keyed by the user-facing preset name.
    key_prefix : str, optional
        Prefix used by the related color picker widget keys.

    Returns
    -------
    None
        Updates color picker session state and reruns the app when clicked.
    """
    columns = container.columns(len(presets))
    for column, (name, settings) in zip(columns, presets.items(), strict=True):
        if column.button(name, key=f"{key_prefix}_preset_{_slug(name)}"):
            _apply_theme_settings(settings, key_prefix)
            st.rerun()


def theme_color_controls(
    container,
    settings: list[dict[str, str]],
    key_prefix: str = "theme",
) -> dict[str, str]:
    """Render color pickers for Streamlit theme colors.

    Parameters
    ----------
    container : streamlit.delta_generator.DeltaGenerator
        Streamlit container that receives the color controls.
    settings : list[dict[str, str]]
        Color settings with a UI label, Streamlit key, and default hex value.
    key_prefix : str, optional
        Prefix used to keep Streamlit widget keys unique.

    Returns
    -------
    dict[str, str]
        Selected color values keyed by Streamlit theme color name.
    """
    colors = {}
    for setting in settings:
        streamlit_key = setting["key"]
        colors[streamlit_key] = container.color_picker(
            setting["label"],
            setting["default"],
            key=f"{key_prefix}_{streamlit_key}",
        )
    return colors


def inject_app_overrides(
    colors: dict[str, str],
) -> None:
    """Apply app-level Streamlit theme overrides.

    Parameters
    ----------
    colors : dict[str, str]
        Color values keyed by Streamlit theme color name.

    Returns
    -------
    None
        Injects CSS into the Streamlit app.
    """
    css_vars = _css_variables(colors)

    st.markdown(
        f"""
        <style>
        :root {{
            {css_vars}
        }}

        .stApp {{
            background-color: var(--background-color);
            color: var(--text-color);
            font-family: var(--app-font-body);
        }}

        .stApp p,
        .stApp div,
        .stApp label,
        .stApp span {{
            color: var(--text-color);
            font-family: var(--app-font-body);
        }}

        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp h5,
        .stApp h6 {{
            font-family: var(--app-font-heading);
        }}

        .stApp a {{
            color: var(--link-color);
        }}

        section[data-testid="stSidebar"] {{
            background-color: var(--sidebar-background-color);
            border-color: var(--border-color);
        }}

        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] * {{
            color: var(--sidebar-text-color);
        }}

        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stExpander"],
        div[data-testid="stForm"],
        div[data-testid="stMetric"],
        button[data-testid="stBaseButton-secondary"],
        button[data-testid="stBaseButton-tertiary"],
        div[data-testid="stColorPicker"] button,
        div[data-testid="stColorPicker"] input,
        div[data-testid="stNumberInput"] button,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stNumberInput"] div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        textarea {{
            background-color: var(--secondary-background-color);
        }}

        [data-testid="stBaseButton-primary"] {{
            border-color: var(--border-color);
        }}

        [data-testid="stDataFrame"] {{
            border-color: var(--border-color);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _css_variables(colors: dict[str, str], prefix: str | None = None) -> str:
    return "\n".join(
        f"--{_css_name(name, prefix)}: {value};" for name, value in colors.items()
    )


def _css_name(name: str, prefix: str | None = None) -> str:
    clean_name = name.replace(".", "-")
    css_name = "".join(
        f"-{char.lower()}" if char.isupper() else char for char in clean_name
    )
    return f"{prefix}-{css_name}" if prefix else css_name


def _apply_theme_settings(settings: list[dict[str, str]], key_prefix: str) -> None:
    for setting in settings:
        st.session_state[f"{key_prefix}_{setting['key']}"] = setting["default"]


def _slug(value: str) -> str:
    return value.lower().replace(" ", "_")
