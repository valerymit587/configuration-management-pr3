"""Regression tests for all five stages."""
import unittest
from src.assembler import parse, encode
from src.interpreter import run, bswap


def program(name):
    """Assemble example and execute it."""
    return run(b''.join(map(encode, parse(f'examples/{name}.csv'))))


class VMTests(unittest.TestCase):
    def test_fields(self):
        self.assertEqual([x[1] for x in parse('examples/spec.csv')],
                         [(2, 723, 316), (15, 275, 366, 280),
                          (11, 144, 357), (8, 207, 22, 655)])

    def test_bytes(self):
        expected = ['322d008027', '3f11b76004', '0b89b200', 'f80c0b8f02']
        self.assertEqual([encode(x).hex() for x in
                          parse('examples/spec.csv')], expected)

    def test_copy(self):
        self.assertEqual(program('copy')[1100:1103], [12, 34, 56])

    def test_alu(self):
        self.assertEqual(program('alu')[1000], 0x02010000)

    def test_vectors(self):
        for n in range(1, 4):
            name = f'vector{n}'
            rows = parse(f'examples/{name}.csv')
            values = [fields[1] for _, fields in rows[1:11]]
            expected = [int.from_bytes(v.to_bytes(4, 'big'), 'little')
                        for v in values]
            self.assertEqual(program(name)[1000:1010], expected)

    def test_involution(self):
        self.assertEqual(bswap(bswap(0x12345678)), 0x12345678)
