import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import host_process


class HostProcessTests(unittest.TestCase):
    def test_native_umu_uses_installer_directory_and_prefix(self):
        with patch.object(host_process, 'in_flatpak', return_value=False):
            launch = host_process.umu_command(
                '/nix/store/umu/bin/umu-run', '/games/Example Game/setup.exe',
                cwd='/games/Example Game', wineprefix='/prefixes/Example Game',
            )

        self.assertEqual(launch['args'], [
            '/nix/store/umu/bin/umu-run', '/games/Example Game/setup.exe',
        ])
        self.assertEqual(launch['cwd'], '/games/Example Game')
        self.assertEqual(launch['env']['WINEPREFIX'], '/prefixes/Example Game')
        self.assertEqual(launch['env']['GAMEID'], 'umu-default')
        self.assertEqual(launch['env']['UMU_RUNTIME_UPDATE'], '0')

    def test_flatpak_umu_passes_context_to_host(self):
        with patch.object(host_process, 'in_flatpak', return_value=True):
            launch = host_process.umu_command(
                '/usr/bin/umu-run', '/games/Example Game/setup.exe',
                cwd='/games/Example Game', wineprefix='/prefixes/Example Game',
            )

        self.assertEqual(launch, {'args': [
            'flatpak-spawn', '--host', '--env=WINEPREFIX=/prefixes/Example Game',
            '--env=GAMEID=umu-default', '--env=UMU_RUNTIME_UPDATE=0',
            '--directory=/games/Example Game', '/usr/bin/umu-run',
            '/games/Example Game/setup.exe',
        ]})

    def test_packaged_umu_uses_explicit_path_not_path_lookup(self):
        path = sys.executable
        with (
            patch.dict(os.environ, {'REPACK_INSTALLER_UMU': path}),
            patch.object(host_process.shutil, 'which') as which,
        ):
            self.assertEqual(host_process.find_umu(), path)
            which.assert_not_called()

    def test_missing_packaged_umu_does_not_fall_back(self):
        with (
            patch.dict(os.environ, {'REPACK_INSTALLER_UMU': '/missing/umu-run'}),
            patch.object(host_process.os, 'access', return_value=False),
            patch.object(host_process.shutil, 'which') as which,
        ):
            self.assertIsNone(host_process.find_umu())
            which.assert_not_called()

    def test_packaged_umu_must_be_a_file(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {'REPACK_INSTALLER_UMU': directory}),
        ):
            self.assertIsNone(host_process.find_umu())

    def test_native_umu_is_looked_up_on_path(self):
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(host_process, 'in_flatpak', return_value=False),
            patch.object(host_process.shutil, 'which', return_value='/usr/bin/umu-run') as which,
        ):
            self.assertEqual(host_process.find_umu(), '/usr/bin/umu-run')
            which.assert_called_once_with('umu-run')

    def test_flatpak_resolves_umu_on_the_host(self):
        with (
            patch.object(host_process, 'in_flatpak', return_value=True),
            patch.object(host_process.subprocess, 'run', return_value=subprocess.CompletedProcess(
                args=[], returncode=0, stdout='/usr/bin/umu-run\n',
            )) as run,
        ):
            self.assertEqual(host_process.find_umu(), '/usr/bin/umu-run')
            run.assert_called_once_with(
                args=['flatpak-spawn', '--host', 'sh', '-c', 'command -v umu-run'],
                capture_output=True, text=True,
            )
