from collections import Counter
import json
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from card_api import get_card_data_by_id

# Search URL template for the tournament meta deck listing page.
# This URL uses the `offset` query parameter to paginate through results.
SEARCH_URL = (
    "https://ygoprodeck.com/deck-search/"
    "?_sft_category=Tournament%20Meta%20Decks"
    "&offset={offset}"
)


def get_deck_links(max_pages=5):
    # List to store the unique deck links found on the search pages.
    deck_links = []

    # Set used to avoid adding duplicate deck URLs multiple times.
    seen = set()

    for page in range(max_pages):
        offset = page * 20

        # Build the search URL for the current page offset.
        url = SEARCH_URL.format(offset=offset)

        try:
            # Fetch the search results page.
            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                # Skip this page when the response is not successful.
                continue

            soup = BeautifulSoup(response.text, "html.parser")

            # Extract every anchor tag with an href attribute.
            for link in soup.find_all("a", href=True):
                href = link["href"]

                # Keep only links that point to deck pages and are not duplicates.
                if "/deck/" in href and href not in seen:
                    seen.add(href)
                    deck_links.append(href)

        except Exception:
            # Ignore network or parsing failures and continue.
            continue

    return deck_links


def scrape_deck_cards(deck_url):
    cards = []

    try:
        response = requests.get(deck_url, timeout=10)

        if response.status_code != 200:
            return cards

        soup = BeautifulSoup(response.text, "html.parser")

        card_links = soup.find_all("a", href=True)

        for link in card_links:
            href = link["href"]

            if "/card/" in href:
                cards.append(link.get_text(strip=True))

    except Exception:
        pass

    return cards


def save_deck_json(deck_url, output_path):
    cards = scrape_deck_cards(deck_url)
    data = {
        "url": deck_url,
        "cards": cards,
    }
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


API_DECKS_URL = 'https://ygoprodeck.com/api/decks/getDecks.php'


def get_top_meta_decks(max_decks=5, category='Tournament Meta Decks', sort=None):
    params = {'_sft_category': category}
    if sort:
        params['sort'] = sort

    try:
        response = requests.get(API_DECKS_URL, params=params, timeout=10)
        if response.status_code != 200:
            return []

        decks = response.json()
        return decks[:max_decks]
    except Exception:
        return []


def save_first_decks_json(max_decks=5, output_dir="saved_decks", category='Tournament Meta Decks', sort=None):
    decks = get_top_meta_decks(max_decks=max_decks, category=category, sort=sort)
    saved_paths = []

    for index, deck in enumerate(decks, start=1):
        deck_file = Path(output_dir) / f"meta_deck_{index}.json"
        for field in ('main_deck', 'extra_deck', 'side_deck'):
            value = deck.get(field, [])
            if isinstance(value, str):
                try:
                    deck[field] = json.loads(value)
                except Exception:
                    deck[field] = []
        deck['deck_url'] = f"https://ygoprodeck.com/deck/{deck.get('pretty_url')}/"
        output_path = Path(deck_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(deck, ensure_ascii=False, indent=2), encoding="utf-8")
        saved_paths.append(deck_file)

    return saved_paths


def load_saved_deck_cards(output_dir="saved_decks", max_decks=5):
    cards_by_deck = []

    for index in range(1, max_decks + 1):
        deck_path = Path(output_dir) / f"meta_deck_{index}.json"
        if not deck_path.exists():
            continue

        data = json.loads(deck_path.read_text(encoding="utf-8"))
        cards = []
        for section in ("main_deck", "extra_deck", "side_deck"):
            cards.extend(data.get(section, []))
        if not cards:
            cards = data.get("cards", [])

        cards_by_deck.append(cards)

    return cards_by_deck

def get_meta_cards_from_saved_decks(cards_by_deck):
    counter = Counter()

    for deck in cards_by_deck:

        for card_id in deck:

            data = get_card_data_by_id(card_id)

            if not data:
                continue

            counter[data["name"]] += 1

    return counter