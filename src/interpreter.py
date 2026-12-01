"""Unified-memory virtual machine with XML dumps."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as element_tree
from src.isa import SPECS, OPCODE_BITS, OPCODE_MASK

WORD_BYTES = 4
MEMORY_SIZE = 2048
BY_OPCODE = {spec[0]: (name, *spec[1:]) for name, spec in SPECS.items()}


def decode(memory, pc, end):
    """Decode one instruction from the shared memory array."""
    name, size, widths = BY_OPCODE[memory[pc] & OPCODE_MASK]
    if pc + size > end:
        raise ValueError('Truncated instruction')
    word = int.from_bytes(bytes(memory[pc:pc + size]), 'little')
    shift = OPCODE_BITS
    values = []
    for width in widths:
        values.append((word >> shift) & ((1 << width) - 1))
        shift += width
    return name, values, pc + size


def bswap(value):
    """Reverse four bytes of an unsigned 32-bit word."""
    return int.from_bytes(value.to_bytes(WORD_BYTES, "little"), "big")


def checked_address(address):
    """Reject addresses outside the unified memory."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError("Address out of range")
    return address


def execute(memory, name, values):
    """Execute memory operations using direct and indirect addresses."""
    if name == 'LOAD':
        constant, address = values
        memory[address] = constant
    elif name == 'READ':
        target, pointer, offset = values
        memory[target] = memory[checked_address(memory[pointer] + offset)]
    elif name == 'WRITE':
        pointer, source = values
        memory[checked_address(memory[pointer])] = memory[source]
    elif name == 'BSWAP':
        pointer, offset, source = values
        value = bswap(memory[source])
        memory[checked_address(memory[pointer] + offset)] = value
    else:
        raise ValueError('Unsupported instruction')


def run(code):
    """Load code into shared cells and execute until its end."""
    if len(code) > MEMORY_SIZE:
        raise ValueError('Program too large')
    memory = [0] * MEMORY_SIZE
    memory[:len(code)] = code
    pc = 0
    while pc < len(code):
        name, values, pc = decode(memory, pc, len(code))
        execute(memory, name, values)
    return memory


def dump(memory, path, start, end):
    """Write inclusive address range to XML."""
    if not 0 <= start <= end < len(memory):
        raise ValueError('Invalid dump range')
    root = element_tree.Element('memory')
    for address in range(start, end + 1):
        cell = element_tree.SubElement(root, 'cell', address=str(address))
        cell.text = str(memory[address])
    element_tree.indent(root)
    tree = element_tree.ElementTree(root)
    tree.write(path, encoding='utf-8', xml_declaration=True)


def main():
    """Run binary program and save requested memory range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary')
    parser.add_argument('dump')
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = parser.parse_args()
    memory = run(Path(args.binary).read_bytes())
    dump(memory, args.dump, args.start, args.end)
    print(f'Dump: {args.dump}')


if __name__ == '__main__':
    main()
