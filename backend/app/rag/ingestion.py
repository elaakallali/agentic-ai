"""Controlled ingestion of approved AFI text, web, and PDF sources."""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

MAX_DOWNLOAD_BYTES = 8 * 1024 * 1024
DEFAULT_CHUNK_CHARS = 1200


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self.ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self.ignored_depth:
            self.ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.ignored_depth:
            self.parts.append(data)


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _assert_public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only public HTTP(S) source URLs are allowed")
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443)
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if not ip.is_global:
            raise ValueError("Private, loopback, and local source URLs are forbidden")


def _download(url: str, timeout: float = 15.0) -> tuple[bytes, str]:
    _assert_public_url(url)
    request = Request(url, headers={"User-Agent": "Dalila-AFI/1.0"})
    with urlopen(request, timeout=timeout) as response:  # noqa: S310
        content_length = int(response.headers.get("Content-Length", "0"))
        if content_length > MAX_DOWNLOAD_BYTES:
            raise ValueError("Source exceeds the allowed download size")
        data = response.read(MAX_DOWNLOAD_BYTES + 1)
        if len(data) > MAX_DOWNLOAD_BYTES:
            raise ValueError("Source exceeds the allowed download size")
        return data, response.headers.get_content_type()


def _extract_pdf(data: bytes) -> list[tuple[int, str]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - dependency error path
        raise RuntimeError("Install pypdf to ingest PDF sources") from exc

    from io import BytesIO

    reader = PdfReader(BytesIO(data))
    return [
        (page_number, _clean_text(page.extract_text() or ""))
        for page_number, page in enumerate(reader.pages, start=1)
        if (page.extract_text() or "").strip()
    ]


def _extract_html(data: bytes) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(data.decode("utf-8", errors="replace"))
    return _clean_text(" ".join(parser.parts))


def _chunks(text: str, size: int = DEFAULT_CHUNK_CHARS) -> list[str]:
    if not text:
        return []
    sentences = re.split(r"(?<=[.!?؟])\s+", text)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        candidate = f"{current} {sentence}".strip()
        if current and len(candidate) > size:
            chunks.append(current)
            current = sentence
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def ingest_source(source: dict) -> list[dict]:
    """Normalize one approved source configuration into retrievable chunks."""
    source_id = source["id"]
    title = source["title"]
    url = source.get("url")
    path = source.get("path")
    if bool(url) == bool(path):
        raise ValueError("A source must define exactly one of 'url' or 'path'")

    if url:
        data, content_type = _download(url)
        reference = source.get("reference", url)
    else:
        local_path = Path(path).resolve()
        data = local_path.read_bytes()
        content_type = "application/pdf" if local_path.suffix.casefold() == ".pdf" else "text/plain"
        reference = source.get("reference", local_path.name)

    pages = _extract_pdf(data) if content_type == "application/pdf" else [(None, _extract_html(data) if "html" in content_type else _clean_text(data.decode("utf-8")))]
    records: list[dict] = []
    chunk_number = 0
    for page, page_text in pages:
        for content in _chunks(page_text):
            chunk_number += 1
            page_reference = f"{reference}, page {page}" if page else reference
            records.append(
                {
                    "id": f"{source_id}-{chunk_number:04d}",
                    "title": title,
                    "content": content,
                    "reference": page_reference,
                    "url": url,
                    "page": page,
                    "date": source.get("date"),
                    "tags": source.get("tags", []),
                }
            )
    return records


def ingest_config(config_path: str | Path, output_path: str | Path) -> int:
    """Ingest enabled sources and atomically replace the processed corpus."""
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    records = [
        record
        for source in config["sources"]
        if source.get("enabled", True)
        for record in ingest_source(source)
    ]
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(destination)
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest approved Dalila sources")
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    count = ingest_config(args.config, args.output)
    print(f"Ingested {count} chunks")


if __name__ == "__main__":
    main()
