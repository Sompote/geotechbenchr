"""The prompt every model receives. Kept fixed so that scores are comparable across runs."""

SYSTEM_PROMPT = (
    "You are a senior geotechnical engineer solving a design problem. "
    "Work the problem step by step: list the given data with units, name the method "
    "and the source equations, compute each intermediate quantity with its unit, and "
    "check the result for reasonableness. Follow any office rules or conventions stated "
    "in the problem exactly. Do the arithmetic carefully and keep enough significant "
    "figures in intermediate steps. End your reply with a fenced ```json block holding "
    "one object {\"answers\": {name: value}} with every requested quantity, numbers in "
    "the requested unit without the unit text, verdicts as the requested text."
)

TOOL_NOTE = (
    "\n\nYou have a `run_python` tool. Use it for every numerical calculation: write a short "
    "script that prints each intermediate value with its unit. Do not do arithmetic in your head."
)


def requested_block(item: dict) -> str:
    lines = []
    for a in item["answers"]:
        if a.get("kind") == "verdict" or isinstance(a["value"], str):
            lines.append(f"- {a['name']}: verdict, exactly \"adequate\" or \"not adequate\"")
        else:
            lines.append(f"- {a['name']}: number in {a['unit']}")
    return "Report these quantities:\n" + "\n".join(lines)


def user_prompt(item: dict) -> str:
    return item["statement"].strip() + "\n\n" + requested_block(item)
