import os
import shutil
import subprocess


def in_flatpak():
    return os.path.isfile('/.flatpak-info')


def host_command(*args, cwd=None, env=None):
    if not in_flatpak():
        options = {'args': list(args)}
        if cwd:
            options['cwd'] = cwd
        if env:
            options['env'] = {**os.environ, **env}
        return options

    command = ['flatpak-spawn', '--host']
    if env:
        command.extend(f'--env={key}={value}' for key, value in env.items())
    if cwd:
        command.append(f'--directory={cwd}')
    return {'args': command + list(args)}


def find_umu():
    if in_flatpak():
        result = subprocess.run(
            **host_command('sh', '-c', 'command -v umu-run'),
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip() or None

    packaged_umu = os.environ.get('REPACK_INSTALLER_UMU')
    if packaged_umu is not None:
        if (os.path.isabs(packaged_umu) and os.path.isfile(packaged_umu)
                and os.access(packaged_umu, os.X_OK)):
            return packaged_umu
        return None
    return shutil.which('umu-run')


def umu_command(umu, *args, wineprefix, cwd=None):
    return host_command(umu, *args, cwd=cwd, env={
        'WINEPREFIX': wineprefix,
        # Some protonfixes expect a hyphen when parsing GAMEID.
        'GAMEID': 'umu-default',
        'UMU_RUNTIME_UPDATE': '0',
    })
