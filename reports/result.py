
from pathlib import Path
from rich.text import Text
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box


console = Console()


def get_severity_style(severity):
    severity = str(severity).upper()

    styles = {
        "CRITICAL": "bold white on red",
        "HIGH": "bold red",
        "ERROR": "bold red",
        "MEDIUM": "bold yellow",
        "WARNING": "yellow",
        "LOW": "green",
        "INFO": "cyan",
    }

    return styles.get(severity, "white")


def get_findings(data):
    """Get findings from a scanner result."""

    return data.get(
        "vulnerabilities",
        data.get("issues", [])
    )



def display_scanner_table(tool_name, data, project_path=None):

    status = data.get("status", "unknown")

    if status != "completed":
        console.print(
            f"[bold red]{tool_name}: Scanner failed[/bold red]"
        )
        return []

    findings = data.get(
        "vulnerabilities",
        data.get("issues", [])
    )

    console.print()
    console.print(
        f"[bold cyan]{tool_name}[/bold cyan] "
        f"[dim]({len(findings)} findings)[/dim]"
    )

    if not findings:
        console.print("[green]No issues detected.[/green]")
        return []

    table = Table(
        box=box.ROUNDED,
        show_lines=True,
        expand=True
    )

    table.add_column("N°", width=4, justify="center")
    table.add_column("Rule / CVE", max_width=27)
    table.add_column("Severity", width=11)
    table.add_column("Location", width=10)
    table.add_column("Details", ratio=1, overflow="fold")

    for index, issue in enumerate(findings, start=1):

        rule = str(
            issue.get("rule")
            or issue.get("vulnerability_id")
            or "-"
        )

        severity = str(
            issue.get("severity", "INFO")
        ).upper()

        line = issue.get("line", issue.get("line_number"))
        column = issue.get("column")

        if line is None:
            location = "-"
        elif column is not None:
            location = f"{line}:{column}"
        else:
            location = str(line)

        file_path = (
            issue.get("file")
            or issue.get("target")
            or issue.get("package")
            or "-"
        )

        # Shorten the file path
        if project_path and file_path != "-":
            try:
                file_path = str(
                    Path(file_path).relative_to(
                        Path(project_path)
                    )
                )
            except (ValueError, OSError):
                file_path = Path(file_path).name

        elif file_path != "-":
            file_path = Path(file_path).name

        description = str(
            issue.get("message")
            or issue.get("title")
            or "-"
        )

        # Hide possible hardcoded secrets in messages
        import re

        description = re.sub(
            r"(?i)(hardcoded password:\s*)['\"][^'\"]*['\"]",
            r"\1[REDACTED]",
            description
        )

        description = re.sub(
            r"(?i)((?:password|api[_ -]?key|secret)\s*[:=]\s*)['\"]?[^'\"\s,]+",
            r"\1[REDACTED]",
            description
        )

        details = Text()
        details.append("File: ", style="bold")
        details.append(str(file_path))
        details.append("\n")

        details.append("Description: ", style="bold")
        details.append(description)

        # Optional information for different scanners
        confidence = issue.get("confidence")
        if confidence:
            details.append("\n")
            details.append("Confidence: ", style="bold")
            details.append(str(confidence))

        package_version = issue.get("installed_version")
        if package_version:
            details.append("\n")
            details.append("Installed: ", style="bold")
            details.append(str(package_version))

        fixed_version = issue.get("fixed_version")
        if fixed_version:
            details.append("\n")
            details.append("Fixed in: ", style="bold")
            details.append(str(fixed_version))

        severity_text = Text(
            severity,
            style=get_severity_style(severity)
        )

        table.add_row(
            str(index),
            Text(rule),
            severity_text,
            str(location),
            details
        )

    console.print(table)

    return findings


def display_report(result, project_path=None):

    console.clear()

    console.print(
        Panel(
            "[bold cyan]SECURESCAN v1.0[/bold cyan]\n"
            "[white]Application Security Scanner[/white]",
            border_style="cyan",
            padding=(1, 2)
        )
    )

    # Support automatic scan results and single scanner results
    scanner_results = result.get("results")

    if isinstance(scanner_results, dict):
        detected = result.get("detected", {})

        console.print(
            f"\n[bold]Python files:[/bold] "
            f"{detected.get('python_files', '-')}"
            f"   [bold]Other files:[/bold] "
            f"{detected.get('other_files', '-')}"
        )

        scanners = scanner_results

    else:
        tool_name = result.get("tool", "Scanner")
        scanners = {tool_name: result}

    all_findings = []
    successful_scanners = 0
    failed_scanners = 0

    # Display each scanner
    for tool_name, scanner_data in scanners.items():

        if scanner_data.get("status") == "completed":
            successful_scanners += 1
        else:
            failed_scanners += 1

        findings = display_scanner_table(
            tool_name,
            scanner_data,
            project_path
        )
        all_findings.extend(findings)

    # Severity summary
    severity_counts = {}

    for issue in all_findings:
        severity = str(
            issue.get("severity", "INFO")
        ).upper()

        severity_counts[severity] = (
            severity_counts.get(severity, 0) + 1
        )

    summary = Table(
        title="SCAN SUMMARY",
        box=box.ROUNDED,
        expand=True
    )

    summary.add_column("Metric")
    summary.add_column("Value", justify="center")

    summary.add_row("Total Findings", str(len(all_findings)))
    summary.add_row("Scanners Completed", str(successful_scanners))
    summary.add_row("Scanners Failed", str(failed_scanners))

    for severity in [
        "CRITICAL",
        "HIGH",
        "ERROR",
        "MEDIUM",
        "WARNING",
        "LOW",
        "INFO"
    ]:
        count = severity_counts.get(severity, 0)

        if count:
            style = get_severity_style(severity)

            summary.add_row(
                f"[{style}]{severity}[/{style}]",
                str(count)
            )

    console.print()
    console.print(summary)

    console.print(
        Panel(
            "[bold green]Scan report finished.[/bold green]",
            border_style="green"
        )
    )
