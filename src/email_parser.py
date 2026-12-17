import email
import re
from email.header import decode_header
from email.message import Message
from typing import Optional, Tuple


def _decode_header_value(value: Optional[str]) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded_parts: list[str] = []
    for part, charset in parts:
        if isinstance(part, bytes):
            encoding: str = charset or "utf-8"
            decoded_parts.append(part.decode(encoding, errors="replace"))
        else:
            decoded_parts.append(part)
    return "".join(decoded_parts)


def _strip_html(html: str) -> str:
    text: str = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]*>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _get_body(msg: Message) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            content_type: str = part.get_content_type()
            if content_type == "text/plain":
                payload = part.get_payload(decode=True)
                if payload is not None:
                    charset: str = part.get_content_charset() or "utf-8"
                    return payload.decode(charset, errors="replace")
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/html":
                payload = part.get_payload(decode=True)
                if payload is not None:
                    charset = part.get_content_charset() or "utf-8"
                    html: str = payload.decode(charset, errors="replace")
                    return _strip_html(html)
        return ""
    payload = msg.get_payload(decode=True)
    if payload is None:
        return ""
    charset: str = msg.get_content_charset() or "utf-8"
    return payload.decode(charset, errors="replace")


def parse_raw_email(raw_bytes: bytes) -> Tuple[str, str, str]:
    msg: Message = email.message_from_bytes(raw_bytes)
    subject: str = _decode_header_value(msg.get("Subject"))
    sender: str = _decode_header_value(msg.get("From"))
    body: str = _get_body(msg)
    return sender, subject, body
