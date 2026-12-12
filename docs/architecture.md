# 架构与数据存储

## 从输入到图像

```mermaid
flowchart LR
    Browser[浏览器编辑器] --> API[FastAPI]
    API --> Worker[两个共享工作线程]
    Worker --> Cache[PDF 缓存与并发请求合并]
    Cache --> Tectonic[Tectonic 临时目录编译]
    Tectonic --> PDF[PDF 字节]
    PDF --> MuPDF[PyMuPDF 裁切和转换]
    MuPDF --> Output[SVG / PNG / PDF]
    API --> TeX[TeX 源码导出]
```

`catalog.py` 提供公式与分子目录，`chemfig_gen.py` 负责结构转换，`compiler.py` 负责 LaTeX 包装、Tectonic 调用和格式转换。`server.py` 提供 HTTP 路由并将编译与 OCR 放入共享的两个工作线程。静态资源随 Python 包安装。

片段自动加入 chemfig、mhchem、amsmath 和 TikZ 等宏包；适用的裸数学表达式会补数学环境。含 `\documentclass` 的输入按完整文档编译。含 chemmove 的内容增加一次重编译。

编译器使用 `--untrusted`，先以 `--only-cached` 运行，限时 25 秒；识别到缺失缓存后联网重试，限时 90 秒。临时目录中的 PDF 在目录清理前读入内存，避免 Windows 文件锁阻止清理。

## 并发与缓存

缓存键包括源码、三个长度选项、字号和自定义导言区。同一 Python 进程中：

- SVG 使用最多 256 项的 LRU 缓存。
- PDF 使用最多 128 项的 LRU 缓存。预览、PNG 和 PDF 共用该层。
- 首个请求负责编译，相同键的并发请求等待同一个 Future。不同键可并行编译，耗时工作不持有全局缓存锁。
- 成功结果写入缓存并唤醒等待者。失败会传递给所有等待者并移除正在执行的记录，后续请求可以重试。

合并只覆盖编译，不覆盖 SVG/PNG 转换。HTTP 请求取消不会中断已经启动的 Tectonic 子进程。两个工作线程限制执行数量，执行器等待队列没有额外长度上限。多个服务进程各有自己的缓存。

这些是按条目数量限制的内存缓存，未按字节计费；复杂输入仍可能占用较多内存。服务重启会清空缓存。TeX 包缓存由 Tectonic 自身管理，不属于这些进程内缓存。

## 数据在哪里

浏览器使用 localStorage 保存源码、收藏、历史和界面偏好；它们依赖当前浏览器及站点地址。服务没有项目数据库、账号系统或跨设备同步。

OCR 的分子结构保存在进程内的 32 项 LRU 中。上传和识别不调用外部模型 API。首次编译缺少 TeX 包时，Tectonic 会联网下载依赖。

## 使用边界

这是本地个人工作台。LaTeX 与自定义导言区会交给外部编译器执行；`--untrusted` 是编译器保护选项，不能替代独立容器或操作系统隔离。面向不可信网络用户的部署需另外实现认证、请求大小与速率限制、资源隔离。

结构转换与 OCR 是辅助输入工具。论文或教学材料导出前，应核对显示结构与源码中的原子、电荷、键级和立体信息；像素或文件成功生成不证明化学语义正确。
