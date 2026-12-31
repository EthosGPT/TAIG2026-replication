"""Check the browser app locally. Only the main-branch workflow can publish it."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import URLError
from urllib.request import urlopen

import yaml

SOURCE = "EthosGPT/TAIG2026-replication"
TARGET = "zlysunshine/EthosGPT"
PUBLIC_ORIGIN = "https://zlysunshine-ethosgpt.static.hf.space"
FILES = {"README.md", "LICENSE", "index.html", "style.css", "engine.js", "scene.js", "app.js"}
PREFIX = f"Deploy {SOURCE} at "
ROOT = Path(__file__).resolve().parents[1]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(directory):
    """Freeze only the reviewed public files in memory before any network operation."""
    check(not directory.is_symlink() and directory.is_dir(), "Expected an ordinary space directory.")
    check({p.name for p in directory.iterdir()} == FILES, "Unexpected or missing files in space/.")
    data = {}
    for name in sorted(FILES):
        path = directory / name
        check(not path.is_symlink() and path.is_file(), f"Refusing link or special file: {name}")
        raw = path.read_bytes()
        check(0 < len(raw) < 2_000_000 and b"\x00" not in raw, f"Invalid size or binary content: {name}")
        text = raw.decode("utf-8")
        check(not text.startswith("version https://git-lfs.github.com/"), f"LFS pointer: {name}")
        check(not re.search(r"hf_[a-zA-Z0-9]{20,}|-----BEGIN .*PRIVATE KEY-----", text), "Review credentials.")
        data[name] = raw
    card = data["README.md"].decode().replace("\r\n", "\n")
    check(card.startswith("---\n") and "\n---\n" in card, "Missing YAML card.")
    meta = yaml.safe_load(card.split("\n---\n", 1)[0][4:])
    check(meta.get("sdk") == "static" and meta.get("app_file") == "index.html", "Expected static index.html.")
    description = meta.get("short_description", "")
    check(isinstance(description, str) and len(description) <= 60,
          "Space short_description must be a string of at most 60 characters.")
    check(not {"app_build_command", "models", "datasets", "preload_from_hub"}.intersection(meta),
          "Unexpected build, model or dataset configuration.")
    html = data["index.html"].decode()
    for asset in FILES - {"README.md", "LICENSE", "index.html"}:
        check(asset in html, f"Missing asset reference: {asset}")
    return data


def summary(message):
    print(message)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            print(message + "\n", file=out)


def remote_files(api, revision):
    return {f.path: f for f in api.list_repo_tree(TARGET, repo_type="space", revision=revision)
            if f.path != ".gitattributes"}


def matches(remote, data):
    if set(remote) != FILES:
        return False
    for name, raw in data.items():
        entry = remote[name]
        if getattr(entry, "lfs", None):
            if hashlib.sha256(raw).hexdigest() != entry.lfs.sha256:
                return False
        else:
            oid = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
            if getattr(entry, "blob_id", None) != oid:
                return False
    return True


def allow_update(api, revision, remote):
    """Accept only a blank Space, the default Static starter or our last managed commit."""
    commits = api.list_repo_commits(TARGET, repo_type="space", revision=revision)
    latest = commits[0]
    if set(remote) == FILES and re.fullmatch(re.escape(PREFIX) + r"[0-9a-f]{40}", latest.title):
        return
    check(set(remote) <= {"README.md", "index.html", "style.css"} and
          all(c.title.lower().strip() == "initial commit" for c in commits),
          "The destination has edits outside this workflow. Review the Space before updating.")
    if "index.html" in remote:
        starter = api.hf_hub_download(TARGET, "index.html", repo_type="space", revision=revision)
        check(b"Welcome to your static Space!" in Path(starter).read_bytes(), "Unrecognized starter app.")


def public_smoke(data, revision):
    """Read the verified Static Space URL anonymously, independently of Hub metadata."""
    assets = ("engine.js", "app.js", "scene.js", "style.css")
    for name in ("index.html", *assets):
        url = f"{PUBLIC_ORIGIN}/{name}?revision={revision}"
        with urlopen(url, timeout=10) as response:
            if not response.geturl().startswith(PUBLIC_ORIGIN + "/"):
                return False
            body = response.read(2_000_000)
        # Static Spaces may inject a platform header into the HTML.
        if name == "index.html":
            if any(asset.encode() not in body for asset in assets):
                return False
        elif body != data[name]:
            return False
    return True


def publish(api, operation, data, source):
    check(api.whoami()["name"] == TARGET.split("/")[0], "HF_TOKEN belongs to another account.")
    info = api.space_info(TARGET)
    check(info.id == TARGET and info.sdk == "static" and info.sha, "Expected the exact Static HTML Space.")
    revision = info.sha
    remote = remote_files(api, revision)
    if not matches(remote, data):
        allow_update(api, revision, remote)
        result = api.create_commit(
            repo_id=TARGET, repo_type="space", revision="main", parent_commit=revision,
            operations=[operation(path_in_repo=n, path_or_fileobj=b) for n, b in data.items()],
            commit_message=PREFIX + source,
        )
        revision = result.oid
    summary(f"GitHub [source](https://github.com/{SOURCE}/commit/{source}) `{source}`  \n"
            f"Hub [revision](https://huggingface.co/spaces/{TARGET}/commit/{revision}) `{revision}`")
    check(matches(remote_files(api, revision), data), "Hub file names or hashes differ.")
    for _ in range(24):
        state = api.space_info(TARGET)
        if state.sha == revision and state.runtime and state.runtime.stage == "RUNNING":
            if state.private:
                summary("Verified seven files. The Space is running privately. Anonymous access is pending.")
                return
            try:
                if public_smoke(data, revision):
                    summary(f"[Open the running Space]({PUBLIC_ORIGIN}/index.html). "
                            "Hub file checks and anonymous app asset checks passed.")
                    if os.getenv("GITHUB_OUTPUT"):
                        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
                            print("public_verified=true", file=out)
                    return
            except (URLError, TimeoutError):
                pass
        time.sleep(5)
    raise ValueError("Hub files passed. Runtime or anonymous asset checks are pending. Inspect the Space and rerun.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deploy", action="store_true")
    args = parser.parse_args()
    payload = snapshot(ROOT / "space")
    print(f"Checked {len(payload)} static application files.")
    if args.deploy:
        from huggingface_hub import HfApi, CommitOperationAdd
        source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        check(os.getenv("GITHUB_REPOSITORY") == SOURCE and os.getenv("GITHUB_REF") == "refs/heads/main"
              and os.getenv("GITHUB_EVENT_NAME") in ("push", "workflow_dispatch")
              and os.getenv("GITHUB_SHA") == source and os.getenv("HF_TOKEN"),
              "Use the main branch workflow with the Space secret.")
        publish(HfApi(token=os.environ["HF_TOKEN"]), CommitOperationAdd, payload, source)
