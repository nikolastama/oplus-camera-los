"""Static checks on the module scripts and policy (no device or firmware needed)."""

import re
import subprocess
import sys
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent / 'module'


def policy_rules():
    for line in (MODULE / 'sepolicy.rule').read_text().splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            yield line


class Policy(unittest.TestCase):
    def test_rules_only_name_the_cameras_domain(self):
        """The camera runs in priv_app_36; rules for plain priv_app only reach other apps."""
        plain = [r for r in policy_rules() if re.search(r'\bpriv_app\b(?!_)', r)]
        self.assertEqual(plain, [])

    def test_no_permissive_or_neverallow_overrides(self):
        for r in policy_rules():
            self.assertNotRegex(r, r'^(permissive|neverallow)\b', r)
            self.assertNotIn('*', r, r)


class CameraService(unittest.TestCase):
    def test_module_ships_no_cameraserver_copy(self):
        """Since v0.37 the frame-timestamp fix lives in the wrapper, not in a cameraserver copy."""
        for f in ('customize.sh', 'post-fs-data.sh', 'service.sh'):
            text = (MODULE / f).read_text()
            self.assertNotIn('system/bin/cameraserver', text, f)
            self.assertNotIn('rom_updated', text, f)


class LibraryFixes(unittest.TestCase):
    def test_fixes_are_made_from_the_roms_own_files(self):
        """A module install must never copy the previous version's fixed copy (stale after an OTA)."""
        text = (MODULE / 'customize.sh').read_text()
        self.assertNotIn('OFFSRC="$INSTALLED', text)
        self.assertIn('src=$(rom_src "$rom")', text)
        self.assertIn('odm_fp > "$MODPATH/.rom_fp"', text)

    def test_copies_are_remade_at_boot_without_asking_the_user(self):
        """After a LineageOS update the fixes are remade silently; the user only hears of one that no longer fits."""
        pfd = (MODULE / 'post-fs-data.sh').read_text()
        self.assertLess(pfd.index('refresh_fixes "$MODDIR"'), pfd.index('prune_mirror "$MODDIR"'))
        self.assertLess(pfd.index('adapt_to_rom "$MODDIR"'), pfd.index('refresh_fixes "$MODDIR"'))
        self.assertIn(
            'sync_mirror "$MODDIR" || { mount_metamodule_image && sync_mirror "$MODDIR"; } || touch "$MODDIR/.sync_mirror"',
            pfd,
        )
        service = (MODULE / 'service.sh').read_text()
        self.assertIn('sync_mirror "$MODDIR" && rm -f "$MODDIR/.sync_mirror"', service)
        common = (MODULE / 'common.sh').read_text()
        refresh = common[common.index('refresh_fixes() {') : common.index('METAMODULE_IMG=')]
        self.assertNotIn('notify_user', refresh, 'a remade copy is not worth a notification')
        self.assertNotIn('notify_user', pfd)
        # only the crash watchdog and a fix that no longer fits
        self.assertEqual(
            re.findall(r'notify_user (\w+)', service), ['oplus_camera_los_fix', 'oplus_camera_los']
        )
        self.assertIn('if [ -f "$MODDIR/.fix_lost" ]; then', service)
        for f in ('post-fs-data.sh', 'service.sh', 'common.sh'):
            self.assertNotIn('install the module', (MODULE / f).read_text().lower(), f)


class SupportedRoms(unittest.TestCase):
    """The installer's ROM check, run as it is in customize.sh."""

    def accepts(self, los, crdroid):
        text = (MODULE / 'customize.sh').read_text()
        check = re.search(r'^case "\$LOSVER/\$CRVER" in\n.*?^esac$', text, re.M | re.S).group(0)
        sys.path.insert(0, str(MODULE.parent / 'tools'))
        import build_module

        script = f'abort() {{ exit 1; }}\nLOSVER="{los}"; CRVER="{crdroid}"\n{check}\n'
        return subprocess.run([build_module.find_sh(), '-c', script]).returncode == 0

    def test_lineageos_24_and_crdroid_on_android_17(self):
        self.assertTrue(self.accepts('24.0', ''))
        self.assertTrue(self.accepts('', '17.0'))

    def test_anything_else_is_refused(self):
        for los, crdroid in (('', ''), ('23.2', ''), ('', '16.0'), ('23.2', '17.0'), ('', '7.0')):
            self.assertFalse(self.accepts(los, crdroid), (los, crdroid))


class ColorOSBlobs(unittest.TestCase):
    """LineageOS's ColorOS-blob builds: the module wraps the ROM's layer and ships the app's files."""

    def test_installer_no_longer_needs_libalgoprocess_on_the_rom(self):
        text = (MODULE / 'customize.sh').read_text()
        self.assertNotIn('[ -e /odm/lib64/libAlgoProcess.so ]', text)
        self.assertNotIn('fixlib /odm/lib64/libAlgoProcess.so', text)
        self.assertIn('chcon u:object_r:ksu_file:s0 "$MODPATH/$BLOB_IMAGE"', text)

    def test_wrapper_over_the_roms_layer_is_the_only_allowed_overlay(self):
        text = (MODULE / 'customize.sh').read_text()
        self.assertIn('[ $ROM_LAYER = 1 ] && [ "$f" = odm/lib64/hw/camera.oemlayer.v2.so ] && continue', text)

    def test_installer_refuses_when_the_metamodule_image_is_too_small(self):
        """meta-overlayfs only warns when its copy fails; a half-copied module must never be mounted."""
        text = (MODULE / 'customize.sh').read_text()
        check = text.index('mountpoint -q "$MM_MNT"')
        self.assertGreater(check, text.index('prune_mirror "$MODPATH" || true'), 'after stale files are gone')
        self.assertIn('abort "! The metamodule\'s image has', text[check:])

    def test_app_files_stay_out_of_the_metamodule_image(self):
        """blobs.img (about 2 GB) isn't a partition folder, so meta-overlayfs doesn't copy it into its
        2 GB image; the size check counts only what it copies, and post-mount.sh mounts the image."""
        text = (MODULE / 'customize.sh').read_text()
        self.assertIn('NEED=$(du -sk "$MODPATH/system"', text)
        self.assertNotIn('label_blobs', text)
        post = (MODULE / 'post-mount.sh').read_text()
        self.assertIn('. "$MODDIR/common.sh"', post)
        self.assertIn('mount_blobs "$MODDIR"', post)
        common = (MODULE / 'common.sh').read_text()
        self.assertIn('BLOB_MOUNTS="odm/lib64 odm/etc/camera"', common)
        self.assertIn('BLOB_IMAGE=blobs.img', common)
        self.assertIn('mount -t erofs -o loop,ro', common)
        sys.path.insert(0, str(MODULE.parent / 'tools'))
        import app_blobs

        self.assertEqual(' '.join(app_blobs.MOUNTS), 'odm/lib64 odm/etc/camera')
        self.assertEqual(app_blobs.IMAGE, 'blobs.img')

    def test_watchdogs_skip_boots_on_outdated_files(self):
        service = (MODULE / 'service.sh').read_text()
        self.assertIn('if [ -f "$L" ] && [ $STALE = 0 ]; then', service)
        self.assertLess(service.index('STALE=1'), service.index('if [ -f "$L" ] && [ $STALE = 0 ]'))

    def test_installer_requires_lineageos_own_layer(self):
        """The ColorOS app and libraries need LineageOS's ColorOS-blob HAL and layer."""
        text = (MODULE / 'customize.sh').read_text()
        self.assertIn('[ -f /odm/lib64/hw/camera.oemlayer.v2.so ] || abort', text)
        self.assertNotIn('check_own_layer', text)
        self.assertNotIn('libcamxofehwl', text)

    def test_offline_service_fix_covers_every_coloros_build(self):
        """Each variant only moves `ldr wN,[x8,#0x1c]` (handle flags) to `#0x2c` (buffer width)."""
        sys.path.insert(0, str(MODULE.parent / 'tools'))
        import check_firmware

        edits = {label: edits for _, edits, label in check_firmware.fixlib_calls()}
        (variants,) = edits['Offline camera service']
        self.assertEqual(
            [orig for orig, _ in variants[:-1]],
            ['a88355f8151d40b9bf020071', 'a8035ef8191d40b93f030071'],  # ColorOS 11.C.80, 11.C.86
        )
        self.assertEqual(variants[-1][1], '~', 'a code pattern for builds not listed yet comes last')
        for orig, new in variants[:-1]:
            o, n = bytes.fromhex(orig), bytes.fromhex(new)
            self.assertEqual((o[:4], o[8:]), (n[:4], n[8:]))
            was, now = (int.from_bytes(b[4:8], 'little') for b in (o, n))
            self.assertEqual(was & ~(0xFFF << 10), now & ~(0xFFF << 10), 'same instruction and registers')
            self.assertEqual([(i >> 10 & 0xFFF) * 4 for i in (was, now)], [0x1C, 0x2C])


class FailSafe(unittest.TestCase):
    def test_installer_refuses_without_a_required_fix(self):
        text = (MODULE / 'customize.sh').read_text()
        self.assertRegex(text, r'"Offline camera service" \\\n  \|\| refuse ')
        self.assertIn('refuse "LineageOS\'s camera layer could not be wrapped"', text)

    def test_boot_guard_runs_and_calls_are_kept_safe(self):
        service = (MODULE / 'service.sh').read_text()
        self.assertIn('camera_guard "$MODDIR" $OUTDATED', service)
        self.assertLess(service.index('sys.boot_completed'), service.index('camera_guard "$MODDIR"'))
        self.assertLess(service.index('monitor_is_safe'), service.index('sys.boot_completed'))

    def test_health_monitor_may_not_abort_the_hal(self):
        common = (MODULE / 'common.sh').read_text()
        orig, new = (
            [
                bytes.fromhex(e)
                for e in re.search(rf'^HWCFG_FIX_{k}="(.+)"$', common, re.M).group(1).split('+')
            ]
            for k in ('ORIG', 'NEW')
        )
        self.assertEqual([len(o) for o in orig], [len(n) for n in new])
        self.assertEqual(orig[1], b'AllowOplusHealthMoniterAbort    = TRUE;')
        self.assertEqual(new[1], b'AllowOplusHealthMoniterAbort   = FALSE;')


class DataDirs(unittest.TestCase):
    def test_tighten_dirs_runs_at_both_boot_stages(self):
        self.assertIn('tighten_dirs "$MODDIR"', (MODULE / 'post-fs-data.sh').read_text())
        service = (MODULE / 'service.sh').read_text()
        self.assertIn('. "$MODDIR/common.sh"', service)
        wait = service.index('sys.boot_completed')
        self.assertGreater(service.index('tighten_dirs "$MODDIR"'), wait, 'needs the app installed')

    def test_privapp_list_is_set_before_the_boot_wait(self):
        service = (MODULE / 'service.sh').read_text()
        self.assertLess(
            service.index('resetprop -n persist.vendor.camera.privapp.list'),
            service.index('until [ "$(getprop sys.boot_completed)" = 1 ]'),
        )


class Precompile(unittest.TestCase):
    def test_runs_in_the_background_after_boot_and_only_once(self):
        service = (MODULE / 'service.sh').read_text()
        self.assertIn('precompile &', service)
        self.assertGreater(service.index('precompile &'), service.index('sys.boot_completed'))
        body = service[service.index('precompile() {') : service.index('precompile &')]
        self.assertIn('status=(verify|run-from-apk)', body, 'leave an already compiled app alone')
        self.assertIn('.precompiled', body, 'one attempt per ROM build and APK')
        self.assertIn('-m speed-profile', body)


class Telemetry(unittest.TestCase):
    def test_patch_runs_before_props_and_lib_drop(self):
        sys.path.insert(0, str(MODULE.parent / 'tools'))
        import build_module as B

        names = [f.__name__ for f in B.APP_PATCHES]
        self.assertLess(names.index('camera_no_telemetry'), names.index('camera_scoped_props'))
        self.assertLess(names.index('camera_scoped_props'), names.index('camera_drop_embedded_libs'))


if __name__ == '__main__':
    unittest.main()
