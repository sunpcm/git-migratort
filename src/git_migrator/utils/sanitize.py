import re

TOKEN_PATTERN = re.compile(r"([?&](?:token|access_token|private_token)=)[^&\s]+", re.IGNORECASE)
URL_SECRET_PATTERN = re.compile(r"(https?://[^:/\s]+:)[^@\s]+(@)")


def sanitize(value: str) -> str:
    value = TOKEN_PATTERN.sub(r"\1***", value)
    value = URL_SECRET_PATTERN.sub(r"\1***\2", value)
    return value

