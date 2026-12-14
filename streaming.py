"""Small async streaming simulator used without a paid API."""
import asyncio


async def text_stream(chunks, interrupt_after=None):
    """Yield chunks; optionally simulate an interrupted stream."""
    for index, chunk in enumerate(chunks):
        if interrupt_after is not None and index >= interrupt_after:
            raise ConnectionError("Stream interrupted during delivery.")
        await asyncio.sleep(0)
        yield chunk


async def collect_stream(chunks, interrupt_after=None):
    parts = []
    async for part in text_stream(chunks, interrupt_after):
        parts.append(part)
    return "".join(parts)
