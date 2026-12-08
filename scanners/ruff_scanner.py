
import subprocess
import json
import sys
from pathlib import Path


def ruff_scan(project_path):

    project_path = Path(project_path).resolve()

    if not project_path.is_dir():
        return {
            "status": "error",
            "message": "Project folder does not exist"
        }

    command = [
        sys.executable,
        "-m",
        "ruff",
        "check",
        "--output-format",
        "json",
        str(project_path)
    ]

    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        issues = json.loads(process.stdout)

        results = []

        for issue in issues:
            results.append({
                "tool": "Ruff",
                "rule": issue.get("code"),
                "severity": "INFO",
                "file": issue.get("filename"),
                "line": issue.get("location", {}).get("row"),
                "column": issue.get("location", {}).get("column"),
                "message": issue.get("message")
            })

        return {
            "status": "completed",
            "tool": "Ruff",
            "total": len(results),
            "issues": results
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
