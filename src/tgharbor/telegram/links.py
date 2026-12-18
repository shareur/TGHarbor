from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit


class MessageReferenceError(ValueError):
    """Raised when text is not one supported Telegram message link."""


@dataclass(frozen=True, slots=True)
class MessageReference:
    chat: str
    message_id: int


_PUBLIC_PATH = re.compile(r"^/([A-Za-z0-9_]{5,32})/([1-9][0-9]*)/?$")
_PRIVATE_PATH = re.compile(r"^/c/([1-9][0-9]*)/([1-9][0-9]*)/?$")
_SINGLE_QUERY_FLAG = "single"


def parse_message_link(text: str) -> MessageReference:
    """Parse one public or private Telegram message link without accepting ranges.

    Telegram may append the bare lowercase ``?single`` share flag to a message
    link to keep one album member as a standalone target. It is accepted and
    discarded; only the path identifiers become part of the reference.
    """
    value = text.strip()
    if any(character.isspace() for character in value):
        raise MessageReferenceError("send exactly one Telegram message link")
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise MessageReferenceError("malformed Telegram message link")
    try:
        parsed = urlsplit(value)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as error:
        raise MessageReferenceError("malformed Telegram message link") from error
    if parsed.scheme != "https" or hostname not in {"t.me", "www.t.me", "telegram.me"}:
        raise MessageReferenceError("link must use https://t.me/")
    # Accept only Telegram's bare lowercase share flag. Empty delimiters are
    # rejected too, so `?`, `#`, values, duplicates, and extra query content
    # cannot pass as a query-free or single-link URL.
    query = parsed.query
    if query != _SINGLE_QUERY_FLAG and (query or "?" in value):
        raise MessageReferenceError("link contains unsupported components")
    authority = parsed.netloc.rpartition("@")[2]
    if (
        parsed.fragment
        or "#" in value
        or parsed.username is not None
        or parsed.password is not None
        or port is not None
        or ":" in authority
    ):
        raise MessageReferenceError("link contains unsupported components")

    private = _PRIVATE_PATH.fullmatch(parsed.path)
    if private:
        return MessageReference(chat=f"-100{private.group(1)}", message_id=int(private.group(2)))
    public = _PUBLIC_PATH.fullmatch(parsed.path)
    if public:
        return MessageReference(chat=public.group(1), message_id=int(public.group(2)))
    raise MessageReferenceError("only single public or private message links are supported")
