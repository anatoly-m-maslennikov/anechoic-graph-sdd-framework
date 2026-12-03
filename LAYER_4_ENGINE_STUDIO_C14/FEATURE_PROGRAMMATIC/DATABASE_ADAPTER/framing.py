"""Split capture bytes into the shared bounded transport parts."""

CAPTURE_PART_BYTES = 64 * 1024


def capture_parts(frames):
    part = bytearray()
    for frame in frames:
        remaining = memoryview(frame)
        while remaining:
            length = min(len(remaining), CAPTURE_PART_BYTES - len(part))
            part.extend(remaining[:length])
            remaining = remaining[length:]
            if len(part) == CAPTURE_PART_BYTES:
                yield bytes(part)
                part.clear()
    if part:
        yield bytes(part)
