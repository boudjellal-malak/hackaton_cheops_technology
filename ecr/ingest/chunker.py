"""Chunk documents into parents and search keys.

Short documents (≤ whole_doc_max_tokens) become one parent + one whole_doc chunk.
Long documents are split by headings, then by RecursiveCharacterTextSplitter
with protected blocks (tables, numbered lists).
Optional row keys and section keys can be enabled via settings.
"""

import hashlib
import re

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from ecr.config import get_settings
from ecr.ingest.metadata import VEHICLES
from ecr.schemas import Chunk, DocMeta, Parent


def chunk_document(meta: DocMeta, markdown: str, n_tokens: int) -> tuple[list[Parent], list[Chunk]]:
    """Chunk a document into parents and search keys.

    Args:
        meta: Document metadata.
        markdown: The document's Markdown text.
        n_tokens: Token count computed by the caller.

    Returns:
        Tuple of (parents, chunks).
    """
    settings = get_settings()
    header = f"[{meta.file_name} | {meta.title}]"

    if n_tokens <= settings.whole_doc_max_tokens:
        return _chunk_whole_doc(meta, markdown, header)
    else:
        return _chunk_long_doc(meta, markdown, header, settings)


def _chunk_whole_doc(meta: DocMeta, markdown: str, header: str) -> tuple[list[Parent], list[Chunk]]:
    """Chunk a short document as one whole-doc parent."""
    parent_id = hashlib.sha1((meta.doc_id + "#doc").encode()).hexdigest()[:8]
    text = header + "\n" + markdown

    parent = Parent(
        parent_id=parent_id,
        doc_id=meta.doc_id,
        heading_path=[meta.title],
        text=text,
    )

    chunk = Chunk(
        chunk_id=f"{parent_id}-0",
        parent_id=parent_id,
        doc_id=meta.doc_id,
        kind="whole_doc",
        header=header,
        text=text,
    )

    parents = [parent]
    chunks = [chunk]

    # Optional: section keys for whole docs
    settings = get_settings()
    if settings.index_section_keys:
        chunks.extend(_make_section_keys(parent, header, markdown))

    # Optional: row keys
    if settings.row_keys:
        chunks.extend(_make_row_keys(parent, header, markdown, meta))

    return parents, chunks


def _chunk_long_doc(meta: DocMeta, markdown: str, header: str, settings) -> tuple[list[Parent], list[Chunk]]:
    """Chunk a long document by headings, then by character limit."""
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")],
        strip_headers=False,
    )
    docs = splitter.split_text(markdown)

    parents: list[Parent] = []
    chunks: list[Chunk] = []
    chunk_idx = 0

    for doc in docs:
        # Build heading path from metadata
        heading_path = []
        for key in ("h1", "h2", "h3"):
            if key in doc.metadata and doc.metadata[key]:
                heading_path.append(doc.metadata[key])

        # Find page number from last "<!-- page N -->" marker before this section
        page = _find_page(markdown, doc.page_content)

        section_text = doc.page_content
        parent_max = settings.parent_max_chars

        if len(section_text) <= parent_max:
            # Simple case: one parent for this section
            parent_id = hashlib.sha1(
                (meta.doc_id + "#".join(heading_path)).encode()
            ).hexdigest()[:8]
            text = header + "\n" + section_text

            parent = Parent(
                parent_id=parent_id,
                doc_id=meta.doc_id,
                heading_path=heading_path,
                text=text,
                page=page,
            )
            parents.append(parent)

            chunk = Chunk(
                chunk_id=f"{parent_id}-{chunk_idx}",
                parent_id=parent_id,
                doc_id=meta.doc_id,
                kind="section",
                header=header,
                text=text,
            )
            chunks.append(chunk)
            chunk_idx += 1
        else:
            # Long section: split into protected blocks, then pack
            sub_parents, sub_chunks = _split_long_section(
                meta, section_text, header, heading_path, page, parent_max, chunk_idx
            )
            parents.extend(sub_parents)
            chunks.extend(sub_chunks)
            chunk_idx += len(sub_chunks)

    # Optional: row keys for all parents
    if settings.row_keys:
        for parent in parents:
            chunks.extend(_make_row_keys(parent, header, parent.text, meta))

    return parents, chunks


def _find_page(markdown: str, section_content: str) -> int | None:
    """Find the last page marker at or before the section content."""
    # Find all page markers and their positions
    markers = [(m.start(), int(m.group(1))) for m in re.finditer(r"<!-- page (\d+) -->", markdown)]
    if not markers:
        return None

    # Find where the section starts in the full markdown
    section_pos = markdown.find(section_content[:100])  # Use first 100 chars to locate
    if section_pos == -1:
        return None

    # Find the last marker before the section
    page = None
    for pos, page_num in markers:
        if pos <= section_pos:
            page = page_num
        else:
            break

    return page


def _split_long_section(
    meta: DocMeta,
    text: str,
    header: str,
    heading_path: list[str],
    page: int | None,
    parent_max: int,
    start_idx: int,
) -> tuple[list[Parent], list[Chunk]]:
    """Split a long section into protected blocks and pack into parents."""
    blocks = _extract_blocks(text)

    # Split non-protected blocks with RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=parent_max,
        chunk_overlap=parent_max // 10,
        separators=["\n\n", "\n", ". ", " "],
    )

    processed_blocks = []
    for block_type, content in blocks:
        if block_type == "protected":
            processed_blocks.append((True, content))
        else:
            # Split regular text
            sub_texts = splitter.split_text(content)
            for sub_text in sub_texts:
                processed_blocks.append((False, sub_text))

    # Greedily pack blocks into parents
    parents: list[Parent] = []
    chunks: list[Chunk] = []
    current_parts: list[str] = []
    current_len = 0
    part_idx = 0

    for is_protected, content in processed_blocks:
        content_len = len(content)

        if is_protected and content_len > parent_max:
            # Protected block too large: flush current, then split the block
            if current_parts:
                parent, chunk = _make_parent_chunk(
                    meta, header, heading_path, page, current_parts, start_idx + part_idx
                )
                parents.append(parent)
                chunks.append(chunk)
                part_idx += 1
                current_parts = []
                current_len = 0

            # Split the large protected block
            sub_parents, sub_chunks = _split_large_protected_block(
                content, parent_max, meta, header, heading_path, page, start_idx + part_idx
            )
            parents.extend(sub_parents)
            chunks.extend(sub_chunks)
            part_idx += len(sub_chunks)
        elif current_len + content_len > parent_max and current_parts:
            # Flush current parent
            parent, chunk = _make_parent_chunk(
                meta, header, heading_path, page, current_parts, start_idx + part_idx
            )
            parents.append(parent)
            chunks.append(chunk)
            part_idx += 1
            current_parts = [content]
            current_len = content_len
        else:
            current_parts.append(content)
            current_len += content_len

    # Flush remaining
    if current_parts:
        parent, chunk = _make_parent_chunk(
            meta, header, heading_path, page, current_parts, start_idx + part_idx
        )
        parents.append(parent)
        chunks.append(chunk)

    return parents, chunks


def _extract_blocks(text: str) -> list[tuple[str, str]]:
    """Extract protected blocks (tables, numbered lists) and regular text."""
    lines = text.split("\n")
    blocks: list[tuple[str, str]] = []
    current_block: list[str] = []
    current_type = "text"

    i = 0
    while i < len(lines):
        line = lines[i]

        # Check for table start (line starting with |)
        if line.strip().startswith("|"):
            # Flush any current text block
            if current_block and current_type == "text":
                blocks.append(("text", "\n".join(current_block)))
                current_block = []

            # Collect table lines
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1

            blocks.append(("protected", "\n".join(table_lines)))
            current_type = "protected"
            continue

        # Check for numbered list start
        if re.match(r"^\s*\d+[.)]\s", line):
            # Flush any current text block
            if current_block and current_type == "text":
                blocks.append(("text", "\n".join(current_block)))
                current_block = []

            # Collect numbered list lines
            list_lines = []
            while i < len(lines) and (re.match(r"^\s*\d+[.)]\s", lines[i]) or lines[i].strip() == ""):
                list_lines.append(lines[i])
                i += 1
                # Stop if we hit a non-list, non-empty line after the list
                if i < len(lines) and not re.match(r"^\s*\d+[.)]\s", lines[i]) and lines[i].strip() != "":
                    break

            blocks.append(("protected", "\n".join(list_lines)))
            current_type = "protected"
            continue

        # Regular text line
        current_block.append(line)
        current_type = "text"
        i += 1

    # Flush remaining
    if current_block:
        blocks.append((current_type, "\n".join(current_block)))

    return blocks


def _split_large_protected_block(
    content: str,
    parent_max: int,
    meta: DocMeta,
    header: str,
    heading_path: list[str],
    page: int | None,
    start_idx: int,
) -> tuple[list[Parent], list[Chunk]]:
    """Split a large protected block (table or numbered list)."""
    lines = content.split("\n")

    # Check if it's a table
    if lines[0].strip().startswith("|"):
        return _split_large_table(content, parent_max, meta, header, heading_path, page, start_idx)
    else:
        # Numbered list: keep whole (procedures are never cut)
        parent_id = hashlib.sha1(
            (meta.doc_id + "#".join(heading_path) + f"#list{start_idx}").encode()
        ).hexdigest()[:8]
        text = header + "\n" + content

        parent = Parent(
            parent_id=parent_id,
            doc_id=meta.doc_id,
            heading_path=heading_path,
            text=text,
            page=page,
        )
        chunk = Chunk(
            chunk_id=f"{parent_id}-{start_idx}",
            parent_id=parent_id,
            doc_id=meta.doc_id,
            kind="section",
            header=header,
            text=text,
        )
        return [parent], [chunk]


def _split_large_table(
    content: str,
    parent_max: int,
    meta: DocMeta,
    header: str,
    heading_path: list[str],
    page: int | None,
    start_idx: int,
) -> tuple[list[Parent], list[Chunk]]:
    """Split a large table into groups of rows, each with the header row."""
    lines = content.split("\n")

    # Find header and separator lines
    header_line = lines[0]
    separator_line = lines[1] if len(lines) > 1 and lines[1].strip().startswith("|") else None
    data_lines = lines[2:] if separator_line else lines[1:]

    parents: list[Parent] = []
    chunks: list[Chunk] = []

    # Group rows
    current_rows: list[str] = []
    current_len = len(header_line) + (len(separator_line) if separator_line else 0)
    group_idx = 0

    for row in data_lines:
        row_len = len(row)

        if current_len + row_len > parent_max and current_rows:
            # Flush current group
            table_text = header_line + ("\n" + separator_line if separator_line else "") + "\n" + "\n".join(current_rows)
            parent, chunk = _make_parent_chunk(
                meta, header, heading_path, page, [table_text], start_idx + group_idx
            )
            parents.append(parent)
            chunks.append(chunk)
            group_idx += 1

            current_rows = [row]
            current_len = len(header_line) + (len(separator_line) if separator_line else 0) + row_len
        else:
            current_rows.append(row)
            current_len += row_len

    # Flush remaining
    if current_rows:
        table_text = header_line + ("\n" + separator_line if separator_line else "") + "\n" + "\n".join(current_rows)
        parent, chunk = _make_parent_chunk(
            meta, header, heading_path, page, [table_text], start_idx + group_idx
        )
        parents.append(parent)
        chunks.append(chunk)

    return parents, chunks


def _make_parent_chunk(
    meta: DocMeta,
    header: str,
    heading_path: list[str],
    page: int | None,
    parts: list[str],
    idx: int,
) -> tuple[Parent, Chunk]:
    """Create a parent and chunk from text parts."""
    parent_id = hashlib.sha1(
        (meta.doc_id + "#".join(heading_path) + f"#part{idx}").encode()
    ).hexdigest()[:8]
    text = header + "\n" + "\n".join(parts)

    parent = Parent(
        parent_id=parent_id,
        doc_id=meta.doc_id,
        heading_path=heading_path,
        text=text,
        page=page,
    )
    chunk = Chunk(
        chunk_id=f"{parent_id}-{idx}",
        parent_id=parent_id,
        doc_id=meta.doc_id,
        kind="section",
        header=header,
        text=text,
    )
    return parent, chunk


def _make_section_keys(parent: Parent, header: str, markdown: str) -> list[Chunk]:
    """Create section keys for a whole-doc parent."""
    chunks = []
    sections = re.split(r"^## ", markdown, flags=re.MULTILINE)

    for i, section in enumerate(sections[1:], 1):  # Skip first part before any ##
        section_text = "## " + section if not section.startswith("## ") else section
        chunk = Chunk(
            chunk_id=f"{parent.parent_id}-sec{i}",
            parent_id=parent.parent_id,
            doc_id=parent.doc_id,
            kind="section",
            header=header,
            text=section_text,
        )
        chunks.append(chunk)

    return chunks


def _make_row_keys(parent: Parent, header: str, text: str, meta: DocMeta) -> list[Chunk]:
    """Create table-row keys for a parent."""
    chunks = []
    lines = text.split("\n")

    i = 0
    row_idx = 0
    while i < len(lines):
        line = lines[i]

        # Look for table header
        if line.strip().startswith("|") and i + 1 < len(lines):
            # Check if next line is separator
            if re.match(r"^\|[-:\s|]+\|$", lines[i + 1].strip()):
                header_line = line
                separator_line = lines[i + 1]
                i += 2

                # Parse header columns
                headers = [h.strip() for h in header_line.split("|")[1:-1]]

                # Process data rows
                while i < len(lines) and lines[i].strip().startswith("|"):
                    row_line = lines[i]
                    values = [v.strip() for v in row_line.split("|")[1:-1]]

                    if len(values) == len(headers):
                        # Create row key
                        row_text = "; ".join(f"{h}={v}" for h, v in zip(headers, values))

                        # Detect vehicles in the row
                        vehicles = _detect_vehicles_in_row(row_line, meta)

                        chunk = Chunk(
                            chunk_id=f"{parent.parent_id}-row{row_idx}",
                            parent_id=parent.parent_id,
                            doc_id=parent.doc_id,
                            kind="table_row",
                            header=header,
                            text=row_text,
                            vehicles=vehicles,
                        )
                        chunks.append(chunk)
                        row_idx += 1

                    i += 1
                continue

        i += 1

    return chunks


def _detect_vehicles_in_row(row_text: str, meta: DocMeta) -> list[str]:
    """Detect vehicles mentioned in a table row."""
    row_lower = row_text.lower()
    found = []

    for canonical, aliases in VEHICLES.items():
        for alias in aliases:
            if alias in row_lower:
                found.append(canonical)
                break

    # Fall back to meta.vehicles if no vehicles found in row
    if not found and meta.vehicles:
        return meta.vehicles

    return found