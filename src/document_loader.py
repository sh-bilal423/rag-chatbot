"""
Document Loader — supports PDF, TXT, and Markdown files.
"""

from pathlib import Path
from typing import List, Dict, Any
import re


class DocumentLoader:
    """Load raw text from PDF / TXT / Markdown files."""

    def load_documents(self, paths: List[Path]) -> List[Dict[str, Any]]:
        """Return list of {text, metadata} dicts."""
        docs = []
        for path in paths:
            path = Path(path)
            try:
                text = self._read(path)
                if text.strip():
                    docs.append({
                        "text": text,
                        "metadata": {
                            "source": path.name,
                            "path": str(path),
                            "type": path.suffix.lower(),
                        },
                    })
                    print(f"[Loader] Loaded: {path.name} ({len(text)} chars)")
            except Exception as e:
                print(f"[Loader] Failed to load {path.name}: {e}")
        return docs

    def _read(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return self._read_pdf(path)
        elif suffix in (".txt", ".md"):
            return path.read_text(encoding="utf-8", errors="ignore")
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

    def _read_pdf(self, path: Path) -> str:
        try:
            import pdfplumber
            pages = []
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        pages.append(t)
            return "\n\n".join(pages)
        except ImportError:
            pass

        try:
            import PyPDF2
            text = []
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    t = page.extract_text()
                    if t:
                        text.append(t)
            return "\n\n".join(text)
        except ImportError:
            raise ImportError(
                "Install a PDF library: pip install pdfplumber OR pip install PyPDF2"
            )
