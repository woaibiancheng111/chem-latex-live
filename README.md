# ChemLaTeX Live

本地运行的化学 LaTeX 工作台。输入 `mhchem`、`chemfig` 或 TikZ 代码，实时预览并导出 SVG、PNG、PDF 和 TeX；内置公式模板、分子库、二维结构画板和可选图片识别。

## 从克隆到运行

需要 Python 3.11+。在仓库根目录执行：

```sh
python -m venv .venv
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
chem-latex-live --host 127.0.0.1 --port 8765
```

Linux / macOS：

```sh
. .venv/bin/activate
python -m pip install -e '.[dev]'
chem-latex-live --host 127.0.0.1 --port 8765
```

打开 <http://127.0.0.1:8765>。也可以运行 `python -m chem_latex_live.server`。安装后的包包含静态资源，不依赖克隆目录的名字或启动时的工作目录。

## 编译器与可选图片识别

实时编译和 SVG / PNG / PDF 导出需要 [Tectonic](https://tectonic-typesetting.github.io/en-US/install.html)。将它放入 `PATH`，或设置 `TECTONIC_PATH` 为其可执行文件的完整路径。首次编译会下载 TeX 包，需要网络；之后优先复用缓存。中文公式还需要 Windows 的 Microsoft YaHei 或 Linux 的 Noto Sans CJK SC 字体。

```powershell
$env:TECTONIC_PATH = 'C:\tools\tectonic\tectonic.exe'
```

无 Tectonic 时仍能使用模板、结构画板转换和 TeX 源码导出。`GET /api/health` 的 `tectonic` 和 `ok` 表示编译器是否可用。

图片识别需要 Java 运行环境及 [MolVec](https://github.com/ncats/molvec) 的 `molvec-0.9.8-jar-with-dependencies.jar`。JAR 不随本仓库分发；设置完整路径即可启用，无需放入 Python 安装目录：

```powershell
$env:CHEMLATEX_MOLVEC_JAR = 'C:\tools\molvec\molvec-0.9.8-jar-with-dependencies.jar'
```

Linux / macOS 使用 `export CHEMLATEX_MOLVEC_JAR=/absolute/path/to/molvec-0.9.8-jar-with-dependencies.jar`。`/api/health` 的 `molvec` 独立报告该功能的可用状态。识别结果需核对原子、电荷、键级和立体信息。

## 验证

```sh
python -m pytest -q
python -m build
```

默认测试不下载 TeX 包或调用外部 OCR；覆盖真实 API、模板资源、TeX 导出、结构转换、上传大小边界和包内静态文件。安装 Tectonic 后可做完整编译检查：

```python
from chem_latex_live import compiler

result = compiler.render_svg(r"\ce{H2O}")
assert result.ok and "<svg" in result.svg
assert compiler.export_pdf(r"\ce{H2O}").startswith(b"%PDF-")
assert compiler.export_png(r"\ce{H2O}").startswith(b"\x89PNG")
```

CI 在 Python 3.11 和 3.12 上安装构建后的 wheel，并从仓库外运行 API 测试，避免仅源码目录能运行的假象。

## 部署

默认监听本机回环地址，适合个人工作台。现有 Linux 服务的更新及回滚流程见 [deploy/README.md](deploy/README.md)。此轮没有操作在线服务器。
