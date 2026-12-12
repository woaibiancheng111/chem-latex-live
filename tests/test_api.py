import asyncio
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from chem_latex_live import chemfig_gen, compiler, server


@pytest.fixture
def client():
    with TestClient(server.app) as test_client:
        yield test_client


def test_installed_package_includes_workbench_and_catalog(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "<html" in response.text.lower()
    assert "no-store" in response.headers["cache-control"]
    assert client.get("/static/app.js").status_code == 200
    payload = client.get("/api/catalog").json()
    assert payload["formula_templates"]
    assert payload["molecule_library"]
    assert payload["previews"]


def test_health_reports_optional_engines_independently(client, monkeypatch, tmp_path):
    def no_tectonic():
        raise RuntimeError("Tectonic is not installed")

    monkeypatch.setattr(compiler, "find_tectonic", no_tectonic)
    monkeypatch.setattr(server, "MOLVEC_JAR", tmp_path / "missing.jar")
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is False
    assert payload["tectonic"] is False
    assert payload["molvec"] is False
    assert payload["sketcher"] is True


def test_tex_export_works_without_external_compiler(client):
    response = client.post("/api/export/tex", json={"code": r"\ce{H2O}"})
    assert response.status_code == 200
    assert r"\ce{H2O}" in response.text
    assert r"\begin{document}" in response.text
    assert "attachment" in response.headers["content-disposition"]


@pytest.mark.parametrize("endpoint", ["/api/render", "/api/export/pdf", "/api/export/png"])
def test_missing_compiler_returns_actionable_503(client, monkeypatch, endpoint):
    def missing(*args, **kwargs):
        raise compiler.CompilerUnavailableError("Tectonic is not installed")

    monkeypatch.setattr(compiler, "compile_to_pdf_bytes", missing)
    response = client.post(endpoint, json={"code": endpoint + " missing compiler"})
    assert response.status_code == 503
    payload = response.json()
    assert payload["code"] == "compiler_unavailable"
    assert payload["ok"] is False
    assert "TECTONIC_PATH" in payload["hint"]
    assert client.post("/api/export/tex", json={"code": r"\ce{H2O}"}).status_code == 200


@pytest.mark.parametrize("payload", [{"code": ""}, {"code": r"\ce{H2O}", "atom_sep": "bad"}])
def test_tex_export_rejects_invalid_input(client, payload):
    response = client.post("/api/export/tex", json=payload)
    assert response.status_code == 400
    assert response.json()["ok"] is False


def test_structure_conversion_round_trip(client):
    response = client.post("/api/chemfig-to-sketch", json={"code": r"\chemfig{H_3C-OH}"})
    assert response.status_code == 200
    graph = response.json()
    assert graph["ok"] and len(graph["atoms"]) >= 2
    converted = client.post("/api/sketch-to-chemfig", json=graph)
    assert converted.status_code == 200
    assert converted.json()["ok"]
    assert r"\chemfig" in converted.json()["code"]


def test_ocr_expired_cache_and_empty_upload_are_actionable(client):
    assert client.post("/api/ocr-reformat", json={"ocr_id": "missing"}).status_code == 404
    response = client.post("/api/image-to-latex", files={"file": ("empty.png", b"", "image/png")})
    assert response.status_code == 400
    assert response.json()["ok"] is False


def test_large_upload_reads_only_limit_plus_one(monkeypatch):
    class LargeUpload:
        async def read(self, size):
            assert size == server.MAX_UPLOAD_BYTES + 1
            return b"x" * size

    response = asyncio.run(server.image_to_latex(file=LargeUpload()))
    assert response.status_code == 400
    assert b"20 MB" in response.body


def test_math_wrapping_preserves_chemistry_and_validates_dimensions():
    source, features = compiler.build_tex_document(r"\frac{1}{2}", atom_sep="2.5")
    assert features["auto_math_wrapped"]
    assert r"\[ \frac{1}{2} \]" in source
    assert "atom sep=2.5em" in source
    assert not compiler.detect_features(r"\chemfig{*6(-=-=-=)}")["auto_math_wrapped"]


def test_package_resources_and_native_chemfig_macros():
    assert Path(server.STATIC_DIR, "template_previews.json").is_file()
    assert chemfig_gen.sanitize_mol2chemfig(r"\chemfig{\mcfright{N}{H}}") == r"\chemfig{NH}"
