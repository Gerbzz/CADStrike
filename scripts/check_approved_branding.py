"""Approved v2 Instant-Recognition PWDS Strike branding contract. Requires Pillow; does not modify files."""
from pathlib import Path
from hashlib import sha256
import json
import unittest
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
APP = 'CADStrike'
APPROVED = '6540917d6c39b3cba69eb20fd6e8a97a7a7b5b0c36ccc74ede4c6c89b18f68b4'
APPROVED_ICO = 'ffb7551c6a1b271804e5d7c33d0a3a3af48ce24df4a3546d07010dc1974ae55d'
class ApprovedBranding(unittest.TestCase):
    def test_exact_approved_source_and_readme(self):
        p = ROOT / 'assets/branding' / (APP + '.png')
        self.assertEqual(sha256(p.read_bytes()).hexdigest(), APPROVED)
        with Image.open(p) as image:
            rgba = image.convert('RGBA')
            self.assertEqual(rgba.size, (512, 512))
            self.assertEqual(rgba.getpixel((0, 0))[3], 0)
            self.assertEqual(rgba.getpixel((511, 511))[3], 0)
        self.assertIn('assets/branding/' + APP + '.png', (ROOT/'README.md').read_text(encoding="utf-8"))
        prov = json.loads((p.parent/'provenance.json').read_text(encoding="utf-8"))
        self.assertEqual(prov['sha256'], APPROVED)
        self.assertEqual(prov['derivatives']['ico']['sha256'], APPROVED_ICO)

    def test_runtime_derivative_and_binding(self):
        source = Image.open(ROOT/'assets/branding'/(APP+'.png')).convert('RGBA')
        raw = ROOT/'assets/branding'/(APP+'-128.rgba')
        self.assertTrue(raw.exists(), 'runtime derivative absent')
        self.assertEqual(raw.read_bytes(), source.resize((128,128),Image.Resampling.LANCZOS).tobytes())
        self.assertIn(APP+'-128.rgba', (ROOT/'foundation/apps/cadcraft/src/main.rs').read_text(encoding="utf-8"))

    def test_actual_foundation_runtime_and_resource(self):
        native = (ROOT/'foundation/apps/cadcraft/src/main.rs').read_text(encoding="utf-8")
        self.assertIn('include_bytes!("../../../../assets/branding/CADStrike-128.rgba")', native)
        self.assertNotIn('strike_icon::rgba', native)
        build = (ROOT/'foundation/apps/cadcraft/build.rs').read_text(encoding="utf-8")
        self.assertIn('include_bytes!("../../../assets/branding/CADStrike.ico")', build)
        self.assertNotIn('strike_icon::ico', build)
        self.assertIn('CADCRAFT_REQUIRE_WINRES', build)
        self.assertIn('append_rc_content', build)

    def test_all_windows_frames_preserve_full_canvas(self):
        from io import BytesIO
        import struct
        data = (ROOT/'assets/branding/CADStrike.ico').read_bytes()
        self.assertEqual(sha256(data).hexdigest(), APPROVED_ICO)
        sizes = (16,24,32,48,64,128,256)
        self.assertEqual(struct.unpack_from('<HHH', data), (0,1,len(sizes)))
        for i,size in enumerate(sizes):
            w,h,c,r,planes,bpp,length,offset = struct.unpack_from('<BBBBHHII',data,6+16*i)
            self.assertEqual((w or 256, h or 256, planes, bpp), (size, size, 1, 32))
            frame = Image.open(BytesIO(data[offset:offset+length])).convert('RGBA')
            self.assertEqual(frame.size,(size,size))
            self.assertEqual(frame.getpixel((0, 0))[3], 0)
            self.assertEqual(frame.getpixel((size - 1, size - 1))[3], 0)

if __name__ == "__main__":
    unittest.main()
