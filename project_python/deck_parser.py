# deck_parser.py
from collections import Counter

def parse_deck(file_path: str):
    # Initialize a counter to tally cards and their counts.
    deck = Counter()

    # Open the deck text file and read it line by line.
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            # Remove leading/trailing whitespace from each line.
            line = line.strip()
            if not line:
                # Skip empty lines.
                continue

            # Split the line into a card count and card name if possible.
            parts = line.split(" ", 1)
            if len(parts) == 2 and parts[0].isdigit():
                count = int(parts[0])
                name = parts[1]
            else:
                # If no count is present, assume exactly one copy.
                count = 1
                name = line

            # Add the parsed card count to the deck counter.
            deck[name] += count

    return deck