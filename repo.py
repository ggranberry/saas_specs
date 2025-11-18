#!/usr/bin/env python3
"""
Git Repository Code Updater

Clones a git repository and generates updates to non-test Python files.

Requirements:
    pip install gitpython
"""

import argparse
import sys
from pathlib import Path
from typing import List
from model import Model
from prompt import generate_prompt
from deepseek import query_deepseek

import git
from git import Repo


class GitRepoUpdater:
    def __init__(
        self,
        git_url: str,
        context: dict[str, str],
        model : Model,
        target_dir: str = "cloned_repos",
    ):
        self.git_url = git_url
        self.target_dir = Path(target_dir)
        self.repo_name = self._extract_repo_name()
        self.repo_path = self.target_dir / self.repo_name
        self.repo = None

    def _extract_repo_name(self) -> str:
        """Extract repository name from git URL."""
        name = self.git_url.rstrip("/").split("/")[-1]
        if name.endswith(".git"):
            name = name[:-4]
        return name

    def clone_repository(self) -> bool:
        """Clone or update the git repository."""
        try:
            self.target_dir.mkdir(parents=True, exist_ok=True)

            if self.repo_path.exists():
                print(f"Repository already exists at {self.repo_path}")
                self.repo = Repo(self.repo_path)

                response = input("Pull latest changes? (y/n): ").lower()
                if response == "y":
                    print("Pulling latest changes...")
                    origin = self.repo.remotes.origin
                    origin.pull()
                    print("Successfully pulled latest changes")
                return True

            print(f"Cloning repository from {self.git_url}...")
            self.repo = Repo.clone_from(self.git_url, self.repo_path)
            print(f"Successfully cloned to {self.repo_path}")
            return True

        except git.GitCommandError as e:
            print(f"Git error: {e}")
            return False
        except Exception as e:
            print(f"Unexpected error: {e}")
            return False

    def find_python_files(self) -> List[Path]:
        """Find all non-test Python files in the repository."""
        python_files = []

        for py_file in self.repo_path.rglob("*.py"):
            # Skip test files
            if self._is_test_file(py_file):
                continue

            # Skip virtual environments and common ignore directories
            if any(
                part in [".venv", "venv", "__pycache__", ".git", "node_modules"]
                for part in py_file.parts
            ):
                continue

            python_files.append(py_file)

        return python_files

    def _is_test_file(self, file_path: Path) -> bool:
        """Determine if a file is a test file."""
        name = file_path.name.lower()
        parent = file_path.parent.name.lower()

        # Common test file patterns
        test_patterns = [
            name.startswith("test_"),
            name.endswith("_test.py"),
            name == "test.py",
            "test" in parent and parent in ["tests", "test", "testing"],
        ]

        return any(test_patterns)

    def generate_updates(self, python_files: List[Path]) -> None:
        """Generate updates for Python files."""
        print(f"\nFound {len(python_files)} non-test Python files")
        print("\nGenerating updates...\n")

        for file_path in python_files:
            relative_path = file_path.relative_to(self.repo_path)
            print(f"Processing: {relative_path}")

            try:
                content = file_path.read_text(encoding="utf-8")
                updated_content = self._add_specification(content)

                # Optionally write back (uncomment if you want to apply changes)
                # file_path.write_text(updated_content, encoding='utf-8')

                print(
                    f"  ✓ Analyzed ({len(content)} chars -> {len(updated_content)} chars)"
                )

            except Exception as e:
                print(f"  ✗ Error processing file: {e}")

    def _add_specification(self, content: str) -> str:
        """
        Given the content of a python file, generate crosshair specifications
        """

        return content

    def create_summary(self, python_files: List[Path]) -> None:
        """Create a summary of the repository."""
        print("\n" + "=" * 60)
        print("REPOSITORY SUMMARY")
        print("=" * 60)
        print(f"Location: {self.repo_path}")
        print(f"Total Python files (non-test): {len(python_files)}")

        if self.repo:
            try:
                print(f"Current branch: {self.repo.active_branch.name}")
                print(f"Latest commit: {self.repo.head.commit.hexsha[:8]}")
            except:
                pass

        # Group by directory
        dirs = {}
        for f in python_files:
            dir_name = f.parent.relative_to(self.repo_path)
            dirs[dir_name] = dirs.get(dir_name, 0) + 1

        print(f"\nFiles by directory:")
        for dir_name, count in sorted(dirs.items()):
            print(f"  {dir_name or '.'}: {count} files")


def main():
    parser = argparse.ArgumentParser(
        description="Clone a git repository and update Python files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://github.com/user/repo.git
  %(prog)s git@github.com:user/repo.git --target custom_dir
        """,
    )

    parser.add_argument("git_url", help="Git repository URL (HTTPS or SSH)")

    parser.add_argument(
        "--target",
        default="cloned_repos",
        help="Target directory for cloning (default: cloned_repos)",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be updated without making changes",
    )

    args = parser.parse_args()

    model = Model(generate_prompt, {}, query_deepseek)
    updater = GitRepoUpdater(git_url=args.git_url, context={}, model= model)

    # Clone repository
    if not updater.clone_repository():
        sys.exit(1)

    # Find Python files
    python_files = updater.find_python_files()

    if not python_files:
        print("No non-test Python files found in repository")
        sys.exit(0)

    # Generate updates
    updater.generate_updates(python_files)

    # Show summary
    updater.create_summary(python_files)

    print(f"\n{'Dry run complete' if args.dry_run else 'Update complete'}!")


if __name__ == "__main__":
    main()
