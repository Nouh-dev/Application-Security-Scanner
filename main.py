from scanners.semgrep_github import scan_github_repo
from scanners.auto_scanner import auto_scan
from scanners.semgrep_zip import scan_zip_file
from reports.result import display_report
import json



def main_menu():
    print("""
-----------------------------------
       SECURESCAN v1.0
   Application Security Scanner
-----------------------------------

 [1] Scan Local Project
 [2] Scan GitHub Repository
 [3] Scan ZIP File
 [0] Exit

-----------------------------------
""")

    choice = input(" [?] Select an option: ")

    if choice == "1":
        print("Starting Local Scan...")
        path = input("Enter your project path...")
        result = auto_scan(path)
        display_report(result, path)

    elif choice == "2":
        print("Starting GitHub Scan...")
        url = input("Enter url repo...")
        result = scan_github_repo(url)
        display_report(result, path)

    elif choice == "3":
        print("Starting ZIP Scan...")
        path = input("Enter your project path...")
        result = scan_zip_file(path)
        display_report(result, path)


    elif choice == "0":
        print("Exiting SecureScan...")

    else:
        print("Invalid option!")


main_menu()