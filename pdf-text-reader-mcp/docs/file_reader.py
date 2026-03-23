from mcp.server.fastmcp import FastMCP
from PyPDF2 import PdfReader
import os

# Initialize the MCP server
mcp = FastMCP("PDFAndTextReader")

@mcp.tool()
async def read_from_pdf_or_txt_file(file_path: str) -> str:
    """Reads a PDF (.pdf) or TEXT (.txt) file and returns all text content."""
    if not os.path.exists(file_path):
        return "Error: File does not exist."

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        reader = PdfReader(file_path)
        full_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

        return full_text

    elif extension == ".txt":
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()

    else:
        return "Error: Unsupported file type. Only .pdf and .txt are allowed."

if __name__ == "__main__":
    print("Starting PDF/Text Reader MCP server...")
    mcp.run(transport="stdio")