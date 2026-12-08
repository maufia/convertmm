#!python3
"""Python file"""


from dataclasses import dataclass, field
from pathlib import Path
import xml.etree.ElementTree as ET
import re


# --------------------------------------------------
# Configuration
# --------------------------------------------------

MAX_HEADING_LENGTH = 100

ICON_RULES = {
    "button_ok": "INFO",
    "idea": "IMPORTANT",
    "messagebox_warning": "WARNING",
    "help": "NOTE",
    "button_cancel": "IGNORE",
}

# --------------------------------------------------
# Intermediate representation
# --------------------------------------------------

@dataclass
class MapNode:
    text: str
    children: list["MapNode"] = field(default_factory=list)
    icons: list[str] = field(default_factory=list)
    note: str = ""
    details: str = ""

    @property
    def is_leaf(self) -> bool:
        return not self.children

    @property
    def icon_actions(self) -> set[str]:
        return {
            ICON_RULES[icon]
            for icon in self.icons
            if icon in ICON_RULES
        }


# --------------------------------------------------
# XML parsing
# --------------------------------------------------

def extract_richcontent(node, content_type):
    """Extract XHTML text from a richcontent element."""

    element = node.find(
        f"richcontent[@TYPE='{content_type}']"
    )

    if element is None:
        return ""

    return " ".join(
        "".join(element.itertext()).split()
    )


def parse_node(element) -> MapNode:

    text = element.get("TEXT", "")

    # Support HTML-formatted node text
    if not text:
        text = extract_richcontent(element, "NODE")

    icons = [
        icon.get("BUILTIN", "")
        for icon in element.findall("icon")
    ]

    children = [
        parse_node(child)
        for child in element.findall("node")
    ]

    return MapNode(
        text=text.strip(),
        children=children,
        icons=icons,
        note=extract_richcontent(element, "NOTE"),
        details=extract_richcontent(element, "DETAILS"),
    )


def load_map(filename: str | Path) -> MapNode:

    tree = ET.parse(filename)
    root = tree.getroot()

    root_node = root.find("node")

    if root_node is None:
        raise ValueError("No root node found")

    return parse_node(root_node)


# --------------------------------------------------
# Document classification
# --------------------------------------------------

def is_heading(node: MapNode) -> bool:

    return (
        bool(node.children)
        and len(node.text) <= MAX_HEADING_LENGTH
    )


# --------------------------------------------------
# Markdown rendering
# --------------------------------------------------

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def render_paragraph(text: str) -> str:
    return clean_text(text)


def render_icon(text: str, actions: set[str]) -> str:

    if "WARNING" in actions:
        return f"> **WARNING:** {text}"

    if "IMPORTANT" in actions:
        return f"> **IMPORTANT:** {text}"

    if "NOTE" in actions:
        return f"> **NOTE:** {text}"

    if "INFO" in actions:
        return f"> **INFO:** {text}"

    return text


def render_markdown(
    node: MapNode,
    level: int = 1,
    is_root: bool = True,
) -> list[str]:

    actions = node.icon_actions

    # Ignore node and its descendants
    if "IGNORE" in actions:
        return []

    output = []

    # Root is always the document title
    if is_root:
        if node.text:
            output.append(f"# {node.text}")

    elif "IGNORE_TEXT" not in actions:

        if is_heading(node):
            heading_level = min(level + 1, 6)
            output.append(
                f"{'#' * heading_level} {node.text}"
            )

        elif node.text:
            output.append(
                render_icon(node.text, actions)
            )

    # Include details and notes
    if node.details:
        output.append(node.details)

    if node.note:
        output.append(node.note)

    # Process descendants
    for child in node.children:
        output.extend(
            render_markdown(
                child,
                level=level + (1 if is_heading(child) else 0),
                is_root=False,
            )
        )

    return output


# --------------------------------------------------
# Main conversion
# --------------------------------------------------

def convertmm(
    source: str | Path,
    destination: str | Path,
):

    root = load_map(source)

    content = render_markdown(root)

    Path(destination).write_text(
        "\n\n".join(content) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":

    convertmm(
        "test_files/input.mm",
        "test_files/output.md",
    )
