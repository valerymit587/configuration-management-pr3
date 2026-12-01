"""CSV assembler for variant 16."""
import argparse
import csv
from pathlib import Path
from src.isa import SPECS, OPCODE_BITS

FIELD_STAGE = 1
BINARY_STAGE = 2


def parse(path):
    """Translate CSV rows into tuples of numeric instruction fields."""
    result = []
    with open(path, encoding='utf-8-sig', newline='') as stream:
        for row in csv.reader(stream):
            if row:
                result.append(parse_row(row))
    return result


def parse_row(row):
    """Validate mnemonic and unsigned operand widths."""
    name = row[0].strip().upper()
    opcode, _, widths = SPECS[name]
    values = tuple(int(value.strip(), 0) for value in row[1:])
    if len(values) != len(widths):
        raise ValueError('Incorrect operand count')
    for value, width in zip(values, widths):
        if not 0 <= value < (1 << width):
            raise ValueError('Operand out of range')
    return name, (opcode, *values)


def encode(instruction):
    """Pack fields in little-endian order."""
    name, fields = instruction
    _, size, widths = SPECS[name]
    word = fields[0]
    shift = OPCODE_BITS
    for value, width in zip(fields[1:], widths):
        word |= value << shift
        shift += width
    return word.to_bytes(size, "little")


def main():
    """Read CLI arguments and display intermediate representation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--test', action='store_true')
    parser.add_argument(
        '--stage', type=int, choices=(FIELD_STAGE, BINARY_STAGE),
        default=BINARY_STAGE,
    )
    args = parser.parse_args()
    program = parse(args.source)
    if args.stage == BINARY_STAGE:
        chunks = [encode(item) for item in program]
        Path(args.output).write_bytes(b"".join(chunks))
        print(f"Commands: {len(chunks)}")
        if args.test:
            for chunk in chunks:
                print(", ".join(f"0x{byte:02X}" for byte in chunk))
        return
    if args.test:
        for _, fields in program:
            print(', '.join(f'{key}={value}' for key, value in
                            zip('ABCD', fields)))


if __name__ == '__main__':
    main()
