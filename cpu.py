"""Vole işlemcisi ve getir, çöz, yürüt döngüsü."""

from float8 import add as add_float
from float8 import output_value
from memory import BYTE_MASK

STEP_LIMIT = 1000


def signed_byte(value):
    return value - 256 if value & 0x80 else value


def disassemble(opcode, r, s, t):
    address = (s << 4) | t
    if opcode == 1:
        return f"LOAD R{r:X} <- [{address:02X}]"
    if opcode == 2:
        return f"LOAD R{r:X} <- {address:02X}"
    if opcode == 3:
        return f"STORE [{address:02X}] <- R{r:X}"
    if opcode == 4:
        return f"MOVE R{t:X} <- R{s:X}"
    binary_names = {5: "ADD", 6: "FADD", 7: "OR", 8: "AND", 9: "XOR"}
    if opcode in binary_names:
        symbol = {5: "+", 6: "+", 7: "|", 8: "&", 9: "^"}[opcode]
        return f"{binary_names[opcode]} R{r:X} <- R{s:X} {symbol} R{t:X}"
    if opcode == 0xA:
        return f"ROTATE R{r:X} right {t}"
    if opcode == 0xB:
        return f"JUMP {address:02X} if R{r:X} == R0"
    if opcode == 0xC:
        return "HALT"
    if opcode == 0xD:
        return f"LOAD R{r:X} <- [R{t:X}]"
    if opcode == 0xE:
        return f"STORE [R{t:X}] <- R{r:X}"
    if opcode == 0xF:
        mode = {0: "hex", 1: "signed", 2: "ASCII", 3: "float"}.get(t, "invalid")
        return f"OUT R{r:X} as {mode}"
    return "INVALID INSTRUCTION"


class CPU:
    def __init__(self, memory, start=0):
        self.memory = memory
        self.initial_memory = bytes(memory)
        self.registers = bytearray(16)
        self.pc = start
        self.ir = 0
        self.steps = 0
        self.reason = None
        self.stop_address = None
        self.output = []
        self.trace = []

    def run(self, trace=False):
        while self.reason is None and self.steps < STEP_LIMIT:
            address = self.pc
            self.ir = (self.memory[address] << 8) | self.memory[(address + 1) & BYTE_MASK]
            self.pc = (address + 2) & BYTE_MASK
            opcode = self.ir >> 12
            r = (self.ir >> 8) & 0xF
            s = (self.ir >> 4) & 0xF
            t = self.ir & 0xF
            self.steps += 1
            change = self._execute(opcode, r, s, t)
            if self.reason is not None:
                self.stop_address = address
            if trace:
                command = disassemble(opcode, r, s, t)
                row = f"  {self.steps:4d} {address:02X} {self.ir:04X}  {command:<22} {change}"
                self.trace.append(row.rstrip())

        if self.reason is None:
            self.reason = "STEP LIMIT REACHED"
            self.stop_address = self.pc

    def _register(self, index, value):
        self.registers[index] = value
        return f"R{index:X}={value:02X}"

    def _store(self, address, value):
        self.memory[address] = value
        return f"[{address:02X}]={value:02X}"

    def _stop(self, reason):
        self.reason = reason
        return reason

    def _execute(self, opcode, r, s, t):
        registers = self.registers
        address = (s << 4) | t
        if opcode == 1:
            return self._register(r, self.memory[address])
        if opcode == 2:
            return self._register(r, address)
        if opcode == 3:
            return self._store(address, registers[r])
        if opcode == 4:
            return self._register(t, registers[s])
        if opcode == 5:
            total = signed_byte(registers[s]) + signed_byte(registers[t])
            change = self._register(r, total & BYTE_MASK)
            if not -128 <= total <= 127:
                change += " (INTEGER OVERFLOW)"
            return change
        if opcode == 6:
            try:
                result = add_float(registers[s], registers[t])
            except OverflowError:
                return self._stop("FLOAT OVERFLOW")
            return self._register(r, result)
        if opcode == 7:
            return self._register(r, registers[s] | registers[t])
        if opcode == 8:
            return self._register(r, registers[s] & registers[t])
        if opcode == 9:
            return self._register(r, registers[s] ^ registers[t])
        if opcode == 0xA:
            count = t % 8
            value = registers[r]
            return self._register(r, ((value >> count) | (value << (8 - count))) & BYTE_MASK)
        if opcode == 0xB:
            if registers[r] == registers[0]:
                self.pc = address
                return f"jump taken, PC={address:02X}"
            return f"jump not taken, PC={self.pc:02X}"
        if opcode == 0xC:
            self._stop("HALT")
            return ""
        if opcode == 0xD:
            return self._register(r, self.memory[registers[t]])
        if opcode == 0xE:
            return self._store(registers[t], registers[r])
        if opcode == 0xF:
            value = self._format_output(registers[r], t)
            if value is None:
                return self._stop("INVALID INSTRUCTION")
            self.output.append(value)
            effect = value if value.isprintable() else repr(value)
            return f"output: {effect}"
        return self._stop("INVALID INSTRUCTION")

    @staticmethod
    def _format_output(value, mode):
        if mode == 0:
            return f"{value:02X}"
        if mode == 1:
            return str(signed_byte(value))
        if mode == 2:
            return chr(value)
        if mode == 3:
            return str(output_value(value))
        return None

    def changed_memory(self):
        return {
            address: value
            for address, value in enumerate(self.memory)
            if value != self.initial_memory[address]
        }

