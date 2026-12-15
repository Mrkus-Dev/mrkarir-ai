#!/usr/bin/env python3
"""Read-only local STB audit. No installation, network uploads or service changes."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

SSD = Path("/srv/mrk-ssd")
STATE = SSD / "ai-headquarters/persistence"

def query(*args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=12)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def backup_status(verify):
    receipt = STATE / "verified-emmc.json"
    if not receipt.is_file():
        return {"status": "receipt_missing", "note": "Other backups may exist; completeness unknown."}
    try:
        data = json.loads(receipt.read_text())
        images = data["images"]
        expected = {"mmcblk2.img.gz", "mmcblk2boot0.img.gz", "mmcblk2boot1.img.gz"}
        if {Path(i["path"]).name for i in images} != expected or len(images) != 3:
            return {"status": "receipt_incomplete_or_device_changed"}
        checks = []
        for item in images:
            p = Path(item["path"])
            if not p.resolve().is_relative_to(SSD.resolve()):
                return {"status": "unexpected_backup_path"}
            exists = p.is_file()
            checksum = None
            if verify and exists:
                checksum = digest(p) == item["compressed_sha256"]
            checks.append({"file": p.name, "exists": exists,
                           "bytes": p.stat().st_size if exists else None,
                           "compressed_checksum_ok": checksum})
        complete = all(c["exists"] for c in checks)
        verified = complete and verify and all(c["compressed_checksum_ok"] for c in checks)
        return {"status": "compressed_checksums_match" if verified else
                          "missing_image" if not complete else
                          "checksum_mismatch" if verify else "present_not_rehashed",
                "images": checks, "restore_test": "not_performed"}
    except (OSError, ValueError, KeyError, TypeError):
        return {"status": "receipt_invalid_or_unreadable"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-backup", action="store_true",
                        help="Rehash backup archives; substantial local disk I/O")
    args = parser.parse_args()
    mounted = query("mountpoint", "-q", str(SSD)) is not None
    report = {
        "timezone": query("timedatectl", "show", "-p", "Timezone", "--value"),
        "ntp_synchronized": query("timedatectl", "show", "-p", "NTPSynchronized", "--value"),
        "disks": query("lsblk", "-o", "NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS"),
        "root": query("findmnt", "-n", "-o", "SOURCE,FSTYPE", "/"),
        "ssd_mounted": mounted,
        "ssd_free_bytes": shutil.disk_usage(SSD).free if mounted else None,
        "docker_mount": query("findmnt", "-n", "-o", "SOURCE,FSTYPE", "-T", "/var/lib/docker"),
        "containerd_mount": query("findmnt", "-n", "-o", "SOURCE,FSTYPE", "-T", "/var/lib/containerd"),
        "swap": query("swapon", "--show"),
        "memory": query("free", "-m"),
        "services": {
            s: {"active": query("systemctl", "show", s, "-p", "ActiveState", "--value"),
                "enabled": query("systemctl", "show", s, "-p", "UnitFileState", "--value")}
            for s in ("docker.service", "cloudflared.service", "mrkx-hq.service", "hermes.service")
        },
        "containers": query("docker", "ps", "-a", "--format", "{{.Names}} | {{.Status}}"),
        "n8n_health": query("curl", "-fsS", "--max-time", "5", "http://127.0.0.1:5678/healthz"),
        "hermes_cli_present": shutil.which("hermes") is not None,
        "backup": backup_status(args.verify_backup) if mounted else {"status": "ssd_not_mounted"},
        "notes": ["No secrets, environment values, or service command lines collected.",
                  "Backup receipt and compressed checksums do not prove restore success.",
                  "This audit does not validate API credentials or modify local data."]
    }
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
