import re

IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK_RE = re.compile(r"\[([^\]]+)\]\(https?://[^)]+\)")
# A trailing bracket group may be the start of an image/link split across
# chunks; hold it until the next chunk (or end of stream) before emitting.
PARTIAL_RE = re.compile(r"(!?\[[^\]\n]*)$")


def sanitize_markdown(text: str) -> str:
    """Drop remote images and strip remote link targets from model output."""
    text = IMAGE_RE.sub("", text)
    return LINK_RE.sub(r"\1", text)


def sanitize_stream(chunks, max_hold: int = 2048):
    """Filter Markdown images/links across chunk boundaries while streaming."""
    buffer = ""
    for chunk in chunks:
        buffer += chunk
        buffer = sanitize_markdown(buffer)

        tail = buffer[-max_hold:]
        match = PARTIAL_RE.search(tail)
        if match:
            hold_start = len(buffer) - len(tail) + match.start()
            safe, buffer = buffer[:hold_start], buffer[hold_start:]
        else:
            safe, buffer = buffer, ""

        if safe:
            yield safe

    if buffer:
        yield sanitize_markdown(buffer)
