"""Step 1 - fetch (or refresh) the snapshot from OpenAlex.

Offline-first: if data/snapshot already holds a record for a seed, it is reused.
Only `python run.py --fetch` calls this, and only when the snapshot is missing
or `--force` is given. Everything downstream reads the snapshot, so the graph
can be rebuilt with no network at all.

    python build/01_fetch.py                 # fill gaps only
    python build/01_fetch.py --force         # re-download everything
"""
import argparse
import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent.parent
SNAP = P.snapshot_dir()
API = "https://api.openalex.org/works"
FIELDS = ("id,doi,display_name,publication_year,type,cited_by_count,is_retracted,"
          "topics,primary_location,referenced_works,abstract_inverted_index")
UA = "mapeg-task1/1.0 (student project; contact: example@example.org)"


def get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if k == tries - 1:
                raise SystemExit(
                    "\n  could not reach OpenAlex (%s).\n"
                    "  The graph does not need the network: data/snapshot/ already holds\n"
                    "  a complete snapshot, so `python run.py` works offline. Re-run this\n"
                    "  step on a machine with network access to add or refresh seeds.\n" % e)
            time.sleep(2 + 3 * k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    SNAP.mkdir(parents=True, exist_ok=True)

    seeds = [s.strip() for s in (P.paper_dir() / "seeds.txt").read_text(encoding="utf-8").splitlines()
             if s.strip() and not s.strip().startswith("#")]

    for wid in seeds:
        tag = wid.split("/")[-1]
        seed_file = SNAP / ("seed_%s.json" % tag)
        refs_file = SNAP / ("refs_%s.json" % tag)
        if seed_file.exists() and refs_file.exists() and not a.force:
            print("  %s  cached (%d refs)" % (tag, len(json.loads(refs_file.read_text(encoding='utf-8'))["results"])))
            continue
        seed = get("%s/%s?select=%s" % (API, tag, FIELDS))
        seed_file.write_text(json.dumps(seed, indent=1, ensure_ascii=False), encoding="utf-8")
        ids = [r.split("/")[-1] for r in (seed.get("referenced_works") or [])]
        results = []
        for i in range(0, len(ids), 40):
            chunk = "|".join(ids[i:i + 40])
            batch = get("%s?filter=openalex_id:%s&per-page=50&select=%s" % (API, chunk, FIELDS))
            results.extend(batch["results"])
            time.sleep(0.5)
        refs_file.write_text(json.dumps({"results": results}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("  %s  fetched %d references" % (tag, len(results)))


if __name__ == "__main__":
    main()
