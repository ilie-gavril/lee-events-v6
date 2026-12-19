"""Generate and validate the static site. Only dist/ is intended for upload."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"


def run(tool, *args):
    subprocess.run([sys.executable, ROOT / "tools" / tool, *args], cwd=ROOT, check=True)


def build():
    run("build-event-pages.py")
    run("build-event-pages.py", "--check")
    run("sync-faq-schema.py", "--check")
    pages = {p.stem for p in (ROOT / "event-content").glob("dj-*.json")
             if json.loads(p.read_text(encoding="utf-8")).get("published", True)}
    site = "https://lee-events.ro/"
    urls = [x.text for x in ET.parse(ROOT / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if sorted(urls) != sorted([site] + [site + slug + "/" for slug in pages]):
        raise SystemExit("Check sitemap against published pages")
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        stage = Path(temp) / "site"
        stage.mkdir()
        for name in ("index.html", "404.html", "styles.css", "event-page.css", "script.js",
                     "_headers", "robots.txt", "llms.txt", "sitemap.xml"):
            shutil.copyfile(ROOT / name, stage / name)
        # Keep archived client comments in the editable source only.
        content = (ROOT / "content.js").read_text(encoding="utf-8")
        live, _, archive = content.partition("// Intrări arhivate")
        if any(line.strip() and not line.lstrip().startswith("//") for line in archive.splitlines()[1:]):
            raise SystemExit("Unexpected live code after the reviews archive")
        (stage / "content.js").write_text(live.rstrip() + "\n", encoding="utf-8")
        for key in ROOT.glob("????????????????????????????????.txt"):
            if key.read_text().strip() != key.stem:
                raise SystemExit(f"Invalid IndexNow file: {key.name}")
            shutil.copyfile(key, stage / key.name)
        for slug in pages:
            (stage / slug).mkdir()
            for source in [ROOT / slug / "index.html", *(ROOT / slug).glob("*.css")]:
                shutil.copyfile(source, stage / slug / source.name)
        excluded = [".*", "*.ttf", "dj-lee-portret.png", "dj-lee-portret.jpg"]
        if "dj-corporate-iasi" not in pages:
            excluded.append("palas-chopin-corporate.*")
        shutil.copytree(ROOT / "assets", stage / "assets", ignore=shutil.ignore_patterns(*excluded))
        # The nested wordmark is identical to the logo served from assets/.
        duplicate = stage / "assets/evenimente/lee-events-wordmark.png"
        if duplicate.exists() and duplicate.read_bytes() == (stage / "assets/lee-events-wordmark.png").read_bytes():
            duplicate.unlink()
        for path in stage.rglob("*"):
            if path.stat().st_size > 25 * 1024**2:
                raise SystemExit(f"Asset exceeds 25 MiB: {path.name}")
            if path.suffix in {".html", ".js", ".css", ".txt", ".xml"}:
                if "dj-corporate-iasi" not in pages and "/dj-corporate-iasi" in path.read_text(encoding="utf-8"):
                    raise SystemExit(f"Unpublished link in {path.name}")
        if OUT.exists():
            if OUT.is_symlink() or not (OUT / "index.html").is_file():
                raise SystemExit("Unexpected dist directory")
            OUT.rename(Path(temp) / "previous")
        try:
            stage.rename(OUT)
        except OSError:
            if (Path(temp) / "previous").exists():
                (Path(temp) / "previous").rename(OUT)
            raise
    print("Production build ready in dist/")


if __name__ == "__main__":
    build()
