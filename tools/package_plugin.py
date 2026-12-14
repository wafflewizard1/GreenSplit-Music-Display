"""Build the installable Music Display Plugin ZIP for Windows and Linux."""
from pathlib import Path
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_FILES = ("plugin.toml", "main.py", "audio_spectrum.py", "media_renderer.py",
                "media_session.py", "transitions.py", "README.md", "CHANGELOG.md", "LICENSE")


def build():
    version = tomllib.loads((ROOT / "plugin.toml").read_text(encoding="utf-8"))["version"]
    files = [ROOT / name for name in PLUGIN_FILES]
    for directory in ("vendor", "vendor-linux-cp312"):
        vendor = ROOT / directory
        assert vendor.is_dir(), f"Missing bundled dependencies: {directory}"
        files.extend(sorted(path for path in vendor.rglob("*")
            if path.is_file() and not any(part in {"__pycache__", "tests", "testing", "_pyinstaller", "__pyinstaller"}
                                         for part in path.relative_to(vendor).parts)
            and path.suffix not in (".pyc", ".pyo")
            and not path.name.split(".", 1)[0].endswith("_tests")
            and path.name != "testutils.py"))
    output = ROOT / "dist" / f"greensplit-music-display-{version}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as package:
        for path in files:
            package.write(path, path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(output) as package:
        assert package.testzip() is None
    print(f"{output} ({output.stat().st_size:,} bytes; {len(files)} files)")
    return output


if __name__ == "__main__":
    build()
