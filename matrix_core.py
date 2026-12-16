import argparse
import json
import re
from pathlib import Path

FIELDS = {"name", "description", "instructions"}

def load(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate field: " + key)
            result[key] = value
        return result
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle, object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("expected exactly name, description and instructions")
    name, desc, body = (data[k] for k in ("name", "description", "instructions"))
    if not all(isinstance(x, str) for x in (name, desc, body)):
        raise ValueError("all fields must be text")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError("name must be a lowercase slug, at most 64 characters")
    if not desc.strip() or len(desc) > 500 or not desc.isprintable():
        raise ValueError("description must be one printable line of 1–500 characters")
    if not body.strip() or len(body) > 10000 or "\x00" in body:
        raise ValueError("instructions must contain 1–10000 characters without NUL")
    return name, desc.strip(), body.strip()

def main():
    parser = argparse.ArgumentParser(description="Validate a local manifest or generate a Codex skill")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "init"):
        cmd = commands.add_parser(command)
        cmd.add_argument("manifest", type=Path)
        if command == "init":
            cmd.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        name, description, body = load(args.manifest)
        if args.command == "validate":
            print("Valid:", name)
            return
        target = args.output_dir / name
        target.mkdir()
        skill = target / "SKILL.md"
        with skill.open("x", encoding="utf-8") as handle:
            handle.write(f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n{body}\n")
        print(skill)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"matrix-core: {exc}\n")

if __name__ == "__main__":
    main()
