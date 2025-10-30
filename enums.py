"""This module contains the Enums used in the PyBuraco game."""

from enum import IntEnum, StrEnum


class Suit(StrEnum):
    """This class represents the suit of a card."""

    CLUBS = "C"
    SPADES = "E"
    HEARTS = "O"
    DIAMONDS = "P"


class Rank(IntEnum):
    """This class represents the rank of a card."""

    ACE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13


class PlayerBuyDecision(StrEnum):
    """This class represents the player's decision to buy from the buying stack or the trash stack."""

    BUYING_STACK = "m"
    TRASH_STACK = "l"


class PlayerAction(StrEnum):
    """This class represents the player's action to either create a new meld, add to an existing meld, or discard."""

    NEW_MELD = "b"
    ADD_TO_MELD = "a"
    DISCARD = "d"
