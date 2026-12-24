"""Check the order of top-level Terraform input and output declarations."""

import sys
from pathlib import Path

import hcl2
from lark.exceptions import LarkError

KINDS = {"variables.tf": "variable", "outputs.tf": "output"}


def check(path: Path) -> list[str]:
    """Report out-of-order labels without changing any Terraform content."""
    kind = KINDS.get(path.name)
    if not kind or ".terraform" in path.parts:
        return []
    try:
        source = path.read_text(encoding="utf-8-sig")
        blocks = hcl2.loads(source, with_meta=True).get(kind, [])
    except (LarkError, OSError, ValueError) as error:
        line = getattr(error, "line", 1)
        return [f"{path}:{line}: cannot read Terraform declarations. Check HCL syntax."]

    errors = []
    previous = ""
    for block in blocks:
        for name, details in block.items():
            if name < previous:
                line = details["__start_line__"]
                errors.append(
                    f"{path}:{line}: move {kind} {name!r} before {previous!r}"
                )
            previous = name
    return errors


def main(paths: list[str]) -> int:
    """Check every supplied path and fail if any declaration is out of order."""
    errors = [error for name in paths for error in check(Path(name))]
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
