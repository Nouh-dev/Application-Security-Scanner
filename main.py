
from scanners.semgrep_github import scan_github_repo
from scanners.auto_scanner import auto_scan
from scanners.semgrep_zip import scan_zip_file
from reports.result import display_report


GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


def main_menu():

    while True:

        print(f"""{GREEN}
--    ███████╗███████╗ ██████╗██╗   ██╗██████╗ ███████╗███████╗ ██████╗ █████╗ ███╗   ██╗
--    ██╔════╝██╔════╝██╔════╝██║   ██║██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗████╗  ██║
--    ███████╗█████╗  ██║     ██║   ██║██████╔╝█████╗  ███████╗██║     ███████║██╔██╗ ██║
--    ╚════██║██╔══╝  ██║     ██║   ██║██╔══██╗██╔══╝  ╚════██║██╔══██╗██║╚██╗██║
--    ███████║███████╗╚██████╗╚██████╔╝██║  ██║███████╗███████║╚██████╗██║  ██║██║ ╚████║
--    ╚══════╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝ ╚═════╝╚═╝  ╚═══╝

------------------------------------------
              SECURESCAN
     Application Security Scanner
------------------------------------------

 [1] Scan Local Project
 [2] Scan GitHub Repository
 [3] Scan ZIP File
 [0] Exit

------------------------------------------
{RESET}""")

        choice = input(f"{GREEN} [?] Select an option: {RESET}").strip()

        if choice == "1":

            print(f"{GREEN}\n[+] Starting Local Scan...{RESET}")
            path = input(f"{GREEN}Enter your project path: {RESET}")

            result = auto_scan(path)

            if result is not None and result.get("total_scans", 0) > 0:
                display_report(result, path)

        elif choice == "2":

            print(f"{GREEN}\n[+] Starting GitHub Scan...{RESET}")
            url = input(f"{GREEN}Enter URL repo: {RESET}")

            result = scan_github_repo(url)

            if result is not None:
                display_report(result, url)

        elif choice == "3":

            print(f"{GREEN}\n[+] Starting ZIP Scan...{RESET}")
            path = input(f"{GREEN}Enter ZIP path: {RESET}")

            result = scan_zip_file(path)

            if result is not None:
                display_report(result, path)

        elif choice == "0":

            print(f"{GREEN}\n[+] Exiting SecureScan...{RESET}")
            break

        else:

            print(f"{RED}\n[!] Invalid option! Try again.{RESET}")


if __name__ == "__main__":
    main_menu()
