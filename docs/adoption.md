# Optional adoption of ci-lint in the AWS projects

The [workflow copies](../README.md#aws-workflow-copies) in `cicd-pipelines` are for reference. The steps below describe a separate, optional migration of the linter.

The reviewed versions of [Infrastructure Platform](https://github.com/vuskeedoo/aws-infrastructure-platform/tree/49ff91c2bcfacc0ce0b7f65df828a9f5ce6aff49) and [Organizations Examples](https://github.com/vuskeedoo/aws-organizations-examples/tree/1ab312f231be80183bceaf09137203632745ad63) call `verify.yml` from both the pipeline and the release workflow.

## Integration

- Follow the [export instructions](../README.md#reuse-in-another-repository). Add the `source-lint` job alongside the existing `verify` matrix in `.github/workflows/verify.yml`. Keep the existing required checks, routing, release gates and deployment settings.
- Set Ruff's `line-length` to 88 in `pyproject.toml` to match Black. Check for newer tool or workflow changes before making edits.
- Use Python 3.12 with an active virtual environment. Run `python -m pip install -r requirements-dev.txt -r quality/requirements.txt`, adding `-r apps/requirements.txt` for Infrastructure Platform. The shared workflow includes both files when present. Run `python tools/install.py terraform tflint terraform-docs actionlint gitleaks` for the existing local checks.
- The [adapter](../quality/repository.py) runs `python tools/check.py fast` and `python tools/staged.py` at commit time when it finds `tools/providers.json` or `tools/staged.py`. The manual stage omits these two local checks. Keep the existing CI security scans.
- Workflows are exempt from the YAML document-start rule. The generated platform files `gitops/base/core.yaml` and `gitops/overlays/*/resources.yaml` are exempt from indentation and document-start checks. Continue checking them against the generator.

## Baseline at the reviewed commits

| Finding | Infrastructure Platform | Organizations Examples |
| --- | ---: | ---: |
| Unsorted variables.tf files | 10 | 7 |
| Unsorted outputs.tf files | 6 | 2 |
| Python files Black would reformat | 12 | 7 |
| Remaining Flake8 E501 lines after Black | 12 | 10 |
| Files with strict YAML findings | 16 | 15 |

Both snapshots also had docstring and Pylint findings. Resolve these on a branch before requiring the new check. Recheck the current branches to measure any changes since these revisions.

## Prompt for a migration

> Integrate the files exported from ci-lint into separate working branches of vuskeedoo/aws-infrastructure-platform and vuskeedoo/aws-organizations-examples. Inspect repository instructions, working trees, hooks and workflows first. Preserve unrelated changes. Merge the hidden files and quality directory. Keep a single shared pre-commit configuration, both existing local hooks and all existing CI checks. Add the read-only local workflow call to verify.yml and align Ruff with Black at 88 columns.
>
> For Terraform, check only the order of variable names in variables.tf and output names in outputs.tf. Never add or require headers. Move complete declarations with their comments only where needed. Preserve behavior, lock files and existing Terraform checks. Fix Python, YAML, JSON and shell findings without blanket suppressions. Keep generated content consistent with its generator.
>
> Use Python 3.12 and install the project and lint dependencies. Run pre-commit validate-config, the Terraform ordering unit tests, the manual all-files stage, the normal pre-commit stage, actionlint, python tools/check.py quality and python -m pytest -q. Inspect the diffs and rerun to verify stability. Report changes and outstanding failures per project. Leave changes local. Do not push, create PRs, deploy, apply Terraform, access live AWS or change repository permissions.
