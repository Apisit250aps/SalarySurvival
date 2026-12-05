"""Build the Ren'Py web package and apply the game's loading bar theme."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def theme_loader(destination):
    index = destination / "index.html"
    html = index.read_text(encoding="utf-8")
    progress = '<progress id="statusProgress"'
    if html.count(progress) != 1 or html.count("</head>") != 1:
        raise SystemExit("Ren'Py web template changed. Check the loading bar before publishing.")

    css = Path(__file__).with_name("web_loading.css").read_text(encoding="utf-8")
    html = html.replace(progress, progress + ' aria-label="กำลังโหลดเกม"', 1)
    html = html.replace("</head>", f'<style id="salary-web-loading">\n{css}</style>\n</head>', 1)
    index.write_text(html, encoding="utf-8")

    archive = destination.with_name(destination.name + ".zip")
    with TemporaryDirectory(dir=destination.parent) as temporary:
        updated_archive = Path(temporary) / archive.name
        with ZipFile(updated_archive, "w") as package:
            for entry in sorted(destination.rglob("*")):
                package.write(entry, entry.relative_to(destination))
        updated_archive.replace(archive)
    return archive


def main():
    project = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=project.parent, help="Ren'Py SDK directory")
    parser.add_argument("--destination", type=Path, default=project.with_name(project.name + "-web"))
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    destination = args.destination.resolve()

    if destination == project or destination in project.parents or project in destination.parents:
        parser.error("Choose a build destination outside the project directory.")
    if destination == sdk or destination in sdk.parents:
        parser.error("Choose a build destination that does not replace the SDK.")

    subprocess.run([
        str(sdk / "renpy.sh"), str(sdk / "launcher"), "web_build", str(project),
        "--destination", str(destination),
    ], check=True)
    print(theme_loader(destination))


if __name__ == "__main__":
    main()
