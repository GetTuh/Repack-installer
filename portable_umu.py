from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tarfile
import tempfile
import urllib.request


RELEASES_API = 'https://api.github.com/repos/Open-Wine-Components/umu-launcher/releases/latest'


@dataclass(frozen=True)
class UmuRelease:
    url: str
    tag: str
    sha256: str


def latest_release():
    req = urllib.request.Request(
        RELEASES_API, headers={'Accept': 'application/vnd.github+json',
                               'User-Agent': 'repack-installer'},
    )
    with urllib.request.urlopen(req, timeout=15) as response:
        data = json.load(response)

    for asset in data.get('assets', []):
        if asset['name'].endswith('-zipapp.tar'):
            digest = re.fullmatch(r'sha256:([0-9a-f]{64})', asset.get('digest') or '')
            if digest:
                return UmuRelease(asset['browser_download_url'], data['tag_name'], digest[1])
    return None


def _sha256(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def _metadata_path(binary):
    return binary.with_name(binary.name + '.json')


def cached_version(binary):
    try:
        if binary.is_file() and not binary.is_symlink() and os.access(binary, os.X_OK):
            metadata = json.loads(_metadata_path(binary).read_text())
            tag = metadata['tag']
            if isinstance(tag, str) and tag and metadata['sha256'] == _sha256(binary):
                return tag
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return None


def _download(url, path):
    req = urllib.request.Request(url, headers={'User-Agent': 'repack-installer'})
    with urllib.request.urlopen(req, timeout=120) as response, path.open('wb') as out:
        shutil.copyfileobj(response, out)


def install(release, binary):
    binary.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=binary.parent) as tmp:
        archive_path = Path(tmp, 'umu.tar')
        _download(release.url, archive_path)
        if _sha256(archive_path) != release.sha256:
            raise ValueError('UMU archive checksum does not match the release metadata')

        executable = Path(tmp, 'umu-run')
        with tarfile.open(archive_path) as archive:
            try:
                member = archive.getmember('umu/umu-run')
            except KeyError as e:
                raise ValueError('UMU archive does not contain umu/umu-run') from e
            if not member.isfile():
                raise ValueError('Expected a regular umu-run file in the release archive')
            with archive.extractfile(member) as source, executable.open('wb') as target:
                shutil.copyfileobj(source, target)

        executable.chmod(0o755)
        metadata = _metadata_path(executable)
        metadata.write_text(json.dumps({'tag': release.tag, 'sha256': _sha256(executable)}))
        executable.replace(binary)
        metadata.replace(_metadata_path(binary))
