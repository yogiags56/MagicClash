import lzma
import struct
import unittest

from tools.supercell_csv import DecodeError, decode_bytes


class SupercellCsvTests(unittest.TestCase):
    @staticmethod
    def make_container(payload: bytes) -> bytes:
        filters = [{
            "id": lzma.FILTER_LZMA1,
            "dict_size": 0x40000,
            "lc": 3,
            "lp": 0,
            "pb": 2,
        }]
        compressor = lzma.LZMACompressor(format=lzma.FORMAT_RAW, filters=filters)
        packed = compressor.compress(payload) + compressor.flush()
        return b"\x5d" + struct.pack("<II", 0x40000, len(payload)) + packed

    def test_round_trip(self):
        payload = b'"Name","TID"\nstring,string\n"Archer","TID_ARCHER"\n'
        self.assertEqual(decode_bytes(self.make_container(payload)), payload)

    def test_reject_bad_magic(self):
        with self.assertRaises(DecodeError):
            decode_bytes(b"X" + b"\0" * 20)

    def test_reject_oversize(self):
        with self.assertRaises(DecodeError):
            decode_bytes(b"\x5d" + struct.pack("<II", 0x40000, 100), max_output=99)

    def test_reject_truncated(self):
        with self.assertRaises(DecodeError):
            decode_bytes(b"\x5d\0\0")


if __name__ == "__main__":
    unittest.main()
