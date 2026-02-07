from games.my_hunter.constants import LoopKind
from games.my_hunter.game import Game


def game_loop_start():
    game = Game(LoopKind.START);
    game.run()
    return game.score * 10


def game_loop_end():
    game = Game(LoopKind.END);
    game.run()
    return game.score * 10


def game_loop_full():
    game = Game(LoopKind.FULL);
    game.run()
    return game.score * 10


def game_loop(loop_kind):
    if isinstance(loop_kind, LoopKind):
        choice = loop_kind
    elif isinstance(loop_kind, str):
        try:
            choice = LoopKind(loop_kind.strip().lower())
        except ValueError as exc:
            raise ValueError("Loop invalide: start, end, full") from exc
    else:
        raise TypeError("Loop invalide: utiliser LoopKind ou str")

    if choice == LoopKind.START:
        return game_loop_start()
    if choice == LoopKind.END:
        return game_loop_end()
    return game_loop_full()
    
if __name__ == '__main__':
    # Choisis ici: ""start"", ""end"", ""full""
    game_loop("end")
