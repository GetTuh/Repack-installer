import hashlib
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import portable_umu


class PortableUmuTests(unittest.TestCase):
    def test_checksum_mismatch_does_not_replace_existing_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory, 'umu-run')
            binary.write_bytes(b'existing')
            release = portable_umu.UmuRelease('https://example.org/umu.tar', '1.0', '0' * 64)
            with patch.object(portable_umu, '_download', side_effect=self._write_archive):
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    portable_umu.install(release, binary)

            self.assertEqual(binary.read_bytes(), b'existing')
            self.assertIsNone(portable_umu.cached_version(binary))

    def test_verified_executable_can_be_reused_until_its_contents_change(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory, 'umu-run')
            archive = Path(directory, 'release.tar')
            self._write_archive(None, archive)
            release = portable_umu.UmuRelease(
                'https://example.org/umu.tar', '1.0', hashlib.sha256(archive.read_bytes()).hexdigest(),
            )
            with patch.object(portable_umu, '_download', side_effect=self._write_archive):
                portable_umu.install(release, binary)

            self.assertEqual(binary.read_bytes(), b'portable executable')
            self.assertEqual(portable_umu.cached_version(binary), '1.0')
            binary.write_bytes(b'modified')
            self.assertIsNone(portable_umu.cached_version(binary))

    @staticmethod
    def _write_archive(_url, path):
        contents = b'portable executable'
        with tarfile.open(path, 'w') as archive:
            member = tarfile.TarInfo('umu/umu-run')
            member.size = len(contents)
            archive.addfile(member, io.BytesIO(contents))
