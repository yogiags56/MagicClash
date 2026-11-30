import unittest

from tools.supercell_sc_strings import ScFormatError, find_candidates, decompress_sc


class ScStringIndexTests(unittest.TestCase):
    def test_finds_length_prefixed_identifiers(self):
        payload = b"\\x0adebug_menu\\x05title"
        found = find_candidates(payload)
        self.assertEqual(
            [(item["offset"], item["name"]) for item in found],
            [(1, "debug_menu"), (12, "title")],
        )

    def test_ignores_unprefixed_or_wrong_length_text(self):
        payload = b"debug_menu\\x09wrong_size"
        self.assertEqual(find_candidates(payload), [])

    def test_minimum_length_is_configurable(self):
        payload = b"\\x03cat\\x04wolf"
        found = find_candidates(payload, min_length=3)
        self.assertEqual([item["name"] for item in found], ["cat", "wolf"])

    def test_does_not_treat_non_ascii_as_identifier(self):
        payload = b"\\x04caf\\xc3\\xa9"
        self.assertEqual(find_candidates(payload), [])

    def test_short_data_has_format_error(self):
        with self.assertRaises(ScFormatError):
            decompress_sc(b"\\x5d")


if __name__ == "__main__":
    unittest.main()
