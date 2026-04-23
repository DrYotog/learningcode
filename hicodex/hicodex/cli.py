from __future__ import annotations

import argparse
import json

from .config import CleanerConfig
from .scaffold import init_repo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser("hicodex")
    sub = parser.add_subparsers(dest="command", required=True)

    clean = sub.add_parser("clean", help="清洗图像数据集")
    clean.add_argument("input_dir", help="输入图像目录")
    clean.add_argument("--output", dest="output_dir", required=True, help="清洗后输出目录")
    clean.add_argument("--report", dest="report_path", default="report.json", help="报告 JSON 路径")
    clean.add_argument("--hash-threshold", type=int, default=5, help="去重哈希阈值")
    clean.add_argument(
        "--wm-score-threshold", type=float, default=0.35, help="水印得分阈值"
    )
    clean.add_argument("--nsfw-threshold", type=float, default=0.6, help="NSFW 阈值")
    clean.add_argument(
        "--extensions",
        default="jpg,jpeg,png,webp,bmp",
        help="逗号分隔扩展名列表，不带点",
    )

    init_repo_parser = sub.add_parser("init-repo", help="初始化一个本地 hicodex 项目仓库")
    init_repo_parser.add_argument("repo_path", help="要创建的仓库目录（例如 ./hicodex）")
    init_repo_parser.add_argument("--no-git", action="store_true", help="仅创建目录结构，不执行 git init")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "init-repo":
        created = init_repo(args.repo_path, init_git=not args.no_git)
        print(json.dumps({"created_repo": str(created)}, ensure_ascii=False))
        return

    if args.command == "clean":
        exts = tuple(f".{x.strip().lower()}" for x in args.extensions.split(",") if x.strip())
        cfg = CleanerConfig(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            report_path=args.report_path,
            hash_threshold=args.hash_threshold,
            watermark_score_threshold=args.wm_score_threshold,
            nsfw_threshold=args.nsfw_threshold,
            extensions=exts,
        )
        from .pipeline import clean_dataset

        result = clean_dataset(cfg)
        print(json.dumps(result["stats"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
