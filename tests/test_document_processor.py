"""Tests unitarios para DocumentProcessor."""

import pytest
from pathlib import Path
from clauseai.core.document_processor import DocumentProcessor, UnsupportedFormatError


@pytest.fixture
def processor():
    return DocumentProcessor()


@pytest.fixture
def sample_txt_file(tmp_path):
    """Crea un archivo TXT temporal para pruebas."""
    content = "CONTRATO DE SERVICIOS\n\nCláusula 1: El proveedor entregará servicios..."
    file = tmp_path / "contrato.txt"
    file.write_text(content, encoding="utf-8")
    return file


class TestLoadFromText:
    def test_carga_texto_valido(self, processor):
        texto = "Este es un contrato de prueba con cláusulas."
        result = processor.load_from_text(texto)
        assert result == texto.strip()

    def test_rechaza_texto_vacio(self, processor):
        with pytest.raises(ValueError, match="no puede estar vacío"):
            processor.load_from_text("")

    def test_rechaza_texto_solo_espacios(self, processor):
        with pytest.raises(ValueError):
            processor.load_from_text("   \n  ")

    def test_elimina_espacios_extremos(self, processor):
        result = processor.load_from_text("  contrato  ")
        assert result == "contrato"


class TestLoadFile:
    def test_carga_txt(self, processor, sample_txt_file):
        result = processor.load(sample_txt_file)
        assert "CONTRATO DE SERVICIOS" in result

    def test_archivo_no_existe(self, processor):
        with pytest.raises(FileNotFoundError):
            processor.load("/ruta/que/no/existe.txt")

    def test_formato_no_soportado(self, processor, tmp_path):
        archivo = tmp_path / "contrato.odt"
        archivo.write_text("contenido")
        with pytest.raises(UnsupportedFormatError):
            processor.load(archivo)

    def test_acepta_path_como_string(self, processor, sample_txt_file):
        result = processor.load(str(sample_txt_file))
        assert len(result) > 0

    def test_acepta_path_como_pathlib(self, processor, sample_txt_file):
        result = processor.load(sample_txt_file)
        assert len(result) > 0


class TestSupportedFormats:
    def test_extensiones_soportadas(self):
        expected = {".pdf", ".docx", ".txt", ".md"}
        assert DocumentProcessor.SUPPORTED_EXTENSIONS == expected
