import lzma
import struct
import unittest

from tools.supercell_sc_probe import ProbeError, inspect_bytes


class SupercellScProbeTests(unittest.TestCase):
    @staticmethod
    def make_container(payload: bytes, declared_size: int | None = None) -> bytes:
        filters = [{
            "id": lzma.FILTER_LZMA1,
            "dict_size": 0x40000,
            "lc": 3,
            "lp": 0,
            "pb": 2,
        }]
        compressor = lzma.LZMACompressor(format=lzma.FORMAT_RAW, filters=filters)
        packed = compressor.compress(payload) + compressor.flush()
        size = len(payload) if declared_size is None else declared_size
        return b"\x5d" + struct.pack("<II", 0x40000, size) + packed

    def test_exact_declared_size(self):
        payload = b"SC metadata record: debug_menu"
        result = inspect_bytes(self.make_container(payload))
        self.assertEqual(result["probe_output_size"], len(payload))
        self.assertEqual(result["size_delta"], 0)

    def test_preserves_one_byte_size_discrepancy(self):
        payload = b"SC metadata record: debug_menu"
        result = inspect_bytes(
            self.make_container(payload, declared_size=len(payload) - 1)
        )
        self.assertEqual(result["probe_output_size"], len(payload))
        self.assertEqual(result["size_delta"], 1)

    def test_rejects_short_header(self):
        with self.assertRaises(ProbeError):
            inspect_bytes(b"\x5d\x00")

    def test_rejects_unknown_properties(self):
        with self.assertRaises(ProbeError):
            inspect_bytes(b"X" + b"\x00" * 20)

    def test_rejects_oversize_header(self):
        with self.assertRaises(ProbeError):
            inspect_bytes(
                b"\x5d" + struct.pack("<II", 0x40000, 100),
                max_output=99,
            )


if __name__ == "__main__":
    unittest.main()
