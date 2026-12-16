"""Komut satırı giriş noktası. python vole.py program.txt [--trace] [--start XY]"""

import argparse
import sys

from cpu import CPU
from memory import HEX_BYTE, ProgramFormatError, load_program


def start_address(text):
    if HEX_BYTE.fullmatch(text) is None:
        raise argparse.ArgumentTypeError("expected a two-digit hexadecimal address (00-FF)")
    return int(text, 16)


def render(cpu, trace=False):
    lines = ["OUTPUT:", *(f"  {value}" for value in cpu.output)]
    if trace:
        lines.extend(["TRACE:", "  STEP PC IR    INSTRUCTION            EFFECT", *cpu.trace])

    lines.extend(["FINAL STATE:", f"  {cpu.reason} at PC={cpu.stop_address:02X} after {cpu.steps} steps"])
    for start in range(0, 16, 8):
        lines.append("  " + " ".join(f"R{i:X}={cpu.registers[i]:02X}" for i in range(start, start + 8)))

    changes = cpu.changed_memory()
    changed_cells = " ".join(f"[{address:02X}]={value:02X}" for address, value in changes.items())
    lines.append(f"  Changed memory: {changed_cells or 'none'}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a Vole machine-language program.")
    parser.add_argument("program", help="text file with ADDRESS: VALUE records")
    parser.add_argument("--trace", action="store_true", help="print each executed instruction")
    parser.add_argument("--start", type=start_address, default=0, metavar="XY", help="start address in hexadecimal")
    args = parser.parse_args(argv)

    try:
        memory = load_program(args.program)
    except ProgramFormatError as error:
        print("LOAD ERRORS:")
        for message in error.errors:
            print(f"  {message}")
        print(f"{len(error.errors)} error(s) found. Program not run.")
        return 1
    except OSError as error:
        print(f"PROGRAM LOAD ERROR: {error}")
        return 1

    cpu = CPU(memory, args.start)
    cpu.run(trace=args.trace)
    print(render(cpu, args.trace))
    return 0 if cpu.reason == "HALT" else 1


if __name__ == "__main__":
    # Konsol ya da dosya kodlaması ASCII modunun çıktı üretmesini engellemesin.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    raise SystemExit(main())

