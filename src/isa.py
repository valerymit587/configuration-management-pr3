"""Instruction layouts: opcode, byte length, operand bit widths."""
SPECS = {'LOAD': (2, 5, (25, 11)), 'READ': (15, 5, (11, 11, 9)),
         'WRITE': (11, 4, (11, 11)), 'BSWAP': (8, 5, (11, 9, 11))}
OPCODE_BITS = 4
OPCODE_MASK = 15
