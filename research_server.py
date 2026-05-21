import json
import os
import httpx
from pathlib import Path
from datetime import datetime
import fitz #pymyuPDF
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ResearchAssistant")

NOTES_FILE = Path(__file__).parent / "notes.json"

def load_notes() -> dict:
    if NOTES_FILE.exists():
        return json.loads(NOTES_FILE.read_text())
    return {}

def save_notes(notes: dict):
    NOTES_FILE.write_text(json.dumps(notes, indent=2))
    
# Web Search ----------------------------------------------------

@mcp.tool()
async def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for research topics using DuckDuckGo HTML search.
    Returns titles, URLs, and snippets for the top results."""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"}
    url = f"https://html.duckduckgo.com/html/?q={query}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers, timeout=10, follow_redirects=True)
    
    from re import findall
    snippets = findall(r'class="result__snippet">(.*?)</a>', resp.text)
    titles = findall(r'class="result__a"[^>]*>(.*?)</a>', resp.text)
    links = findall(r'class="result__url"[^>]*>(.*?)</span>', resp.text)

    results = []
    for i in range(min(max_results, len(titles))):
        title = titles[i] if i < len(titles) else "No title"
        link = links[i].strip() if i < len(links) else ""
        snippet = snippets[i] if i < len(snippets) else ""
        results.append(f"• {title}\n  {link}\n  {snippet}")

    if not results:
        return f"No results found for: {query}"
    return f"Search results for '{query}':\n\n" + "\n\n".join(results)
    
# PDF Reader -----------------------------------------------------------

@mcp.tool()
def read_pdf(file_path: str, max_pages: int = 10) -> str:
    path = Path(file_path)
    if not path.exists():
        return f"Error: File not found at {file_path}"
    if path.suffix.lower() != ".pdf":
        return f"Error: File must be a .pdf (got {path.suffix})"
    
    doc = fitz.open(str(path))
    pages_to_read = min(max_pages, len(doc))
    text_parts = []
    for i in range(pages_to_read):
        text = doc[i].get_text()
        if text.strip():
            text_parts.append(f"Page {i+1} \n{text.strip()}")
            
    doc.close()
    if not text_parts:
        return "No readable text found in this PDF"
    return f"Content from '{path.name}' ({pages_to_read}/{len(doc)} pages):\n\n" + "\n\n".join(text_parts)

@mcp.tool()
def save_note(title: str, content: str, tags: str = "") -> str:
    """Save a research note with a title, content, and optional comma-separated tags.
    Notes persist to disk so they survive between sessions."""
    notes = load_notes()
    note_id = title.lower().replace(" ", "_")
    notes[note_id] = {
        "title": title,
        "content": content,
        "tags": [t.strip() for t in tags.split(",") if t.strip()],
        "saved_at": datetime.now().isoformat(),
    }
    save_notes(notes)
    return f"Note '{title}' saved successfully (ID: {note_id})"


@mcp.tool()
def get_notes(search_query: str = "") -> str:
    """Retrieve saved research notes. Pass a search query to filter by title,
    content, or tags. Leave blank to list all notes."""
    notes = load_notes()
    if not notes:
        return "No notes saved yet."

    if search_query:
        q = search_query.lower()
        filtered = {
            k: v for k, v in notes.items()
            if q in v["title"].lower()
            or q in v["content"].lower()
            or any(q in tag for tag in v["tags"])
        }
    else:
        filtered = notes

    if not filtered:
        return f"No notes matching '{search_query}'."

    output = []
    for note in filtered.values():
        tags = ", ".join(note["tags"]) if note["tags"] else "none"
        output.append(
            f"📝 {note['title']}\n"
            f"   Tags: {tags}\n"
            f"   Saved: {note['saved_at'][:10]}\n"
            f"   {note['content'][:200]}{'...' if len(note['content']) > 200 else ''}"
        )
    return "\n\n".join(output)


# Citation Formatter -------------------------------------------------------------------

@mcp.tool()
def format_citation(
    style: str,
    title: str,
    authors: str,
    year: str,
    url: str = "",
    publisher: str = "",
    journal: str = "",
) -> str:
    """Format a citation in APA, MLA, or Chicago style.
    Authors should be comma-separated (e.g. 'Smith, J., Doe, A.')."""
    author_list = [a.strip() for a in authors.split(",") if a.strip()]
    style = style.upper()

    if style == "APA":
        author_str = "; ".join(author_list)
        cite = f"{author_str} ({year}). {title}."
        if journal:
            cite += f" {journal}."
        if publisher:
            cite += f" {publisher}."
        if url:
            cite += f" Retrieved from {url}"

    elif style == "MLA":
        first = author_list[0] if author_list else "Unknown"
        others = ", ".join(author_list[1:])
        author_str = f"{first}{', and ' + others if others else ''}."
        cite = f'{author_str} "{title}."'
        if journal:
            cite += f" {journal},"
        if publisher:
            cite += f" {publisher},"
        cite += f" {year}."
        if url:
            cite += f" {url}."

    elif style == "CHICAGO":
        author_str = ", ".join(author_list)
        cite = f'{author_str}. "{title}."'
        if journal:
            cite += f" {journal}"
        if publisher:
            cite += f" ({publisher},"
        cite += f" {year})."
        if url:
            cite += f" {url}."

    else:
        return f"Unknown citation style '{style}'. Use APA, MLA, or Chicago."

    return f"{style} Citation:\n{cite}"


if __name__ == "__main__":
    mcp.run()