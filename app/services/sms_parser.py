"""Parse SMS commands from incoming messages."""

def parse_sms_command(body: str) -> tuple[str, dict]:
    """
    Parse SMS body and extract command.

    Supported formats:
    - "agenda: Buy milk" -> Add to next meeting agenda
    - "todo: Call plumber" -> Create a standalone todo
    - Default: If no command prefix, treat as agenda item

    Returns (command, args_dict)
    """
    body = body.strip()

    if body.lower().startswith("agenda:"):
        text = body[7:].strip()
        return "agenda", {"text": text}

    elif body.lower().startswith("todo:"):
        text = body[5:].strip()
        return "todo", {"text": text}

    # Default: treat as agenda item
    return "agenda", {"text": body}
