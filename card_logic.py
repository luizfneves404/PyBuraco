"""This module contains the card logic for the PyBuraco game.

It includes classes for the cards, as well as for the base Stack class and its children. It also
includes the parse_card_name function, as well as some card-logic exceptions.

"""

import random
from dataclasses import dataclass, field

from enums import Rank, Suit


def parse_card_name(card_name: str) -> tuple[Rank | None, Suit | None]:
    """Receives a card_name in the format "10C", "AP", "Joker" and returns a tuple of rank and suit."""
    if card_name == "Joker":
        return None, None

    suit_str = card_name[-1]
    rank_str = card_name[:-1]

    suit = Suit(suit_str)

    if rank_str == "A":
        rank = Rank.ACE
    elif rank_str == "J":
        rank = Rank.JACK
    elif rank_str == "Q":
        rank = Rank.QUEEN
    elif rank_str == "K":
        rank = Rank.KING
    else:
        rank = Rank(int(rank_str))

    return rank, suit


class SpreadOutError(ValueError):
    """Raised when an operation in which card position matters is being tried on a spread_out stack"""


class EmptyStackError(ValueError):
    """Raised when an operation in which card position matters is being tried on a spread_out stack"""


class InvalidMeldError(ValueError):
    """Raised when an invalid meld is being created"""


@dataclass
class Card:
    """This is the Card class. It has two attributes: rank and suit. The rank is an integer between 1
    and 13 (or None for jokers), and the suit is None (for jokers) or a string that can be "C", "E", "O" or "P".
    """

    rank: Rank | None
    suit: Suit | None

    def __post_init__(self):
        if self.rank is None:
            if self.suit is not None:
                raise ValueError("Joker must have no suit")

        if self.suit is None:
            if self.rank is not None:
                raise ValueError("Joker must have no rank")

    def __str__(self) -> str:
        if self.suit is None:
            return "Joker"
        elif self.rank == Rank.ACE:
            return f"A{self.suit}"
        elif self.rank == Rank.JACK:
            return f"J{self.suit}"
        elif self.rank == Rank.QUEEN:
            return f"Q{self.suit}"
        elif self.rank == Rank.KING:
            return f"K{self.suit}"
        else:
            return str(self.rank) + self.suit

    def is_wildcard(self) -> bool:
        """Returns True if the card can act as a wildcard in gameplay, False otherwise."""
        return self.rank == Rank.TWO or self.rank is None


@dataclass
class Stack:
    """This is the main Stack class, from which the other classes inherit. Stack.cards is indexed
    from bottom to top, so, for example, the top card has index -1.
    """

    cards: list[Card] = field(default_factory=list)
    is_face_up: bool = False
    is_spread_out: bool = False

    def __str__(self) -> str:
        return str(self.cards)

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def sort(self) -> None:
        """Sorts the stack by suit and then by rank, so as not to disturb order."""
        self.cards.sort(
            key=lambda card: (
                card.suit if card.suit is not None else "",
                card.rank if card.rank is not None else -1,
            )
        )

    def add_card_on_top(self, card: Card) -> None:
        self.cards.append(card)

    def add_cards_on_top(self, card_list: list[Card]) -> None:
        self.cards.extend(card_list)

    def add_card_on_bottom(self, card: Card) -> None:
        self.cards.insert(0, card)

    def add_cards_on_bottom(self, card_list: list[Card]) -> None:
        # iterating backwards so that the cards are in the right order
        for card in card_list[::-1]:
            self.add_card_on_bottom(card)

    def add_stack_on_top(self, stack: "Stack") -> None:
        self.add_cards_on_top(stack.take_all_cards())

    def add_stack_on_bottom(self, stack: "Stack") -> None:
        # iterating backwards so that the cards are in the right order
        for card in stack.take_all_cards()[::-1]:
            self.add_card_on_bottom(card)

    def get_cards(self) -> list[Card]:
        return self.cards

    def get_card_names(self) -> list[str]:
        return [str(card) for card in self.cards]

    def take_card(self, card: Card) -> Card:
        """Takes a card from the stack (removing it) and returns it."""
        self.cards.remove(card)
        return card

    def take_card_by_name(self, rank: Rank | None, suit: Suit | None) -> Card | None:
        """Takes a card from the stack by its rank and suit. If the card is not found, returns None."""
        for card in self.cards:
            if card.rank == rank and card.suit == suit:
                self.cards.remove(card)
                return card

        return None

    def take_top_card(self) -> Card:
        """Takes the top card from the stack (removing it) and returns it."""
        # if the Stack is spread out, this command does not make sense, raise error
        if self.is_spread_out:
            raise SpreadOutError("Cannot take top card from a spread out stack")

        # the cards in the cards_list are from bottom to top, so the last card is on top
        try:
            return self.cards.pop()
        except IndexError as e:
            raise ValueError("Cannot take top card from empty stack") from e

    def take_top_cards(self, quantity: int) -> list[Card]:
        """Takes quantity number of top cards from the stack (removing them) and returns them as a list."""
        if self.is_spread_out:
            raise SpreadOutError("Cannot take top cards from a spread out stack")

        if quantity < 1:
            raise ValueError("Quantity must be greater than 0")

        cards_to_be_taken: list[Card] = []

        for _ in range(quantity):
            try:
                cards_to_be_taken.append(self.take_top_card())
            except ValueError as e:
                raise ValueError("Cannot take top cards from empty stack") from e

        return cards_to_be_taken

    def take_all_cards(self) -> list[Card]:
        """Takes all cards from the stack (removing them) and returns them as a list."""
        cards = self.cards
        self.cards = []
        return cards

    def is_empty(self) -> bool:
        return len(self.cards) == 0

    def get_size(self) -> int:
        return len(self.cards)

    def get_top_card(self) -> Card:
        return self.cards[-1]

    def get_bottom_card(self) -> Card:
        return self.cards[0]


class Deck(Stack):
    def __init__(self) -> None:
        cards: list[Card] = []
        for suit in Suit:
            cards.extend(Card(rank, suit) for rank in Rank)  # 1-13
        cards.extend(Card(None, None) for _ in range(2))  # 2 jokers

        super().__init__(cards, False, False)
        self.shuffle()


class BuyingStack(Stack):
    def __init__(self, cards_list: list[Card]) -> None:
        super().__init__(cards_list, False, False)

    def buy(self) -> Card:
        if self.is_empty():
            raise EmptyStackError("Buying stack is empty")
        else:
            return self.take_top_card()


class TrashStack(Stack):
    def __init__(self) -> None:
        super().__init__([], True, True)

    # if buying from trash, you have to get all the cards in the trash
    def buy(self) -> list[Card]:
        if self.is_empty():
            raise EmptyStackError("Trash stack is empty")
        else:
            return self.take_all_cards()


class Morto(Stack):
    def __init__(self, cards_list: list[Card]) -> None:
        super().__init__(cards_list, False, False)

    def take(self) -> list[Card]:
        if self.is_empty():
            raise EmptyStackError("Morto stack is empty")
        else:
            return self.take_all_cards()


class Meld(Stack):
    """A meld of cards of the same suit (except one optional wildcard) in ascending order."""

    def __init__(self, cards_list: list[Card]) -> None:
        """Meld constructor takes a list of cards and creates a meld if it is a valid meld."""

        super().__init__(cards_list, True, False)

        self.sort()
        self.suit: Suit | None = self.set_meld_suit()

        if not self.is_valid_meld():  # if the meld is not valid, raise an error
            raise InvalidMeldError("The meld is not valid")

    def set_meld_suit(self) -> Suit | None:
        """Sets the suit of the meld based on the cards it has and returns the suit."""
        # if any two cards in the meld have the same suit, then set the suit of the meld to
        # that suit
        # assumes that the meld actually has just one suit, except occasional wildcard
        for i in range(len(self.cards)):
            for j in range(i + 1, len(self.cards)):
                if self.cards[i].suit == self.cards[j].suit:
                    return self.cards[i].suit
        return None

    def is_wildcard_in_meld(self, i: int) -> bool:
        card = self.cards[i]
        if card.rank is None:  # Joker
            return True
        elif card.rank == Rank.TWO:
            if card.suit != self.suit:
                return True
            else:  # 2 of the same suit
                # it is a natural 2 if it is preceded by a 1 or followed by a 3
                if i > 0 and self.cards[i - 1].rank == Rank.ACE:
                    return False
                if i < len(self.cards) - 1 and self.cards[i + 1].rank == Rank.THREE:
                    return False
                return True
        return False

    def is_valid_meld(self) -> bool:
        if len(self.cards) < 3:
            return False

        wildcard_count = self.get_wildcard_count()
        if wildcard_count > 1:
            return False

        if self.has_two_cards_trying_to_occupy_same_rank():
            return False

        # Find first non-wildcard card
        first_card_index = -1
        for i in range(len(self.cards)):
            if not self.is_wildcard_in_meld(i):
                first_card_index = i
                break

        if first_card_index == -1:  # all wildcards
            return True

        # Check cards after first non-wildcard card
        expected_rank_value = self.cards[first_card_index].rank
        if expected_rank_value is None:
            return False
        for i in range(first_card_index, len(self.cards)):
            if not self.is_wildcard_in_meld(i):
                if self.cards[i].rank != expected_rank_value:
                    return False
            expected_rank_value += 1

        # Check cards before first non-wildcard card
        expected_rank_value = self.cards[first_card_index].rank
        if expected_rank_value is None:
            return False
        for i in range(first_card_index - 1, -1, -1):
            expected_rank_value -= 1
            if not self.is_wildcard_in_meld(i):
                if self.cards[i].rank != expected_rank_value:
                    return False

        return True

    def get_wildcard_count(self) -> int:
        """Number of wildcards in the meld, assuming the meld is sorted by rank then by suit"""
        wildcard_count = 0
        for i, card in enumerate(self.cards):
            if card.rank is None:  # Joker
                wildcard_count += 1
            elif card.rank == Rank.TWO:
                if card.suit != self.suit:
                    wildcard_count += 1
                else:  # 2 of the same suit
                    is_natural_2 = False
                    if i > 0 and self.cards[i - 1].rank == Rank.ACE:
                        is_natural_2 = True
                    if i < len(self.cards) - 1 and self.cards[i + 1].rank == Rank.THREE:
                        is_natural_2 = True
                    if not is_natural_2:
                        wildcard_count += 1
        return wildcard_count

    def has_two_cards_trying_to_occupy_same_rank(self) -> bool:
        """Assuming the meld is sorted by rank, returns True if the meld has two cards trying to occupy the same rank, False otherwise."""
        # two consecutive 2s may not be trying to occupy the same rank, maybe one of them is a wildcard replacing a 1 or a 3
        # if a two of the meld's suit is the first card, and is followed by a 2, continue loop
        # if a two is the last card, and is preceded by a 2, continue loop
        # if a two in another position
        # if a card is not a 2, and is the same rank as the next card, return True
        for i in range(len(self.cards) - 1):
            if (
                i == 0
                and self.cards[i].rank == Rank.TWO
                and self.cards[i + 1].rank == Rank.TWO
            ):
                continue
            elif (
                i == len(self.cards) - 2
                and self.cards[i].rank == Rank.TWO
                and self.cards[i + 1].rank == Rank.TWO
            ):
                continue
            elif (
                self.cards[i].rank == self.cards[i + 1].rank
                and self.cards[i].rank != Rank.TWO
            ):
                return True
        return False

    def is_dirty(self) -> bool:
        """Returns True if the meld has a wildcard, False otherwise. Assumes meld is sorted"""
        # loop through cards (using index to reference previous and next)
        # looking for any card of a different suit
        # if a card of a different suit is found, return True
        for i in range(len(self.cards)):
            if self.cards[i].suit != self.suit and self.cards[i].rank is not None:
                return True
            elif self.cards[i].rank == Rank.TWO:
                if i == 0:
                    if self.cards[i + 1].rank != Rank.THREE:
                        return True
                elif i == len(self.cards) - 1:
                    if self.cards[i - 1].rank != Rank.ACE:
                        return True
                elif (
                    self.cards[i - 1].rank != Rank.ACE
                    and self.cards[i + 1].rank != Rank.THREE
                ):
                    return True
        return False

    def add_card(self, card: Card) -> None:
        suit = card.suit
        if self.suit == suit:
            rank = card.rank
            if self.is_empty():
                self.add_card_on_top(card)
                return
            bottom_card_rank = self.get_bottom_card().rank
            top_card_rank = self.get_top_card().rank
            if (
                bottom_card_rank is not None
                and rank is not None
                and bottom_card_rank - 1 == rank.value
            ):
                self.add_card_on_bottom(card)
            elif (
                top_card_rank is not None
                and rank is not None
                and top_card_rank + 1 == rank.value
            ):
                self.add_card_on_top(card)
            else:
                raise ValueError("Card cannot enter this meld")

    def add_cards(self, cards: list[Card]) -> None:
        for card in cards:
            self.add_card(card)
