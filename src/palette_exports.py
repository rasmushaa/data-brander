from __future__ import annotations

import io
import json
import zipfile
from xml.sax.saxutils import escape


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
        "color_source",
        "color_group",
        "color_name",
        "application_color_hex",
        "application_color_rgb",
        "selected_map_color_hex",
        "selected_map_color_rgb",
        "gradient_step_1_hex",
        "gradient_step_1_rgb",
        "gradient_step_2_hex",
        "gradient_step_2_rgb",
        "gradient_step_3_hex",
        "gradient_step_3_rgb",
        "gradient_step_4_hex",
        "gradient_step_4_rgb",
        "gradient_step_5_hex",
        "gradient_step_5_rgb",
        "gradient_step_6_hex",
        "gradient_step_6_rgb",
        "gradient_step_7_hex",
        "gradient_step_7_rgb",
        "gradient_step_8_hex",
        "gradient_step_8_rgb",
        "gradient_step_9_hex",
        "gradient_step_9_rgb",
        "gradient_step_10_hex",
        "gradient_step_10_rgb",
    ]


def _export_rows(
    app_colors: dict[str, str],
    colormaps: dict[str, list[str]],
    gradient_steps: int,
) -> list[dict[str, str]]:
    rows = []

    for name, color in app_colors.items():
        rows.append(
            _base_row(
                source="application_theme",
                group="streamlit_app_colors",
                name=name,
                color=color,
                color_column="application",
            )
        )

    for map_name, colors in colormaps.items():
        for index, color in enumerate(colors, start=1):
            rows.append(
                _base_row(
                    source="visualization_colormap",
                    group=map_name,
                    name=f"{map_name}_selected_color_{index}",
                    color=color,
                    color_column="map",
                )
            )
        rows.append(
            _gradient_row(
                map_name=map_name,
                colors=colors,
                gradient_steps=gradient_steps,
            )
        )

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
        f"<cols>{_column_widths_xml(len(fieldnames))}</cols>"
        f"<sheetData>{''.join(worksheet_rows)}</sheetData>"
        f'<autoFilter ref="A1:{_column_letter(len(fieldnames))}{len(rows) + 1}"/>'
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


def _column_widths_xml(column_count: int) -> str:
    return "".join(
        f'<col min="{index}" max="{index}" width="24" customWidth="1"/>'
        for index in range(1, column_count + 1)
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


def _base_row(
    source: str,
    group: str,
    name: str,
    color: str,
    color_column: str,
) -> dict[str, str]:
    row = {
        "color_source": source,
        "color_group": group,
        "color_name": name,
        "application_color_hex": "",
        "application_color_rgb": "",
        "selected_map_color_hex": "",
        "selected_map_color_rgb": "",
    }
    if color_column == "application":
        row["application_color_hex"] = _normalize_hex(color)
        row["application_color_rgb"] = _rgb_string(color)
    else:
        row["selected_map_color_hex"] = _normalize_hex(color)
        row["selected_map_color_rgb"] = _rgb_string(color)
    return row


def _gradient_row(
    map_name: str,
    colors: list[str],
    gradient_steps: int,
) -> dict[str, str]:
    row = _base_row(
        source="generated_gradient",
        group=map_name,
        name=f"{map_name}_10_step_gradient",
        color=colors[0],
        color_column="map",
    )
    for index, color in enumerate(_gradient_colors(colors, gradient_steps), start=1):
        row[f"gradient_step_{index}_hex"] = _normalize_hex(color)
        row[f"gradient_step_{index}_rgb"] = _rgb_string(color)
    return row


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
