import json
import re
import sys
import zipfile
from pathlib import Path

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def validate_manifest(path: Path, seen_uuids: set[str]) -> list[str]:
    errors = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"{path}: invalid JSON ({e})"]

    if data.get("format_version") not in (1, 2):
        errors.append(f"{path}: format_version should be 1 or 2")

    header = data.get("header", {})
    if not isinstance(header, dict):
        return [f"{path}: missing 'header' object"]

    header_uuid = header.get("uuid", "")
    if not UUID_RE.match(str(header_uuid)):
        errors.append(f"{path}: invalid header UUID '{header_uuid}'")
    elif header_uuid.lower() in seen_uuids:
        errors.append(f"{path}: duplicate UUID '{header_uuid}'")
    else:
        seen_uuids.add(header_uuid.lower())

    min_ver = header.get("min_engine_version")
    if not (isinstance(min_ver, list) and len(min_ver) == 3):
        errors.append(f"{path}: min_engine_version should be a 3-number list (e.g. [1, 20, 0])")

    modules = data.get("modules", [])
    if not isinstance(modules, list) or not modules:
        errors.append(f"{path}: missing or empty 'modules' list")
    else:
        for i, mod in enumerate(modules):
            mod_uuid = mod.get("uuid", "")
            if not UUID_RE.match(str(mod_uuid)):
                errors.append(f"{path}: invalid modules[{i}] UUID '{mod_uuid}'")
            elif mod_uuid.lower() in seen_uuids:
                errors.append(f"{path}: duplicate modules[{i}] UUID '{mod_uuid}'")
            else:
                seen_uuids.add(mod_uuid.lower())

    return errors


def package_mcaddon(root: Path, output_name: str = "release.mcaddon") -> Path:
    out = root / output_name
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in root.rglob("*"):
            if file.is_file() and file != out and ".git" not in file.parts:
                zf.write(file, file.relative_to(root))
    return out


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    manifests = list(target.rglob("manifest.json"))

    if not manifests:
        print(f"No manifest.json files found in {target}")
        return 1

    seen_uuids: set[str] = set()
    all_errors: list[str] = []

    for m in manifests:
        all_errors.extend(validate_manifest(m, seen_uuids))

    if all_errors:
        print("Validation failed:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print(f"OK: validated {len(manifests)} manifest.json file(s), no UUID or schema errors.")
    if "--pack" in sys.argv:
        out = package_mcaddon(target)
        print(f"Packaged: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
