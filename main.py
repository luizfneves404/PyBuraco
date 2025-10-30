"""PyBuraco is a text-based implementation of the famous card game "Buraco",
also known as Canastra.
"""

from card_logic import (
    BuyingStack,
    Card,
    Deck,
    Meld,
    Morto,
    Stack,
    TrashStack,
    parse_card_name,
)
from enums import PlayerAction, PlayerBuyDecision, Rank, Suit


class Player:
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.hand: Stack = Stack()

    def add_card(self, card: Card) -> None:
        self.hand.add_card_on_top(card)

    def add_cards(self, cards_list: list[Card]) -> None:
        self.hand.add_cards_on_top(cards_list)

    def add_stack(self, stack: Stack) -> None:
        self.add_cards(stack.take_all_cards())

    def take_card_by_name(
        self,
        rank: Rank | None,
        suit: Suit | None,
    ) -> Card | None:
        return self.hand.take_card_by_name(rank, suit)

    def get_cards(self) -> list[Card]:
        return self.hand.cards

    def get_card_names(self) -> list[str]:
        return self.hand.get_card_names()

    def is_batido(self) -> bool:
        return self.hand.is_empty()

    def sort_hand(self) -> None:
        print(f"Before sorting: {self.hand.get_card_names()}")
        self.hand.sort()
        print(f"After sorting: {self.hand.get_card_names()}")


class BuracoGame:
    def __init__(self, is_four_player: bool) -> None:
        self.big_deck: Stack = Stack(
            Deck().take_all_cards() + Deck().take_all_cards(), False, False
        )
        self.big_deck.shuffle()

        self.table_sides: list[list[Meld]] = [[], []]

        self.is_four_player: bool = is_four_player
        if self.is_four_player is False:
            self.players: list[Player] = [Player("Jack"), Player("Bob")]

            self.team_1: list[Player] = [self.players[0]]
            self.team_2: list[Player] = [self.players[1]]

        else:
            self.players = [
                Player("Jack"),
                Player("Bob"),
                Player("James"),
                Player("Barbara"),
            ]
            self.team_1 = [self.players[0], self.players[2]]
            self.team_2 = [self.players[1], self.players[3]]

        for player in self.players:
            player.add_cards(self.big_deck.take_top_cards(11))
            player.sort_hand()

        self.mortos: list[Morto] = [
            Morto(self.big_deck.take_top_cards(11)),
            Morto(self.big_deck.take_top_cards(11)),
        ]

        self.buying_stack: BuyingStack = BuyingStack(self.big_deck.take_all_cards())
        self.trash_stack: TrashStack = TrashStack()

        self.player_now: Player = self.players[0]
        self.batidas: list[int] = [0, 0]

    def batida(self) -> bool:
        """ran when a player is batido (has no cards)

        Returns:
            bool: whether or not the game has ended
        """
        team_index = 0 if self.player_now in self.team_1 else 1
        if self.batidas[team_index] == 0:
            self.batidas[team_index] += 1
            if len(self.mortos) > 0:
                self.player_now.add_stack(self.mortos.pop())
            return False
        else:
            self.end_game()
            return True

    def end_game(self) -> None:
        """End game and calculate scores."""
        print("\n=== Game Over ===")
        self.calculate_scores()

    def calculate_scores(self) -> None:
        """Calculate and display final scores."""
        print("\n=== Final Scores ===")
        for i, player in enumerate(self.players):
            team_index = 0 if player in self.team_1 else 1
            table_side = self.table_sides[team_index]

            total_points = 0
            canastras = 0
            clean_canastras = 0

            for meld in table_side:
                meld_points = sum(self.card_points(card) for card in meld.cards)
                total_points += meld_points

                if len(meld.cards) >= 7:
                    canastras += 1
                    # Check if clean (no wildcards)
                    has_wildcard = any(card.is_wildcard() for card in meld.cards)
                    if not has_wildcard:
                        clean_canastras += 1
                        total_points += 200  # Clean canastra bonus
                    else:
                        total_points += 100  # Dirty canastra bonus

            # Penalty for cards left in hand
            hand_penalty = sum(self.card_points(card) for card in player.hand.cards)
            total_points -= hand_penalty

            print(
                f"{player.name}: {total_points} points ({canastras} canastras, {clean_canastras} clean)"
            )

    def card_points(self, card: Card) -> int:
        """Return point value of a card."""
        if card.rank is None:  # Joker
            return 50
        elif card.rank.value >= 4 and card.rank.value <= 7:
            return 5
        elif card.rank in [Rank.ACE, Rank.JACK, Rank.QUEEN, Rank.KING]:
            return 10
        elif card.rank in [Rank.TWO, Rank.THREE]:
            return 20
        else:
            return 0

    def play_game(self) -> None:
        # main game loop
        while True:
            for player in self.players:
                self.player_now = player

                self.situation_report()

                player_buy_decision = self.get_player_buy_decision()

                if player_buy_decision == PlayerBuyDecision.BUYING_STACK:
                    if self.buy_from_buying_stack():
                        return
                else:
                    self.buy_from_trash_stack()

                self.situation_report()

                self.play_turn()

                if self.player_now.is_batido():
                    if self.batida():
                        return
                    self.situation_report()
                    self.play_turn()

                self.player_discards()

                # sourcery skip: merge-nested-ifs
                if self.player_now.is_batido():
                    if self.batida():
                        return
                    self.situation_report()

    def play_turn(self) -> None:
        player_action = self.get_player_action()
        team_index = 0 if self.player_now in self.team_1 else 1

        if player_action == PlayerAction.ADD_TO_MELD:
            # get the cards to be added, while removing them from the player's hand
            cards_to_be_added = self.take_cards_to_be_added()
            # get the meld to be added to
            meld_to_be_added_to = self.get_meld_to_be_added_to()
            # add the cards to the meld
            meld_to_be_added_to.add_cards(cards_to_be_added)

        elif player_action == PlayerAction.NEW_MELD:
            # get the cards to be added, while removing them from the player's hand
            cards_to_be_added = self.take_cards_to_be_added()
            self.table_sides[team_index].append(Meld(cards_to_be_added))

    def player_discards(self) -> None:
        """Player discards one card to the trash stack."""
        if self.player_now.hand.is_empty():
            return  # Player has no cards to discard

        try:
            card_name_string = input(
                "Qual carta você quer descartar? (Ex: '7P' para 7 de paus) "
            )
            card_to_be_discarded = self.player_now.take_card_by_name(
                *parse_card_name(card_name_string)
            )
            if card_to_be_discarded is not None:
                self.trash_stack.add_card_on_top(card_to_be_discarded)
            else:
                print("Card not found in hand. Discarding first card.")
                if not self.player_now.hand.is_empty():
                    card = self.player_now.hand.take_top_card()
                    self.trash_stack.add_card_on_top(card)
        except (ValueError, IndexError) as e:
            print(f"Error discarding card: {e}. Discarding first card.")
            if not self.player_now.hand.is_empty():
                card = self.player_now.hand.take_top_card()
                self.trash_stack.add_card_on_top(card)

    def take_cards_to_be_added(self) -> list[Card]:
        cards_to_be_added: list[Card | None] = []

        card_name_string = input(
            "Digite a carta que deseja selecionar. (Ex: '7P' para 7 de paus) "
        )

        if card_name_string == "p":
            return [card for card in cards_to_be_added if card is not None]
        else:
            cards_to_be_added.append(
                self.player_now.take_card_by_name(*parse_card_name(card_name_string))
            )

        while card_name_string != "p":
            card_name_string = input(
                "Se quiser adicionar mais uma, só digitar. Se quiser parar, digite 'p'. "
            )

            if card_name_string == "p":
                return [card for card in cards_to_be_added if card is not None]
            else:
                cards_to_be_added.append(
                    self.player_now.take_card_by_name(
                        *parse_card_name(card_name_string)
                    )
                )

        return [card for card in cards_to_be_added if card is not None]

    def get_meld_to_be_added_to(self) -> Meld:
        # list all of the melds in the table side of the person that is playing (player_now), numbering them
        print("Jogos no seu lado da mesa:")
        team_index = 0 if self.player_now in self.team_1 else 1
        for i, meld in enumerate(self.table_sides[team_index]):
            print(f"{i}: {meld}")

        return self.table_sides[team_index][int(input("A qual você quer adicionar? "))]

    def get_player_action(self) -> PlayerAction:
        while True:
            choice = input(
                "\nYou quer: baixar um jogo novo ('b'), adicionar cartas em um jogo ('a') ou só descartar ('d')? "
            )
            if choice in [
                PlayerAction.NEW_MELD.value,
                PlayerAction.ADD_TO_MELD.value,
                PlayerAction.DISCARD.value,
            ]:
                return PlayerAction(choice)
            else:
                print("Choose either 'b', 'a' or 'd'")

    def situation_report(self) -> None:
        player_now = self.player_now
        player_now.sort_hand()
        print("\n")
        print(f"Vez do jogador {player_now.name}")
        # print cartas na mão as a string separated by spaces
        print(f"Cartas na mão: {' '.join(player_now.get_card_names())}")
        # print jogos na mesa as a string separated by spaces
        team_index = 0 if self.player_now in self.team_1 else 1
        print(
            f"Jogos na mesa: {' '.join(str(meld) for meld in self.table_sides[team_index])}"
        )

        # print lixo
        if self.trash_stack.is_empty():
            print("Lixo vazio")
        else:
            print(f"Cartas no lixo: {' '.join(self.trash_stack.get_card_names())}")

    def get_player_buy_decision(self) -> PlayerBuyDecision:
        while True:
            choice = input("\nComprar do monte ('m') ou do lixo ('l')? ")
            if choice in [
                PlayerBuyDecision.BUYING_STACK.value,
                PlayerBuyDecision.TRASH_STACK.value,
            ]:
                return PlayerBuyDecision(choice)
            else:
                print("Choose either 'l' or 'm'")

    def buy_from_buying_stack(self) -> bool:
        """buys from buying stack

        Returns:
            bool: whether the game has ended or not
        """
        player_now = self.player_now
        while True:
            if self.buying_stack.get_size() > 0:
                card = self.buying_stack.buy()
                player_now.add_card(card)
                print(f"\nJogador {player_now.name} comprou {card}")
                return False

            elif not self.mortos_are_empty():
                self.morto_becomes_buying_stack()

            else:
                self.end_game()
                return True

    def buy_from_trash_stack(self) -> None:
        player_now = self.player_now
        player_now.add_cards(self.trash_stack.buy())
        print(f"\nJogador {player_now.name} comprou do lixo")
        return

    def mortos_are_empty(self) -> bool:
        return self.mortos[0].is_empty() and self.mortos[1].is_empty()

    def morto_becomes_buying_stack(self) -> None:
        if self.mortos[0].is_empty():
            self.buying_stack.add_stack_on_top(self.mortos[1])
        else:
            self.buying_stack.add_stack_on_top(self.mortos[0])

    def give_morto(self) -> None:
        player_now = self.player_now
        if self.mortos[0].is_empty():
            player_now.add_stack(self.mortos[1])
        else:
            player_now.add_stack(self.mortos[0])


jogo = BuracoGame(False)
jogo.play_game()
