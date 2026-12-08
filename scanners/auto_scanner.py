
from pathlib import Path
from scanners.bandit_scanner import bandit_scan
from scanners.semgrep_scanner import semgrep_scan
from scanners.ruff_scanner import ruff_scan
from scanners.gitleaks_scanner import gitleaks_scan
from scanners.trivy_scanner import trivy_scan


def auto_scan(project_path):

    project_path = Path(project_path).resolve()

    if not project_path.is_dir():
        return {
            "status": "error",
            "message": "Project folder does not exist"
        }

    python_files = list(project_path.rglob("*.py"))

    other_extensions = {
        ".js", ".jsx", ".ts", ".tsx",
        ".php", ".java", ".cpp", ".c",
        ".cs", ".go", ".rb", ".html",
        ".vue", ".kt", ".swift"
    }

    other_files = [
        file for file in project_path.rglob("*")
        if file.is_file() and file.suffix.lower() in other_extensions
    ]

    results = {}

    # Python files
    if python_files:
        results["bandit"] = bandit_scan(str(project_path))

    # Other languages
    if other_files:
        results["semgrep"] = semgrep_scan(str(project_path))

    results["ruff"] = ruff_scan(str(project_path))

    results["Gitleaks"] = gitleaks_scan(str(project_path))

    
    return {
        "status": "completed",
        "detected": {
            "python_files": len(python_files),
            "other_files": len(other_files)
        },
        "results": results
    }
