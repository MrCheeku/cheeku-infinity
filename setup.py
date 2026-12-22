"""Setuptools build hooks for bundled CHEEKU INFINITY workspace documentation."""
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildPyWithWorkspaceDocs(build_py):
    """Copy the repository's workspace guides into the installed Python package."""

    def run(self):
        super().run()
        source = Path(__file__).parent / "projects"
        destination = Path(self.build_lib) / "cheeku_infinity" / "projects"
        if not source.is_dir():
            raise RuntimeError(f"Workspace documentation directory is missing: {source}")

        destination.parent.mkdir(parents=True, exist_ok=True)
        copied = self.copy_tree(str(source), str(destination), preserve_symlinks=1)
        if any(Path(path).is_symlink() for path in copied):
            raise RuntimeError("Workspace documentation must not contain symbolic links.")
        self.workspace_docs_outputs = copied

    def get_outputs(self, include_bytecode=1):
        outputs = super().get_outputs(include_bytecode)
        extra = getattr(self, "workspace_docs_outputs", [])
        return outputs + [path for path in extra if path not in outputs]


setup(cmdclass={"build_py": BuildPyWithWorkspaceDocs})
