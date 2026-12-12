# 运行与排障

## 安装和启动

先按 [README](../README.md) 创建虚拟环境并安装。生产安装可以去掉 `.[dev]` 中的开发依赖，使用 `python -m pip install .`。安装完成后支持 `chem-latex-live` 或 `python -m chem_latex_live.server` 启动。

默认地址为 `127.0.0.1:8765`。`--host`、`--port` 可覆盖，`--open` 会打开浏览器。端口占用时，CLI 从指定端口开始检查连续 20 个端口；实际地址以终端输出为准。

## 功能依赖

| 功能 | 额外依赖 |
| --- | --- |
| 模板与已有预览、编辑、TeX 导出 | 无 |
| 二维画板与 chemfig 转换 | 已列入 Python 包依赖的 RDKit 等 |
| 新公式预览、SVG / PNG / PDF | Tectonic；首次获取 TeX 包需要网络 |
| 中文内容编译 | Windows 的 Microsoft YaHei，其他平台的 Noto Sans CJK SC |
| 图片识别为 chemfig / TikZ | Java 与 MolVec JAR |
| 笔迹轨迹 JSON 转 TikZ | 无需 MolVec；这是轨迹绘图，不是语义识别 |

安装 [Tectonic](https://tectonic-typesetting.github.io/en-US/install.html) 后设置 `PATH` 或以下变量。中文检测针对正文；只在自定义导言区使用中文时，应自行加载字体。

| 环境变量 | 作用 |
| --- | --- |
| `TECTONIC_PATH` | Tectonic 可执行文件的完整路径 |
| `CODEX_TECTONIC_PATH` | 兼容已有环境的编译器路径，优先于 `TECTONIC_PATH` |
| `CHEMLATEX_MOLVEC_JAR` | MolVec JAR 的完整路径；未设置时查找包目录上一级 `tools/molvec-0.9.8-jar-with-dependencies.jar` |

MolVec JAR 不随仓库分发，从 [MolVec 项目](https://github.com/ncats/molvec) 取得对应发行文件。Windows 示例：

```powershell
$env:TECTONIC_PATH = 'C:\tools\tectonic\tectonic.exe'
$env:CHEMLATEX_MOLVEC_JAR = 'C:\tools\molvec\molvec-0.9.8-jar-with-dependencies.jar'
.\.venv\Scripts\chem-latex-live.exe --port 8765
```

环境变量在服务启动前设置，修改后重启服务。`CHEMLATEX_MOLVEC_JAR` 在模块加载时读取。

## 健康检查

浏览器打开 <http://127.0.0.1:8765/api/health>：

- `tectonic`：已找到编译器文件；`ok` 与其相同。这不是一次实际编译。
- `tectonic_path`：找到的路径，或未找到时的说明。
- `molvec`：JAR 文件存在且 `java` 在 PATH 中。这不是一次识别测试。
- `sketcher`：画板转换入口可用。
- `preview_count`：已打包的模板预览数量。

## 常见问题

| 现象 | 检查与处理 |
| --- | --- |
| 渲染或导出返回 503，`code=compiler_unavailable` | 检查路径是否指向可执行文件、文件权限和平台架构；设置 `TECTONIC_PATH` 后重启。可先导出 TeX。 |
| 首次编译慢或下载失败 | 编译器先尝试本地缓存，缺少字体或宏包时重试联网下载。检查终端、返回的 `raw_log` 和网络。 |
| 返回 400 且提示行号 | 查看 `error_line` 和 `hint`；片段行号对应编辑器正文，导言区错误会在错误文字中说明。 |
| 中文显示为空或编译报字体不存在 | 安装上表指定字体，重启服务后重试；完整 LaTeX 文档需自行配置字体与宏包。 |
| OCR 返回 JAR 或 Java 错误 | 检查 `java -version`、JAR 路径和 `/api/health`。识别后核对原子、电荷、键级与立体信息。 |
| 上传返回文件过大 | 单次上传上限 20 MiB；压缩图片或减少笔迹点数。 |
| 启动后旧页面没有更新 | 刷新页面并检查启动的虚拟环境。首页和静态资源设置为不缓存。 |
| 收藏或历史在另一台机器不见了 | 这些数据保存在当前浏览器的 localStorage；导出所需源码并自行保存。 |

默认面向本机个人使用，API 没有登录或租户隔离。监听外部地址前需自行配置认证、反向代理和访问限制；现有服务器更新流程见 [deploy/README.md](../deploy/README.md)。
