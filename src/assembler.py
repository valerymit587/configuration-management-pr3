"""CSV assembler for variant 16."""
import argparse
import csv
from pathlib import Path
from src.isa import SPECS, OPCODE_BITS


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


def main():
    """Read CLI arguments and display intermediate representation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--stage', type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    program = parse(args.source)
    if args.test:
        for _, fields in program:
            print(', '.join(f'{key}={value}' for key, value in
                            zip('ABCD', fields)))


if __name__ == '__main__':
    main()
