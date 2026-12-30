"""Approved v2 Instant-Recognition PWDS Strike branding & LICENSE-BRAND hygiene contract.

Verifies exact SHA-256 hashes, pixel/frame invariants (with Pillow when installed),
Rust runtime & Windows resource bindings, and zero upstream SolidCraft Brand Material residue.
Does not modify files.
"""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import unittest

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parents[1]
APP = "CADStrike"
APPROVED = "6540917d6c39b3cba69eb20fd6e8a97a7a7b5b0c36ccc74ede4c6c89b18f68b4"
APPROVED_ICO = "ffb7551c6a1b271804e5d7c33d0a3a3af48ce24df4a3546d07010dc1974ae55d"
APPROVED_RGBA_128 = "e34820830756a0f08e9b541c46e91f39fdcc8366785c0eeb53f8cfa3a2c6ce86"


class ApprovedBranding(unittest.TestCase):
    def test_exact_approved_source_and_readme(self):
        p = ROOT / "assets/branding" / f"{APP}.png"
        raw_png = p.read_bytes()
        self.assertEqual(sha256(raw_png).hexdigest(), APPROVED)
        # Verify PNG signature & IHDR dimensions (512x512 RGBA) even without Pillow
        self.assertEqual(raw_png[:8], b"\x89PNG\r\n\x1a\n")
        w, h, bit_depth, color_type = struct.unpack(">IIBB", raw_png[16:26])
        self.assertEqual((w, h, bit_depth, color_type), (512, 512, 8, 6))
        if Image is not None:
            with Image.open(p) as image:
                rgba = image.convert("RGBA")
                self.assertEqual(rgba.size, (512, 512))
                self.assertEqual(rgba.getpixel((0, 0))[3], 0)
                self.assertEqual(rgba.getpixel((511, 511))[3], 0)
        self.assertIn(f"assets/branding/{APP}.png", (ROOT / "README.md").read_text(encoding="utf-8"))
        prov = json.loads((p.parent / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(prov["sha256"], APPROVED)
        self.assertEqual(prov["derivatives"]["ico"]["sha256"], APPROVED_ICO)
        self.assertEqual(prov["derivatives"]["rgba_128"]["sha256"], APPROVED_RGBA_128)

    def test_runtime_derivative_and_binding(self):
        raw = ROOT / "assets/branding" / f"{APP}-128.rgba"
        self.assertTrue(raw.exists(), "runtime derivative absent")
        raw_bytes = raw.read_bytes()
        self.assertEqual(len(raw_bytes), 128 * 128 * 4)
        self.assertEqual(sha256(raw_bytes).hexdigest(), APPROVED_RGBA_128)
        if Image is not None:
            source = Image.open(ROOT / "assets/branding" / f"{APP}.png").convert("RGBA")
            self.assertEqual(raw_bytes, source.resize((128, 128), Image.Resampling.LANCZOS).tobytes())
        app_icon = (ROOT / "crates/viewport/src/app_icon.rs").read_text(encoding="utf-8")
        self.assertIn('include_bytes!("../../../assets/branding/CADStrike-128.rgba")', app_icon)
        self.assertNotIn("FACES", app_icon, "upstream SolidCraft mark polygons must not remain in app_icon.rs")

    def test_actual_desktop_runtime_and_windows_resource(self):
        build = (ROOT / "apps/solidcraft/build.rs").read_text(encoding="utf-8")
        self.assertIn("../../assets/branding/CADStrike.ico", build)
        self.assertNotIn("solidcraft-executable.ico", build)
        self.assertIn("cargo:rustc-link-arg-bin=cadstrike=", build)

        winres = (ROOT / "apps/solidcraft/build/windows_res.rs").read_text(encoding="utf-8")
        self.assertIn('("ProductName", "CADStrike")', winres)
        self.assertIn('("OriginalFilename", "cadstrike.exe")', winres)
        self.assertIn('("InternalName", "cadstrike")', winres)

        cargo_toml = (ROOT / "apps/solidcraft/Cargo.toml").read_text(encoding="utf-8")
        self.assertIn('name = "cadstrike"', cargo_toml)

    def test_all_windows_frames_preserve_full_canvas(self):
        data = (ROOT / "assets/branding/CADStrike.ico").read_bytes()
        self.assertEqual(sha256(data).hexdigest(), APPROVED_ICO)
        sizes = (16, 24, 32, 48, 64, 128, 256)
        self.assertEqual(struct.unpack_from("<HHH", data), (0, 1, len(sizes)))
        for i, size in enumerate(sizes):
            w, h, c, r, planes, bpp, length, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
            self.assertEqual((w or 256, h or 256, planes, bpp), (size, size, 1, 32))
            frame_bytes = data[offset : offset + length]
            self.assertEqual(frame_bytes[:8], b"\x89PNG\r\n\x1a\n")
            if Image is not None:
                frame = Image.open(BytesIO(frame_bytes)).convert("RGBA")
                self.assertEqual(frame.size, (size, size))
                self.assertEqual(frame.getpixel((0, 0))[3], 0)
                self.assertEqual(frame.getpixel((size - 1, size - 1))[3], 0)

    def test_no_upstream_solidcraft_brand_kit_files(self):
        forbidden = [
            ROOT / "assets/icons/app",
            ROOT / "assets/icons/documents",
            ROOT / "assets/branding/logo",
            ROOT / "assets/branding/web",
            ROOT / "docs/sponsors/blacksmith-ci-powered.png",
            ROOT / "solidcore/docs/sponsors/blacksmith-ci-powered.png",
            ROOT / "docs/screenshots",
            ROOT / "docs/book/src/media",
            ROOT / "assets/platforms/macos/dmg/background.tiff",
            ROOT / "assets/archive/icons",
        ]
        for path in forbidden:
            self.assertFalse(path.exists(), f"Forbidden upstream brand asset still present: {path}")

        dmg_script = ROOT / "assets/platforms/macos/dmg/make_background.py"
        if dmg_script.exists():
            self.assertNotIn('"SolidCraft"', dmg_script.read_text(encoding="utf-8"))

        for subdir in ("docs/design/ux-redesign", "docs/design/drawing-ui"):
            folder = ROOT / subdir
            if folder.exists():
                leaked = [p for p in folder.rglob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".webm", ".webp"}]
                self.assertEqual(leaked, [], f"Upstream SolidCraft UI captures leaked under {subdir}: {leaked}")

    def test_web_manifest_uses_cadstrike_branding(self):
        manifest = (ROOT / "apps/solidcraft-web/manifest.webmanifest").read_text(encoding="utf-8")
        self.assertIn('"CADStrike"', manifest)
        self.assertNotIn("io.tangencylabs.solidcraft", manifest)
        web_index = (ROOT / "apps/solidcraft-web/index.html").read_text(encoding="utf-8")
        self.assertNotIn("docs.solidcraft.io/og.png", web_index)
        self.assertIn("CADStrike", web_index)


if __name__ == "__main__":
    unittest.main()
