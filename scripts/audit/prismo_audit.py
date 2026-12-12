#!/usr/bin/env python3

import subprocess
import shutil
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.1.0"
REPO = Path("/opt/prismo-repo")
HEALTH = Path("/opt/prismo-health")


def section(title):
    print()
    print("=" * 65)
    print(title)
    print("=" * 65)


def run(title, command, timeout=30):
    print(f"\n--- {title} ---")

    if not shutil.which(command[0]):
        print("[UNAVAILABLE] Command not installed")
        return

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if result.returncode == 0:
            print(result.stdout.strip() or "[OK] No output")
        else:
            print(f"[FAILED] Exit code: {result.returncode}")

    except subprocess.TimeoutExpired:
        print("[TIMEOUT] Check exceeded time limit")

    except Exception as exc:
        print(f"[ERROR] {type(exc).__name__}")


def check_path(path):
    status = "PRESENT" if path.exists() else "NOT FOUND"
    print(f"[{status}] {path}")


def main():
    print("=" * 65)
    print("PRISMO SYSTEM AUDIT")
    print("=" * 65)
    print(f"Audit version: {VERSION}")
    print(f"Generated: {datetime.now(timezone.utc).isoformat()}")
    print("Mode: Read-only inventory")

    section("01 - SYSTEM")

    run("Hostname", ["hostname"])
    run("Operating system", ["lsb_release", "-ds"])
    run("Kernel", ["uname", "-r"])
    run("Uptime", ["uptime", "-p"])

    section("02 - HARDWARE")

    run("Processor", [
        "lscpu", "-e=CPU,SOCKET,CORE,ONLINE"
    ])

    run("Memory", ["free", "-h"])

    run("NVIDIA GPUs", [
        "nvidia-smi",
        "--query-gpu=name,driver_version,memory.total,"
        "temperature.gpu,power.draw,utilization.gpu",
        "--format=csv"
    ])

    section("03 - STORAGE")

    run("Storage devices", [
        "lsblk", "-o",
        "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS"
    ])

    run("Storage utilization", [
        "df", "-h", "/", "/srv/ai", "/srv/ai-data"
    ])

    run("AI storage mount", [
        "findmnt", "--mountpoint", "/srv/ai"
    ])

    run("Data storage mount", [
        "findmnt", "--mountpoint", "/srv/ai-data"
    ])

    section("04 - NETWORK")

    run("Network interfaces", [
        "ip", "-br", "link"
    ])

    run("Listening ports", [
        "ss", "-tuln"
    ])

    section("05 - DOCKER SERVICES")

    run("Docker version", ["docker", "--version"])

    run("Compose version", [
        "docker", "compose", "version"
    ])

    run("Containers", [
        "docker", "ps", "-a",
        "--format",
        "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
    ])

    run("Persistent storage", [
        "docker", "inspect",
        "ollama", "prismo-postgres", "prismo-qdrant",
        "--format",
        "{{.Name}}{{range .Mounts}} "
        "{{.Source}} -> {{.Destination}}{{end}}"
    ])

    section("06 - AI CAPABILITIES")

    run("Installed Ollama models", [
        "docker", "exec", "ollama", "ollama", "list"
    ])

    run("Loaded Ollama models", [
        "docker", "exec", "ollama", "ollama", "ps"
    ])

    section("07 - HEALTH DATABASE")

    run("PostgreSQL readiness", [
        "docker", "exec", "prismo-postgres",
        "pg_isready", "-U", "prismo",
        "-d", "prismo_health"
    ])

    run("Health database tables", [
        "docker", "exec", "prismo-postgres",
        "psql", "-X", "-U", "prismo",
        "-d", "prismo_health",
        "-v", "ON_ERROR_STOP=1",
        "-c",
        """
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema IN (
            'raw', 'core', 'analytics',
            'synthetic', 'ai', 'audit', 'reference'
        )
        AND table_type = 'BASE TABLE'
        ORDER BY table_schema, table_name;
        """
    ])

    run("Health pipeline record counts", [
        "docker", "exec", "prismo-postgres",
        "psql", "-X", "-U", "prismo",
        "-d", "prismo_health",
        "-v", "ON_ERROR_STOP=1",
        "-c",
        """
        SELECT 'Completed imports' AS dataset, COUNT(*) AS records
        FROM raw.import_batches
        WHERE import_status = 'completed'

        UNION ALL

        SELECT 'Raw Dexcom', COUNT(*)
        FROM raw.dexcom_records

        UNION ALL

        SELECT 'Raw CGM', COUNT(*)
        FROM raw.cgm_readings

        UNION ALL

        SELECT 'Core observations', COUNT(*)
        FROM core.glucose_observations

        UNION ALL

        SELECT 'Daily analytics', COUNT(*)
        FROM analytics.daily_glucose_metrics;
        """
    ])

    section("08 - HEALTH SOFTWARE")

    paths = [
        HEALTH / "importers/dexcom_import.py",
        HEALTH / "importers/inspect_dexcom.py",
        HEALTH / "normalizers/normalize_glucose.py",
        HEALTH / "analytics/calculate_daily_glucose.py",
        HEALTH / "venv/bin/python"
    ]

    for path in paths:
        check_path(path)

    run("Python dependencies", [
        str(HEALTH / "venv/bin/python"),
        "-m", "pip", "list"
    ])

    section("09 - DEVELOPMENT")

    run("Git branch", [
        "git", "-C", str(REPO), "branch", "--show-current"
    ])

    run("Current commit", [
        "git", "-C", str(REPO), "log", "-1", "--oneline"
    ])

    run("Repository status", [
        "git", "-C", str(REPO), "status", "--short"
    ])

    section("10 - RECOVERY")

    print("[NOT VERIFIED] Database backups")
    print("[NOT VERIFIED] Source data backups")
    print("[NOT VERIFIED] Disaster recovery test")

    section("AUDIT COMPLETE")

    print("Inventory collected.")
    print("This report does not certify overall system health.")
    print("Review failed, unavailable and unverified checks.")


if __name__ == "__main__":
    main()
