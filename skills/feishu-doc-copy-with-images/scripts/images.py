"""Transform and compare Lark DocxXML fragments locally."""
import argparse
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET


def normalize(xml):
    if not xml.strip() or re.search(r"<!DOCTYPE|<!ENTITY", xml, re.I):
        raise ValueError("Empty or unsupported XML")
    root = ET.fromstring("<doc>" + xml + "</doc>")
    sizes = []
    for node in root.iter():
        node.attrib.pop("id", None)
        if any(attr in node.attrib for attr in ("path", "href")) and node.tag != "a":
            raise ValueError("External media not supported")
        if node.tag != "img":
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", node.get("src", "")):
            raise ValueError("Expected an accessible image token")
        scale = float(node.attrib.pop("scale", "1"))
        pair = []
        for attr in ("width", "height"):
            number = float(node.get(attr, "0"))
            if not (0 < scale and 0 < number and math.isfinite(number * scale)):
                raise ValueError("Missing or invalid image dimensions")
            pair.append(max(1, round(number * scale)))
            node.set(attr, str(pair[-1]))
        sizes.append(pair)
    text = " ".join("".join(root.itertext()).split())
    if not sizes and not text:
        raise ValueError("No supported content")
    return "".join(ET.tostring(n, encoding="unicode") for n in root), sizes, text


def read(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    return normalize(obj["data"]["document"]["content"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "verify"])
    parser.add_argument("source", type=Path)
    parser.add_argument("other", type=Path)
    args = parser.parse_args()
    xml, sizes, text = read(args.source)
    if args.mode == "prepare":
        with args.other.open("x", encoding="utf-8") as stream:
            stream.write(xml)
    else:
        _, actual, body = read(args.other)
        if sizes != actual or body != text:
            raise SystemExit("Image dimensions/count or text mismatch")
    print(args.mode, "OK, images:", len(sizes))


if __name__ == "__main__":
    main()
