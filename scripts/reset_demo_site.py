"""Restore or verify the ERP half of the demo on the selected Frappe site."""
import argparse
from contextlib import contextmanager
import fcntl
import gzip
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

import frappe


@contextmanager
def replace_attachments(site_path):
    moved = []
    with TemporaryDirectory(prefix="demo-reset-", dir=site_path / "private") as temporary:
        try:
            for area in ("public", "private"):
                directory = site_path / area / "files"
                previous = Path(temporary) / area
                if directory.exists():
                    directory.rename(previous)
                moved.append((directory, previous))
                directory.mkdir(parents=True, exist_ok=True)
            yield
        except Exception:
            for directory, previous in reversed(moved):
                if directory.exists():
                    shutil.rmtree(directory)
                if previous.exists():
                    previous.rename(directory)
            raise


def restore(site, snapshot, password):
    database = snapshot / "database.sql.gz"
    public = snapshot / "files.tar"
    private = snapshot / "private-files.tar"
    with gzip.open(database, "rb") as dump:
        while dump.read(1024 * 1024):
            pass
    for archive in (public, private):
        with tarfile.open(archive) as files:
            files.getmembers()

    site_path = Path(site)
    if not (site_path / "site_config.json").is_file():
        raise ValueError(f"Site {site} does not exist")
    bench = ["bench", "--site", site]
    with (site_path / "private" / ".demo-reset.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(f">>> Backing up the current site to {site_path}/private/backups", flush=True)
        subprocess.run([*bench, "backup", "--with-files", "--ignore-backup-conf"], check=True)
        with replace_attachments(site_path):
            subprocess.run([
                *bench, "restore", str(database), "--mariadb-root-password", password,
                "--force", "--with-public-files", str(public), "--with-private-files", str(private),
            ], check=True)
        subprocess.run([*bench, "migrate"], check=True)
        for filename in ("seed_trade_cases_and_costing.py", "run_demo_scenarios.py", "prepare_demo_data.py"):
            script = Path(__file__).with_name(filename)
            subprocess.run([sys.executable, str(script)], check=True, env={**os.environ, "FRAPPE_SITE_NAME": site})
        subprocess.run([*bench, "clear-cache"], check=True)
        verify(site)


def verify(site):
    frappe.init(site=site)
    try:
        frappe.connect()
        frappe.set_user("Administrator")
        from logistics_wizard.costing_engine.operations import lcv_state

        broken = []
        documents = frappe.get_all("Trade Document", filters={"file_url": ["is", "set"]}, pluck="file_url")
        for url in documents:
            if url.startswith("/private/files/"):
                path = Path(frappe.get_site_path(url.lstrip("/")))
            elif url.startswith("/files/"):
                path = Path(frappe.get_site_path("public", url.lstrip("/")))
            else:
                continue
            if not path.is_file():
                broken.append(url)
        if broken:
            raise ValueError(f"Missing demo attachments ({len(broken)}): {', '.join(broken[:5])}")

        apple_name = frappe.db.get_value("Trade Cost Sheet", {"trade_case": "TC-2026-00001"}, "name")
        apple = frappe.get_doc("Trade Cost Sheet", apple_name)
        if not lcv_state(apple)["stock_cost_effective"]:
            raise ValueError("The Apple demo LCV is missing or has not applied landed costs")
        discrepancy = frappe.db.get_value(
            "Trade Warehouse Receipt", {"trade_case": "IMP-2026-0003"},
            ["expected_qty", "received_qty", "missing_qty", "damaged_qty", "receiving_status"], as_dict=True,
        )
        if not discrepancy or (
            discrepancy.expected_qty, discrepancy.received_qty, discrepancy.missing_qty,
            discrepancy.damaged_qty, discrepancy.receiving_status,
        ) != (1000, 985, 15, 10, "DISCREPANCY"):
            raise ValueError("The Busan warehouse demo is missing its original discrepancy")

        for title in ("[DEMO-S1]", "[DEMO-S2]", "[DEMO-S3]", "[DEMO-S4]", "[DEMO-S5]", "[DEMO-S6]", "[DEMO-S7]"):
            if not frappe.db.exists("Trade Case", {"case_title": ["like", f"{title}%"]}):
                raise ValueError(f"Missing demo scenario {title}")
        print(f">>> Verified {frappe.db.count('Trade Case')} cases and {len(documents)} linked documents.")
        print(f">>> Apple LCV {apple.landed_cost_voucher} is applied. The Busan discrepancy is open.")
    finally:
        frappe.destroy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("site")
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--db-root-password", default="admin")
    options = parser.parse_args()
    try:
        if options.snapshot:
            restore(options.site, options.snapshot, options.db_root_password)
        else:
            verify(options.site)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Demo ERP restore step exited with status {exc.returncode}. See the command output above.") from None
