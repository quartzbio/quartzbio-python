# -*- coding: utf-8 -*-
# Code generated or updated by AI
"""Guards the support address in client error messages (EDPOPS-1669)."""

# standard imports ########
import re
import unittest
from pathlib import Path

# ============================================================================

# third-party imports #####
import requests

# ============================================================================

# local-app imports #######
from quartzbio.client import _handle_request_error
from quartzbio.errors import QuartzBioError

# ============================================================================

SUPPORT_EMAIL = "help@quartz.bio"

# Built from parts so this file never matches its own pattern.
DEAD_DOMAIN = "quartzbio" + ".com"
DEAD_EMAIL_RE = re.compile(r"[\w.+-]+@" + re.escape(DEAD_DOMAIN))

PACKAGE_DIR = Path(__file__).resolve().parent.parent
TEST_DIR = Path(__file__).resolve().parent
SCANNED_SUFFIXES = {".py", ".js", ".md", ".html"}


class SupportEmailTests(unittest.TestCase):
    """Checks every client error message points users to the live support inbox."""

    def assert_support_email(self, message):
        """Assert ``message`` names the support inbox and no dead address.

        Args:
            message (str): error message shown to the user

        """
        self.assertIn(SUPPORT_EMAIL, message)
        self.assertNotIn(DEAD_DOMAIN, message)

    def test_default_message(self):
        """The default ``QuartzBioError`` message names the support inbox."""
        self.assert_support_email(QuartzBioError.default_message)
        self.assertEqual(QuartzBioError().message, QuartzBioError.default_message)

    def test_request_error_message(self):
        """A network failure (``RequestException``) names the support inbox."""
        with self.assertRaises(QuartzBioError) as ctx:
            _handle_request_error(requests.exceptions.ConnectionError("refused"))
        self.assert_support_email(ctx.exception.message)

    def test_local_configuration_error_message(self):
        """A non-network failure (local configuration) names the support inbox."""
        with self.assertRaises(QuartzBioError) as ctx:
            _handle_request_error(ValueError("bad config"))
        self.assert_support_email(ctx.exception.message)

    def test_no_dead_support_address_in_package(self):
        """No shipped source file outside ``quartzbio/test`` has a dead address."""
        offenders = []
        for path in sorted(PACKAGE_DIR.rglob("*")):
            if path.suffix not in SCANNED_SUFFIXES or TEST_DIR in path.parents:
                continue
            if "node_modules" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), start=1):
                for match in DEAD_EMAIL_RE.findall(line):
                    rel = path.relative_to(PACKAGE_DIR.parent)
                    offenders.append("%s:%d %s" % (rel, lineno, match))
        self.assertEqual(offenders, [], "\n".join(offenders))


if __name__ == "__main__":
    unittest.main()
