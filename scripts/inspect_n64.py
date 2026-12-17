from pathlib import Path
import hashlib
import struct
import sys


def normalise_rom(raw: bytes) -> tuple[bytes, str]:
    if len(raw) < 0x1000 or len(raw) % 4:
        raise ValueError(
            "Expected a cartridge image of at least 0x1000 bytes, word aligned"
        )

    magic = raw[:4]
    if magic == bytes.fromhex("80371240"):
        return raw, "big-endian (.z64)"

    data = bytearray(raw)
    if magic == bytes.fromhex("37804012"):
        data[0::2], data[1::2] = raw[1::2], raw[0::2]
        return bytes(data), "byte-swapped (.v64)"

    if magic == bytes.fromhex("40123780"):
        for i in range(4):
            data[i::4] = raw[3 - i :: 4]
        return bytes(data), "word-reversed (.n64)"

    raise ValueError(
        "Unknown header: check for a copier header, truncation, or another format"
    )


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/inspect_n64.py <ROM>")

    rom_path = Path(sys.argv[1])
    raw = rom_path.read_bytes()
    rom, order = normalise_rom(raw)

    entry = struct.unpack_from(">I", rom, 0x08)[0]
    crc1, crc2 = struct.unpack_from(">II", rom, 0x10)
    raw_title = rom[0x20:0x34]
    decoded_title = raw_title.decode("shift_jis", errors="replace").strip()

    print(f"Input order:          {order}")
    print(f"Size:                 {len(rom):#x} bytes ({len(rom)} bytes)")
    print(f"Input SHA-1:          {hashlib.sha1(raw).hexdigest()}")
    print(f"Normalised SHA-1:     {hashlib.sha1(rom).hexdigest()}")
    print(f"Input SHA-256:        {hashlib.sha256(raw).hexdigest()}")
    print(f"Normalised SHA-256:   {hashlib.sha256(rom).hexdigest()}")
    print(f"Header entry field:   {entry:#010x}")
    print(f"Header CRC1 / CRC2:   {crc1:08X} {crc2:08X}")
    print(f"Title bytes:          {raw_title!r}")
    print(f"Title (Shift-JIS):    {decoded_title}")


if __name__ == "__main__":
    main()
