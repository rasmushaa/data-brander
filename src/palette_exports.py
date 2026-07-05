from __future__ import annotations

import io
import json
import zipfile
from xml.sax.saxutils import escape


APP_ELEMENT_NAMES = {
    "backgroundColor": "App background",
    "secondaryBackgroundColor": "Button color",
    "borderColor": "Line color",
    "textColor": "Text color",
    "sidebar.backgroundColor": "Sidebar background",
    "sidebar.textColor": "Sidebar text color",
}


def export_colormaps_excel(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
    gradient_steps: int = 10,
) -> bytes:
    """Create an Excel export for app colors and visualization colormaps.

    Parameters
    ----------
    app_colors : dict[str, str]
        Application theme colors keyed by Streamlit theme setting name.
    colormaps : dict[str, list[str]]
        Selected visualization colors keyed by map name.
    gradient_steps : int, default=10
        Number of sampled colors for smooth gradient-style maps.

    Returns
    -------
    bytes
        XLSX workbook bytes with descriptive color columns.
    """
    return _xlsx_bytes(_fieldnames(), _export_rows(app_colors, colormaps, gradient_steps))


def export_colormaps_json(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
    gradient_steps: int = 10,
) -> str:
    """Create a JSON export for app colors and visualization colormaps.

    Parameters
    ----------
    app_colors : dict[str, str]
        Application theme colors keyed by Streamlit theme setting name.
    colormaps : dict[str, list[str]]
        Selected visualization colors keyed by map name.
    gradient_steps : int, default=10
        Number of sampled colors for smooth gradient-style maps.

    Returns
    -------
    str
        JSON text structured for developers and web UI usage.
    """
    data = {
        "applicationTheme": {
            "colors": {
                name: _color_record(color)
                for name, color in app_colors.items()
            }
        },
        "visualizationColormaps": {
            name: {
                "selectedColors": [
                    _color_record(color)
                    for color in colors
                ],
                "tenStepGradient": [
                    {
                        "step": index + 1,
                        "position": _step_position(index, gradient_steps),
                        **_color_record(color),
                    }
                    for index, color in enumerate(
                        _gradient_colors(colors, gradient_steps)
                    )
                ],
            }
            for name, colors in colormaps.items()
        },
    }
    return json.dumps(data, indent=2)


def _fieldnames() -> list[str]:
    return [
        "app_element_name",
        "app_element_rgb",
        "app_element_hex",
        "",
        "sequential_color_rgb",
        "sequential_color_hex",
        "",
        "gradient_color_point_rgb",
        "gradient_color_point_hex",
        "gradient_color_step_rgb",
        "gradient_color_step_hex",
        "",
        "divergence_color_point_rgb",
        "divergence_color_point_hex",
        "divergence_color_step_rgb",
        "divergence_color_step_hex",
    ]


def _export_rows(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
    gradient_steps: int,
) -> list[dict[str, str]]:
    sequential_colors = colormaps.get("quantitative", []) or colormaps.get(
        "sequential", []
    )
    gradient_colors = colormaps.get("gradient", [])
    divergence_colors = colormaps.get("divergence", [])
    gradient_step_colors = (
        _gradient_colors(gradient_colors, gradient_steps) if gradient_colors else []
    )
    divergence_step_colors = (
        _gradient_colors(divergence_colors, gradient_steps) if divergence_colors else []
    )
    app_color_items = list(app_colors.items())
    row_count = max(
        len(app_color_items),
        len(sequential_colors),
        len(gradient_colors),
        len(gradient_step_colors),
        len(divergence_colors),
        len(divergence_step_colors),
    )
    rows = []

    for index in range(row_count):
        row = {}

        if index < len(app_color_items):
            name, color = app_color_items[index]
            row["app_element_name"] = APP_ELEMENT_NAMES.get(name, name)
            _set_color_columns(
                row,
                rgb_field="app_element_rgb",
                hex_field="app_element_hex",
                color=color,
            )

        if index < len(sequential_colors):
            _set_color_columns(
                row,
                rgb_field="sequential_color_rgb",
                hex_field="sequential_color_hex",
                color=sequential_colors[index],
            )

        if index < len(gradient_colors):
            _set_color_columns(
                row,
                rgb_field="gradient_color_point_rgb",
                hex_field="gradient_color_point_hex",
                color=gradient_colors[index],
            )

        if index < len(gradient_step_colors):
            _set_color_columns(
                row,
                rgb_field="gradient_color_step_rgb",
                hex_field="gradient_color_step_hex",
                color=gradient_step_colors[index],
            )

        if index < len(divergence_colors):
            _set_color_columns(
                row,
                rgb_field="divergence_color_point_rgb",
                hex_field="divergence_color_point_hex",
                color=divergence_colors[index],
            )

        if index < len(divergence_step_colors):
            _set_color_columns(
                row,
                rgb_field="divergence_color_step_rgb",
                hex_field="divergence_color_step_hex",
                color=divergence_step_colors[index],
            )

        rows.append(row)

    return rows


def _xlsx_bytes(fieldnames: list[str], rows: list[dict[str, str]]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as workbook:
        workbook.writestr("[Content_Types].xml", _content_types_xml())
        workbook.writestr("_rels/.rels", _root_relationships_xml())
        workbook.writestr("xl/workbook.xml", _workbook_xml())
        workbook.writestr("xl/_rels/workbook.xml.rels", _workbook_relationships_xml())
        workbook.writestr("xl/styles.xml", _styles_xml())
        workbook.writestr("xl/worksheets/sheet1.xml", _worksheet_xml(fieldnames, rows))
    return output.getvalue()


def _worksheet_xml(fieldnames: list[str], rows: list[dict[str, str]]) -> str:
    worksheet_rows = [_sheet_row(1, fieldnames)]
    for row_index, row in enumerate(rows, start=2):
        worksheet_rows.append(
            _sheet_row(
                row_index,
                [row.get(fieldname, "") for fieldname in fieldnames],
            )
        )

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<sheetViews><sheetView workbookViewId=\"0\"><pane ySplit=\"1\" "
        'topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
        f"<cols>{_column_widths_xml(fieldnames)}</cols>"
        f"<sheetData>{''.join(worksheet_rows)}</sheetData>"
        "</worksheet>"
    )


def _sheet_row(row_index: int, values: list[str]) -> str:
    cells = [
        _sheet_cell(row_index, column_index, value)
        for column_index, value in enumerate(values, start=1)
    ]
    return f'<row r="{row_index}">{"".join(cells)}</row>'


def _sheet_cell(row_index: int, column_index: int, value: str) -> str:
    cell_reference = f"{_column_letter(column_index)}{row_index}"
    safe_value = escape(str(value))
    return (
        f'<c r="{cell_reference}" t="inlineStr">'
        f"<is><t>{safe_value}</t></is>"
        "</c>"
    )


def _column_widths_xml(fieldnames: list[str]) -> str:
    widths = [
        4 if fieldname == "" else 28 if fieldname.endswith("_name") else 24
        for fieldname in fieldnames
    ]
    return "".join(
        f'<col min="{index}" max="{index}" width="{width}" customWidth="1"/>'
        for index, width in enumerate(widths, start=1)
    )


def _column_letter(index: int) -> str:
    letters = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _content_types_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        "</Types>"
    )


def _root_relationships_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )


def _workbook_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<sheets>"
        '<sheet name="Color Export" sheetId="1" r:id="rId1"/>'
        "</sheets>"
        "</workbook>"
    )


def _workbook_relationships_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
        "</Relationships>"
    )


def _styles_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="1"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font></fonts>'
        '<fills count="2"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        "</styleSheet>"
    )


def _set_color_columns(
    row: dict[str, str],
    rgb_field: str,
    hex_field: str,
    color: str,
) -> None:
    row[rgb_field] = _rgb_string(color)
    row[hex_field] = _normalize_hex(color)


def _gradient_colors(colors: list[str], steps: int) -> list[str]:
    return [
        _color_at(colors, _step_position(index, steps))
        for index in range(steps)
    ]


def _step_position(index: int, steps: int) -> float:
    return index / max(steps - 1, 1)


def _color_record(color: str) -> dict[str, str | dict[str, int]]:
    red, green, blue = _hex_to_rgb(color)
    return {
        "hex": _normalize_hex(color),
        "rgb": {
            "red": red,
            "green": green,
            "blue": blue,
        },
        "rgbString": f"rgb({red}, {green}, {blue})",
    }


def _color_at(colors: list[str], position: float) -> str:
    if len(colors) == 1:
        return _normalize_hex(colors[0])

    scaled_position = position * (len(colors) - 1)
    left_index = min(int(scaled_position), len(colors) - 2)
    amount = scaled_position - left_index
    return _mix_hex(colors[left_index], colors[left_index + 1], amount)


def _mix_hex(start_color: str, end_color: str, amount: float) -> str:
    start_rgb = _hex_to_rgb(start_color)
    end_rgb = _hex_to_rgb(end_color)
    mixed = [
        round(start + (end - start) * amount)
        for start, end in zip(start_rgb, end_rgb)
    ]
    return _rgb_to_hex(mixed)


def _normalize_hex(color: str) -> str:
    return f"#{color.strip().lstrip('#')[:6].upper()}"


def _rgb_string(color: str) -> str:
    red, green, blue = _hex_to_rgb(color)
    return f"rgb({red}, {green}, {blue})"


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    clean_color = _normalize_hex(color).lstrip("#")
    return (
        int(clean_color[0:2], 16),
        int(clean_color[2:4], 16),
        int(clean_color[4:6], 16),
    )


def _rgb_to_hex(rgb: list[int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
