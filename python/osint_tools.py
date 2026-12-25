"""Numbers for the post on Maltego alternatives: what the open-source tools contain, how many lookups ask for a key, and how recent they are.

    python python/osint_tools.py

Needs the GitHub command line, signed in. The source archives are read in memory: nothing is installed, written to disk or run.
Whether a service still exists is asked of three public name servers with `dig`; a service counts as gone when none of them knows an address.
"""
import ast
import datetime as dt
import io
import json
import re
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "osint-tools.json"
REPOS = {
    "flowsint": "flowsint/flowsint", "ogi": "khashashin/ogi", "ogi_hub": "opengraphintel/ogi-transforms", "spiderfoot": "smicallef/spiderfoot",
    "harvester": "laramies/theHarvester", "recon": "lanmaster53/recon-ng", "recon_modules": "lanmaster53/recon-ng-marketplace",
    "gephi": "gephi/gephi", "maigret": "soxoj/maigret", "sherlock": "sherlock-project/sherlock",
}
REGISTRY = r"opencorporates|gleif|sirene|company-information\.service|companieshouse|recherche-entreprises|data\.brreg|sec\.gov"


def gh(path, raw=False):
    got = subprocess.run(["gh", "api", path], capture_output=True, timeout=50)
    if got.returncode:
        return None
    return got.stdout if raw else json.loads(got.stdout)


def source(name):
    archive = tarfile.open(fileobj=io.BytesIO(gh(f"repos/{REPOS[name]}/tarball", raw=True)))
    return {m.name.split("/", 1)[1]: archive.extractfile(m).read().decode("utf8", "replace") for m in archive.getmembers() if m.isfile() and m.size < 400_000}


def state(name):
    repo, release, last = (gh(f"repos/{REPOS[name]}{x}") for x in ("", "/releases/latest", "/commits?per_page=1"))
    return {"stars": repo["stargazers_count"], "licence": (repo["license"] or {}).get("spdx_id"), "open": repo["open_issues_count"],
            "release": release and [release["tag_name"], release["published_at"][:10]], "commit": last[0]["commit"]["committer"]["date"][:10]}


def known(host):
    for server in ("1.1.1.1", "8.8.8.8", "9.9.9.9"):
        for kind in ("A", "AAAA"):
            got = subprocess.run(["dig", "+time=3", "+tries=2", f"@{server}", host, kind], capture_output=True, text=True).stdout
            if re.search(rf"^\S+\s+\d+\s+IN\s+{kind}\s", got, re.M):
                return True
    return False


def spiderfoot(files):
    """Each module describes itself in `meta`; the flag "apikey" marks the ones that take a key."""
    asks, keys, registries = {}, 0, []
    total = 0
    for name, text in files.items():
        if not re.fullmatch(r"modules/sfp_\w+\.py", name):
            continue
        total += 1
        node = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "meta")
        meta = ast.literal_eval(node.value)
        keys += "apikey" in meta.get("flags", [])
        code = "\n".join(x for i, x in enumerate(text.split("\n"), 1) if not node.lineno <= i <= node.end_lineno and not x.strip().startswith("#"))
        hosts = {h.lower() for h in re.findall(r"https?://([\w.-]+\.[a-zA-Z]{2,})", code)}
        if meta.get("dataSource") and hosts and not any(h.endswith(".onion") for h in hosts):
            asks[meta["name"]] = hosts - {"chrome.google.com"}  # only a link to the shop in the one module that names it
        if re.search(REGISTRY, code, re.I):
            registries.append(meta["name"])
    with ThreadPoolExecutor(24) as pool:
        every = sorted(set().union(*asks.values()))
        alive = dict(zip(every, pool.map(known, every)))
    return {"modules": total, "keys": keys, "registries": registries, "asked": len(asks), "gone": sorted(n for n, h in asks.items() if h and not any(alive[x] for x in h))}


def flowsint(files):
    """Without the two enrichers that invent test data and the connector to n8n."""
    mine = {n.split("flowsint_enrichers/")[1]: t for n, t in files.items() if re.fullmatch(r"flowsint-enrichers/src/flowsint_enrichers/\w+/to_\w+\.py", n) and "dummy" not in n}
    key = [n for n, t in mine.items() if re.search(r'"type":\s*"vaultSecret"[^}]*"required":\s*True|"required":\s*True[^}]*"type":\s*"vaultSecret"', t)]
    return {"modules": len(mine), "keys": len(key), "registries": [n for n, t in mine.items() if re.search(REGISTRY, t, re.I)]}


def ogi(files, hub):
    built = [n for n in files if re.fullmatch(r"backend/ogi/transforms/\w+/\w+\.py", n) and not n.endswith("__init__.py")]
    plugins = {n.split("/")[-2]: t for n, t in hub.items() if re.search(r"plugin\.ya?ml$", n)}
    key = [n for n, t in plugins.items() if re.search(r"api_keys_required:\n\s+- ", t)]
    return {"built_in": len(built), "modules": len(plugins), "keys": len(key), "with_key": sorted(key), "registries": [n for n, t in plugins.items() if re.search(REGISTRY, t, re.I)]}


def harvester(files):
    """The sources of its catalogue, and the services in its key file."""
    specs = re.findall(r"(?m)^    _spec\(\s*'([^']+)'", files["theHarvester/lib/source_catalog.py"])
    keys = next(t for n, t in files.items() if n.endswith("api-keys.yaml"))
    return {"modules": len(set(specs)), "keys": len(re.findall(r"(?m)^  \w+:\s*$", keys)), "registries": [n for n, t in files.items() if "/discovery/" in n and "tests/" not in n and re.search(REGISTRY, t, re.I)]}


def recon(files):
    parts = re.split(r"(?m)^- ", files["modules.yml"])[1:]
    return {"modules": len(parts), "keys": sum(bool(re.search(r"required_keys:\n\s+- ", p)) for p in parts), "newest": max(re.findall(r"last_updated: '([\d-]+)'", files["modules.yml"])),
            "registries": [p.split("path: ")[1].split("\n")[0] for p in parts if re.search(REGISTRY, p, re.I)]}


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as pool:
        states = {k: pool.submit(state, k) for k in REPOS if k not in ("ogi_hub", "recon_modules")}
        files = {k: pool.submit(source, k) for k in ("flowsint", "ogi", "ogi_hub", "spiderfoot", "harvester", "recon_modules")}
        states, files = ({k: f.result() for k, f in x.items()} for x in (states, files))
    data = {"asOf": dt.date.today().isoformat(), **states}
    data["spiderfoot"] |= spiderfoot(files["spiderfoot"])
    data["flowsint"] |= flowsint(files["flowsint"])
    data["ogi"] |= ogi(files["ogi"], files["ogi_hub"])
    data["harvester"] |= harvester(files["harvester"])
    data["recon"] |= recon(files["recon_modules"])
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps(data, indent=0))
