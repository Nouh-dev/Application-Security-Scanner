
import subprocess
import json
import sys

def bandit_scan(project_path):

    command = [
        sys.executable,
        "-m",
        "bandit",
        "-r",
        project_path,
        "-f",
        "json"
    ]

    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        data = json.loads(process.stdout)

        vulnerabilities = []

        for issue in data.get("results", []):

            vulnerabilities.append({
                "tool": "Bandit",
                "rule": issue.get("test_id"),
                "severity": issue.get("issue_severity"),
                "confidence": issue.get("issue_confidence"),
                "file": issue.get("filename"),
                "line": issue.get("line_number"),
                "message": issue.get("issue_text")
            })

        return {
            "status": "completed",
            "tool": "Bandit",
            "total": len(vulnerabilities),
            "vulnerabilities": vulnerabilities
        }

    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "Scan timeout"}

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "Bandit returned invalid JSON",
            "details": process.stderr
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}


result = bandit_scan(r"C:\Users\nouhm\OneDrive\Desktop\application securité\scanners\bandit_test.py")

print(json.dumps(result, indent=4, ensure_ascii=False))
