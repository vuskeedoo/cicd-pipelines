"""Regression tests for alphabetical ordering without Terraform rewrites."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from quality.terraform_order import check


class OrderTests(unittest.TestCase):
    """Exercise both file types using real HCL parsing."""

    def inspect(self, name, text):
        """Run the check on an isolated file and verify byte-for-byte preservation."""
        with TemporaryDirectory() as folder:
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            original = text.encode()
            path.write_bytes(original)
            issues = check(path)
            self.assertEqual(path.read_bytes(), original)
            return issues

    def test_plain_variables(self):
        """Names are ordered across nested module paths with no opening comments."""
        body = 'variable "a" {}\nvariable "b" { type = string }\n'
        self.assertEqual(self.inspect("modules/x/variables.tf", body), [])

    def test_outputs(self):
        """Report the label and actual line number despite comments and CRLF."""
        body = 'output "z" { value = 0 }\r\n# Comment\r\noutput "a" { value = 1 }\r\n'
        problems = self.inspect("outputs.tf", body)
        self.assertEqual(len(problems), 1)
        self.assertIn("outputs.tf:3:", problems[0])
        self.assertIn("'a' before 'z'", problems[0])

    def test_variables(self):
        """Use case-sensitive name order across sections."""
        body = '# group\nvariable "z" {}\n\n# group\nvariable "A" {}\n'
        self.assertEqual(len(self.inspect("variables.tf", body)), 1)

    def test_ignore_lookalikes(self):
        """Ignore embedded HCL text, comments, other block kinds and attributes."""
        body = """
variable "b" {
  default = <<-TEXT
variable "a" {}
TEXT
}
# variable "a" {}
/* variable "a" {} */
variable "c" {
  default = { z = 1, a = 2 }
}
output "z" { value = 1 }
output "a" { value = 2 }
"""
        self.assertEqual(self.inspect("variables.tf", body), [])

    def test_other_files(self):
        """Leave declarations in examples and other files alone."""
        body = 'variable "z" {}\nvariable "a" {}\n'
        for name in ("main.tf", "versions.tf", "inputs.tf", ".terraform/variables.tf"):
            self.assertEqual(self.inspect(name, body), [])

    def test_invalid_hcl(self):
        """A parsing failure must not be reported as a successful ordering check."""
        self.assertTrue(self.inspect("variables.tf", 'variable "unfinished" {'))


if __name__ == "__main__":
    unittest.main()
