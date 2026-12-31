"""Собирает kerill-standalone.html: игра, three.js и все модели в одном файле."""
import base64, pathlib, sys

root = pathlib.Path(__file__).resolve().parent
page = (root / "index.html").read_text(encoding="utf-8")
three = (root / "three.min.js").read_text(encoding="utf-8")

# Models whose licence does not allow redistribution stay out of the public repository.
PRIVATE = ("ka52", "t90", "ural", "fpv", "mil_ka52", "mil_ural", "mil_fpv")
# --artifact DIR FILE: everything inside the page fragment, three.js still from the CDN.
artifact = sys.argv[sys.argv.index("--artifact") + 1] if "--artifact" in sys.argv else None
full = "--full" in sys.argv or artifact is not None

assets = {}
for path in sorted(root.glob("*.bin")) + sorted(root.glob("*.jpg")):
    if not full and path.name.startswith(PRIVATE):
        continue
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
    "window.fetch=(url,options)=>{const data=ASSETS[url];if(!data)return netFetch(url,options);\n"
    "  const text=atob(data.slice(data.indexOf(',')+1)),bytes=new Uint8Array(text.length);for(let i=0;i<text.length;i++)bytes[i]=text.charCodeAt(i);\n"
    "  return Promise.resolve(new Response(bytes));};\n"
    "THREE.DefaultLoadingManager.setURLModifier(url=>ASSETS[url]||url);\n"
    "</script>"
)
if artifact:
    page = pathlib.Path(artifact).read_text(encoding="utf-8")
    out = pathlib.Path(sys.argv[sys.argv.index("--artifact") + 2])
    loader = tag + "\n" + loader.replace("<script>\n" + three + "\n</script>\n", "")
else:
    out = root / ("kerill-full.html" if full else "kerill-standalone.html")
out.write_text(page.replace(tag, loader), encoding="utf-8")
print(f"{out.name}: {len(assets)} assets, {out.stat().st_size / 1e6:.1f} MB")
