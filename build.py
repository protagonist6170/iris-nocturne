"""Export theme resources to an explicit directory using Python 3.11+."""

import argparse
import os
import pathlib
import subprocess
import sys

from generator.exports import generate
from generator.ports import check_layout, generate_ports


def show_dotfiles_diff(path: pathlib.Path, relative: str, expected: bytes) -> None:
    """Compare the current file with the rendered bytes on standard input."""
    exists = path.exists()
    if exists and not path.is_file():
        raise ValueError(f"expected a regular file: {path}")
    if not exists:
        print(f"Missing: home/{relative}", flush=True)
    result = subprocess.run(
        [
            "diff", "-u", "-L", f"home/{relative}", "-L", f"generated/{relative}",
            path if exists else os.devnull, "-",
        ],
        input=expected,
    )
    if result.returncode not in (0, 1):
        raise OSError(f"diff failed for {relative}")


def main() -> int:
    """Check or export only within an explicitly named destination."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root",
        type=pathlib.Path,
        required=True,
        help="export root for home-relative configs and theme packages",
    )
    parser.add_argument(
        "--source-root",
        type=pathlib.Path,
        help="read existing Starship/Herdr configs here (default: output root)",
    )
    parser.add_argument(
        "--check", action="store_true", help="compare without writing"
    )
    parser.add_argument(
        "--target", choices=("all", "dotfiles", "ports"), default="all",
        help="resources to export or check (default: all)",
    )
    args = parser.parse_args()
    if args.target == "ports" and args.source_root is not None:
        parser.error("--target ports does not accept personal configuration (--source-root)")
    if args.target == "ports" and args.output_root.is_symlink():
        parser.error(f"refusing linked port root: {args.output_root}")
    dotfiles = args.target == "dotfiles"
    output_root = args.output_root.resolve()
    try:
        source_root = (args.source_root or output_root).resolve()
        if not source_root.is_dir() and (
            args.source_root is not None or (dotfiles and args.check)
        ):
            raise ValueError(f"source root is not a directory: {source_root}")
        if args.target == "ports":
            outputs = generate_ports()
            check_layout(output_root, outputs)
        else:
            outputs = generate(source_root, dotfiles_only=dotfiles)
        different = []
        for relative, data in outputs.items():
            target = output_root / relative
            if target.is_file() and target.read_bytes() == data:
                continue
            different.append(relative)
        if args.check:
            if dotfiles:
                for relative in sorted(different):
                    show_dotfiles_diff(output_root / relative, relative, outputs[relative])
                print(f"{len(different)} of {len(outputs)} dotfiles theme exports differ.")
                return int(bool(different))
            if different:
                print(
                    "Theme output differs:\n  " + "\n  ".join(different),
                    file=sys.stderr,
                )
                return 1
            print(f"Theme outputs match ({len(outputs)} files).")
            return 0
        for relative in different:
            target = output_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(outputs[relative])
        print(f"Generated {len(different)} changed files in {output_root}.")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Theme build failed: {error}", file=sys.stderr)
        return 2 if dotfiles and args.check else 1


if __name__ == "__main__":
    sys.exit(main())
