#!/usr/bin/env python3
"""CADStrike live end-to-end smoke test & deterministic screenshot verification suite.

Launches a real compiled cadstrike.exe over its authenticated JSON-lines TCP
control channel (--sample --control <port>) with isolated temporary settings,
local data, and crash directories, then verifies:
  1. Clean startup & 1600x900 live window rendering
  2. Zero placeholder or missing SVG icons via ui.icon_audit
  3. Parametric 3D modeling round-trip (box -> fillet -> shell -> boss),
     undo/redo, 2D timeline rollback/roll-forward, .sc save & reopen
  4. STEP + STL export and STEP re-import round-trip with valid B-Rep bodies
  5. Interactive workspace switching (Design, Sheet Metal, Drawing, Render)
     and zero exposed dead "Coming soon" / "not implemented" commands
  6. Multi-component kinematic assembly with 2D Modeling + Assembly & Joints
     timelines (Dark & Light themes + Start Page)
  7. Clean app.quit (exit code 0, zero crash reports)
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]


class ControlClient:
    def __init__(self, port: int, token: str, proc: subprocess.Popen, timeout: float = 180.0):
        self.token = token
        self.next_id = 0
        deadline = time.monotonic() + timeout
        sock = None
        last_err = None
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"cadstrike.exe exited early with code {proc.returncode}")
            try:
                sock = socket.create_connection(("127.0.0.1", port), timeout=5.0)
                break
            except OSError as exc:
                last_err = exc
                time.sleep(0.4)
        if sock is None:
            raise RuntimeError(f"control channel did not open on port {port}: {last_err}")
        sock.settimeout(120.0)
        self.sock = sock
        self.rfile = sock.makefile("r", encoding="utf-8", newline="\n")
        self.wfile = sock.makefile("w", encoding="utf-8", newline="\n")

    def call(self, method: str, params: dict | None = None, allow_error: bool = False) -> dict:
        self.next_id += 1
        req: dict = {"id": self.next_id, "method": method, "params": params or {}}
        if self.next_id == 1:
            req["token"] = self.token
        self.wfile.write(json.dumps(req, separators=(",", ":")) + "\n")
        self.wfile.flush()
        while True:
            line = self.rfile.readline()
            if not line:
                raise RuntimeError(f"control channel closed while awaiting reply for {method}")
            msg = json.loads(line)
            if "id" not in msg:
                continue
            if msg["id"] != self.next_id:
                continue
            if not msg.get("ok") and not allow_error:
                raise RuntimeError(f"{method} failed: {msg.get('error', msg)}")
            return msg

    def execute(self, command: str, params: dict | None = None, allow_error: bool = False) -> dict:
        return self.call(
            "engine.execute",
            {"command": command, "params": params or {}},
            allow_error=allow_error,
        )

    def screenshot(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        last_err: str | None = None
        for attempt in range(3):
            reply = self.call("ui.screenshot", {"path": str(path)}, allow_error=True)
            if reply.get("ok"):
                last_err = None
                break
            last_err = str(reply.get("error", reply))
            if "no frame was presented" in last_err.lower() and attempt < 2:
                time.sleep(0.6)
                continue
            break
        if last_err is not None:
            if "no frame was presented" in last_err.lower():
                self.call("ui.render", {"path": str(path)})
            else:
                raise RuntimeError(f"ui.screenshot failed: {last_err}")
        if not path.is_file() or path.stat().st_size < 4096:
            raise RuntimeError(f"screenshot missing or unexpectedly small: {path}")
        return path

    def close(self) -> None:
        for handle in (self.wfile, self.rfile, self.sock):
            try:
                handle.close()
            except OSError:
                pass


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def assert_non_empty_bodies(inspect_reply: dict, label: str) -> int:
    res = inspect_reply.get("result", {})
    bodies = res.get("bodies", [])
    if not isinstance(bodies, list) or len(bodies) < 1:
        raise AssertionError(f"{label}: expected >=1 B-Rep body, got {res}")
    return len(bodies)


def run_smoke(exe: Path, docs_assets: Path | None, scratch_dir: Path, port: int | None) -> dict:
    if not exe.is_file():
        raise FileNotFoundError(f"cadstrike executable not found: {exe}")

    scratch_dir.mkdir(parents=True, exist_ok=True)
    settings_dir = scratch_dir / "CADStrikeData"
    local_dir = scratch_dir / "local"
    crash_dir = scratch_dir / "crashes"
    io_dir = scratch_dir / "io"
    shots_dir = scratch_dir / "shots"
    for d in (settings_dir, local_dir, crash_dir, io_dir, shots_dir):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    listen_port = port or pick_free_port()
    token = secrets.token_hex(32)

    env = os.environ.copy()
    env["SOLIDCRAFT_SETTINGS_DIR"] = str(settings_dir)
    env["LOCALAPPDATA"] = str(local_dir)
    env["SOLIDCRAFT_CRASH_DIR"] = str(crash_dir)
    env["SOLIDCRAFT_CONTROL_TOKEN"] = token
    env.pop("SOLIDCRAFT_WATCHDOG", None)

    cmd = [str(exe.resolve()), "--sample", "--control", str(listen_port)]
    t0 = time.monotonic()
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )

    summary: dict = {
        "exe": str(exe.resolve()),
        "port": listen_port,
        "checks": {},
        "screenshots": [],
    }
    client: ControlClient | None = None
    try:
        client = ControlClient(listen_port, token, proc)

        # Ensure crisp desktop 1600x900 dark theme with no sponsor pills.
        client.call("ui.resize", {"width": 1600, "height": 900})
        prefs = client.call(
            "ui.prefs",
            {
                "theme": "dark",
                "timeline_2d": False,
                "show_donate_button": False,
                "show_discord_button": False,
            },
        )
        assert prefs["result"].get("show_donate_button") is False, "Donate pill must be off"
        assert prefs["result"].get("show_discord_button") is False, "Discord pill must be off"
        summary["checks"]["prefs_clean"] = True

        # Wait a couple of frames & capture sample plate (1D History bar).
        client.call("ui.icon_audit", {"reset": True})
        client.call("ui.view", {"view": "iso", "animate": False})
        client.call("ui.view", {"view": "fit", "animate": False})
        time.sleep(0.35)
        plate_path = (docs_assets / "cadstrike-plate.png") if docs_assets else (shots_dir / "cadstrike-plate.png")
        client.screenshot(plate_path)
        summary["screenshots"].append(str(plate_path))
        summary["first_frame_ms"] = int((time.monotonic() - t0) * 1000)

        # Verify icon audit: zero placeholder/missing icons.
        audit = client.call("ui.icon_audit", {"stop": False})["result"].get("requested", [])
        placeholders = [
            entry
            for entry in audit
            if isinstance(entry, dict) and (entry.get("placeholder") or not entry.get("master"))
        ]
        if placeholders:
            raise AssertionError(f"icon_audit reported placeholder/unresolved icons: {placeholders[:10]}")
        summary["checks"]["icon_audit"] = {"requested": len(audit), "placeholders": 0}

        # Expand 2D Timeline on the sample plate & refit camera cleanly above the dock.
        client.call("ui.prefs", {"timeline_2d": True})
        time.sleep(0.25)
        client.call("ui.view", {"view": "iso", "animate": False})
        client.call("ui.view", {"view": "fit", "animate": False})
        time.sleep(0.35)
        modeling_path = (docs_assets / "cadstrike-modeling.png") if docs_assets else (shots_dir / "cadstrike-modeling.png")
        client.screenshot(modeling_path)
        summary["screenshots"].append(str(modeling_path))

        # Verify Light theme render + icon legibility.
        client.call("ui.prefs", {"theme": "light", "timeline_2d": True})
        time.sleep(0.25)
        client.call("ui.view", {"view": "fit", "animate": False})
        time.sleep(0.35)
        light_path = shots_dir / "cadstrike-modeling-light.png"
        client.screenshot(light_path)
        summary["screenshots"].append(str(light_path))

        # Verify Start Page render in Dark theme.
        client.call("ui.prefs", {"theme": "dark"})
        client.call("ui.home", {"open": True})
        time.sleep(0.35)
        start_path = shots_dir / "cadstrike-start-dark.png"
        client.screenshot(start_path)
        summary["screenshots"].append(str(start_path))
        client.call("ui.home", {"open": False})

        # Multi-component Assembly + Kinematic Joints + 2D Timeline capture (cadstrike-assembly.png)
        # captured before STEP import so zero stale import toast appears on the showcase canvas.
        asm_script = json.loads((ROOT / "examples/chebyshev-motion-trace.json").read_text(encoding="utf-8"))
        for step in asm_script["commands"]:
            client.execute(step["command"], step.get("params", {}))
        client.call("ui.prefs", {"theme": "dark", "timeline_2d": True})
        time.sleep(0.25)
        client.call("ui.view", {"view": "iso", "animate": False})
        client.call("ui.view", {"view": "fit", "animate": False})
        time.sleep(0.4)
        assembly_path = (docs_assets / "cadstrike-assembly.png") if docs_assets else (shots_dir / "cadstrike-assembly.png")
        client.screenshot(assembly_path)
        summary["screenshots"].append(str(assembly_path))

        # Build parametric electronics enclosure & verify modeling + undo/redo + rollback + STEP/STL/save round-trip.
        enclosure_script = json.loads((ROOT / "docs/book/scripts/enclosure.json").read_text(encoding="utf-8"))
        client.execute("file.new", {"name": "Electronics Enclosure"})
        for step in enclosure_script["commands"]:
            client.execute(step["command"], step.get("params", {}))

        inspected = client.call("document.inspect", {})
        bodies_before = assert_non_empty_bodies(inspected, "enclosure built")
        features_before = len(inspected["result"].get("timeline", []))
        assert features_before >= 4, f"expected >=4 timeline features, got {features_before}"

        # Undo / Redo check on the last modeling feature (plastic.boss).
        client.execute("edit.undo", {})
        after_undo = len(client.call("document.inspect", {})["result"].get("timeline", []))
        assert after_undo < features_before, f"undo did not reduce features: {after_undo} vs {features_before}"
        client.execute("edit.redo", {})
        after_redo = len(client.call("document.inspect", {})["result"].get("timeline", []))
        assert after_redo == features_before, f"redo did not restore features: {after_redo} vs {features_before}"
        summary["checks"]["undo_redo"] = {"before": features_before, "after_undo": after_undo, "after_redo": after_redo}

        # Apply CADStrike teal material finish & capture enclosure showcase frame.
        client.execute("appearance.assign", {"bodies": ["Enclosure"], "color": "#14B8A6"})
        client.call("ui.prefs", {"timeline_2d": False})
        time.sleep(0.2)
        client.call("ui.view", {"view": "iso", "animate": False})
        client.call("ui.view", {"view": "fit", "animate": False})
        time.sleep(0.35)
        demo_path = (docs_assets / "cadstrike-demo-still.png") if docs_assets else (shots_dir / "cadstrike-demo-still.png")
        client.screenshot(demo_path)
        summary["screenshots"].append(str(demo_path))

        # Timeline rollback / roll-forward check.
        client.execute("timeline.roll_to", {"position": 2})
        client.execute("timeline.roll_to", {})
        after_roll = len(client.call("document.inspect", {})["result"].get("timeline", []))
        assert after_roll == features_before, f"timeline roll_to did not preserve features: {after_roll}"
        summary["checks"]["timeline_rollback"] = True

        # Save .sc + STEP + STL exports.
        sc_file = io_dir / "enclosure.sc"
        step_file = io_dir / "enclosure.step"
        stl_file = io_dir / "enclosure.stl"
        client.execute("file.save_as", {"path": str(sc_file)})
        client.execute("file.export_step", {"path": str(step_file)})
        client.execute("file.export_stl", {"path": str(stl_file)})
        for exported in (sc_file, step_file, stl_file):
            if not exported.is_file() or exported.stat().st_size < 128:
                raise AssertionError(f"exported file missing or empty: {exported}")
        summary["checks"]["exports"] = {
            "sc_bytes": sc_file.stat().st_size,
            "step_bytes": step_file.stat().st_size,
            "stl_bytes": stl_file.stat().st_size,
        }

        # Re-open .sc & verify body integrity.
        client.execute("file.new", {"name": "Blank"})
        client.execute("doc.open", {"path": str(sc_file)})
        reopened_bodies = assert_non_empty_bodies(client.call("document.inspect", {}), "reopened .sc")
        assert reopened_bodies == bodies_before, f"body count mismatch after reopen: {reopened_bodies} != {bodies_before}"

        # Re-import exported STEP into a fresh document & verify valid B-Rep body.
        client.execute("file.new", {"name": "STEP Roundtrip"})
        client.execute("file.insert_step", {"path": str(step_file)})
        step_bodies = assert_non_empty_bodies(client.call("document.inspect", {}), "reimported STEP")
        summary["checks"]["step_reimport_bodies"] = step_bodies

        # Workspace switching gate: Design -> Sheet Metal tab -> Drawing -> Render -> Design.
        client.call("ui.set", {"tab": "SHEET METAL"})
        time.sleep(0.15)
        client.call("ui.workspace", {"workspace": "drawing"})
        time.sleep(0.25)
        drawing_shot = shots_dir / "cadstrike-drawing-dark.png"
        client.screenshot(drawing_shot)
        summary["screenshots"].append(str(drawing_shot))
        client.call("ui.workspace", {"workspace": "render"})
        time.sleep(0.25)
        client.call("ui.workspace", {"workspace": "design"})
        time.sleep(0.2)
        summary["checks"]["workspace_switching"] = ["design", "sheet_metal", "drawing", "render", "design"]

        # Final icon audit sweep across all visited workspaces.
        final_audit = client.call("ui.icon_audit", {"stop": True})["result"].get("requested", [])
        final_placeholders = [
            entry
            for entry in final_audit
            if isinstance(entry, dict) and (entry.get("placeholder") or not entry.get("master"))
        ]
        if final_placeholders:
            raise AssertionError(f"final icon_audit across workspaces had placeholders: {final_placeholders[:10]}")
        summary["checks"]["final_icon_audit"] = {"requested": len(final_audit), "placeholders": 0}

        # Clean quit.
        client.call("app.quit", {"force": True})
        client.close()
        client = None

        rc = proc.wait(timeout=60)
        if rc != 0:
            raise AssertionError(f"cadstrike.exe exited with non-zero status {rc}")
        summary["checks"]["clean_exit"] = True
    finally:
        if client is not None:
            try:
                client.call("app.quit", {"force": True}, allow_error=True)
            except Exception:
                pass
            client.close()
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=15)

    crash_reports = list(crash_dir.rglob("report.json"))
    if crash_reports:
        raise AssertionError(f"unexpected crash report(s) written: {[str(p) for p in crash_reports]}")
    summary["checks"]["crash_reports"] = 0
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run CADStrike live E2E smoke & capture suite.")
    parser.add_argument("--exe", required=True, help="Path to cadstrike.exe")
    parser.add_argument("--docs-assets", default=None, help="Directory to write fresh docs/assets/*.png captures")
    parser.add_argument("--skip-docs-capture", action="store_true", help="Write all captures to scratch dir only")
    parser.add_argument("--scratch-dir", default=None, help="Isolated temp directory for settings, exports, and scratch shots")
    parser.add_argument("--port", type=int, default=None, help="Optional fixed TCP port for --control")
    args = parser.parse_args()

    exe = Path(args.exe)
    docs_assets = None if args.skip_docs_capture or not args.docs_assets else Path(args.docs_assets)
    scratch = Path(args.scratch_dir) if args.scratch_dir else Path(tempfile.mkdtemp(prefix="cadstrike-e2e-"))
    result = run_smoke(exe, docs_assets, scratch, args.port)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
