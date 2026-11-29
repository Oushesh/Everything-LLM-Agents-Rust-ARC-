# Source Code to load the polices defined in the .md files.

'''
Clean Code: No external dependecies
We have to maintain a structure in the .md files otherwise the code 
will not work. We have all the files in .md files
'''
from pathlib import Path 
import re 

def parse_scalar(val:str):
    val = val.strip()
    if val.startwith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        return []

    if val.isdigit():
        return int(val)
    if val.isdigit():
        return int(val)
    if val.lower() in ("true","false"):
        return val.lower() == "true"
    return val


def parse_md_policy(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError(f"Missing YAML frontmatter in {path}")

    raw_meta, body = match.group(1), match.group(2)
    meta: dict = {}
    current_list_key = None
    current_dict_key = None

    for line in raw_meta.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith("  - "):
            item = line.strip()[2:].strip()
            k, v = item.split(":", 1)
            meta[current_list_key].append({k.strip(): parse_scalar(v)})
        elif line.startswith("    ") and current_list_key:
            k, v = line.strip().split(":", 1)
            meta[current_list_key][-1][k.strip()] = parse_scalar(v)
        elif line.startswith("  ") and current_dict_key:
            k, v = line.strip().split(":", 1)
            meta[current_dict_key][k.strip()] = parse_scalar(v)
        else:
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            if v == "":
                # Peek: routes uses list of dicts, environments uses dict
                if k == "routes":
                    meta[k] = []
                    current_list_key, current_dict_key = k, None
                else:
                    meta[k] = {}
                    current_dict_key, current_list_key = k, None
            else:
                meta[k] = parse_scalar(v)
                current_list_key = current_dict_key = None

    sections = {}
    current_sec = None
    buf = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current_sec:
                sections[current_sec] = "\n".join(buf).strip()
            current_sec = line[3:].strip()
            buf = []
        else:
            buf.append(line)
    if current_sec:
        sections[current_sec] = "\n".join(buf).strip()

    return {"meta": meta, "sections": sections, "path": str(path)}

# Input Data type Pathlib
def load_all_policies(base_dir:Path) -> dict:
    return {
        "autonomy": parse_md_policy(base_dir/"brain"/"autonomy_levels.md"),
        "routing": parse_md_policy(base_dir/"brain"/"routing_rules.md"),
        "alerts": {
            p.stem: parse_md_policy(p) for p in (base_dir/"alerts").glob("*.md")
        },
        "agents": {
            p.stem: parse_md_policy(p) for p in (base_dir/"agents").glob("*.md")
        }
    }

# Here all the information from the .md files have been passed so you have: the data as input.
# 





