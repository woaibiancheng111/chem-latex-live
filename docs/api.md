# API 参考

默认根地址为 `http://127.0.0.1:8765`。JSON 请求使用 `Content-Type: application/json`。交互式完整参数文档在服务启动后的 `/docs`，OpenAPI 在 `/openapi.json`。

## 渲染与导出

以下端点接收相同的基础请求：

```json
{
  "code": "\\ce{2H2 + O2 -> 2H2O}",
  "atom_sep": "2.5em",
  "bond_offset": null,
  "double_bond_sep": "2pt",
  "font_size": "normalsize",
  "custom_preamble": ""
}
```

| 字段 | 说明 |
| --- | --- |
| `code` | 非空 LaTeX 片段，或包含 `\documentclass` 的完整文档 |
| `atom_sep` | 原子间距，默认单位 `em`；空值使用宏包默认值 |
| `bond_offset`、`double_bond_sep` | 键偏移和双键间距，默认单位 `pt` |
| `font_size` | `small`、`normalsize`、`large`、`Large`；其他值按 `normalsize` 处理 |
| `custom_preamble` | 片段的附加导言区；完整文档使用自身导言区，忽略排版选项 |

长度支持数字，或数字加 `pt/em/ex/mm/cm/in/bp/pc`。无效长度返回 400。

| 方法与路径 | 成功响应 |
| --- | --- |
| `POST /api/render` | JSON：`ok`、`svg`、`width`、`height`、`elapsed_ms`、`cached`、`features`、`tex_source` |
| `POST /api/export/pdf` | `application/pdf` 附件 |
| `POST /api/export/png` | `image/png` 附件；额外接受 `scale`（1–8，默认 3）和 `transparent`（默认 false） |
| `POST /api/export/tex` | `application/x-tex` 附件；不调用编译器 |

尺寸单位为 pt。SVG 和 PNG 从第一页裁切；PDF 保留文档页数，仅裁切第一页。普通工作台片段通常生成单页。

PowerShell 示例：

```powershell
$body = @{ code = '\ce{H2O}'; font_size = 'large' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8765/api/render -ContentType application/json -Body $body
```

错误状态：

- 400：空代码、无效排版、编译错误、超时或空白输出。字段有 `ok=false`、`error`、`hint`、`error_line`；渲染还返回截断的 `raw_log`。
- 422：请求类型错误，或 PNG 缩放超出范围。使用 FastAPI 的 `detail` 格式。
- 503：找不到或无法启动 Tectonic。预览、PDF、PNG 均返回 `code=compiler_unavailable`，以及安装提示。TeX 导出不受影响。
- 500：未预期的服务端错误。

`cached=true` 表示 SVG 已缓存；一个首次 SVG 请求即使复用了已有 PDF，仍需转换 SVG，因此可能为 false。并发相同输入共用 PDF 编译，但各自进行格式转换。失败不缓存。

## 资源与画板

| 方法与路径 | 请求 / 响应 |
| --- | --- |
| `GET /api/health` | 编译器、MolVec、画板和预览数量；字段含义见[运行指南](running.md) |
| `GET /api/catalog` | 功能区、公式分类与模板、分子分类与条目、已有 SVG 预览 |
| `POST /api/chemfig-to-sketch` | 输入 `{"code":"\\chemfig{H_3C-OH}"}`，返回 `atoms`、`bonds`、`rings` 等图数据 |
| `POST /api/sketch-to-chemfig` | 输入上述图数据及可选排版参数，返回 `ok`、`code` |

画板转换支持的是项目实现的 chemfig 语法子集，不能保证任意手写宏或完整文档可逆。转换失败返回 400。

## 图片与轨迹识别

`POST /api/image-to-latex` 接收 `multipart/form-data`，文件字段为 `file`，最大 20 MiB。可选字段包括 `target`（`chemfig` / `tikz`）、`preprocess`、`thicken`、`rotate`、`show_carbon`、`show_methyl`、`snap_angles`、`circle_aromatic`。实际默认值见 `/docs`。

成功返回 `ok`、`code`、`target`、`ocr_id`、`preview_data_url`。上传轨迹 JSON 并选 `target=tikz` 时直接转换轨迹，没有 `ocr_id`。其余识别路径需要 MolVec。

`POST /api/ocr-reformat` 用 `ocr_id` 加显示选项重新生成代码，无需重复上传。缓存只保留最近 32 次识别，进程重启即丢失；找不到 ID 返回 404，应重新上传。空文件、格式或识别错误返回 400。
