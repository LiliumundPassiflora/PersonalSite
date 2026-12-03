"""One-time migration: logs.json + writing/*.md -> articles.json.

The site now treats every piece of writing as one article record. A series
(project) is just an optional field on the article; logs and writing files are
no longer separate kinds of content.

The old files are left untouched on disk as source archives.
"""

from datetime import datetime
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
WRITING = CONTENT / "writing"
OUT = CONTENT / "articles.json"


def pair(value):
    if isinstance(value, dict):
        return {
            "en": str(value.get("en", "") or ""),
            "zh": str(value.get("zh", "") or ""),
        }
    text = str(value or "")
    return {"en": text, "zh": text}


def verify(articles):
    by_slug = {item["slug"]: item for item in articles}
    problems = []

    logs_file = CONTENT / "logs.json"
    logs = json.loads(logs_file.read_text(encoding="utf-8")) if logs_file.exists() else []
    for log in logs:
        project = str(log.get("project", "")).strip()
        slug = f"log-{project}-{log.get('slug', '')}" if project else str(log.get("slug", ""))
        item = by_slug.get(slug)
        if not item:
            problems.append(f"missing log article {slug}")
            continue
        for key in ("title", "summary", "body"):
            if item[key] != pair(log.get(key)):
                problems.append(f"{slug}: {key} changed")

    for path in WRITING.glob("*.md"):
        slug = "fiction-" + hashlib.sha1(path.name.encode("utf-8")).hexdigest()[:10]
        item = by_slug.get(slug)
        if not item:
            problems.append(f"missing file article {slug}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if item["body"]["zh"] != text:
            problems.append(f"{slug}: body changed")
        if item["title"]["zh"] != path.stem:
            problems.append(f"{slug}: title changed")

    print(f"verified {len(logs)} logs and {len(list(WRITING.glob('*.md')))} files, {len(problems)} problems")
    for problem in problems:
        print(" -", problem)
    return not problems


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} already exists; remove it or migrate manually.")

    articles = []

    logs_file = CONTENT / "logs.json"
    logs = json.loads(logs_file.read_text(encoding="utf-8")) if logs_file.exists() else []
    for log in logs:
        project = str(log.get("project", "")).strip()
        slug = str(log.get("slug", "")).strip()
        if not slug:
            continue
        articles.append({
            "slug": f"log-{project}-{slug}" if project else slug,
            "series": project,
            "chapter": int(log.get("chapter", 1) or 1),
            "date": str(log.get("date", "")),
            "category": "logs",
            "title": pair(log.get("title")),
            "summary": pair(log.get("summary")),
            "body": pair(log.get("body")),
        })

    meta_file = CONTENT / "writing.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    for path in sorted(WRITING.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
        text = path.read_text(encoding="utf-8", errors="replace")
        info = meta.get(path.name) if isinstance(meta.get(path.name), dict) else {}
        summary = " ".join(text.strip().lstrip("> ").split())[:180]
        modified = datetime.fromtimestamp(path.stat().st_mtime)
        articles.append({
            "slug": "fiction-" + hashlib.sha1(path.name.encode("utf-8")).hexdigest()[:10],
            "series": str(info.get("series", "") or ""),
            "chapter": int(info.get("chapter", 1) or 1),
            "date": modified.strftime("%Y.%m"),
            "category": "fiction",
            "title": {"en": path.stem, "zh": path.stem},
            "summary": {"en": summary, "zh": summary},
            "body": {"en": "", "zh": text},
        })

    articles.sort(key=lambda item: (item["date"], item["title"]["zh"]), reverse=True)
    if not verify(articles):
        raise SystemExit("migration verification failed; articles.json not written")
    OUT.write_text(json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(articles)} articles to {OUT}")


if __name__ == "__main__":
    main()
