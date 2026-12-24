def format_inr(paise: int) -> str:
    """₹ with Indian digit grouping, rounded to whole rupees: 15000000 -> '₹1,50,000'."""
    rupees = (abs(paise) + 50) // 100
    digits = str(rupees)
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups: list[str] = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join([*groups, tail])
    return f"{'-' if paise < 0 else ''}₹{digits}"


def rupees(amount: int) -> int:
    """Rupees to paise."""
    return amount * 100
