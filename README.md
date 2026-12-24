# ci-lint

[![Verify ci-lint](https://github.com/vuskeedoo/ci-lint/actions/workflows/verify.yml/badge.svg)](https://github.com/vuskeedoo/ci-lint/actions/workflows/verify.yml)

One [pre-commit configuration](.pre-commit-config.yaml) for Terraform, Python, YAML, JSON and shell scripts. The [GitHub Actions workflow](.github/workflows/pre-commit.yml) runs the same checks as the local manual stage. It needs read access to the checkout. No AWS credentials or private package credentials are required.

## Run the checks

Use Python 3.12. Create a virtual environment with `python -m venv .venv`. Activate it with `source .venv/bin/activate` in Bash on Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in PowerShell on Windows.

```sh
python -m pip install -r quality/requirements.txt
python -m pip check
pre-commit validate-config
python -m unittest quality.test_terraform_order
pre-commit run --all-files --hook-stage manual
pre-commit install
```

Keep the virtual environment active when committing. Hooks use programs on your PATH. Formatters can update files and fail the first run. Review `git diff`, stage the intended edits and run again. CI never pushes changes.

## Reuse in another repository

1. Run `bash scripts/export.sh` in this checkout using Bash or Git Bash. It writes the ten shared files from the current commit to `dist/ci-lint-<commit>.zip`. The filename records the version. Local edits are excluded.
2. Extract to a temporary folder. On a working branch of the target repository, merge the files at the repository root. Preserve existing checks and editor settings. Review the files before including them in a public repository.
3. Add the following job under your existing workflow's `jobs` key. The relative path uses the target's own copy. Public repositories can run the workflow without a token for this private repository.
4. Install the project's Python dependencies alongside `quality/requirements.txt`. Stage the imported files, run the checks above and resolve baseline findings before making the job required. Repeat the export when updating to a newer commit.

```yaml
jobs:
  source-lint:
    permissions:
      contents: read
    uses: ./.github/workflows/pre-commit.yml
```

See [the AWS integration notes and migration prompt](docs/adoption.md) for the existing Infrastructure Platform and Organizations Examples workflows.

## Files in the export

```text
.pre-commit-config.yaml
.editorconfig
.github/workflows/pre-commit.yml
quality/
  __init__.py
  requirements.txt
  flake8.ini
  yamllint.yml
  terraform_order.py
  test_terraform_order.py
  repository.py
```

## Rules

| Language | Checks |
| --- | --- |
| Terraform | [Check](quality/terraform_order.py) the case-sensitive alphabetical order of top-level `variable` labels in each `variables.tf` and `output` labels in each `outputs.tf`. Sections share one order per file. The parser ignores comments, nested attributes and other block types. No headers or automatic edits. |
| Python | isort with the Black profile, Black at 88 columns, [Flake8](quality/flake8.ini) at 88 with E203 ignored, pydocstyle and Pylint. See the [pinned dependencies](quality/requirements.txt). |
| YAML | Parse multi-document YAML and custom tags. Apply [strict yamllint rules](quality/yamllint.yml) including two-space indentation, indented sequences, duplicate keys, document starts, LF, comments and brackets. Allow `yes`, `no`, `true` and `false`. The truthy rule skips mapping keys for GitHub's `on` trigger. |
| JSON | Reject invalid JSON and duplicate keys before formatting. Use two spaces, preserve key order and allow the formatter to escape Unicode. |
| Shell | Run ShellCheck on identified shell scripts, including executable scripts with shell shebangs. |
| Common | Check private keys, locally configured AWS credentials, file sizes over 500 KiB, filename case conflicts, symlinks, executable shebangs and merge markers. Remove BOMs, trim whitespace and normalize final newlines and LF in Python, YAML, JSON and shell files. |

To focus on Terraform, run `pre-commit run terraform-order --all-files`. See the [example module](examples/terraform) and [regression tests](quality/test_terraform_order.py). When a name is out of order, move its whole block with the associated comments. Keep types, defaults, values and validation clauses intact.

## How this repository runs CI

[Verify ci-lint](.github/workflows/verify.yml) calls the shared workflow on pull requests, pushes to `main` and manual dispatches. Examples exercise Terraform and JSON, the export script exercises ShellCheck, and the hooks and workflows exercise Python and YAML. The export leaves out this caller, the examples and the documentation.

PR creation is limited to collaborators. Keep `@vuskeedoo` as the only writer to retain owner-only PR creation and merging. GitHub Actions runs with read-only contents permission.
