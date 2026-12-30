"""The module's signing key. Every release must be signed with the same one: Android doesn't update an
app signed with another key, users would have to remove the module first.

The key lives outside the repository, in ~/oplus-camera-signing (or $OPLUS_CAMERA_SIGNING):
    release.jks    the key, alias opluscam
    password.txt   its password
The build finds both by itself. CERT is the key's certificate (public), so a build with any other key
stops unless it is asked for (--any-key).
"""

import os
import re
import subprocess
from pathlib import Path

CERT = 'f5f88f2a41acfdcb4eb37c1468d53d7208f7e20bebb58f7978fc57e2703f74e1'
ALIAS = 'opluscam'


def folder():
    return Path(os.environ.get('OPLUS_CAMERA_SIGNING') or Path.home() / 'oplus-camera-signing')


def release_key():
    """(keystore, password) of the release key, or (None, None) if this computer doesn't have it."""
    key, password = folder() / 'release.jks', folder() / 'password.txt'
    if not key.is_file() or not password.is_file():
        return None, None
    return key, password.read_text(encoding='utf-8').strip()


def certificate(keystore, alias, password):
    """SHA-256 of the certificate in <keystore>. The password is passed on in the environment only."""
    r = subprocess.run(
        ['keytool', '-list', '-v', '-keystore', str(keystore), '-alias', alias, '-storepass:env', 'OCAM_KS'],
        env={**os.environ, 'OCAM_KS': password},
        capture_output=True,
        text=True,
    )
    m = re.search(r'SHA256: ([0-9A-F]{2}(?::[0-9A-F]{2}){31})', r.stdout)
    if r.returncode or not m:
        raise ValueError(f'{keystore}: wrong password, or no key named {alias}')
    return m.group(1).replace(':', '').lower()


def check(keystore, alias, password):
    """Raise ValueError unless <keystore> holds the release key."""
    found = certificate(keystore, alias, password)
    if found != CERT:
        raise ValueError(
            f'{keystore} is not the release key (certificate {found[:16]}…, expected {CERT[:16]}…): '
            'users could not update to this build. Pass --any-key for a build of your own.'
        )
