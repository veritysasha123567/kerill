"""Собирает kerill-standalone.html: игра, three.js и все модели в одном файле."""
import base64, pathlib, sys

root = pathlib.Path(__file__).resolve().parent
page = (root / "index.html").read_text(encoding="utf-8")
three = (root / "three.min.js").read_text(encoding="utf-8")

assets = {}
for path in sorted(root.glob("*.bin")) + sorted(root.glob("*.jpg")):
    mime = "image/jpeg" if path.suffix == ".jpg" else "application/octet-stream"
    assets[path.name] = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()

tag = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
if tag not in page:
    sys.exit("three.js script tag not found in index.html")

table = ",".join(f'"{name}":"{url}"' for name, url in assets.items())
loader = (
    "<script>\n" + three + "\n</script>\n<script>\n"
    "const ASSETS={" + table + "};\n"
    "const netFetch=window.fetch.bind(window);\n"
    "window.fetch=(url,options)=>netFetch(ASSETS[url]||url,options);\n"
    "THREE.DefaultLoadingManager.setURLModifier(url=>ASSETS[url]||url);\n"
    "</script>"
)
out = root / "kerill-standalone.html"
out.write_text(page.replace(tag, loader), encoding="utf-8")
print(f"{out.name}: {len(assets)} assets, {out.stat().st_size / 1e6:.1f} MB")
