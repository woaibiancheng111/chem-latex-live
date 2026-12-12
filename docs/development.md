# 开发与验证

在已激活的虚拟环境中安装开发依赖：

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
python -m build
```

PowerShell 也可以直接使用 `.\.venv\Scripts\python.exe`，无需执行激活脚本。如果虚拟环境由 uv 创建且未包含 pip，用 `uv pip install --python .venv/Scripts/python.exe -e '.[dev]'` 安装。

## 默认测试的范围

API 测试覆盖静态资源、健康字段、TeX 导出、输入边界、结构转换、上传有界读取及缺少编译器时的 503。编译并发测试用事件和屏障同步，验证预览与多种导出只编译一次、不同排版可以并行、失败会释放等待者且可重试。

这些测试不启动 Tectonic、不下载 TeX 包、不运行 Java 或 MolVec，也不检验 OCR 准确率。

## 验证安装包

构建会在 `dist/` 产生 sdist 和 wheel。安装 wheel 后，从仓库外的目录测试，避免源码意外掩盖打包缺失。PowerShell 示例：

```powershell
$repoPath = (Get-Location).Path
$pythonPath = Join-Path $repoPath '.venv\Scripts\python.exe'
$wheelPath = (Get-ChildItem dist -Filter *.whl | Select-Object -First 1).FullName
& $pythonPath -m pip install --force-reinstall --no-deps $wheelPath
Push-Location $env:TEMP
try {
    & $pythonPath -m pytest (Join-Path $repoPath 'tests') -q
    & $pythonPath -m chem_latex_live.server --help
} finally {
    Pop-Location
}
```

uv 环境可用 `uv pip install --python $pythonPath --reinstall --no-deps $wheelPath` 替代安装命令。开发时再安装 editable 包，修改源码才会立即生效。CI 在 Python 3.11/3.12 上重复 wheel 安装与仓库外测试。

## 真实编译检查

配置 Tectonic 后运行以下 Python 代码：

```python
from chem_latex_live import compiler

for source in (r"\ce{H2O}", r"\chemfig{*6(-=-=-=)}"):
    result = compiler.render_svg(source)
    assert result.ok and "<svg" in result.svg
    assert compiler.export_pdf(source).startswith(b"%PDF-")
    assert compiler.export_png(source).startswith(b"\x89PNG")
```

再启动服务并通过 `/api/render`、`/api/export/pdf` 和 `/api/export/png` 验证 HTTP 响应。文件头和 SVG 标签证明格式产出，显示内容仍需人工检查。

模板更新后可运行 `chem-latex-warmup` 重建包内 `static/template_previews.json`。此操作需要编译器，可能联网下载宏包，并覆盖预览文件；应在源码工作区中运行，检查差异后提交。
