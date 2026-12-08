# Freeplane to Document Converter

A Python utility to convert Freeplane mind maps (`.mm` files) into structured text documents, using either Markdown (`.md`) or reStructuredText (`.rst`).

## 1. Purpose

Freeplane is a useful tool for organising information hierarchically. However, mind maps are not always the most suitable format for distributing technical documentation, specifications or reports.

This project aims to transform a Freeplane mind map into a readable document while preserving its logical structure and interpreting the meaning of individual nodes.

The conversion is based on:
- The hierarchy of the mind map.
- The length and content of node text.
- The presence or absence of child nodes.
- Icons assigned to nodes.
- Additional node information, such as notes and details.

The objective is to produce a document that reads naturally, rather than simply reproducing the mind map as a nested list.

## 2. Supported formats

| Format | Description |
|---|---|
| Freeplane `.mm` | Input format (XML-based) |
| Markdown `.md` | Primary output format |
| reStructuredText `.rst` | Alternative output format |

The architecture separates parsing, document interpretation and rendering. This allows additional output formats to be implemented without modifying the Freeplane parser.

## 3. Conversion principles

### 3.1 Node interpretation

Nodes are interpreted according to their position, text and children.

| Node characteristics | Document interpretation |
|---|---|
| Root node | Document title |
| Short text with children | Section heading or subtitle |
| Long text with children | Paragraph followed by its children |
| Node without children | Paragraph |
| Node with a recognised icon | Apply the corresponding semantic rule |

The distinction between headings and paragraphs is configurable through a text-length threshold.

A node containing children is not necessarily a heading. Long explanatory text should remain a paragraph even when it has subordinate nodes.

### 3.2 Hierarchy

The original mind map hierarchy determines the logical structure of the document.

Headings should reflect the nearest heading ancestor, rather than simply the depth of a node in the original mind map.

This allows paragraphs to contain subordinate information without unnecessarily increasing heading levels.

### 3.3 Icons

Freeplane icons are interpreted as semantic indicators.

The icon mapping is configurable, allowing individual icons to represent document-specific instructions.

Example conventions:

| Freeplane icon | Semantic meaning | Suggested output |
|---|---|---|
| `button_ok` | Information / verified | Information paragraph |
| `idea` | Important information | Important blockquote |
| `messagebox_warning` | Warning | Warning blockquote |
| `help` | Additional information | Note blockquote |
| `button_cancel` | Ignore node | Exclude node and descendants |

Special processing instructions may include:

- `IGNORE`: Exclude the node and its descendants.
- `IGNORE_TEXT`: Exclude the node text but process its descendants.
- `FORCE_PARAGRAPH`: Always treat the node as a paragraph.

These conventions are examples and can be adapted to the intended use of the mind maps.

## 4. Architecture

The converter is organised into four main stages.

### 4.1 XML parser

Reads the Freeplane `.mm` file and extracts:
- Node text.
- Parent/child relationships.
- Icons.
- Notes.
- Details.
- Hyperlinks and formatting metadata (where supported).

### 4.2 Intermediate representation

Parsed information is stored in Python dataclasses.

The intermediate representation is independent of the output format.

This avoids coupling Freeplane-specific XML processing with document-generation logic.

### 4.3 Document interpretation

Determines the semantic role of each node:
- Title.
- Heading.
- Paragraph.
- Warning.
- Note.
- Other special content.

Classification rules and icon mappings are configurable.

### 4.4 Document rendering

Converts the interpreted structure into the selected output format.

Separate renderers are provided for:
- Markdown.
- reStructuredText.

## 5. Installation

The initial implementation uses Python standard-library modules:

- `xml.etree.ElementTree`
- `dataclasses`
- `pathlib`
- `re`

No external dependencies are required for the basic conversion.

Python 3.10 or later is recommended.

## 6. Usage

Example:

```python
from convertmm import convertmm

convertmm(
    source="input.mm",
    destination="output.md",
)
```

The input is a Freeplane `.mm` file and the destination specifies the generated document.

The intended implementation will support both Markdown and reStructuredText output.

## 7. Configuration

The converter should allow the following parameters to be configured:

| Parameter | Purpose |
|---|---|
| Maximum heading length | Determines whether a short node can become a heading |
| Icon mapping | Defines the semantic meaning of Freeplane icons |
| Special node rules | Defines behaviours such as ignoring or forcing paragraphs |
| Output format | Selects Markdown or reStructuredText |
| Formatting options | Controls document presentation |

Configuration should be kept separate from the core conversion logic.

## 8. Design principles

The project follows these principles:

1. **Separation of concerns:** Parsing, interpretation and rendering are independent.
2. **Preservation of information:** The parser should retain relevant Freeplane metadata, even if it is not immediately used.
3. **Configurable interpretation:** Node classification and icon meanings should not be hardcoded into the renderer.
4. **Reusable components:** The same parsed mind map should support multiple output formats.
5. **Predictable output:** The same input and configuration should always produce the same document.
6. **Extensibility:** New semantic rules and output formats should be easy to introduce.

## 9. Future improvements

Potential extensions include:

- Full support for Freeplane rich text and formatting.
- Hyperlink preservation.
- Support for images and attachments.
- Configurable icon mappings using YAML or JSON.
- Additional node types, such as code blocks and tables.
- Automatic table-of-contents generation.
- Support for document templates.
- Validation of mind map structure before conversion.
- A command-line interface for batch conversion.
- Automated tests using representative Freeplane files.

## 10. Limitations

The initial implementation focuses on the XML structure, standard node text, hierarchy, icons, notes and details.

Freeplane supports additional features that may require dedicated processing, particularly:
- Rich HTML node content.
- Conditional styles.
- Node attributes.
- Formulas and external links.
- Embedded images and attachments.

These features should be introduced incrementally, without compromising the separation between parsing and rendering.

## 11. Project objective

The long-term objective is to use Freeplane as an authoring environment for structured technical documentation.

This allows information to be organised visually in Freeplane and subsequently transformed into conventional documents suitable for distribution, version control and further editing.