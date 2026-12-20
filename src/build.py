#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 思政课题库 single-page app.

Usage (from the repository root):
    python src/build.py

Reads:
    src/template.html
    src/mayuan_questions.json
    src/history_questions.json

Writes:
    tiku/index.html      -> https://<user>.github.io/gcxl-quiz/tiku/
    mayuan/index.html    -> same app, kept for old QR-code links

No third-party packages are required (Python 3 standard library only).
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as fh:
        return json.load(fh)


def main():
    mayuan = load("mayuan_questions.json")
    history = load("history_questions.json")
    data = {"modules": [
        {"id": "mayuan", "name": "马克思主义基本原理",
         "chapters": mayuan["chapters"], "questions": mayuan["questions"]},
        {"id": "history", "name": "中国近现代史纲要",
         "chapters": history["chapters"], "questions": history["questions"]},
    ]}
    with open(os.path.join(SRC, "template.html"), encoding="utf-8") as fh:
        template = fh.read()
    html = template.replace(
        "__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    )
    for rel in ("tiku/index.html", "mayuan/index.html"):
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html)
        print("wrote", rel, os.path.getsize(path))
    print("questions:", len(mayuan["questions"]), "+", len(history["questions"]))


if __name__ == "__main__":
    main()
