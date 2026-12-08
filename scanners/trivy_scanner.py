
import subprocess
import json
import shutil
from pathlib import Path
import os

def get_trivy_path():

    # Method 1: Search in PATH
    path = shutil.which("trivy")

    if path:
        return path

    # Method 2: Search in Winget packages
    local_appdata = os.getenv("LOCALAPPDATA")

    if local_appdata:

        winget_folder = (
            Path(local_appdata)
            / "Microsoft"
            / "WinGet"
            / "Packages"
        )

        if winget_folder.exists():

            for exe in winget_folder.glob(
                "AquaSecurity.Trivy_*/trivy.exe"
            ):

                if exe.is_file():
                    return str(exe)

    return None


def trivy_scan(project_path):

    project_path = Path(project_path).resolve()

    trivy_path = get_trivy_path()

    # Check Trivy installation
    if not trivy_path:
        return {
            "status": "error",
            "message": "Trivy executable not found"
        }

    # Check project directory
    if not project_path.is_dir():
        return {
            "status": "error",
            "message": "Project folder does not exist"
        }

    command = [
        trivy_path,
        "fs",
        "--scanners", "vuln",
        "--format", "json",
        "--skip-dirs", ".git",
        str(project_path)
    ]

    try:

        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=600
        )

        if process.returncode != 0:
            return {
                "status": "error",
                "message": "Trivy scan failed",
                "details": process.stderr
            }

        data = json.loads(process.stdout)

        vulnerabilities = []

        for result in data.get("Results", []):

            for vuln in result.get("Vulnerabilities") or []:

                vulnerabilities.append({
                    "tool": "Trivy",
                    "target": result.get("Target"),
                    "package": vuln.get("PkgName"),
                    "installed_version": vuln.get("InstalledVersion"),
                    "fixed_version": vuln.get("FixedVersion"),
                    "vulnerability_id": vuln.get("VulnerabilityID"),
                    "severity": vuln.get("Severity"),
                    "title": vuln.get("Title")
                })

        return {
            "status": "completed",
            "tool": "Trivy",
            "total": len(vulnerabilities),
            "vulnerabilities": vulnerabilities
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Scan timeout"
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "Invalid JSON output",
            "details": process.stderr
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
