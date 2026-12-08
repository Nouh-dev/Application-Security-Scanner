
import zipfile
import tempfile
import stat

from pathlib import Path
from scanners.auto_scanner import auto_scan


def scan_zip_file(zip_path):

    try:
        zip_path = Path(zip_path).expanduser().resolve()

        # Check ZIP file
        if not zip_path.is_file():
            return {
                "error": "ZIP file does not exist",
                "path": str(zip_path)
            }

        if not zipfile.is_zipfile(zip_path):
            return {
                "error": "Invalid ZIP file"
            }

        # Create workspace
        project_root = Path(__file__).resolve().parent.parent

        workspace = project_root / "workspace" / "zip_projects"
        workspace.mkdir(parents=True, exist_ok=True)

        destination = Path(
            tempfile.mkdtemp(
                prefix="zip_project_",
                dir=str(workspace)
            )
        )

        # Extract ZIP safely
        with zipfile.ZipFile(zip_path, "r") as archive:

            members = archive.infolist()

            if len(members) > 10000:
                return {"error": "Too many files in ZIP"}

            total_size = sum(item.file_size for item in members)

            if total_size > 500 * 1024 * 1024:
                return {"error": "ZIP extraction size limit exceeded"}

            for item in members:

                target = (destination / item.filename).resolve()

                if not target.is_relative_to(destination.resolve()):
                    return {"error": "Unsafe ZIP file path detected"}

                # Reject symbolic links
                if stat.S_ISLNK(item.external_attr >> 16):
                    return {"error": "Symbolic links are not allowed"}

            archive.extractall(destination)

        # Run Semgrep
        results = auto_scan(destination)

        return results

    except zipfile.BadZipFile:
        return {"error": "Corrupted ZIP file"}

    except Exception as e:
        return {
            "error": str(e)
        }
