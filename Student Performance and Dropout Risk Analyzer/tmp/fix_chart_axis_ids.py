from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

source = Path(__file__).resolve().parents[1] / "Project_Presentation.pptx"
output = Path(__file__).resolve().parent / "project_presentation_axis_fixed.pptx"
chart_ns = "http://schemas.openxmlformats.org/drawingml/2006/chart"
ET.register_namespace("c", chart_ns)
replacements = {"-2068027336": "2068027336", "-2113994440": "2113994440"}
with ZipFile(source, "r") as src, ZipFile(output, "w", ZIP_DEFLATED) as dst:
    for item in src.infolist():
        data = src.read(item.filename)
        if item.filename in {"ppt/charts/chart2.xml", "ppt/charts/chart3.xml"}:
            root = ET.fromstring(data)
            for element in root.iter(f"{{{chart_ns}}}axId"):
                element.set("val", replacements.get(element.get("val"), element.get("val")))
            data = ET.tostring(root, encoding="UTF-8", xml_declaration=True)
        dst.writestr(item, data)
print(output)
