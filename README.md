# Research Assistant MCP Server

A local AI-powered research assistant built on Anthropic's Model Context Protocol (MCP). It connects Claude Desktop to a set of custom Python tools — so instead of Claude just knowing things, it can actually *do* things: search the web, read your PDFs, save notes that persist between sessions, and format citations.

There's also a live web dashboard that shows everything Claude has saved, updating in real time as you work.

![Dashboard Preview](dashboard-preview.png)

## Why I built this

MCP is genuinely new territory. It's an open standard Anthropic released that lets you plug external tools directly into Claude — think of it like giving the AI hands. I wanted to build something that wasn't just a toy demo, but something I'd actually use while doing research. The result is a multi-tool server that turns Claude Desktop into a proper research assistant.

## What it does

Four tools, all running locally

- `web_search` — Claude can search the web mid-conversation and pull back real results
- `read_pdf` — point it at any PDF on your machine and Claude will read and summarize it
- `save_note` — Claude saves notes with tags and timestamps to a local JSON file that persists across sessions
- `format_citation` — generates properly formatted APA, MLA, or Chicago citations on demand

**Plus a Flask dashboard** at `localhost:5000` that displays all your saved notes, tags, and citation history in a clean dark UI. Hit refresh and it shows whatever Claude just saved.

## Tech stack

- **Python 3.10+**
- **FastMCP** — the high-level MCP server framework from Anthropic
- **Flask** — serves the local dashboard
- **PyMuPDF (fitz)** — PDF text extraction
- **httpx** — async HTTP for web search
- **Claude Desktop** — the MCP client that connects to the server

## Project structure

```
research-assistant-mcp/
├── research_server.py     # MCP server — all four tools live here
├── dashboard.py           # Flask app for the web dashboard
├── notes.json             # Auto-created when Claude saves a note
├── templates/
│   └── index.html         # Dashboard UI
└── .venv/                 # Virtual environment
```

## Setup

**1. Clone the repo and set up a virtual environment**

```bash
git clone https://github.com/yourusername/research-assistant-mcp
cd research-assistant-mcp
python -m venv .venv
```

Activate it:
- Windows: `.venv\Scripts\activate`
- Mac/Linux: `source .venv/bin/activate`

**2. Install dependencies**

```bash
python -m pip install "mcp[cli]" httpx pymupdf flask
```

**3. Connect to Claude Desktop**

Find your Claude Desktop config file:
- Windows (Store app): `C:\Users\<you>\AppData\Local\Packages\Claude_*\LocalCache\Roaming\Claude\claude_desktop_config.json`
- Mac: `~/Library/Application Support/Claude/claude_desktop_config.json`

Add this (update the paths to match your machine):

```json
{
  "mcpServers": {
    "research-assistant": {
      "command": "/absolute/path/to/.venv/Scripts/python.exe",
      "args": ["/absolute/path/to/research_server.py"]
    }
  }
}
```

Fully quit and reopen Claude Desktop. Click the `+` button in the chat input — you should see `research-assistant` listed with a toggle.

**4. Run the dashboard**

```bash
python dashboard.py
```

Open `http://localhost:5000` in your browser.

## Example usage

Once connected, just talk to Claude normally:

> *"Search for recent papers on transformer attention mechanisms and save a note with the key findings, tagged as ML and transformers"*

> *"Read the PDF at /Users/me/Downloads/paper.pdf and summarize the methodology section"*

> *"Format an APA citation for 'Attention Is All You Need' by Vaswani et al., 2017"*

Claude will use your tools automatically, and anything saved will show up on the dashboard immediately.

## How MCP works (quick version)

MCP (Model Context Protocol) is an open standard that lets AI models talk to external tools over a standard interface — JSON-RPC over stdio. Your server registers tools with names and descriptions, and Claude decides when to call them based on the conversation. The `FastMCP` library handles all the protocol boilerplate so you just write normal Python functions and decorate them with `@mcp.tool()`.

## What I learned

- How to build and register MCP tools using FastMCP
- How Claude decides which tools to call and when
- Async Python with httpx for non-blocking HTTP requests
- PDF text extraction with PyMuPDF
- Serving a live local dashboard with Flask that reads from the same data the AI writes to
- The quirks of getting MCP working on Windows (Store app config path, venv Python path, etc.)

## License

MIT
