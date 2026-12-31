#!/usr/bin/python3
"""Install symbolic links to files in this repository.

Maintain compatibility with the system Python on Debian stable. Today that is
Python 3.13 on Debian 13, trixie.
"""

# bin/install.py
# Copyright 2025 Keith Maxwell
# SPDX-License-Identifier: MPL-2.0

# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

from os.path import relpath
from pathlib import Path
from subprocess import run

HOME = Path.home()

SPECIFICATIONS: list[tuple[str] | tuple[str, str]] = [
    ("~/.config/adf/dll.conf",),
    ("~/.config/ghostty/config",),
    ("~/.config/git/attributes",),
    ("~/.config/git/config",),
    ("~/.config/git/ignore",),
    ("~/.config/jj/config.toml",),
    ("~/.config/lf/lfrc",),
    ("~/.config/litecli/config",),
    ("~/.config/mpv/input.conf",),
    ("~/.config/mpv/mpv.conf",),
    ("~/.config/newsboat/config",),
    ("~/.config/newsboat/urls",),
    ("~/.config/pgcli/config",),
    ("~/.config/tig/config",),
    ("~/.config/yamllint/config",),
    ("~/.config/zathura/zathurarc",),
    ("~/.local/bin/adf",),
    ("~/.local/bin/ansible-lint",),
    ("~/.local/bin/bag.py",),
    ("~/.local/bin/create-dot-sha256.sh",),
    ("~/.local/bin/from.py",),
    ("~/.local/bin/gtree",),
    ("~/.local/bin/jpeg2000.py",),
    ("~/.local/bin/keep.py",),
    ("~/.local/bin/landscape.py",),
    ("~/.local/bin/lint-all",),
    ("~/.local/bin/mvh1", "local/bin/mvh1.py"),
    ("~/.local/bin/mvslugify",),
    ("~/.local/bin/node",),
    ("~/.local/bin/npm",),
    ("~/.local/bin/openwhispr.py",),
    ("~/.local/bin/pdf-information.py",),
    ("~/.local/bin/percollate",),
    ("~/.local/bin/podcast-to-dropbox.py",),
    ("~/.local/bin/receipt.py",),
    ("~/.local/bin/reference.py",),
    ("~/.local/bin/repositories.py",),
    ("~/.local/bin/unrecognised.py",),
    ("~/.local/bin/venv.py",),
    ("~/.local/bin/ygg",),
    ("~/.npmrc",),
    ("~/.tmux.conf", ".tmux.conf"),
    ("~/.zshrc",),
]


def _determine(
    specification: tuple[str] | tuple[str, str],
    repository: str | None = None,
) -> tuple[Path, Path]:
    """Determine the link and the target from the specification.

    >>> _determine(('~/.a',), '~/repository')
    (PosixPath('~/.a'), PosixPath('repository/a'))

    >>> _determine(('~/.a/b', 'a/b.py'), '~/repository')
    (PosixPath('~/.a/b'), PosixPath('../repository/a/b.py'))
    """
    repository_path = _repository() if repository is None else Path(repository)
    relative = repository_path.relative_to(Path("~"))
    link_string = specification[0]
    link = Path(link_string)
    prefix = Path(relpath(Path("~"), link.parent))
    if len(specification) == 1:
        tail = link_string.removeprefix("~/.")
    else:
        tail = specification[1]
    target = prefix / relative / tail
    return (link, target)


def _repository() -> Path:
    """Tilde path to the repository root."""
    result = run(
        ["/usr/bin/git", "rev-parse", "--show-toplevel"],
        check=True,
        capture_output=True,
        text=True,
    )
    return Path("~") / Path(result.stdout.rstrip()).relative_to(Path.home())


def _main() -> int:

    def correct(link: Path, relative_target: Path) -> bool:
        return link.is_symlink() and link.readlink() == relative_target

    paths = list(map(_determine, SPECIFICATIONS))

    problems = 0
    for tilde_link, relative_target in paths:

        link = tilde_link.expanduser()
        if link.exists(follow_symlinks=False) and not correct(link, relative_target):
            print(f"{link} exists and must be removed first")
            problems += 1

        target = link.parent / relative_target
        if not target.resolve().exists():
            # target.exists() can be false here
            print(f"{target} does not exist and must be created first")
            problems += 1

    if problems:
        return 1

    for tilde_link, relative_target in paths:
        link = tilde_link.expanduser()
        created = " "
        if not correct(link, relative_target):
            if not link.parent.is_dir():
                link.parent.mkdir(parents=True)
            link.symlink_to(relative_target)
            created = "+"
        print(f"{created} {tilde_link} -> {relative_target}")

    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
