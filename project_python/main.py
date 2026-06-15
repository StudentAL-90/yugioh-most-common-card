from collections import Counter
from meta_data import save_first_decks_json, load_saved_deck_cards
from analyzer import analyze_deck, most_common_cards
from card_api import get_card_data_by_id


def get_top_cards(cards_by_deck, top_n=5):
    # Count occurrences of each card across all loaded decks.
    counter = Counter()

    for deck in cards_by_deck:
        counter.update(deck)

    # Return the top N most common cards and their counts.
    return counter.most_common(top_n)


def main():
    # Inform the user that the deck download step is beginning.
    print("Downloading and saving the first 5 tournament decks...")

    # Save the first 5 decks from the meta deck API into local JSON files.
    saved_paths = save_first_decks_json(max_decks=5, output_dir="saved_decks")
    print("Saved deck JSON files:")
    for path in saved_paths:
        print(f"  - {path}")

    # Load deck card lists from the saved JSON files.
    cards_by_deck = load_saved_deck_cards(output_dir="saved_decks", max_decks=5)
    print("\nDEBUG")
    print(f"Decks loaded: {len(cards_by_deck)}")

    # Print basic information about each saved deck.
    for i, deck in enumerate(cards_by_deck):
        print(f"Deck {i+1}: {len(deck)} cards")

        if deck:
            # Print the first card in this deck if the deck is not empty.
            print("First card:", deck[0])

    top_cards = get_top_cards(cards_by_deck, 5)

    print("\nTop 5 cards across the first 5 saved decks:\n")

    # Look up card information for each of the most common card IDs.
    for card_id, count in top_cards:
        card_data = get_card_data_by_id(card_id)

        if not card_data:
            # Report when card details could not be found via the API.
            print(f"ID {card_id} | copies: {count} | No data found")
            continue

        print(
            f"{card_data['name']}"
            f" | copies: {count}"
            f" | TCG Release: {card_data['tcg_date']}"
        )


if __name__ == "__main__":
    # Run the main workflow when the script is executed directly.
    main()