"""PyBuraco is a text-based implementation of the famous card game "Buraco",
also known as Canastra.
"""

import random
from card_logic import (
    Stack,
    Morto,
    Deck,
    Hand,
    BuyingStack,
    TrashStack,
    parse_card_name,
)


class Player:
    def __init__(self, name):
        self.name = name
        self.hand = Hand()

    def append_card(self, card):
        self.hand.add_card_on_top(card)

    def append_cards(self, cards_list):
        self.hand.add_cards_on_top(cards_list)

    def append_stack(self, stack):
        self.append_cards(stack.take_all_cards())

    def pick_card_by_name(self, rank, suit):
        return self.hand.take_card_by_name(rank, suit)

    def get_cards(self):
        return self.hand.cards


class TableSide(list):
    def add_sequence(self, sequence):
        if len(sequence) < 3:
            raise Exception("Sequence must have at least 3 cards")
        self.append(sequence)


class BuracoGame:
    def __init__(self, is_four_player):
        deck1 = Deck()
        deck2 = Deck()
        self.big_deck = Stack(deck1.cards + deck2.cards, False, False)

        self.is_four_player = is_four_player
        if self.is_four_player == False:
            self.players = [Player("Jack"), Player("Bob")]
        else:
            self.players = [
                Player("Jack"),
                Player("Bob"),
                Player("James"),
                Player("Barbara"),
            ]

        for player in self.players:
            player.append_cards(self.big_deck.deal_cards(11))

        self.mortos = [
            Morto(self.big_deck.deal_cards(11)),
            Morto(self.big_deck.deal_cards(11)),
        ]

        self.buying_stack = BuyingStack(self.big_deck.take_all_cards())
        self.trash_stack = TrashStack()

        self.table_sides = [TableSide(), TableSide()]

        self.player_now = self.players[0]

    def play_game(self):
        # main game loop
        while True:
            for player in self.players:
                self.player_now = player

                self.situation_report()

                player_buy_decision = self.get_player_buy_decision()

                if player_buy_decision == "m":
                    self.buy_from_buying_stack()
                else:
                    self.buy_from_trash_stack()

                self.situation_report()
                self.play_turn()

                self.player_discards()
                
                # Check if player has no cards left (batida)
                if len(self.player_now.hand.cards) == 0:
                    self.handle_batida()

    def get_table_side_index(self) -> int:
        """Get the table side index for the current player."""
        if self.is_four_player:
            # Players 0,1 share side 0; players 2,3 share side 1
            return 0 if self.players.index(self.player_now) < 2 else 1
        else:
            # Players 0,1 have sides 0,1 respectively
            return self.players.index(self.player_now)

    def play_turn(self):
        player_action = self.get_player_action()
        if player_action == "b":
            self.create_new_sequence()
        elif player_action == "a":
            self.add_cards_to_sequence()
        # 'd' means discard only, so no action needed here

    def create_new_sequence(self):
        """Allow player to create a new sequence from their hand."""
        print("Creating a new sequence. Enter at least 3 cards (format: 'rank-suit', e.g., '7-P').")
        cards_list = []
        
        while len(cards_list) < 3:
            card_name_string = input(f"Card {len(cards_list) + 1} (need at least 3): ")
            try:
                rank, suit = parse_card_name(card_name_string)
                card = self.player_now.pick_card_by_name(rank, suit)
                if card is None:
                    print(f"Card {card_name_string} not found in hand.")
                    continue
                cards_list.append(card)
            except (ValueError, IndexError) as e:
                print(f"Invalid card format: {e}")
        
        while True:
            more = input("Add another card (or 'p' to place sequence): ")
            if more.lower() == "p":
                break
            try:
                rank, suit = parse_card_name(more)
                card = self.player_now.pick_card_by_name(rank, suit)
                if card is None:
                    print(f"Card {more} not found in hand.")
                    continue
                cards_list.append(card)
            except (ValueError, IndexError) as e:
                print(f"Invalid card format: {e}")
        
        try:
            # Sort cards by rank to ensure sequence order
            cards_list.sort(key=lambda c: c.rank)
            # Validate all cards are same suit (basic validation)
            suits = {card.suit for card in cards_list}
            if len(suits) > 1:
                print("Error: All cards in a sequence must be the same suit.")
                self.player_now.append_cards(cards_list)
                return
            
            from card_logic import Sequence
            sequence = Sequence(cards_list)
            table_side_index = self.get_table_side_index()
            self.table_sides[table_side_index].add_sequence(sequence)
            print(f"Sequence created with {len(cards_list)} cards.")
        except ValueError as e:
            print(f"Cannot create sequence: {e}")
            # Return cards to hand
            self.player_now.append_cards(cards_list)

    def add_cards_to_sequence(self):
        """Allow player to add cards to an existing sequence."""
        table_side_index = self.get_table_side_index()
        table_side = self.table_sides[table_side_index]
        
        if len(table_side) == 0:
            print("No sequences available to add cards to.")
            return
        
        # Show available sequences
        print("Available sequences:")
        for i, seq in enumerate(table_side):
            print(f"  {i}: {[str(c) for c in seq.cards]}")
        
        try:
            seq_index = int(input("Which sequence (enter index)? "))
            if seq_index < 0 or seq_index >= len(table_side):
                print("Invalid sequence index.")
                return
            
            sequence = table_side[seq_index]
            card_name_string = input("Card to add (format: 'rank-suit'): ")
            rank, suit = parse_card_name(card_name_string)
            card = self.player_now.pick_card_by_name(rank, suit)
            
            if card is None:
                print("Card not found in hand.")
                return
            
            sequence.add_card(card)
            print(f"Added {card} to sequence.")
        except (ValueError, IndexError) as e:
            print(f"Error: {e}")

    def get_player_action(self):
        while True:
            choice = input(
                "Você quer: baixar um jogo novo ('b'), adicionar cartas em um jogo ('a') ou só descartar ('d')?"
            )
            if choice in ["b", "a", "d"]:
                return choice
            else:
                raise Exception("Choose either 'b', 'a' or 'd'")

    def situation_report(self):
        player_now = self.player_now
        print(f"Player {player_now.name}")
        print(f"Cards in hand: {player_now.get_cards()}")
        print(f"Cards in trash: {self.trash_stack.get_cards()}")

    def get_player_buy_decision(self):
        while True:
            choice = input("Comprar do monte ('m') ou do lixo ('l')?")
            if choice in ["l", "m"]:
                return choice
            else:
                raise Exception("Choose either 'l' or 'm'")

    def buy_from_buying_stack(self):
        player_now = self.player_now
        while True:
            if self.buying_stack.get_size() > 0:
                card = self.buying_stack.buy()
                player_now.append_card(card)
                print(f"Player {player_now.name} bought {card}")
                return

            elif self.mortos_are_empty():
                self.end_game_empty()
                return

            else:
                self.morto_becomes_buying_stack()

    def buy_from_trash_stack(self):
        player_now = self.player_now
        player_now.append_cards(self.trash_stack.buy())
        print(f"Player {player_now.name} bought from trash stack")
        return

    def mortos_are_empty(self) -> bool:
        return self.mortos[0].is_empty() and self.mortos[1].is_empty()

    def end_game_empty(self):
        """End game when buying stack runs out and mortos are empty."""
        print("Game over - buying stack empty and mortos empty")
        self.calculate_scores()
        exit(0)

    def end_game_batida(self):
        """End game when a player/pair gets their second batida."""
        print(f"Game over - {self.player_now.name} got second batida!")
        self.calculate_scores()
        exit(0)

    def calculate_scores(self):
        """Calculate and display final scores."""
        print("\n=== Final Scores ===")
        for i, player in enumerate(self.players):
            table_side_index = 0 if (not self.is_four_player and i == 0) or (self.is_four_player and i < 2) else 1
            table_side = self.table_sides[table_side_index]
            
            total_points = 0
            canastras = 0
            clean_canastras = 0
            
            for sequence in table_side:
                seq_points = sum(self.card_points(card) for card in sequence.cards)
                total_points += seq_points
                
                if len(sequence.cards) >= 7:
                    canastras += 1
                    # Check if clean (no jokers or 2s as placeholders)
                    has_joker_or_two = any(card.rank == 2 or (card.rank == 0 and card.suit == "J") for card in sequence.cards)
                    if not has_joker_or_two:
                        clean_canastras += 1
                        total_points += 200  # Clean canastra bonus
                    else:
                        total_points += 100  # Dirty canastra bonus
            
            # Penalty for cards left in hand
            hand_penalty = sum(self.card_points(card) for card in player.hand.cards)
            total_points -= hand_penalty
            
            print(f"{player.name}: {total_points} points ({canastras} canastras, {clean_canastras} clean)")

    def card_points(self, card) -> int:
        """Return point value of a card."""
        if card.rank >= 4 and card.rank <= 7:
            return 5
        elif card.rank == 1 or card.rank == 11 or card.rank == 12 or card.rank == 13:
            return 10
        elif card.rank == 2 or card.rank == 3:
            return 20
        else:
            return 0

    def morto_becomes_buying_stack(self):
        if self.mortos[0].is_empty():
            self.buying_stack.append_stack(self.mortos[1])
        else:
            self.buying_stack.append_stack(self.mortos[0])

    def player_discards(self):
        """Player discards one card to the trash stack."""
        if len(self.player_now.hand.cards) == 0:
            return  # Player has no cards to discard
        
        print(f"Your hand: {[str(c) for c in self.player_now.hand.cards]}")
        card_name_string = input("Card to discard (format: 'rank-suit'): ")
        
        try:
            rank, suit = parse_card_name(card_name_string)
            card = self.player_now.pick_card_by_name(rank, suit)
            
            if card is None:
                print("Card not found in hand. Discarding first card.")
                card = self.player_now.hand.take_top_card()
            
            self.trash_stack.add_card_on_top(card)
            print(f"Discarded {card}")
        except (ValueError, IndexError) as e:
            print(f"Error discarding card: {e}. Discarding first card.")
            if len(self.player_now.hand.cards) > 0:
                card = self.player_now.hand.take_top_card()
                self.trash_stack.add_card_on_top(card)

    def handle_batida(self):
        """Handle when a player runs out of cards (batida)."""
        player_index = self.players.index(self.player_now)
        table_side_index = self.get_table_side_index()
        
        # Check if this player/pair already got a morto
        if not hasattr(self, 'first_batida_player'):
            # First batida - give morto
            self.first_batida_player = table_side_index
            self.give_morto()
            print(f"Player {self.player_now.name} got the first morto!")
        elif self.first_batida_player == table_side_index:
            # Same player/pair got second batida - game ends
            self.end_game_batida()
        else:
            # Other player/pair got morto - game continues
            self.second_batida_player = table_side_index
            self.give_morto()
            print(f"Player {self.player_now.name} got the second morto!")

    def give_morto(self):
        """Give a morto to the current player."""
        player_now = self.player_now
        if self.mortos[0].is_empty():
            if not self.mortos[1].is_empty():
                player_now.append_stack(self.mortos[1])
        else:
            player_now.append_stack(self.mortos[0])
