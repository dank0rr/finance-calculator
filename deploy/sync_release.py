"""Install the latest calculator release on the Ubuntu production VM."""

import argparse
import hashlib
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


def download(url: str) -> bytes:
    with urlopen(url, timeout=20) as response:
        return response.read()


def synchronize(repository: str, directory: Path) -> None:
    releases_url = f"https://github.com/{repository}/releases"
    with urlopen(f"{releases_url}/latest", timeout=20) as response:
        resolved_url = response.geturl()
    tag = resolved_url.removeprefix(f"{releases_url}/tag/")
    if re.fullmatch(r"prod-[0-9a-f]{40}", tag) is None:
        raise ValueError(f"Unexpected production release URL: {resolved_url}")

    asset_url = f"{releases_url}/download/{tag}"
    manifest = download(f"{asset_url}/calculator.py.sha256").split()
    if (
        len(manifest) != 2
        or manifest[1] != b"calculator.py"
        or re.fullmatch(rb"[0-9a-f]{64}", manifest[0]) is None
    ):
        raise ValueError(f"Invalid SHA-256 manifest for {tag}")
    expected_hash = manifest[0].decode("ascii")

    installed = directory / "calculator.py"
    if installed.is_file() and hashlib.sha256(installed.read_bytes()).hexdigest() == expected_hash:
        return

    source = download(f"{asset_url}/calculator.py")
    if hashlib.sha256(source).hexdigest() != expected_hash:
        raise ValueError(f"SHA-256 mismatch for {tag}")

    with NamedTemporaryFile(dir=directory, prefix=".calculator-", delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(source)
            temporary.close()
            temporary_path.chmod(0o644)
            temporary_path.replace(installed)
        finally:
            temporary_path.unlink(missing_ok=True)

    print(f"Installed {tag} ({expected_hash})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", help="GitHub repository in owner/name format")
    parser.add_argument("directory", type=Path, help="Existing application directory")
    arguments = parser.parse_args()
    synchronize(arguments.repository, arguments.directory)
