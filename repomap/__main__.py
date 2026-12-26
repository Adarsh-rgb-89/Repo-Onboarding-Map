import argparse
import json
import sys
import webbrowser
from pathlib import Path

from .analyzer import analyze


def render(data):
    template = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    # Escaping "<" stops file contents from closing the script tag.
    return template.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))


def main():
    parser = argparse.ArgumentParser(prog="repomap", description="Map a Python repository.")
    parser.add_argument("path", nargs="?", default=".", help="repository folder")
    parser.add_argument("-o", "--output", default="repomap.html", help="output HTML file")
    parser.add_argument("--no-open", action="store_true", help="do not open the browser")
    args = parser.parse_args()

    if not Path(args.path).is_dir():
        sys.exit(f"Not a folder: {args.path}")
    data = analyze(args.path)
    if not data["modules"]:
        sys.exit("No readable Python files found.")
    out = Path(args.output).resolve()
    out.write_text(render(data), encoding="utf-8")
    print(f"Mapped {len(data['modules'])} modules to {out}")
    if not args.no_open:
        webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()