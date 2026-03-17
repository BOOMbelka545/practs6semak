import re


def validate_login(login: str) -> bool:
    pattern = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,18}[A-Za-z0-9]$")
    return bool(pattern.fullmatch(login))


def find_dates(text: str) -> list[str]:
    pattern = re.compile(r"\b(?:[0-2]?\d|3[0-1])([./-])(?:0?\d|1[0-2])\1(?:\d{2}|\d{4})\b")
    return [match.group(0) for match in pattern.finditer(text)]


def parse_log_line(log_line: str) -> dict[str, str]:
    pattern = re.compile(
        r"^(?P<date>\d{4}-\d{2}-\d{2})\s+"
        r"(?P<time>\d{2}:\d{2}:\d{2})\s+"
        r"[A-Z]+\s+"
        r"user=(?P<user>\S+)\s+"
        r"action=(?P<action>\S+)\s+"
        r"ip=(?P<ip>\S+)$"
    )
    match = pattern.fullmatch(log_line.strip())
    if not match:
        raise ValueError("Некорректный формат лога")

    return {
        "date": match.group("date"),
        "time": match.group("time"),
        "user": match.group("user"),
        "action": match.group("action"),
        "ip": match.group("ip"),
    }


def validate_password(password: str) -> bool:
    if len(password) < 8:
        return False

    checks = [
        re.search(r"[A-Z]", password),
        re.search(r"[a-z]", password),
        re.search(r"\d", password),
        re.search(r"[@#$%^&*]", password),
    ]
    return all(checks)


def validate_email_with_domains(email: str, domains: list[str]) -> bool:
    if not domains:
        return False

    email_pattern = re.compile(
        r"^[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)$"
    )
    match = email_pattern.fullmatch(email.strip())
    if not match:
        return False

    domain = match.group(1).lower()
    allowed = {item.lower() for item in domains}
    return domain in allowed


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)

    if len(digits) == 11 and digits[0] in {"7", "8"}:
        return "+7" + digits[1:]
    if len(digits) == 10:
        return "+7" + digits

    raise ValueError("Невозможно нормализовать номер к формату +7XXXXXXXXXX")


if __name__ == "__main__":
    print("1) validate_login('User_01'):", validate_login("User_01"))
    print(
        "2) find_dates:",
        find_dates("Сегодня 01.2.24, завтра 01-02-2024, потом 31/12/99 и текст"),
    )
    print(
        "3) parse_log_line:",
        parse_log_line("2024-02-10 14:23:01 INFO user=ada action=login ip=192.168.1.15"),
    )
    print("4) validate_password('Strong1@'):", validate_password("Strong1@"))
    print(
        "5) validate_email_with_domains:",
        validate_email_with_domains("student@edu.ru", ["gmail.com", "yandex.ru", "edu.ru"]),
    )
    print("6) normalize_phone('+7 (999) 123-45-67'):", normalize_phone("+7 (999) 123-45-67"))
