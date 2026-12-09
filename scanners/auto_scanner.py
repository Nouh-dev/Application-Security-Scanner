
from pathlib import Path

from scanners.bandit_scanner import bandit_scan
from scanners.semgrep_scanner import semgrep_scan
from scanners.ruff_scanner import ruff_scan
from scanners.gitleaks_scanner import gitleaks_scan

GREEN = "\033[92m"
RESET = "\033[0m"

def select_scan_mode():

    print(f"""{GREEN}
-------------------------------------------------
              SECURESCAN SCAN MODE
-------------------------------------------------

 [1] Full Scan
     Run all security and code analysis tools

 [2] Vulnerability Scan
     Detect security vulnerabilities and secrets

 [3] Python Code Analysis
     Detect errors and code quality issues in Python

 [4] Back
     Return to previous menu

 [0] exit

================================================
{RESET}""")

    while True:

        choice = input(f" {GREEN}[?] Select scan mode: {RESET}").strip()

        if choice in ["0", "1", "2", "3","4"]:
            return choice

        print(f"{GREEN}[!] Invalid choice. Try again.{RESET}")



def auto_scan(project_path):

    project_path = Path(project_path).resolve()

    if not project_path.is_dir():
        return {
            "status": "error",
            "message": "Project folder does not exist"
        }

    python_files = list(project_path.rglob("*.py"))

    code_extensions = {
        ".js", ".jsx", ".ts", ".tsx",
        ".php", ".java", ".cpp", ".c",
        ".cs", ".go", ".rb", ".html",
        ".vue", ".kt", ".swift"
    }

    other_files = [
        file for file in project_path.rglob("*")
        if file.is_file() and file.suffix.lower() in code_extensions
    ]

    print(f"\n{GREEN}[+] Project detected{RESET}")
    print(f"{GREEN}[+] Python files: {len(python_files)}{RESET}")
    print(f"{GREEN}[+] Other code files: {len(other_files)}{RESET}")

    mode_names = {
        "1": "Full Scan",
        "2": "Vulnerability Scan",
        "3": "Python Code Analysis"
    }

    # Keep all scan results
    all_results = []

    while True:

        mode = select_scan_mode()

        if mode == "0":
            print(f"\n{GREEN}[+] Returning to main menu...{RESET}")
            return None

        results = {}

        if mode == "1":

            print(f"\n{GREEN}[+] Starting Full Security Scan...{RESET}")

            if python_files:
                print(f"\n{GREEN}[+] Running Bandit...{RESET}")
                results["bandit"] = bandit_scan(str(project_path))

            elif python_files or other_files:
                print(f"\n{GREEN}[+] Running Semgrep...{RESET}")
                results["semgrep"] = semgrep_scan(str(project_path))

            elif python_files:
                print(f"\n{GREEN}[+] Running Ruff...{RESET}")
                results["ruff"] = ruff_scan(str(project_path))

            print(f"\n{GREEN}[+] Running Gitleaks...{RESET}")
            results["Gitleaks"] = gitleaks_scan(str(project_path))

        elif mode == "2":

            print(f"\n{GREEN}[+] Starting Vulnerability Scan...{RESET}")

            if python_files:
                print(f"\n{GREEN}[+] Running Bandit...{RESET}")
                results["bandit"] = bandit_scan(str(project_path))

            if python_files or other_files:
                print(f"\n{GREEN}[+] Running Semgrep...{RESET}")
                results["semgrep"] = semgrep_scan(str(project_path))

            print(f"\n{GREEN}[+] Running Gitleaks...{RESET}")
            results["Gitleaks"] = gitleaks_scan(str(project_path))

        elif mode == "3":

            print(f"\n{GREEN}[+] Starting Python Code Analysis...{RESET}")

            if not python_files:
                print(f"\n{GREEN}[!] No Python files found.{RESET}")
                continue

            print(f"\n{GREEN}[+] Running Ruff...{RESET}")
            results["ruff"] = ruff_scan(str(project_path))

        elif mode == "4":
            print("\n[+] Returning to previous menu...")
            return None
        
        # Save current scan
        scan_result = {
            "status": "completed",
            "mode": mode_names[mode],
            "detected": {
                "python_files": len(python_files),
                "other_files": len(other_files)
            },
            "results": results
        }

        all_results.append(scan_result)

        # Display current scan result
        from reports.result import display_report
        display_report(scan_result, str(project_path))

        print(f"\n{GREEN}[+] Scan completed.{RESET}")
        print(f"{GREEN}[+] You can choose another scan mode.{RESET}")

    return {
        "status": "completed",
        "project": str(project_path),
        "total_scans": len(all_results),
        "scans": all_results
    }
