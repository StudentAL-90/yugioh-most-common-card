from collections import Counter
from typing import Optional
from card_api import get_card_data


def analyze_deck(deck_counter: Counter, year: Optional[int] = None):
    """Return analysis for each card in the deck.

    If `year` is provided, only include cards whose release year matches it.
    Each item is a dict with keys: 'card', 'count', 'release_year'.
    """
    results = []

    # Iterate through each card and its count in the provided deck counter.
    for card, count in deck_counter.items():
        data = get_card_data(card)
        if not data:
            # Skip cards for which the API did not return data.
            continue

        # The API response may include multiple date fields.
        # Prefer release_date, fall back to tcg_date or ocg_date.
        release_date = data.get("release_date") or data.get("tcg_date") or data.get("ocg_date")
        if not release_date:
            # Skip cards without any usable release date.
            continue

        try:
            # Convert the release date to an integer year.
            release_year = int(str(release_date)[:4])
        except Exception:
            # Skip if the release date cannot be parsed.
            continue

        if year is not None and release_year != year:
            # Skip cards that do not match the requested year.
            continue

        results.append({
            "card": card,
            "count": count,
            "release_year": release_year,
        })

    return results


def cards_released_in_year(deck_counter: Counter, year: int):
    """Return cards from `deck_counter` that were released in `year`."""
    return analyze_deck(deck_counter, year)


def most_common_cards(deck, top_n: int = 10):
    """Return the top `top_n` most common cards as (card, count) tuples."""
    return sorted(
        deck.items(),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n]
