from concurrent.futures import Future, ThreadPoolExecutor
from threading import Barrier, Event, Lock

import pytest

from chem_latex_live import compiler


@pytest.fixture(autouse=True)
def isolated_caches(monkeypatch):
    monkeypatch.setattr(compiler, "_PDF_CACHE", compiler.OrderedDict())
    monkeypatch.setattr(compiler, "_PDF_INFLIGHT", {})
    monkeypatch.setattr(compiler, "_SVG_CACHE", compiler._RenderCache())


def test_preview_pdf_and_png_share_one_running_compilation(monkeypatch):
    waiters_ready = Event()
    lock = Lock()
    waiter_count = 0
    compile_count = 0

    class ObservedFuture(Future):
        def result(self, timeout=None):
            nonlocal waiter_count
            with lock:
                waiter_count += 1
                if waiter_count == 2:
                    waiters_ready.set()
            return super().result(timeout=5)

    def compile_once(*args, **kwargs):
        nonlocal compile_count
        with lock:
            compile_count += 1
        assert waiters_ready.wait(5), "Concurrent callers did not join the running compilation"
        return b"pdf", 10.0

    monkeypatch.setattr(compiler, "Future", ObservedFuture)
    monkeypatch.setattr(compiler, "compile_to_pdf_bytes", compile_once)
    monkeypatch.setattr(compiler, "crop_pdf_to_svg", lambda value: ("<svg/>", 20.0, 10.0))
    monkeypatch.setattr(compiler, "crop_pdf_bytes", lambda value: b"cropped-pdf")
    monkeypatch.setattr(compiler, "crop_pdf_to_png", lambda value, **kwargs: b"png")

    with ThreadPoolExecutor(max_workers=3) as pool:
        svg = pool.submit(compiler.render_svg, r"\ce{H2O}")
        pdf = pool.submit(compiler.export_pdf, r"\ce{H2O}")
        png = pool.submit(compiler.export_png, r"\ce{H2O}")
        assert svg.result(timeout=10).svg == "<svg/>"
        assert pdf.result(timeout=10) == b"cropped-pdf"
        assert png.result(timeout=10) == b"png"
    assert compile_count == 1
    assert not compiler._PDF_INFLIGHT


def test_distinct_layouts_compile_concurrently(monkeypatch):
    both_running = Barrier(2)

    def compile_pdf(*args, **kwargs):
        both_running.wait(timeout=5)
        return b"pdf", 10.0

    monkeypatch.setattr(compiler, "compile_to_pdf_bytes", compile_pdf)
    monkeypatch.setattr(compiler, "crop_pdf_bytes", lambda value: value)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(compiler.export_pdf, r"\ce{H2O}", font_size="small")
        second = pool.submit(compiler.export_pdf, r"\ce{H2O}", font_size="large")
        assert first.result(timeout=10) == second.result(timeout=10) == b"pdf"


def test_failed_compilation_releases_waiters_and_can_retry(monkeypatch):
    waiter_ready = Event()
    attempts = 0

    class ObservedFuture(Future):
        def result(self, timeout=None):
            waiter_ready.set()
            return super().result(timeout=5)

    def failing_compile(*args, **kwargs):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            assert waiter_ready.wait(5)
            raise compiler.CompileError("invalid formula")
        return b"pdf", 10.0

    monkeypatch.setattr(compiler, "Future", ObservedFuture)
    monkeypatch.setattr(compiler, "compile_to_pdf_bytes", failing_compile)
    monkeypatch.setattr(compiler, "crop_pdf_bytes", lambda value: value)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(compiler.export_pdf, r"\ce{H2O}") for _ in range(2)]
        for job in jobs:
            with pytest.raises(compiler.CompileError, match="invalid formula"):
                job.result(timeout=10)
    assert not compiler._PDF_INFLIGHT
    assert not compiler._PDF_CACHE
    assert compiler.export_pdf(r"\ce{H2O}") == b"pdf"
    assert attempts == 2


def test_unstartable_compiler_has_dependency_error(monkeypatch):
    monkeypatch.setattr(compiler, "find_tectonic", lambda: "unstartable-tectonic")

    def cannot_start(*args, **kwargs):
        raise PermissionError("access denied")

    monkeypatch.setattr(compiler, "_run_tectonic", cannot_start)
    with pytest.raises(compiler.CompilerUnavailableError, match="运行权限"):
        compiler.compile_to_pdf_bytes("source")
