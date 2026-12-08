
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from scanners.auto_scanner import auto_scan

def validate_github_url(repo_url):
    parsed = urlparse(repo_url.strip())

    if parsed.scheme != "https":
        raise ValueError("Use an HTTPS GitHub URL.")

    if parsed.hostname != "github.com":
        raise ValueError("Only github.com repositories are supported.")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise ValueError("Invalid GitHub repository URL.")

    owner, repo = parts
    repo = repo.removesuffix(".git")

    if not owner or not repo:
        raise ValueError("Invalid repository name.")

    return owner, repo


def scan_github_repo(repo_url):

    try:
        owner, repo = validate_github_url(repo_url)

        # Create a folder to store downloaded repositories
        project_root = Path(__file__).resolve().parent.parent
        workspace = project_root / "workspace" / "github_repos"
        workspace.mkdir(parents=True, exist_ok=True)

        # Create a unique folder for this download
        destination = Path(
            tempfile.mkdtemp(
                prefix=f"{owner}_{repo}_",
                dir=str(workspace)
            )
        )

        # Download the repository
        command = [
            "git",
            "clone",
            "--depth", "1",
            "--no-tags",
            repo_url,
            str(destination)
        ]

        clone_result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300
        )

        if clone_result.returncode != 0:
            raise RuntimeError(
                clone_result.stderr.strip() or "Git clone failed."
            )

        # Scan the downloaded source code
        results = auto_scan(destination)

        return results

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Repository download timed out."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
