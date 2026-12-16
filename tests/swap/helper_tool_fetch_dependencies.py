#!/usr/bin/env python3
"""Fetch the applications needed by the swap tests (Exchange as main app, Ethereum as library).

The `use_case` of each dependency listed in `[pytest.swap.dependencies]` of `ledger_app.toml`
selects where its binaries come from:
- `default`: the latest release of the repository, with one `app-<tag>-<device>.elf` per device.
- any other use case: the rolling GitHub pre-release tagged `test-binaries`. It holds one zip per
  use case (`<use_case>.zip`) with the `build/<device>/bin/app.elf` files of all devices.
The binaries are put where ragger expects them: `.test_dependencies/main/<repo>/` for Exchange,
`.test_dependencies/libraries/<repo>/` otherwise.

Nothing is built. It reads `ledger_app.toml` with `ledgered`, installed by `tests/swap/requirements.txt`.
For private repositories, set GH_TOKEN (or GITHUB_TOKEN), or log in with `gh auth login`.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path

from ledgered.manifest import Manifest


RELEASE_TAG = "test-binaries"
DEFAULT_USE_CASE = "default"
MAIN_APP_REPO = re.compile(r"^app-exchange(-dev)?$")

APP_DIR = Path(__file__).parent.parent.parent.resolve()
BASE_DIR = Path(__file__).parent.resolve() / ".test_dependencies"
COMMIT_FILE = ".test-binaries-commit"
TIMEOUT_SECONDS = 60


def get_token() -> str | None:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    try:
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=5, check=False)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


class _DropAuthOnRedirect(urllib.request.HTTPRedirectHandler):
    """Do not send the GitHub token to another host (release assets are served from a CDN)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlparse(newurl).netloc != urllib.parse.urlparse(req.full_url).netloc:
            new.headers.pop("Authorization", None)
        return new


_OPENER = urllib.request.build_opener(_DropAuthOnRedirect)


def github(api_path: str, token: str | None, accept: str = "application/vnd.github+json") -> bytes:
    headers = {"Accept": accept}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{api_path}", headers=headers)
    with _OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read()


def read_dependencies() -> list[tuple[str, str]]:
    """Return the (repository slug, use case) of the swap dependencies of ledger_app.toml."""
    manifest = Manifest.from_path(APP_DIR / "ledger_app.toml")
    swap = next(tests for tests in manifest.pytests if getattr(tests, "key", None) == "swap")
    return [
        ("/".join(dep.url.removesuffix(".git").split("/")[-2:]), dep.use_case)
        for group in (swap.dependencies or {}).values()
        for dep in group.dependencies
    ]


def write_files(files: dict[str, bytes], dest: Path) -> None:
    """Write the files in a temporary directory, then replace `dest`, so no stale file remains."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=f".{dest.name}-") as tmp:
        staging = Path(tmp) / "content"
        for name, data in files.items():
            path = staging / name
            if not path.resolve().is_relative_to(staging.resolve()):
                raise ValueError(f"Unsafe path: {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if dest.exists():
            shutil.rmtree(dest)
        staging.rename(dest)


def extract(content: bytes, dest: Path) -> None:
    with zipfile.ZipFile(BytesIO(content)) as archive:
        write_files({name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}, dest)


def fetch_latest_release(repo_slug: str, dest: Path, token: str | None) -> None:
    """Download the `app-<tag>-<device>.elf` files of the latest release to `build/<device>/bin/app.elf`."""
    release = json.loads(github(f"repos/{repo_slug}/releases/latest", token))
    tag = release["tag_name"]
    prefix = f"app-{tag}-"
    elfs = {
        a["name"].removeprefix(prefix).removesuffix(".elf"): a["id"]
        for a in release["assets"]
        if a["name"].startswith(prefix) and a["name"].endswith(".elf")
    }
    if not elfs:
        raise ValueError(
            f"the latest release ({tag}) of {repo_slug} has no {prefix}<device>.elf file. If the repository "
            f"publishes a '{RELEASE_TAG}' pre-release, set a use case that it provides in ledger_app.toml."
        )
    fetched = f"release@{tag}"
    commit_file = dest / COMMIT_FILE
    if commit_file.exists() and commit_file.read_text() == fetched:
        print(f"{repo_slug}: release {tag} is up to date")
        return

    print(f"{repo_slug}: downloading release {tag} ({', '.join(sorted(elfs))}) into {dest.relative_to(APP_DIR)}")
    files = {
        f"build/{device}/bin/app.elf": github(f"repos/{repo_slug}/releases/assets/{asset_id}", token, "application/octet-stream")
        for device, asset_id in elfs.items()
    }
    write_files(files, dest)
    commit_file.write_text(fetched)


def missing_pre_release_message(repo_slug: str) -> str:
    return (
        f"{repo_slug} has no '{RELEASE_TAG}' pre-release. Only Exchange publishes one. If this dependency is not "
        f"Exchange, set use_case = \"{DEFAULT_USE_CASE}\" for it in ledger_app.toml to use its latest release. "
        "If it is Exchange, the pre-release appears after the next push to its public master branch. "
        "If the repository is private, set GH_TOKEN or run 'gh auth login'."
    )


def fetch(repo_slug: str, use_case: str, token: str | None) -> None:
    repo_name = repo_slug.rsplit("/", maxsplit=1)[-1]
    dest = BASE_DIR / ("main" if MAIN_APP_REPO.match(repo_name) else "libraries") / repo_name
    if use_case == DEFAULT_USE_CASE:
        fetch_latest_release(repo_slug, dest, token)
        return
    asset_name = f"{use_case}.zip"

    # The release tag points to the commit the binaries were built from.
    try:
        commit = json.loads(github(f"repos/{repo_slug}/git/ref/tags/{RELEASE_TAG}", token))["object"]["sha"]
        release = json.loads(github(f"repos/{repo_slug}/releases/tags/{RELEASE_TAG}", token))
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        raise ValueError(missing_pre_release_message(repo_slug)) from error
    asset = next((a for a in release["assets"] if a["name"] == asset_name), None)
    if asset is None:
        available = ", ".join(sorted(a["name"].removesuffix(".zip") for a in release["assets"])) or "none"
        raise ValueError(
            f"the '{RELEASE_TAG}' pre-release of {repo_slug} has no {asset_name} (available use cases: {available}). "
            f"If you need {use_case}, add it to use_cases in the publish_test_binaries.yml workflow of "
            f"{repo_slug}. Else, set one of the available use cases in ledger_app.toml."
        )
    fetched = f"{asset_name}@{commit}@{asset['id']}"
    commit_file = dest / COMMIT_FILE
    if commit_file.exists() and commit_file.read_text() == fetched:
        print(f"{repo_slug}: {asset_name} is up to date ({commit[:8]})")
        return

    print(f"{repo_slug}: downloading {asset_name} ({commit[:8]}) into {dest.relative_to(APP_DIR)}")
    extract(github(f"repos/{repo_slug}/releases/assets/{asset['id']}", token, "application/octet-stream"), dest)
    commit_file.write_text(fetched)


def main() -> int:
    token = get_token()
    failed = False
    for repo_slug, use_case in read_dependencies():
        try:
            fetch(repo_slug, use_case, token)
        except (urllib.error.URLError, ValueError, zipfile.BadZipFile, OSError) as error:
            hint = (
                " (private repository? set GH_TOKEN or run 'gh auth login')"
                if isinstance(error, urllib.error.HTTPError)
                else ""
            )
            print(f"{repo_slug}: failed: {error}{hint}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
