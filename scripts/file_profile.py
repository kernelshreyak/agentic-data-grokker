#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import mimetypes
from pathlib import Path
from typing import Any
from zipfile import BadZipFile

import pandas as pd
from docx import Document
from pypdf import PdfReader
from pptx import Presentation


TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".json",
    ".yaml",
    ".yml",
    ".xml",
    ".html",
    ".htm",
    ".csv",
    ".tsv",
}


def chunk_text(text: str, size: int = 800) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    return [text[i:i + size] for i in range(0, len(text), size)]


def profile_dataframe(df: pd.DataFrame, label: str) -> dict[str, Any]:
    sample = df.head(5).to_dict(orient="records")
    missing = df.isna().sum().sort_values(ascending=False).head(10)
    return {
        "label": label,
        "rows": int(df.shape[0]),
        "columns": [str(c) for c in df.columns.tolist()],
        "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
        "sample": sample,
        "top_missing": {str(k): int(v) for k, v in missing.items() if int(v) > 0},
    }


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def profile_csv(path: Path) -> dict[str, Any]:
    df = pd.read_csv(path)
    return {
        "kind": "tabular",
        "profiles": [profile_dataframe(df, path.name)],
    }


def profile_excel(path: Path) -> dict[str, Any]:
    workbook = pd.ExcelFile(path)
    profiles = []
    for sheet_name in workbook.sheet_names:
        df = pd.read_excel(path, sheet_name=sheet_name)
        profiles.append(profile_dataframe(df, f"{path.name}:{sheet_name}"))
    return {
        "kind": "tabular",
        "profiles": profiles,
        "sheet_names": workbook.sheet_names,
    }


def profile_json(path: Path) -> dict[str, Any]:
    raw = json.loads(read_text_file(path))
    if isinstance(raw, list) and raw and isinstance(raw[0], dict):
        df = pd.DataFrame(raw)
        return {
            "kind": "tabular",
            "profiles": [profile_dataframe(df, path.name)],
        }
    return {
        "kind": "document",
        "characters": len(json.dumps(raw)),
        "preview": json.dumps(raw, indent=2)[:2000],
    }


def profile_pdf(path: Path) -> dict[str, Any]:
    reader = PdfReader(str(path))
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    joined = "\n".join(texts)
    return {
        "kind": "document",
        "pages": len(reader.pages),
        "characters": len(joined),
        "chunks": chunk_text(joined, 700)[:5],
    }


def profile_docx(path: Path) -> dict[str, Any]:
    document = Document(path)
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    joined = "\n".join(paragraphs)
    return {
        "kind": "document",
        "paragraphs": len(paragraphs),
        "characters": len(joined),
        "chunks": chunk_text(joined, 700)[:5],
    }


def profile_pptx(path: Path) -> dict[str, Any]:
    presentation = Presentation(path)
    slides: list[dict[str, Any]] = []
    full_text: list[str] = []
    for index, slide in enumerate(presentation.slides, start=1):
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                texts.append(shape.text.strip())
        slide_text = "\n".join([t for t in texts if t])
        full_text.append(slide_text)
        slides.append({
            "slide": index,
            "text_preview": slide_text[:500],
        })
    joined = "\n".join(full_text)
    return {
        "kind": "document",
        "slides": slides,
        "characters": len(joined),
        "chunks": chunk_text(joined, 700)[:5],
    }


def profile_textual(path: Path) -> dict[str, Any]:
    text = read_text_file(path)
    return {
        "kind": "document",
        "characters": len(text),
        "chunks": chunk_text(text, 700)[:5],
    }


def profile_path(path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {
        "path": str(path),
        "name": path.name,
        "suffix": path.suffix.lower(),
        "size_bytes": path.stat().st_size,
        "mime_type": mimetypes.guess_type(path.name)[0],
    }
    suffix = path.suffix.lower()

    try:
        if path.is_dir():
            children = sorted(child.name for child in path.iterdir())
            info.update({
                "kind": "directory",
                "children": children,
            })
            return info
        if suffix == ".csv" or suffix == ".tsv":
            if suffix == ".tsv":
                df = pd.read_csv(path, sep="\t")
                info.update({"kind": "tabular", "profiles": [profile_dataframe(df, path.name)]})
                return info
            info.update(profile_csv(path))
            return info
        if suffix in {".xlsx", ".xlsm", ".xls"}:
            info.update(profile_excel(path))
            return info
        if suffix == ".json":
            info.update(profile_json(path))
            return info
        if suffix == ".pdf":
            info.update(profile_pdf(path))
            return info
        if suffix == ".docx":
            info.update(profile_docx(path))
            return info
        if suffix == ".pptx":
            info.update(profile_pptx(path))
            return info
        if suffix in TEXT_EXTENSIONS:
            info.update(profile_textual(path))
            return info
        info.update({
            "kind": "unknown",
            "note": "No specialized parser configured. Inspect with file-specific tools or a custom script.",
        })
        return info
    except (BadZipFile, ValueError, KeyError, TypeError) as exc:
        info.update({
            "kind": "error",
            "error": str(exc),
        })
        return info


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Profile: {report['name']}",
        f"- Path: `{report['path']}`",
        f"- Kind: `{report.get('kind', 'unknown')}`",
        f"- Size: `{report['size_bytes']}` bytes",
    ]
    if report.get("mime_type"):
        lines.append(f"- MIME: `{report['mime_type']}`")
    if report.get("kind") == "directory":
        lines.append("")
        lines.append("## Children")
        lines.extend(f"- `{child}`" for child in report.get("children", []))
        return "\n".join(lines)

    if report.get("profiles"):
        lines.append("")
        lines.append("## Tabular Summary")
        for profile in report["profiles"]:
            lines.append(f"### {profile['label']}")
            lines.append(f"- Rows: `{profile['rows']}`")
            lines.append(f"- Columns: `{len(profile['columns'])}`")
            lines.append(f"- Column names: {', '.join(profile['columns'])}")
            lines.append("")
            if profile["sample"]:
                sample_df = pd.DataFrame(profile["sample"])
                lines.append(sample_df.to_markdown(index=False))
                lines.append("")
    if report.get("chunks"):
        lines.append("")
        lines.append("## Text Preview")
        for index, chunk in enumerate(report["chunks"], start=1):
            lines.append(f"### Chunk {index}")
            lines.append(chunk)
            lines.append("")
    if report.get("slides"):
        lines.append("")
        lines.append("## Slides")
        for slide in report["slides"]:
            lines.append(f"- Slide {slide['slide']}: {slide['text_preview']}")
    if report.get("preview"):
        lines.append("")
        lines.append("## Preview")
        lines.append("```json")
        lines.append(report["preview"])
        lines.append("```")
    if report.get("error"):
        lines.append("")
        lines.append(f"## Error\n{report['error']}")
    return "\n".join(lines).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile local data or document files.")
    parser.add_argument("path", help="File or directory to profile")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit raw JSON")
    args = parser.parse_args()

    report = profile_path(Path(args.path).expanduser().resolve())
    if args.as_json:
        print(json.dumps(report, indent=2, default=str))
    else:
        print(render_markdown(report))


if __name__ == "__main__":
    main()
