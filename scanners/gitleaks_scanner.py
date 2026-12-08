
import subprocess
import json
import shutil
from pathlib import Path



import shutil
import os
from pathlib import Path


def get_gitleaks_path():

    # Method 1: Search in PATH
    path = shutil.which("gitleaks")

    if path:
        return path

    # Method 2: Search in Winget directory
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
                "Gitleaks.Gitleaks_* /gitleaks.exe".replace(" ", "")
            ):
                if exe.is_file():
                    return str(exe)

    # Not found
    return None

def gitleaks_scan(project_path):

    project_path = Path(project_path).resolve()

    gitleaks_path = get_gitleaks_path()

    if not gitleaks_path:
        return {
            "status": "error",
            "message": "Gitleaks executable not found"
        }

    if not project_path.is_dir():
        return {
            "status": "error",
            "message": "Project folder does not exist"
        }

    command = [
        gitleaks_path,
        "dir",
        str(project_path),
        "--report-format",
        "json",
        "--report-path",
        "-"
    ]

    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        if process.returncode not in (0, 1):
            return {
                "status": "error",
                "message": "Gitleaks scan failed",
                "details": process.stderr
            }

        data = json.loads(process.stdout or "[]")

        vulnerabilities = []

        for issue in data:

            vulnerabilities.append({
                "tool": "Gitleaks",
                "rule": issue.get("RuleID"),
                "file": issue.get("File"),
                "line": issue.get("StartLine"),
                "message": "Potential secret detected",
                "severity": "HIGH"
            })

        return {
            "status": "completed",
            "tool": "Gitleaks",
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
