# /// script
# dependencies = [
#   "lxml",
#   "latex2mathml",
# ]
# ///

# WARNING: this file is AI generated.

import argparse
from pathlib import Path
import re
import sys

from lxml import etree
from latex2mathml.converter import convert
from latex2mathml.exceptions import DoubleSubscriptsError


def export_article(source: Path) -> str:
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.parse(source, parser).getroot()
    if root.tag != "math-article" or root.get("version") != "1":
        raise ValueError('expected a <math-article version="1"> root')

    title = root.get("title")
    if not title or not title.strip():
        raise ValueError("math-article requires a title")

    section_numbers = {}
    statement_counts = {None: 0}
    targets = {}
    references = []
    ids = {element.get("id") for element in root.iter() if "id" in element.attrib}
    for element in list(root.iterdescendants()):
        reference_text = None
        if element.tag == "section" and "title" in element.attrib:
            section_number = len(section_numbers) + 1
            reference_text = f"Section {section_number}"
            section_numbers[element] = section_number
            statement_counts[element] = 0
            heading = etree.Element("h2")
            heading.text = f"{section_number}. {element.attrib.pop('title')}"
            heading.tail = element.text
            element.text = None
            element.insert(0, heading)
        elif element.tag in ("definition", "proposition", "theorem", "proof"):
            kind = element.tag
            css_class = "proof" if kind == "proof" else "math-statement"
            element.set("class", " ".join(filter(None, (element.get("class"), css_class))))
            element.tag = "section"
            if kind == "proof":
                reference_text = "Proof"
                etree.SubElement(element, "span", {"class": "qed"}).text = "■"
            else:
                section = next(
                    (ancestor for ancestor in element.iterancestors() if ancestor in section_numbers),
                    None,
                )
                statement_counts[section] += 1
                number = str(statement_counts[section])
                if section is not None:
                    number = f"{section_numbers[section]}.{number}"
                reference_text = f"{kind.capitalize()} {number}"
                heading = etree.Element("strong")
                heading.text = f"{reference_text}."
                heading.tail = " " + (element.text or "")
                element.text = None
                element.insert(0, heading)
        elif element.tag == "ref":
            if len(element) or (element.text or "").strip():
                raise ValueError(f"line {element.sourceline}: <ref> must be empty")
            references.append(element)
        elif element.tag in ("m", "eq"):
            if len(element) or not element.text or not element.text.strip():
                raise ValueError(f"line {element.sourceline}: <{element.tag}> needs TeX text")
            display = "block" if element.tag == "eq" else "inline"
            tex = element.text.strip()
            try:
                mathml = convert(tex, display=display)
                math = etree.fromstring(mathml.encode("utf-8"))
            except Exception as exc:
                reason = type(exc).__name__
                if isinstance(exc, DoubleSubscriptsError):
                    reason = "double subscript (combine the indices or group the base)"
                elif str(exc):
                    reason += f": {exc}"
                raise ValueError(
                    f"line {element.sourceline}: could not convert <{element.tag}>: {reason}\n"
                    f"  TeX: {tex}"
                ) from exc
            replacement = math
            if display == "block":
                replacement = etree.Element("div", {"class": "display-equation"})
                replacement.append(math)
            replacement.tail = element.tail
            element.getparent().replace(element, replacement)

        if reference_text is not None and "label" in element.attrib:
            target = element.attrib.pop("label")
            if not re.fullmatch(r"[A-Za-z0-9_.:-]+", target):
                raise ValueError(f"line {element.sourceline}: invalid label {target!r}")
            if target in targets or target in ids:
                raise ValueError(f"line {element.sourceline}: duplicate anchor {target!r}")
            if "id" in element.attrib:
                raise ValueError(f"line {element.sourceline}: use either label or id")
            element.set("id", target)
            targets[target] = reference_text

    for reference in references:
        target = reference.get("to")
        if target not in targets:
            raise ValueError(f"line {reference.sourceline}: unknown <ref> target {target!r}")
        reference.tag = "a"
        del reference.attrib["to"]
        reference.set("href", f"#{target}")
        reference.text = targets[target]

    root.tag = "article"
    del root.attrib["version"]
    del root.attrib["title"]

    html = etree.Element("html", lang="en")
    head = etree.SubElement(html, "head")
    etree.SubElement(head, "meta", charset="utf-8")
    etree.SubElement(head, "meta", name="viewport", content="width=device-width, initial-scale=1")
    etree.SubElement(head, "title").text = title
    etree.SubElement(head, "link", rel="stylesheet", href="../../math_style.css")
    etree.SubElement(html, "body").append(root)
    return etree.tostring(html, method="html", encoding="unicode", doctype="<!doctype html>")


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a math article from XML to HTML.")
    parser.add_argument("source", type=Path, help="path to the math article XML file")
    args = parser.parse_args()
    try:
        html = export_article(args.source)
    except (OSError, etree.XMLSyntaxError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {args.source}: {exc}\n")
    sys.stdout.buffer.write((html + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
