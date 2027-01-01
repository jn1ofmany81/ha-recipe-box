"""Turn a Google Keep Takeout note into a recipe."""
import re

QTY = re.compile(r"^([\d./]+(?:\s*&\s*[\d./]+)?)\s*x\s+(.*)$", re.I)


def parse_note(note: dict) -> dict:
    variants, steps, notes, mode, cur = [], [], [], None, None
    for raw in note.get("textContent", "").splitlines():
        line = raw.strip()
        low = line.lower()
        if not line:
            continue
        if low.startswith("yield:"):
            if cur is None or cur["yield"] or cur["ingredients"]:
                cur = {"yield": "", "time": "", "ingredients": []}
                variants.append(cur)
            cur["yield"] = line[6:].strip()
        elif low.startswith("total time:") and cur:
            cur["time"] = line[11:].strip()
        elif low.rstrip(":") == "ingredients":
            mode = "ing"
        elif low.rstrip(":") == "directions":
            mode = "steps"
        elif mode == "ing":
            if cur is None:
                cur = {"yield": "", "time": "", "ingredients": []}
                variants.append(cur)
            if m := QTY.match(line):
                qty, rest = m.groups()
                line = f"{qty}{' ×' if rest[0].isdigit() else ''} {rest}"
            cur["ingredients"].append(line)
        elif mode == "steps":
            steps.append(line)
        else:
            notes.append(line)
    return {
        "title": note.get("title", "").strip() or "Untitled",
        "tags": [l["name"] for l in note.get("labels", [])],
        "variants": variants,
        "steps": steps,
        "notes": notes,
    }
