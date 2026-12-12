def responder(cmd: str) -> str:
    cmd = cmd.strip().upper()
    if cmd == "010C":
        return "41 0C 1A F8"
    elif cmd == "010D":
        return "41 0D 3C"
    elif cmd == "0105":
        return "41 05 7B"
    elif cmd == "ATZ":
        return "ELM327 v1.5"
    else:
        return "NO DATA"
