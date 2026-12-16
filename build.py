"""Generate native themes or package the VS Code extension with Python 3.11+."""

import argparse
from pathlib import Path
import sys

from generator.ports import check_layout
from generator.ports import generate_ports
from generator.ports import generate_vscode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report differences without writing",
    )
    parser.add_argument(
        "--target", choices=("ports", "vscode"), default="vscode"
    )
    args = parser.parse_args()
    root = args.output_root
    try:
        if root.is_symlink():
            raise ValueError(f"refusing linked output root: {root}")
        if args.target == "ports":
            outputs = generate_ports()
            check_layout(root, outputs)
        else:
            outputs = generate_vscode()
        different = []
        for name, data in outputs.items():
            path = root
            for part in Path(name).parts:
                path = path / part
                if path.is_symlink():
                    raise ValueError(f"refusing linked output path: {path}")
            if not path.is_file() or path.read_bytes() != data:
                different.append(name)
        if args.check:
            for name in different:
                print(f"Missing or changed: {name}", file=sys.stderr)
            return int(bool(different))
        for name in different:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(outputs[name])
        print(f"Generated {len(different)} changed files in {root}.")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Theme build failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
