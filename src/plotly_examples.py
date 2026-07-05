import json
import math
import random
from collections.abc import Callable
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st


CACHE_MAX_ENTRIES = 128
CHART_FAMILY_TITLES = {
    "Scatter": "Plotly scatter examples",
    "Postal maps": "Plotly postal code map examples",
    "Lines": "Plotly line examples",
    "Bars": "Plotly bar examples",
    "Grouped bars": "Plotly grouped bar examples",
    "Areas": "Plotly stacked area examples",
    "Heatmaps": "Plotly heatmap examples",
    "Pies": "Plotly pie examples",
}


def render_plotly_examples(
    palettes: dict[str, list[str]],
    grid_color: str,
    background_color: str,
) -> None:
    """Render scatter-map Plotly examples.

    Parameters
    ----------
    palettes : dict[str, list[str]]
        Color maps keyed by quantitative, gradient, and divergence.
    grid_color : str
        Color used for figure grid lines and axis defaults.
    background_color : str
        App background color used to choose light or dark map tiles.

    Returns
    -------
    None
        Renders Streamlit controls and Plotly scatter examples.
    """
    fallback_quantitative = ["#1c83e1", "#21c354", "#faca2b", "#ea4bff"]
    fallback_gradient = ["#f4f6f5", "#52a0e8", "#17377A"]
    fallback_divergence = ["#1c83e1", "#f4f6f5", "#ff4b4b"]
    quantitative_colors = tuple(palettes.get("quantitative") or fallback_quantitative)
    gradient_colors = tuple(palettes.get("gradient") or fallback_gradient)
    divergence_colors = tuple(palettes.get("divergence") or fallback_divergence)

    st.header("Plotly examples")
    control_cols = st.columns(4)
    seed = control_cols[0].selectbox("Random seed", [1, 7, 21, 42, 99], index=3)
    data_amount = control_cols[1].selectbox("Data amount", ["small", "medium", "large"], index=1)
    segment_count = int(control_cols[2].number_input(
        "Segments",
        min_value=2,
        value=8,
        step=1,
    ))
    randomness = control_cols[3].selectbox(
        "Randomness",
        ["small", "medium", "large"],
        index=1,
    )

    for chart_family, title in CHART_FAMILY_TITLES.items():
        st.subheader(title)
        figures = _figures_for_family(
            chart_family,
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
            background_color,
        )
        _render_figure_row(figures)


def _figures_for_family(
    chart_family: str,
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
    background_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    if chart_family == "Scatter":
        return _scatter_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    if chart_family == "Postal maps":
        return _postal_map_figures(
            seed,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
            background_color,
        )
    if chart_family == "Lines":
        return _line_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    if chart_family == "Bars":
        return _bar_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    if chart_family == "Grouped bars":
        return _grouped_bar_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    if chart_family == "Areas":
        return _area_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    if chart_family == "Heatmaps":
        return _heatmap_figures(
            seed,
            data_amount,
            segment_count,
            randomness,
            quantitative_colors,
            gradient_colors,
            divergence_colors,
            grid_color,
        )
    return _pie_figures(
        seed,
        data_amount,
        segment_count,
        randomness,
        quantitative_colors,
        gradient_colors,
        divergence_colors,
    )


def _render_figure_row(figures: tuple[go.Figure, go.Figure, go.Figure]) -> None:
    columns = st.columns(3)
    for column, figure in zip(columns, figures, strict=True):
        column.plotly_chart(figure, width="stretch")


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _scatter_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    data = make_scatter_data(seed, data_amount, segment_count, randomness)
    density_values = density_counts(data)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_scatter(data, quantitative, grid_color),
        _density_scatter(
            data,
            density_values,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _density_scatter(
            data,
            density_values,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _postal_map_figures(
    seed: int,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
    background_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    postal_data, postal_geojson = make_postal_code_map_data(seed)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _postal_quantitative_map(
            postal_data,
            postal_geojson,
            quantitative,
            grid_color,
            background_color,
        ),
        _postal_value_map(
            postal_data,
            postal_geojson,
            "gradient_value",
            gradient_colorscale(gradient),
            grid_color,
            background_color,
            "Gradient",
        ),
        _postal_value_map(
            postal_data,
            postal_geojson,
            "divergence_value",
            divergence_colorscale(divergence),
            grid_color,
            background_color,
            "Divergence",
            value_range=(-1.0, 1.0),
            value_mid=0.0,
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _line_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    line_data = make_line_data(seed, data_amount, segment_count, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_lines(line_data, quantitative, grid_color),
        _mean_colored_lines(
            line_data,
            gradient,
            gradient_color,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _mean_colored_lines(
            line_data,
            divergence,
            divergence_color,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _bar_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    line_data = make_line_data(seed, data_amount, segment_count, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_bars(line_data, quantitative, grid_color),
        _mean_colored_bars(
            line_data,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _mean_colored_bars(
            line_data,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _grouped_bar_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    line_data = make_line_data(seed, data_amount, segment_count, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _grouped_segment_bars(line_data, data_amount, quantitative, grid_color),
        _grouped_value_bars(
            line_data,
            data_amount,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _grouped_value_bars(
            line_data,
            data_amount,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
            center_zero=True,
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _area_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    line_data = make_line_data(seed, data_amount, segment_count, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_areas(line_data, quantitative, grid_color),
        _sum_colored_areas(
            line_data,
            gradient,
            gradient_color,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _sum_colored_areas(
            line_data,
            divergence,
            divergence_color,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _heatmap_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
    grid_color: str,
) -> tuple[go.Figure, go.Figure, go.Figure]:
    heatmap_data = make_heatmap_data(seed, data_amount, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_heatmap(heatmap_data, segment_count, quantitative, grid_color),
        _value_heatmap(
            heatmap_data,
            gradient_colorscale(gradient),
            grid_color,
            "Gradient",
        ),
        _value_heatmap(
            heatmap_data,
            divergence_colorscale(divergence),
            grid_color,
            "Divergence",
            divergence=True,
        ),
    )


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _pie_figures(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
    quantitative_colors: tuple[str, ...],
    gradient_colors: tuple[str, ...],
    divergence_colors: tuple[str, ...],
) -> tuple[go.Figure, go.Figure, go.Figure]:
    line_data = make_line_data(seed, data_amount, segment_count, randomness)
    quantitative = list(quantitative_colors)
    gradient = list(gradient_colors)
    divergence = list(divergence_colors)
    return (
        _segment_pie(line_data, quantitative),
        _value_pie(line_data, gradient, gradient_color),
        _value_pie(line_data, divergence, divergence_color),
    )


def quantitative_color(colors: list[str], index: int) -> str:
    """Select a categorical color by cycling through the palette.

    Parameters
    ----------
    colors : list[str]
        Available categorical colors.
    index : int
        Zero-based category index.

    Returns
    -------
    str
        Hex color selected from the palette.
    """
    return colors[index % len(colors)]


def gradient_color(colors: list[str], value: float) -> str:
    """Map a numeric value to a smooth gradient color.

    Parameters
    ----------
    colors : list[str]
        Gradient color points.
    value : float
        Normalized value from 0 to 1.

    Returns
    -------
    str
        Interpolated hex color.
    """
    return _interpolate_colorscale(colors, value)


def divergence_color(colors: list[str], value: float) -> str:
    """Map a numeric value to a smooth divergence color.

    Parameters
    ----------
    colors : list[str]
        Divergence color points.
    value : float
        Normalized value from 0 to 1.

    Returns
    -------
    str
        Interpolated hex color.
    """
    return _interpolate_colorscale(colors, value)


def gradient_colorscale(colors: list[str]) -> list[list[float | str]]:
    """Create a smooth Plotly gradient colorscale.

    Parameters
    ----------
    colors : list[str]
        Gradient color points.

    Returns
    -------
    list[list[float | str]]
        Plotly colorscale stops from 0 to 1.
    """
    return _colorscale(colors)


def divergence_colorscale(colors: list[str]) -> list[list[float | str]]:
    """Create a smooth Plotly divergence colorscale.

    Parameters
    ----------
    colors : list[str]
        Divergence color points.

    Returns
    -------
    list[list[float | str]]
        Plotly colorscale stops from 0 to 1.
    """
    return _colorscale(colors)


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def make_scatter_data(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
) -> list[dict[str, float | int | str]]:
    """Create clustered scatter data from random centroids.

    Parameters
    ----------
    seed : int
        Random seed used for repeatable examples.
    data_amount : str
        Data size label: small, medium, or large.
    segment_count : int
        Number of generated groups.
    randomness : str
        Standard deviation around centroids: small, medium, or large.

    Returns
    -------
    list[dict[str, float | int | str]]
        Scatter records with x, y, centroid, and segment fields.
    """
    amount_by_name = {"small": 96, "medium": 240, "large": 600}
    std_by_name = {"small": 0.03, "medium": 0.07, "large": 0.14}
    record_count = amount_by_name[data_amount]
    point_std = std_by_name[randomness]
    rng = random.Random(seed)
    centroids = _random_centroids(segment_count, rng)
    records = []

    for index in range(record_count):
        segment = index % segment_count
        centroid_x, centroid_y = centroids[segment]
        x = centroid_x + rng.gauss(0, point_std)
        y = centroid_y + rng.gauss(0, point_std)
        records.append(
            {
                "x": x,
                "y": y,
                "centroid_x": centroid_x,
                "centroid_y": centroid_y,
                "segment": segment,
                "segment_name": f"Group {segment + 1}",
            }
        )

    return records


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def make_line_data(
    seed: int,
    data_amount: str,
    segment_count: int,
    randomness: str,
) -> list[dict[str, float | int | str]]:
    """Create segmented line data with noisy curves.

    Parameters
    ----------
    seed : int
        Random seed used for repeatable examples.
    data_amount : str
        Data size label: small, medium, or large.
    segment_count : int
        Number of generated line groups.
    randomness : str
        Noise amount around each line: small, medium, or large.

    Returns
    -------
    list[dict[str, float | int | str]]
        Line records with x, y, and segment fields.
    """
    points_by_name = {"small": 24, "medium": 48, "large": 96}
    noise_by_name = {"small": 0.03, "medium": 0.08, "large": 0.16}
    point_count = points_by_name[data_amount]
    noise = noise_by_name[randomness]
    rng = random.Random(seed + 1000)
    records = []

    for segment in range(segment_count):
        offset = rng.uniform(-0.8, 0.8)
        slope = rng.uniform(-0.8, 0.8)
        wave = rng.uniform(0.2, 0.8)
        phase = rng.uniform(0, 1)
        for index in range(point_count):
            x = index / max(point_count - 1, 1)
            y = (
                offset
                + slope * x
                + wave * _triangle_wave(x + phase)
                + rng.gauss(0, noise)
            )
            records.append(
                {
                    "x": x,
                    "y": y,
                    "segment": segment,
                    "segment_name": f"Line {segment + 1}",
                }
            )

    return records


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def make_heatmap_data(
    seed: int,
    data_amount: str,
    randomness: str,
) -> list[list[float]]:
    """Create repeatable heatmap values.

    Parameters
    ----------
    seed : int
        Random seed used for repeatable examples.
    data_amount : str
        Data size label: small, medium, or large.
    randomness : str
        Noise amount around the base heatmap gradient.

    Returns
    -------
    list[list[float]]
        Two-dimensional values normalized from 0 to 1.
    """
    size_by_name = {"small": 8, "medium": 12, "large": 18}
    noise_by_name = {"small": 0.10, "medium": 0.18, "large": 0.28}
    size = size_by_name[data_amount]
    noise = noise_by_name[randomness]
    rng = random.Random(seed + 3000)
    values = []

    for y_index in range(size):
        row = []
        y_position = y_index / max(size - 1, 1)
        for x_index in range(size):
            x_position = x_index / max(size - 1, 1)
            value = (x_position + y_position) / 2 + rng.gauss(0, noise)
            row.append(min(max(value, 0.0), 1.0))
        values.append(row)

    return values


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def make_postal_code_map_data(
    seed: int,
) -> tuple[list[dict[str, float | int | str]], dict[str, object]]:
    """Create postal-code map data from all GeoJSON features.

    Parameters
    ----------
    seed : int
        Random seed used for repeatable gradient and divergence values.

    Returns
    -------
    tuple[list[dict[str, float | int | str]], dict[str, object]]
        Postal-code records and a matching GeoJSON FeatureCollection.
    """
    geojson = _load_postal_geojson()
    rng = random.Random(seed + 2000)

    records = []
    for index, feature in enumerate(geojson.get("features", [])):
        properties = feature.get("properties") or {}
        postal_code = str(properties["postinumeroalue"])
        records.append(
            {
                "postal_code": postal_code,
                "segment": index,
                "gradient_value": rng.random(),
                "divergence_value": rng.uniform(-1, 1),
            }
        )

    return records, geojson


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def _load_postal_geojson() -> dict[str, object]:
    path = Path(__file__).with_name("finland-postal-codes.geojson")
    with path.open(encoding="utf-8") as file:
        geojson = json.load(file)

    selected_features = []
    for feature in geojson.get("features", []):
        properties = dict(feature.get("properties") or {})
        postal_code = str(properties["postinumeroalue"])
        feature_copy = dict(feature)
        feature_copy["id"] = postal_code
        feature_copy["properties"] = properties
        selected_features.append(feature_copy)

    return {
        "type": "FeatureCollection",
        "features": selected_features,
    }


def _random_centroids(
    segment_count: int,
    rng: random.Random,
) -> list[tuple[float, float]]:
    return [(rng.uniform(0, 1), rng.uniform(0, 1)) for _ in range(segment_count)]


@st.cache_data(show_spinner=False, max_entries=CACHE_MAX_ENTRIES)
def density_counts(data: list[dict[str, float | int | str]]) -> list[int]:
    """Count connected neighbors with an adaptive radius.

    Parameters
    ----------
    data : list[dict[str, float | int | str]]
        Scatter records with x and y fields.

    Returns
    -------
    list[int]
        Neighbor counts for each point using a radius that connects at least
        60 percent of points.
    """
    target_share = 0.6
    radius = 0.03
    radius_step = 0.02
    max_radius = 2.0
    if not data:
        return []

    while radius <= max_radius:
        counts = _neighbor_counts(data, radius)
        connected_share = sum(count > 0 for count in counts) / len(counts)
        if connected_share >= target_share:
            return counts
        radius += radius_step

    return _neighbor_counts(data, max_radius)


def _neighbor_counts(data: list[dict[str, float | int | str]], radius: float) -> list[int]:
    radius_squared = radius**2
    points = [(float(record["x"]), float(record["y"])) for record in data]
    cell_size = radius
    buckets: dict[tuple[int, int], list[int]] = {}

    for index, (x_value, y_value) in enumerate(points):
        bucket_key = (
            math.floor(x_value / cell_size),
            math.floor(y_value / cell_size),
        )
        buckets.setdefault(bucket_key, []).append(index)

    counts = []
    for index, (x_value, y_value) in enumerate(points):
        count = 0
        x_bucket = math.floor(x_value / cell_size)
        y_bucket = math.floor(y_value / cell_size)
        for nearby_x in range(x_bucket - 1, x_bucket + 2):
            for nearby_y in range(y_bucket - 1, y_bucket + 2):
                for other_index in buckets.get((nearby_x, nearby_y), []):
                    if index == other_index:
                        continue
                    other_x, other_y = points[other_index]
                    x_distance = x_value - other_x
                    y_distance = y_value - other_y
                    if x_distance**2 + y_distance**2 <= radius_squared:
                        count += 1
        counts.append(count)

    return counts


def _segment_scatter(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    figure = go.Figure()

    for segment, segment_records in _records_by_segment(data).items():
        figure.add_trace(
            go.Scatter(
                x=[record["x"] for record in segment_records],
                y=[record["y"] for record in segment_records],
                mode="markers",
                name=f"Group {segment + 1}",
                marker={
                    "color": quantitative_color(colors, segment),
                    "size": 8,
                    "opacity": 0.8,
                },
            )
        )

    return _style_scatter(figure, grid_color)


def _density_scatter(
    data: list[dict[str, float | int | str]],
    density_values: list[int],
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
) -> go.Figure:
    figure = go.Figure(
        go.Scatter(
            x=[record["x"] for record in data],
            y=[record["y"] for record in data],
            mode="markers",
            marker={
                "color": density_values,
                "colorscale": colorscale,
                "colorbar": {"title": colorbar_title},
                "size": 8,
                "opacity": 0.85,
            },
        )
    )
    return _style_scatter(figure, grid_color)


def _postal_quantitative_map(
    data: list[dict[str, float | int | str]],
    geojson: dict[str, object],
    colors: list[str],
    grid_color: str,
    background_color: str,
) -> go.Figure:
    segment_count = len(data)
    figure = go.Figure(
        go.Choroplethmapbox(
            geojson=geojson,
            locations=[record["postal_code"] for record in data],
            z=[int(record["segment"]) for record in data],
            text=[f"Group {int(record['segment']) + 1}" for record in data],
            featureidkey="properties.postinumeroalue",
            colorscale=_discrete_colorscale(colors, segment_count),
            marker={
                "line": {"color": grid_color, "width": 0.8},
                "opacity": 0.62,
            },
            zmin=-0.5,
            zmax=segment_count - 0.5,
            hovertemplate="%{location}<br>%{text}<extra></extra>",
            showscale=False,
        )
    )

    return _style_postal_map(figure, background_color)


def _postal_value_map(
    data: list[dict[str, float | int | str]],
    geojson: dict[str, object],
    value_key: str,
    colorscale: list[list[float | str]],
    grid_color: str,
    background_color: str,
    colorbar_title: str,
    value_range: tuple[float, float] | None = None,
    value_mid: float | None = None,
) -> go.Figure:
    values = [float(record[value_key]) for record in data]
    figure = go.Figure(
        go.Choroplethmapbox(
            geojson=geojson,
            locations=[record["postal_code"] for record in data],
            z=values,
            text=[record["postal_code"] for record in data],
            featureidkey="properties.postinumeroalue",
            colorscale=colorscale,
            colorbar={"title": colorbar_title},
            marker={
                "line": {"color": grid_color, "width": 0.8},
                "opacity": 0.68,
            },
            zmin=value_range[0] if value_range else None,
            zmax=value_range[1] if value_range else None,
            zmid=value_mid,
            hovertemplate="%{text}<br>value=%{z:.2f}<extra></extra>",
        )
    )
    return _style_postal_map(figure, background_color)


def _segment_lines(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    figure = go.Figure()

    for segment, segment_records in _records_by_segment(data).items():
        figure.add_trace(
            go.Scatter(
                x=[record["x"] for record in segment_records],
                y=[record["y"] for record in segment_records],
                mode="lines",
                name=f"Line {segment + 1}",
                line={"color": quantitative_color(colors, segment), "width": 2},
            )
        )

    return _style_scatter(figure, grid_color)


def _mean_colored_lines(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    color_map: Callable[[list[str], float], str],
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
) -> go.Figure:
    figure = go.Figure()
    grouped_records = _records_by_segment(data)
    means = [
        _mean_records(segment_records)
        for segment_records in grouped_records.values()
    ]
    color_values = _normalize_values(means)

    for (segment, segment_records), color_value in zip(
        grouped_records.items(),
        color_values,
        strict=True,
    ):
        figure.add_trace(
            go.Scatter(
                x=[record["x"] for record in segment_records],
                y=[record["y"] for record in segment_records],
                mode="lines",
                name=f"Line {segment + 1}",
                line={
                    "color": color_map(colors, color_value),
                    "width": 2,
                },
            )
        )

    figure.add_trace(
        go.Scatter(
            x=[None for _ in means],
            y=[None for _ in means],
            mode="markers",
            marker={
                "color": means,
                "colorscale": colorscale,
                "colorbar": {"title": colorbar_title},
                "showscale": True,
            },
            showlegend=False,
        )
    )
    return _style_scatter(figure, grid_color)


def _segment_bars(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    grouped_records = _records_by_segment(data)
    segments = list(grouped_records)
    means = [
        _mean_records(segment_records)
        for segment_records in grouped_records.values()
    ]
    figure = go.Figure(
        go.Bar(
            x=[f"Group {segment + 1}" for segment in segments],
            y=means,
            marker={"color": [quantitative_color(colors, segment) for segment in segments]},
        )
    )
    return _style_scatter(figure, grid_color)


def _mean_colored_bars(
    data: list[dict[str, float | int | str]],
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
) -> go.Figure:
    grouped_records = _records_by_segment(data)
    segments = list(grouped_records)
    means = [
        _mean_records(segment_records)
        for segment_records in grouped_records.values()
    ]
    figure = go.Figure(
        go.Bar(
            x=[f"Group {segment + 1}" for segment in segments],
            y=means,
            marker={
                "color": means,
                "colorscale": colorscale,
                "colorbar": {"title": colorbar_title},
                "showscale": True,
            },
        )
    )
    return _style_scatter(figure, grid_color)


def _grouped_segment_bars(
    data: list[dict[str, float | int | str]],
    data_amount: str,
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    x_labels, group_values = _grouped_bar_values(data, data_amount)
    figure = go.Figure()

    for segment, values in group_values.items():
        figure.add_trace(
            go.Bar(
                x=x_labels,
                y=values,
                name=f"Group {segment + 1}",
                marker={"color": quantitative_color(colors, segment)},
            )
        )

    figure.update_layout(barmode="group")
    return _style_scatter(figure, grid_color)


def _grouped_value_bars(
    data: list[dict[str, float | int | str]],
    data_amount: str,
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
    center_zero: bool = False,
) -> go.Figure:
    x_labels, group_values = _grouped_bar_values(data, data_amount)
    all_values = [
        value
        for values in group_values.values()
        for value in values
    ]
    figure = go.Figure()

    for segment, values in group_values.items():
        figure.add_trace(
            go.Bar(
                x=x_labels,
                y=values,
                name=f"Group {segment + 1}",
                marker={"color": values, "coloraxis": "coloraxis"},
            )
        )

    coloraxis = {
        "colorscale": colorscale,
        "colorbar": {"title": colorbar_title},
    }
    if center_zero and all_values:
        max_abs_value = max(abs(value) for value in all_values)
        coloraxis.update(
            {
                "cmin": -max_abs_value,
                "cmax": max_abs_value,
                "cmid": 0,
            }
        )

    figure.update_layout(barmode="group", coloraxis=coloraxis)
    return _style_scatter(figure, grid_color)


def _segment_areas(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    figure = go.Figure()
    grouped_records = _records_by_segment(data)
    area_sums = _area_sums_by_segment(grouped_records)
    segments = sorted(
        grouped_records,
        key=lambda segment: area_sums[segment],
        reverse=True,
    )

    for segment in segments:
        segment_records = grouped_records[segment]
        area_color = quantitative_color(colors, segment)
        figure.add_trace(
            go.Scatter(
                x=[record["x"] for record in segment_records],
                y=_positive_y_values(segment_records),
                mode="lines",
                name=f"Area {segment + 1}",
                stackgroup="one",
                fillcolor=_rgba_color(area_color, 0.72),
                line={
                    "color": area_color,
                    "width": 1,
                },
            )
        )

    return _style_scatter(figure, grid_color)


def _sum_colored_areas(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    color_map: Callable[[list[str], float], str],
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
) -> go.Figure:
    figure = go.Figure()
    grouped_records = _records_by_segment(data)
    area_sums_by_segment = _area_sums_by_segment(grouped_records)
    segments = sorted(
        grouped_records,
        key=lambda segment: area_sums_by_segment[segment],
        reverse=True,
    )
    area_sums = [area_sums_by_segment[segment] for segment in segments]
    color_values = _normalize_values(area_sums)

    for segment, color_value in zip(segments, color_values, strict=True):
        segment_records = grouped_records[segment]
        area_color = color_map(colors, color_value)
        figure.add_trace(
            go.Scatter(
                x=[record["x"] for record in segment_records],
                y=_positive_y_values(segment_records),
                mode="lines",
                name=f"Area {segment + 1}",
                stackgroup="one",
                fillcolor=_rgba_color(area_color, 0.72),
                line={
                    "color": area_color,
                    "width": 1,
                },
            )
        )

    figure.add_trace(
        go.Scatter(
            x=[None for _ in area_sums],
            y=[None for _ in area_sums],
            mode="markers",
            marker={
                "color": area_sums,
                "colorscale": colorscale,
                "colorbar": {"title": colorbar_title},
                "showscale": True,
            },
            showlegend=False,
        )
    )
    return _style_scatter(figure, grid_color)


def _segment_heatmap(
    values: list[list[float]],
    segment_count: int,
    colors: list[str],
    grid_color: str,
) -> go.Figure:
    figure = go.Figure(
        go.Heatmap(
            z=_binned_heatmap_values(values, segment_count),
            colorscale=_discrete_colorscale(colors, segment_count),
            zmin=-0.5,
            zmax=segment_count - 0.5,
            colorbar={"title": "Segment"},
            hovertemplate="x=%{x}<br>y=%{y}<br>segment=%{z}<extra></extra>",
        )
    )
    return _style_heatmap(figure, grid_color)


def _value_heatmap(
    values: list[list[float]],
    colorscale: list[list[float | str]],
    grid_color: str,
    colorbar_title: str,
    divergence: bool = False,
) -> go.Figure:
    z_values = _divergence_heatmap_values(values) if divergence else values
    figure = go.Figure(
        go.Heatmap(
            z=z_values,
            colorscale=colorscale,
            zmin=-1.0 if divergence else 0.0,
            zmax=1.0,
            zmid=0.0 if divergence else None,
            colorbar={"title": colorbar_title},
            hovertemplate="x=%{x}<br>y=%{y}<br>value=%{z:.2f}<extra></extra>",
        )
    )
    return _style_heatmap(figure, grid_color)


def _segment_pie(
    data: list[dict[str, float | int | str]],
    colors: list[str],
) -> go.Figure:
    segments, values = _pie_values(data)
    figure = go.Figure(
        go.Pie(
            labels=[f"Group {segment + 1}" for segment in segments],
            values=values,
            marker={"colors": [quantitative_color(colors, segment) for segment in segments]},
            sort=False,
        )
    )
    return _style_pie(figure)


def _value_pie(
    data: list[dict[str, float | int | str]],
    colors: list[str],
    color_map: Callable[[list[str], float], str],
) -> go.Figure:
    segments, values = _pie_values(data)
    color_values = _normalize_values(values)
    figure = go.Figure(
        go.Pie(
            labels=[f"Group {segment + 1}" for segment in segments],
            values=values,
            marker={
                "colors": [
                    color_map(colors, color_value)
                    for color_value in color_values
                ]
            },
            sort=False,
        )
    )
    return _style_pie(figure)


def _colorscale(colors: list[str]) -> list[list[float | str]]:
    if len(colors) == 1:
        return [[0.0, colors[0]], [1.0, colors[0]]]

    return [
        [index / (len(colors) - 1), color]
        for index, color in enumerate(colors)
    ]


def _quantitative_colorscale(
    colors: list[str],
    segment_count: int,
) -> list[list[float | str]]:
    if segment_count == 1:
        color = quantitative_color(colors, 0)
        return [[0.0, color], [1.0, color]]

    return [
        [index / (segment_count - 1), quantitative_color(colors, index)]
        for index in range(segment_count)
    ]


def _discrete_colorscale(
    colors: list[str],
    value_count: int,
) -> list[list[float | str]]:
    if value_count <= 1:
        color = quantitative_color(colors, 0)
        return [[0.0, color], [1.0, color]]

    colorscale = []
    for index in range(value_count):
        color = quantitative_color(colors, index)
        start = index / value_count
        end = (index + 1) / value_count
        colorscale.extend([[start, color], [end, color]])
    return colorscale


def _binned_heatmap_values(
    values: list[list[float]],
    segment_count: int,
) -> list[list[int]]:
    return [
        [
            min(int(value * segment_count), segment_count - 1)
            for value in row
        ]
        for row in values
    ]


def _divergence_heatmap_values(values: list[list[float]]) -> list[list[float]]:
    return [
        [
            value * 2 - 1
            for value in row
        ]
        for row in values
    ]


def _sample_colorscale(colors: list[str], value: float) -> str:
    if len(colors) == 1:
        return colors[0]

    bounded_value = min(max(value, 0.0), 1.0)
    index = round(bounded_value * (len(colors) - 1))
    return colors[index]


def _interpolate_colorscale(colors: list[str], value: float) -> str:
    if len(colors) == 1:
        return colors[0]

    bounded_value = min(max(value, 0.0), 1.0)
    scaled_value = bounded_value * (len(colors) - 1)
    left_index = int(scaled_value)
    right_index = min(left_index + 1, len(colors) - 1)
    mix = scaled_value - left_index
    left_rgb = _hex_to_rgb(colors[left_index])
    right_rgb = _hex_to_rgb(colors[right_index])

    if left_rgb is None or right_rgb is None:
        return _sample_colorscale(colors, value)

    rgb = [
        round(left_rgb[index] + (right_rgb[index] - left_rgb[index]) * mix)
        for index in range(3)
    ]
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _rgba_color(color: str, alpha: float) -> str:
    rgb = _hex_to_rgb(color)
    if rgb is None:
        return color

    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})"


def _hex_to_rgb(color: str) -> tuple[int, int, int] | None:
    hex_color = color.strip().lstrip("#")
    if len(hex_color) != 6:
        return None

    try:
        return (
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16),
        )
    except ValueError:
        return None


def _grouped_bar_values(
    data: list[dict[str, float | int | str]],
    data_amount: str,
) -> tuple[list[str], dict[int, list[float]]]:
    grouped_records = _records_by_segment(data)
    group_count = _grouped_bar_count(data_amount)
    x_labels = [f"Set {index + 1}" for index in range(group_count)]
    group_values = {}

    for segment, segment_records in grouped_records.items():
        values = []
        for group_index in range(group_count):
            x_min = group_index / group_count
            x_max = (group_index + 1) / group_count
            records = [
                record
                for record in segment_records
                if _in_x_group(float(record["x"]), x_min, x_max)
            ]
            values.append(_mean_records(records))
        group_values[segment] = values

    return x_labels, group_values


def _grouped_bar_count(data_amount: str) -> int:
    counts = {"small": 3, "medium": 5, "large": 7}
    return counts[data_amount]


def _in_x_group(value: float, x_min: float, x_max: float) -> bool:
    if x_max == 1.0:
        return x_min <= value <= x_max

    return x_min <= value < x_max


def _mean_records(records: list[dict[str, float | int | str]]) -> float:
    if not records:
        return 0.0

    return sum(float(record["y"]) for record in records) / len(records)


def _records_by_segment(
    data: list[dict[str, float | int | str]],
) -> dict[int, list[dict[str, float | int | str]]]:
    grouped_records: dict[int, list[dict[str, float | int | str]]] = {}
    for record in data:
        grouped_records.setdefault(int(record["segment"]), []).append(record)
    return dict(sorted(grouped_records.items()))


def _segment_records(
    data: list[dict[str, float | int | str]],
    segment: int,
) -> list[dict[str, float | int | str]]:
    return [
        record
        for record in data
        if int(record["segment"]) == segment
    ]


def _segment_mean(data: list[dict[str, float | int | str]], segment: int) -> float:
    segment_records = _segment_records(data, segment)
    return sum(float(record["y"]) for record in segment_records) / len(segment_records)


def _positive_y_values(data: list[dict[str, float | int | str]]) -> list[float]:
    values = [float(record["y"]) for record in data]
    baseline = min(values)
    return [value - baseline + 0.05 for value in values]


def _segment_area_sum(data: list[dict[str, float | int | str]], segment: int) -> float:
    return sum(_positive_y_values(_segment_records(data, segment)))


def _area_sums_by_segment(
    grouped_records: dict[int, list[dict[str, float | int | str]]],
) -> dict[int, float]:
    return {
        segment: sum(_positive_y_values(segment_records))
        for segment, segment_records in grouped_records.items()
    }


def _pie_values(data: list[dict[str, float | int | str]]) -> tuple[list[int], list[float]]:
    grouped_records = _records_by_segment(data)
    segments = list(grouped_records)
    area_sums = _area_sums_by_segment(grouped_records)
    raw_values = [area_sums[segment] for segment in segments]
    values = _exponential_pie_values(raw_values)
    return segments, values


def _exponential_pie_values(values: list[float]) -> list[float]:
    exponent = 1.6
    minimum_slice = 0.18
    normalized_values = _normalize_values(values)
    return [
        minimum_slice + value**exponent
        for value in normalized_values
    ]


def _segments_by_area_sum(data: list[dict[str, float | int | str]]) -> list[int]:
    grouped_records = _records_by_segment(data)
    area_sums = _area_sums_by_segment(grouped_records)
    return sorted(
        grouped_records,
        key=lambda segment: area_sums[segment],
        reverse=True,
    )


def _normalize_values(values: list[float]) -> list[float]:
    value_min = min(values)
    value_max = max(values)
    if value_min == value_max:
        return [0.5 for _ in values]

    return [
        (value - value_min) / (value_max - value_min)
        for value in values
    ]


def _triangle_wave(value: float) -> float:
    position = value % 1
    return 1 - abs(position * 2 - 1)


def _style_postal_map(figure: go.Figure, background_color: str) -> go.Figure:
    map_style = "carto-darkmatter" if _is_eighty_percent_black(background_color) else "carto-positron"
    figure.update_layout(
        height=360,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 24, "r": 24, "t": 24, "b": 24},
        mapbox={
            "style": map_style,
            "center": {"lat": 60.19, "lon": 24.96},
            "zoom": 9.2,
        },
        showlegend=False,
    )
    return figure


def _style_pie(figure: go.Figure) -> go.Figure:
    figure.update_layout(
        height=360,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 24, "r": 24, "t": 24, "b": 24},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02},
    )
    return figure


def _style_heatmap(figure: go.Figure, grid_color: str) -> go.Figure:
    figure.update_layout(
        height=360,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 24, "r": 24, "t": 24, "b": 24},
    )
    figure.update_xaxes(
        title="x",
        showgrid=False,
        linecolor=grid_color,
        zeroline=False,
    )
    figure.update_yaxes(
        title="y",
        showgrid=False,
        linecolor=grid_color,
        zeroline=False,
    )
    return figure


def _is_eighty_percent_black(color: str) -> bool:
    rgb = _hex_to_rgb(color)
    if rgb is None:
        return False

    luminance = (
        0.2126 * rgb[0]
        + 0.7152 * rgb[1]
        + 0.0722 * rgb[2]
    ) / 255
    return luminance <= 0.2


def _style_scatter(figure: go.Figure, grid_color: str) -> go.Figure:
    figure.update_layout(
        height=360,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 24, "r": 24, "t": 24, "b": 24},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02},
    )
    figure.update_xaxes(
        title="x",
        showgrid=True,
        gridcolor=grid_color,
        linecolor=grid_color,
        zerolinecolor=grid_color,
    )
    figure.update_yaxes(
        title="y",
        showgrid=True,
        gridcolor=grid_color,
        linecolor=grid_color,
        zerolinecolor=grid_color,
    )
    return figure
