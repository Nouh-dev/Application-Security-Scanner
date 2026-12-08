
import subprocess
import json
import sys
import sysconfig
from pathlib import Path


def get_semgrep_path():

    # Ila kan programme EXE
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS)
        bundled_path = base_path / "tools" / "semgrep" / "semgrep.exe"

        if bundled_path.exists():
            return bundled_path

    scripts_path = Path(sysconfig.get_path("scripts"))

    return scripts_path / "semgrep.exe"


def semgrep_scan(project_path):

    semgrep_path = get_semgrep_path()
    project_path = Path(project_path).resolve()

    # Vérification Semgrep
    if not semgrep_path.is_file():
        return {
            "error": "Semgrep executable not found",
            "path": str(semgrep_path)
        }

    # Vérification du projet
    if not project_path.is_dir():
        return {
            "error": "Project folder does not exist",
            "path": str(project_path)
        }

    # Commande Semgrep
    command = [
        str(semgrep_path),
        "scan",
        "--config", "auto",
        "--json",
        "--no-git-ignore",
        str(project_path)
    ]

    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        if not process.stdout.strip():
            return {
                "error": "Semgrep returned no JSON output",
                "details": process.stderr,
                "return_code": process.returncode
            }

        data = json.loads(process.stdout)

        vulnerabilities = []

        for find in data.get("results", []):

            extra = find.get("extra", {})

            vulnerabilities.append({
                "rule": find.get("check_id"),
                "severity": extra.get("severity"),
                "file": find.get("path"),
                "line": find.get("start", {}).get("line"),
                "message": extra.get("message")
            })

        return {
            "status": "completed",
            "total": len(vulnerabilities),
            "vulnerabilities": vulnerabilities
        }

    except subprocess.TimeoutExpired:
        return {"error": "Scan timeout"}

    except json.JSONDecodeError as e:
        return {
            "error": "Invalid JSON response",
            "details": str(e)
        }

    except Exception as e:
        return {
            "error": str(e)
        }


if __name__ == "__main__":

    result = semgrep_scan(
        r"C:\Users\nouhm\OneDrive\Documents\rapport de stage\project"
    )

    print(json.dumps(result, indent=4, ensure_ascii=False))
