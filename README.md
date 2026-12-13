# ChemLaTeX Live

在浏览器里编写 mhchem、chemfig 和 TikZ，预览化学式与结构图，导出 SVG、PNG 或 PDF。可从模板库开始，也可以用二维画板绘制分子。

## 本地运行

使用 Python 3.12 和 [Tectonic](https://tectonic-typesetting.github.io/)。将 `tectonic` 放到 PATH，或将环境变量 `CODEX_TECTONIC_PATH` 指向可执行文件。首次编译会联网下载所需 TeX 资源。

在仓库根目录执行以下 PowerShell 命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe server.py --open
```

默认地址是 http://127.0.0.1:8765 ，端口冲突时以终端显示为准。macOS 或 Linux 可使用 `python3.12 -m venv .venv` 和 `.venv/bin/python` 执行对应命令。

## 验证预览

在编辑区输入 `\ce{H2O}`，预览应显示带下标的水分子式。访问 `/api/health` 检查 `tectonic` 和 `tectonic_path`，通过 `/api/catalog` 查看模板。批量预渲染可运行 `python warmup_previews.py`，请使用已安装依赖的解释器。

图片识别另需 Java 及 MolVec。将 `molvec-0.9.8-jar-with-dependencies.jar` 放在仓库上一级目录的 `tools` 文件夹下。
