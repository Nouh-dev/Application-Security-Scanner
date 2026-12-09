
from pathlib import Path
import re


def clean_message(message):
    """Hide possible secrets before displaying messages."""

    message = str(message or "-")

    message = re.sub(
        r"(?i)(hardcoded password:\s*)['\"][^'\"]*['\"]",
        r"\1[REDACTED]",
        message
    )

    message = re.sub(
        r"(?i)((?:password|api[_ -]?key|secret)\s*[:=]\s*)['\"]?[^'\"\s,]+",
        r"\1[REDACTED]",
        message
    )

    return message


def shorten_path(file_path, project_path=None):

    if not file_path:
        return "-"

    if project_path:
        try:
            return str(
                Path(file_path).relative_to(
                    Path(project_path)
                )
            )
        except (ValueError, OSError):
            pass

    return Path(file_path).name


def get_findings(data):

    return (
        data.get("vulnerabilities")
        or data.get("issues")
        or []
    )


def display_scanner(tool_name, data, project_path=None):

    print("\n" + "=" * 55)
    print(f"  {tool_name.upper()}")
    print("=" * 55)

    if data.get("status") != "completed":
        print("Status: Failed")
        print("Message:", data.get("message", "Unknown error"))
        return []

    findings = get_findings(data)

    print("Status: Completed")
    print(f"Total Findings: {len(findings)}")

    if not findings:
        print("\nNo issues detected.")
        return []

    for index, issue in enumerate(findings, start=1):

        rule = (
            issue.get("rule")
            or issue.get("vulnerability_id")
            or issue.get("id")
            or "-"
        )

        severity = str(
            issue.get("severity", "INFO")
        ).upper()

        line = issue.get("line", issue.get("line_number"))
        column = issue.get("column")

        location = str(line) if line is not None else "-"

        if column is not None and line is not None:
            location = f"{line}:{column}"

        file_path = (
            issue.get("file")
            or issue.get("target")
            or issue.get("package")
            or "-"
        )

        file_path = shorten_path(file_path, project_path)

        description = clean_message(
            issue.get("message")
            or issue.get("title")
            or issue.get("description")
            or "-"
        )

        print(f"\nFinding #{index}")
        print(f"  Rule       : {rule}")
        print(f"  Severity   : {severity}")
        print(f"  Location   : {file_path}:{location}")
        print(f"  Description: {description}")

        confidence = issue.get("confidence")
        if confidence:
            print(f"  Confidence : {confidence}")

        installed = issue.get("installed_version")
        if installed:
            print(f"  Installed  : {installed}")

        fixed = issue.get("fixed_version")
        if fixed:
            print(f"  Fixed in   : {fixed}")

    return findings


def display_report(result, project_path=None):

    if result.get("status") in ["error", "cancelled"]:
        print("\nSecureScan:", result.get("message", "Scan cancelled"))
        return

    print("\n")
    print("=" * 55)
    print("                 SECURESCAN v1.0")
    print("           Application Security Scanner")
    print("=" * 55)

    detected = result.get("detected", {})

    if detected:
        print(f"\nPython Files : {detected.get('python_files', 0)}")
        print(f"Other Files  : {detected.get('other_files', 0)}")

    scanners = result.get("results")

    if not isinstance(scanners, dict):
        scanners = {
            result.get("tool", "Scanner"): result
        }

    all_findings = []
    completed = 0
    failed = 0

    for tool_name, scanner_data in scanners.items():

        if scanner_data.get("status") == "completed":
            completed += 1
        else:
            failed += 1

        findings = display_scanner(
            tool_name,
            scanner_data,
            project_path
        )

        all_findings.extend(findings)

    print("\n" + "=" * 55)
    print("                  SCAN SUMMARY")
    print("=" * 55)

    print(f"Total Findings     : {len(all_findings)}")
    print(f"Scanners Completed : {completed}")
    print(f"Scanners Failed    : {failed}")

    print("\nSeverity Summary:")

    severity_counts = {}

    for issue in all_findings:
        severity = str(
            issue.get("severity", "INFO")
        ).upper()

        severity_counts[severity] = (
            severity_counts.get(severity, 0) + 1
        )

    for severity, count in severity_counts.items():
        print(f"  {severity:<12}: {count}")

    print("\nScan report finished.")
    print("=" * 55)
