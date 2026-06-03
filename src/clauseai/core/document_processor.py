"""
Procesador de documentos para ClauseAI.
Soporta PDF, DOCX y texto plano.
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class UnsupportedFormatError(Exception):
    """El formato del archivo no está soportado."""


class DocumentProcessor:
    """Extrae texto limpio de contratos en distintos formatos."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}

    def load(self, file_path: str | Path) -> str:
        """
        Carga y extrae el texto de un contrato.

        Args:
            file_path: Ruta al archivo del contrato.

        Returns:
            Texto extraído como string.

        Raises:
            FileNotFoundError: Si el archivo no existe.
            UnsupportedFormatError: Si el formato no está soportado.
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {path}")

        ext = path.suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise UnsupportedFormatError(
                f"Formato '{ext}' no soportado. "
                f"Formatos válidos: {self.SUPPORTED_EXTENSIONS}"
            )

        logger.info(f"Procesando archivo: {path.name} ({ext})")

        if ext == ".pdf":
            return self._load_pdf(path)
        elif ext == ".docx":
            return self._load_docx(path)
        else:
            return self._load_text(path)

    def load_from_text(self, text: str) -> str:
        """Acepta texto directo (útil para pruebas y la UI)."""
        if not text or not text.strip():
            raise ValueError("El texto del contrato no puede estar vacío.")
        return text.strip()

    # ─── Loaders privados ────────────────────────────────────────────────

    def _load_pdf(self, path: Path) -> str:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise ImportError("Instala PyMuPDF: pip install pymupdf")

        doc = fitz.open(str(path))
        pages_text = [page.get_text() for page in doc]
        doc.close()

        text = "\n\n".join(pages_text)
        logger.info(f"PDF procesado: {len(pages_text)} páginas, {len(text)} caracteres")
        return text

    def _load_docx(self, path: Path) -> str:
        try:
            from docx import Document
        except ImportError:
            raise ImportError("Instala python-docx: pip install python-docx")

        doc = Document(str(path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n\n".join(paragraphs)
        logger.info(f"DOCX procesado: {len(paragraphs)} párrafos, {len(text)} caracteres")
        return text

    def _load_text(self, path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        logger.info(f"Texto procesado: {len(text)} caracteres")
        return text
