# ChemLaTeX Live

本地运行的化学 LaTeX 工作台。输入 `mhchem`、`chemfig` 或 TikZ 代码，实时预览并导出 SVG、PNG、PDF 和 TeX；内置公式模板、分子库、二维结构画板和可选图片识别。

适合制作讲义、试题和论文中的化学公式或分子插图。编辑器在浏览器中使用，Python 服务负责转换与编译；不需要模型 API Key。

## 快速启动

需要 Python 3.11+。在克隆的仓库根目录运行。Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\chem-latex-live.exe --host 127.0.0.1 --port 8765
```

Linux / macOS：

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/chem-latex-live --host 127.0.0.1 --port 8765
```

打开 <http://127.0.0.1:8765>。端口被占用时程序会尝试附近端口，以终端输出为准。安装包包含静态资源，可以从任意目录启动。

实时预览和 SVG / PNG / PDF 导出还需要 [Tectonic](https://tectonic-typesetting.github.io/en-US/install.html)。将可执行文件加入 `PATH`，或在启动服务前设置完整路径：

```text
Windows PowerShell: $env:TECTONIC_PATH = 'C:\tools\tectonic\tectonic.exe'
Linux / macOS:      export TECTONIC_PATH=/absolute/path/to/tectonic
```

首次编译需要下载 TeX 包，后续优先使用缓存。没有编译器时仍能浏览模板、转换画板结构和导出 TeX；渲染及图片导出会返回安装提示。

## 试一个完整流程

1. 打开工作台，切换至源码模式，输入 `\ce{2H2 + O2 -> 2H2O}`。
2. 等待预览，调整字号或键长，然后导出 SVG、PNG、PDF 或 TeX。
3. 从分子库载入结构，或在二维画板中绘制后转换为 `chemfig`。

相同代码和排版选项的预览、PDF、PNG 请求会共享一次正在进行的编译，并复用有容量上限的内存缓存。失败结果不进入缓存，可以修正代码或配置后重试。

图片识别是独立可选功能，需要 Java 和 MolVec JAR。安装、中文字体及功能限制见[运行指南](docs/running.md)。

## 文档

- [运行与排障](docs/running.md)：依赖、环境变量、健康检查、中文字体及常见错误。
- [API 参考](docs/api.md)：渲染参数、导出、画板转换和 OCR 状态码。
- [架构与数据存储](docs/architecture.md)：编译流程、并发、缓存、浏览器数据及使用边界。
- [开发与验证](docs/development.md)：测试、打包、独立安装检查和真实编译验收。
- [已有 Linux 服务的更新与回滚](deploy/README.md)：面向已配置服务器的更新脚本。

## 开发验证

```sh
python -m pytest -q
python -m build
```

在已激活且安装了 `.[dev]` 的虚拟环境中执行。默认测试不下载 TeX 包或调用外部 OCR。CI 在 Python 3.11 和 3.12 上安装 wheel，并从仓库外运行 API 与并发测试。
