# PDF & Text Reader MCP Server

An MCP (Model Context Protocol) server that exposes a tool for reading PDF and plain-text files, making document content available to any MCP-compatible client (such as Claude Desktop).

## Overview

The server provides a single tool — `read_from_pdf_or_txt_file` — that accepts a file path and returns the full text content of `.pdf` or `.txt` files.

## Project Structure

```
pdf-text-reader-mcp/
├── docs/
│   └── file_reader.py    # FastMCP server implementation
└── screenshots/
    └── outputs/          # Example output screenshots
```

## Tool

### `read_from_pdf_or_txt_file(file_path: str) -> str`

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | `str` | Absolute or relative path to a `.pdf` or `.txt` file |

**Returns:** Full extracted text content as a string.

**Errors returned as strings:**
- `"Error: File does not exist."` — path not found
- `"Error: Unsupported file type. Only .pdf and .txt are allowed."` — wrong extension

## How to Run

### Prerequisites

```bash
pip install mcp PyPDF2
```

### Start the Server

```bash
python docs/file_reader.py
```

The server runs over `stdio` transport, compatible with MCP clients like Claude Desktop.

### Claude Desktop Integration

Add to your Claude Desktop MCP config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "pdf-text-reader": {
      "command": "python",
      "args": ["/absolute/path/to/pdf-text-reader-mcp/docs/file_reader.py"]
    }
  }
}
```

## Implementation Notes

- PDF text extraction uses `PyPDF2.PdfReader` — iterates all pages and concatenates text
- TXT files are read with `utf-8` encoding
- Built with [FastMCP](https://github.com/jlowin/fastmcp) for minimal boilerplate
