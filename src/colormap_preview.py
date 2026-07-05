import math

import altair as alt
import streamlit as st


CACHE_MAX_ENTRIES = 128


def render_colormap_row(
    title: str,
    state_key: str,
    default_colors: list[str],
    smooth: bool,
    grid_color: str,
    tick_count: int | None = None,
    x_limits: tuple[float, float] | None = None,
    y_limits: tuple[float, float] | None = None,
) -> None:
    """Render controls and preview chart for one colormap.

    Parameters
    ----------
    title : str
        Row title shown above the controls and chart.
    state_key : str
        Streamlit session state key used to store the color list.
    default_colors : list[str]
        Initial color values for the map.
    smooth : bool
        Whether to interpolate smoothly between color points.
    grid_color : str
        Color used for chart grid lines and axis defaults.
    tick_count : int, optional
        Number of x-axis ticks sampled between 0 and 1.
    x_limits : tuple[float, float], optional
        X-axis limits used for both function sampling and chart view.
    y_limits : tuple[float, float], optional
        Y-axis limits used only for chart view.

    Returns
    -------
    None
        Renders Streamlit widgets and chart output.
    """
    column_widths = [1, 2]
    default_tick_count = 300
    minimum_colors = 2
    picker_column_count = 5
    preview_tick_count = tick_count or default_tick_count

    if state_key not in st.session_state:
        st.session_state[state_key] = default_colors.copy()

    control_col, chart_col = st.columns(column_widths)
    control_container = control_col.container(border=True)

    with control_container:
        button_container = st.container(
            horizontal=True,
            horizontal_alignment="left"
        )
        with button_container:
            st.subheader(title)
            if st.button("+", key=f"{state_key}_add"):
                st.session_state[state_key].append(st.session_state[state_key][-1])
            if st.button("-", key=f"{state_key}_remove"):
                if len(st.session_state[state_key]) > minimum_colors:
                    st.session_state[state_key].pop()

        colors = []
        picker_cols = st.columns(picker_column_count)
        for index, color in enumerate(st.session_state[state_key]):
            picker_col = picker_cols[index % picker_column_count]
            colors.append(
                picker_col.color_picker(
                    f"Color {index + 1}",
                    color,
                    key=f"{state_key}_color_{index}",
                )
            )
        st.session_state[state_key] = colors

    with chart_col:
        st.altair_chart(
            colormap_line_chart(
                colors,
                smooth=smooth,
                grid_color=grid_color,
                tick_count=preview_tick_count,
                x_limits=x_limits,
                y_limits=y_limits,
            ),
            width="stretch"
        )


def colormap_line_chart(
    colors: list[str],
    smooth: bool,
    grid_color: str,
    tick_count: int,
    x_limits: tuple[float, float] | None = None,
    y_limits: tuple[float, float] | None = None,
) -> alt.Chart:
    """Build a segmented sine wave line chart.

    Parameters
    ----------
    colors : list[str]
        Color points used to color the line from x=0 to x=1.
    smooth : bool
        Whether to interpolate colors smoothly between color points.
    grid_color : str
        Color used for chart grid lines and axis defaults.
    tick_count : int
        Number of x-axis ticks sampled between 0 and 1.
    x_limits : tuple[float, float], optional
        X-axis limits used for both function sampling and chart view.
    y_limits : tuple[float, float], optional
        Y-axis limits used only for chart view.

    Returns
    -------
    altair.Chart
        Altair chart with each line segment colored by the colormap.
    """
    chart_height = 320
    default_x_limits = (0.0, 2.0)
    default_y_limits = (-1.0, 7.0)
    x_domain = x_limits or default_x_limits
    y_domain = y_limits or default_y_limits
    records, segment_names, segment_colors = _line_records(
        tuple(colors), smooth, tick_count, x_domain
    )

    return (
        alt.Chart(alt.Data(values=records))
        .mark_line(strokeWidth=4, clip=True)
        .encode(
            x=alt.X(
                "x:Q",
                axis=alt.Axis(
                    domainColor=grid_color,
                    gridColor=grid_color,
                    tickColor=grid_color,
                ),
                scale=alt.Scale(domain=list(x_domain)),
                title="x",
            ),
            y=alt.Y(
                "y:Q",
                axis=alt.Axis(
                    domainColor=grid_color,
                    gridColor=grid_color,
                    tickColor=grid_color,
                ),
                scale=alt.Scale(domain=list(y_domain)),
                title="sine wave",
            ),
            color=alt.Color(
                "segment:N",
                scale=alt.Scale(domain=segment_names, range=segment_colors),
                legend=None,
            ),
            order=alt.Order("point_order:Q"),
        )
        .properties(height=chart_height)
        .configure_axis(
            domainColor=grid_color,
            gridColor=grid_color,
            tickColor=grid_color,
        )
        .configure(background="transparent")
        .configure_view(fill="transparent", stroke=None)
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _line_records(
    colors: tuple[str, ...],
    smooth: bool,
    tick_count: int,
    x_limits: tuple[float, float],
) -> tuple[list[dict[str, float | str]], list[str], list[str]]:
    records = []
    segment_names = []
    segment_colors = []
    x_min, x_max = x_limits
    x_range = x_max - x_min

    for index in range(tick_count - 1):
        start_position = index / (tick_count - 1)
        end_position = (index + 1) / (tick_count - 1)
        x_start = x_min + start_position * x_range
        x_end = x_min + end_position * x_range
        midpoint = (x_start + x_end) / 2
        midpoint_position = (midpoint - x_min) / x_range
        segment = f"segment_{index}"
        color = _color_at(colors, midpoint_position, smooth)

        segment_names.append(segment)
        segment_colors.append(color)
        records.extend(
            [
                {
                    "x": x_start,
                    "y": _preview_value(x_start),
                    "segment": segment,
                    "point_order": index * 2,
                },
                {
                    "x": x_end,
                    "y": _preview_value(x_end),
                    "segment": segment,
                    "point_order": index * 2 + 1,
                },
            ]
        )

    return records, segment_names, segment_colors


def _preview_value(x: float) -> float:
    power = 2
    base_sine_amplitude = 0.4
    power_amplitude_relation = 0.50
    base_frequency = 0.7
    frequency_sweep = 3.0
    phase_offset = 0.0
    normalized_x = (x + 1) / 2
    power_value = abs(x) ** power
    sine_amplitude = base_sine_amplitude + power_amplitude_relation * power_value
    frequency = base_frequency + frequency_sweep * normalized_x
    sine_value = sine_amplitude * math.sin(2 * math.pi * frequency * x + phase_offset)
    return power_value + sine_value


def _color_at(colors: list[str], position: float, smooth: bool) -> str:
    if not smooth:
        color_index = min(int(position * len(colors)), len(colors) - 1)
        return colors[color_index]

    scaled_position = position * (len(colors) - 1)
    left_index = min(int(scaled_position), len(colors) - 2)
    amount = scaled_position - left_index
    return _mix_hex(colors[left_index], colors[left_index + 1], amount)


def _mix_hex(start_color: str, end_color: str, amount: float) -> str:
    start_rgb = _hex_to_rgb(start_color)
    end_rgb = _hex_to_rgb(end_color)
    mixed = [
        round(start + (end - start) * amount)
        for start, end in zip(start_rgb, end_rgb, strict=True)
    ]
    return _rgb_to_hex(mixed)


def _hex_to_rgb(color: str) -> list[int]:
    clean_color = color.lstrip("#")
    return [int(clean_color[index : index + 2], 16) for index in (0, 2, 4)]


def _rgb_to_hex(rgb: list[int]) -> str:
    return "#" + "".join(f"{value:02x}" for value in rgb)
