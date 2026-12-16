"""Vole belleği ve ADDRESS: VALUE dosyalarının yükleyicisi."""

import re
from pathlib import Path

MEMORY_SIZE = 256
BYTE_MASK = 0xFF
HEX_BYTE = re.compile(r"[0-9A-Fa-f]{2}")
HEX_VALUE = re.compile(r"(?:[0-9A-Fa-f]{2}){1,2}")


class ProgramFormatError(ValueError):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


def load_program(path):
    """Bütün satırları denetle ve programı tek bir 256 baytlık belleğe yükle."""
    memory = bytearray(MEMORY_SIZE)
    errors = []

    # Baytları satır satır çözerek bir bozuk UTF-8 satırından sonra devam et.
    with Path(path).open("rb") as program:
        for line_number, raw_line in enumerate(program, start=1):
            try:
                encoding = "utf-8-sig" if line_number == 1 else "utf-8"
                line = raw_line.decode(encoding)
            except UnicodeDecodeError:
                errors.append(f"Line {line_number}: invalid UTF-8")
                continue

            record = line.partition(";")[0].strip()
            if not record:
                continue

            address_text, separator, value_text = (part.strip() for part in record.partition(":"))
            if not separator:
                errors.append(f"Line {line_number}: missing ':' in '{record}'")
                continue
            if HEX_BYTE.fullmatch(address_text) is None:
                errors.append(f"Line {line_number}: invalid hex address '{record}'")
                continue
            if HEX_VALUE.fullmatch(value_text) is None:
                errors.append(f"Line {line_number}: invalid hex value '{record}'")
                continue

            address = int(address_text, 16)
            data = bytes.fromhex(value_text)
            if address + len(data) > MEMORY_SIZE:
                errors.append(f"Line {line_number}: value extends past address FF")
                continue

            memory[address : address + len(data)] = data

    if errors:
        raise ProgramFormatError(errors)
    return memory

