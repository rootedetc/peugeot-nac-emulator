"""Exercise the guest preflight with disposable paths, without mounting anything."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[1] / "emulator-rt/guest/nac-owner-map.sh"


class OwnerMapRefusals(unittest.TestCase):
    def test_refusals(self):
        for reason in (
            "missing_map", "hash_mismatch", "share_not_read_only",
            "missing_config", "missing_container", "nested_root", "valid_layout",
        ):
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                share = root / "mnt/owner-nav"
                media = root / "media"
                config = media / "datastore_rw/nav/navengine/etc/deauville-genkit-config.xml"
                stock = root / "etc/navkit/deauville-genkit-config.xml"
                (share / "map").mkdir(parents=True)
                (media / "nav/map").mkdir(parents=True)
                config.parent.mkdir(parents=True)
                stock.parent.mkdir(parents=True)
                xml = '<setting name="map_base_path" value="/media/nav/map" />\n'
                stock.write_text(xml)
                if reason != "missing_config":
                    config.write_text(xml)
                payload = b"owner fixture"
                if reason in ("nested_root", "valid_layout"):
                    data = share / "map/DATA"
                    data.mkdir()
                    (data / "PRODUCT.NDS").write_bytes(payload)
                    (data / "ROOT.NDS").write_bytes(payload)
                    if reason == "valid_layout":
                        (share / "map/ROOT.NDS").write_bytes(payload)
                elif reason != "missing_container":
                    (share / "map/PSA.NKS").write_bytes(payload)
                if reason == "missing_map":
                    (share / "map/PSA.NKS").unlink()
                    (share / "map").rmdir()
                digest = hashlib.sha256(payload).hexdigest()
                if reason == "hash_mismatch":
                    digest = "0" * 64
                manifest = share / "owner-nav.sha256"
                manifest.write_text(f"{digest}  map/PSA.NKS\n")
                if reason in ("nested_root", "valid_layout"):
                    manifest.write_text("".join(
                        f"{digest}  {path.relative_to(share)}\n"
                        for path in sorted(share.rglob("*.NDS"))
                    ))
                access = "rw" if reason == "share_not_read_only" else "ro"
                mounts = root / "mounts"
                mounts.write_text(f"tmpfs {media} tmpfs rw 0 0\nowner {share} ext4 {access} 0 0\n")

                # Rewrite only filesystem paths, leaving the stock XML literal intact.
                script = HELPER.read_text()
                for path in ("/mnt/owner-nav", "/media", "/etc/navkit"):
                    script = script.replace(path, str(root) + path)
                script = script.replace(f'value="{root}/media/nav/map"', 'value="/media/nav/map"')
                script = script.replace("/proc/mounts", str(mounts))
                helper = root / "helper"
                helper.write_text(script)
                commands = root / "bin"
                commands.mkdir()
                for name, body in {
                    "pidof": "exit 1",
                    "sha256sum": 'exec shasum -a 256 "$@"',
                    "mount": f'touch "{root / "mount-called"}"; exit 99',
                }.items():
                    command = commands / name
                    command.write_text("#!/bin/sh\n" + body + "\n")
                    command.chmod(0o755)
                env = dict(os.environ, PATH=f"{commands}:{os.environ['PATH']}")
                result = subprocess.run(
                    ["sh", helper, share, manifest], env=env, capture_output=True, text=True
                )
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                expected = {"nested_root": "missing_container",
                            "valid_layout": "bind_failed"}.get(reason, reason)
                self.assertEqual(result.stderr, f"NAC_OWNER_MAP_REFUSED reason={expected}\n")
                self.assertEqual((root / "mount-called").exists(), reason == "valid_layout")


if __name__ == "__main__":
    unittest.main()
