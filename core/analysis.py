from collections import Counter
from string import ascii_lowercase


def _format_frequency_item(letter, count, total):
    percentage = (count / total * 100) if total else 0.0
    return f"{letter}: {count:>2} ({percentage:5.1f}%)"


def format_frequency_analysis(text):
    counts = Counter(character for character in text.lower() if character in ascii_lowercase)
    total = sum(counts.values())
    rows = []

    for index in range(13):
        left_letter = ascii_lowercase[index]
        right_letter = ascii_lowercase[index + 13]
        left_text = _format_frequency_item(left_letter, counts.get(left_letter, 0), total)
        right_text = _format_frequency_item(right_letter, counts.get(right_letter, 0), total)
        rows.append(f"{left_text:<18} {right_text}")

    return rows