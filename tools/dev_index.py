"""Serve this checkout as a one-brick index, to try the brick before a release.

It packages the last commit as the release workflow does, writes the index
arduino-app-cli reads, and serves both over HTTP:

    python3 tools/dev_index.py <ip-of-this-computer>

Then, on the board:

    export ARDUINO_APP_CLI__BRICKS_INDEX_URL=http://<ip>:8099/brick-index.tar.bz2
    export ARDUINO_APP_CLI__BRICKS_INDEX_SKIP_SIGNATURE_VERIFICATION=true
    arduino-app-cli brick update-index
    arduino-app-cli brick install balsick:nesso_companion

An installed version is never replaced: after a change, `brick uninstall` it and
install it again. When you are done, uninstall the brick, unset the variables
and run `brick update-index` once more to go back to the real registry.
"""

import functools
import hashlib
import http.server
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRICK = "src/balsick/nesso_companion"
PORT = 8099


def config_field(name: str) -> str:
    config = (ROOT / BRICK / "brick_config.yaml").read_text()
    return re.search(rf"^{name}: (.+)$", config, re.MULTILINE).group(1).strip()


def build(out: Path, host: str) -> None:
    version = config_field("version")
    archive = out / f"nesso_companion-{version}.zip"
    subprocess.run(
        ["git", "archive", "--format=zip", "-o", str(archive), "HEAD", "--",
         "src", "examples", "docs/API.md", "LICENSE"],
        cwd=ROOT, check=True,
    )
    index = {"bricks": [{
        "id": config_field("id"),
        "namespace": config_field("id").split(":")[0],
        "author": config_field("author"),
        "name": config_field("name"),
        "description": config_field("description"),
        "license": config_field("license"),
        "brick_repo": config_field("brick_repo"),
        "releases": [{
            "version": version,
            "url": f"http://{host}:{PORT}/{archive.name}",
            "hash": hashlib.sha256(archive.read_bytes()).hexdigest(),
            "size": archive.stat().st_size,
        }],
    }]}
    index_file = out / "brick-index.json"
    index_file.write_text(json.dumps(index, indent=2))
    with tarfile.open(out / "brick-index.tar.bz2", "w:bz2") as tar:
        tar.add(index_file, arcname=index_file.name)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: dev_index.py <ip-of-this-computer>")
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), sys.argv[1])
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
        print(f"serving http://{sys.argv[1]}:{PORT}/brick-index.tar.bz2", flush=True)
        try:
            http.server.ThreadingHTTPServer(("", PORT), handler).serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
