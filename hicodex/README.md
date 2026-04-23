# hicodex

一个基于 Python 的图像数据清洗项目，支持：

- 图像去重（感知哈希）
- 滤除包含水印/文字标记的图像（OCR + 规则）
- NSFW 图像识别过滤（NudeNet，可选）
- 输出可追踪的清洗报告（JSON）

## 安装

```bash
cd hicodex
pip install -e .
```

可选依赖：

```bash
pip install -e .[full]
# 或仅安装去重增强: pip install -e .[dedup]
```

> 说明：
> - `watermark` 功能需要本机安装 Tesseract OCR 引擎（`pytesseract` 只是 Python 封装）。
> - `nsfw` 功能默认尝试使用 `nudenet`；若未安装会自动跳过该过滤步骤。

## 先创建项目仓库（可选）

如果你希望先创建一个名为 `hicodex` 的本地仓库目录，可执行：

```bash
hicodex init-repo ./hicodex
```

该命令会自动创建目录、基础 `README.md`、`.gitignore`，并默认执行 `git init`。

## 快速开始

```bash
hicodex clean ./images --output ./cleaned --report ./report.json
```

### 常见参数

- `--hash-threshold`：去重阈值（越小越严格，默认 5）
- `--wm-score-threshold`：水印判定阈值（默认 0.35）
- `--nsfw-threshold`：NSFW 阈值（默认 0.6）
- `--extensions`：支持后缀，默认 `jpg,jpeg,png,webp,bmp`

## 输出结果

- 通过过滤的图片会被复制到 `--output` 目录。
- `report.json` 包含每张图片是否被过滤及原因，例如：

```json
{
  "kept": ["a.jpg", "b.png"],
  "removed": [
    {"path": "dup.jpg", "reason": "duplicate"},
    {"path": "watermark.png", "reason": "watermark"},
    {"path": "bad.webp", "reason": "nsfw"}
  ]
}
```

## 项目结构

- `hicodex/dedup.py`：感知哈希去重
- `hicodex/watermark.py`：水印检测（OCR + 角落文本启发式）
- `hicodex/nsfw.py`：NSFW 检测（优先 NudeNet，失败时降级）
- `hicodex/pipeline.py`：数据清洗主流程
- `hicodex/cli.py`：命令行入口
