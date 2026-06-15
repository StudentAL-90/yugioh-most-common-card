import requests
from functools import lru_cache

# Base API endpoint for retrieving card information by name or id.
BASE_URL = "https://db.ygoprodeck.com/api/v7/cardinfo.php"


@lru_cache(maxsize=10000)
def get_card_data(name: str):
    # Use the card name to query the YGOProDeck card information API.
    try:
        response = requests.get(
            BASE_URL,
            params={
                "name": name,
                "misc": "yes"
            },
            timeout=10
        )

        # Return None if the HTTP request did not succeed.
        if response.status_code != 200:
            return None

        # Parse the API response and take the first card entry.
        card = response.json()["data"][0]

        tcg_date = None

        misc_info = card.get("misc_info")

        # Extract the TCG release date from the misc_info field if present.
        if misc_info:
            tcg_date = misc_info[0].get("tcg_date")

        # Return a simplified card record.
        return {
            "name": card["name"],
            "tcg_date": tcg_date
        }

    except Exception:
        # Return None if any network or parsing error occurs.
        return None


@lru_cache(maxsize=10000)
def get_card_data_by_id(card_id):
    # Use the card ID to query the YGOProDeck card information API.
    try:
        response = requests.get(
            BASE_URL,
            params={
                "id": card_id,
                "misc": "yes"
            },
            timeout=10
        )

        if response.status_code != 200:
            return None

        card = response.json()["data"][0]

        tcg_date = None

        misc_info = card.get("misc_info")

        if misc_info:
            tcg_date = misc_info[0].get("tcg_date")

        return {
            "name": card["name"],
            "tcg_date": tcg_date
        }

    except Exception:
        return None