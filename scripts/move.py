import json
import os
import sys

STATE_FILE = "game_state.json"
SVG_FILE = "game.svg"

def load_state():
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def generate_svg(state):
    cell = 44
    pad = 12
    w = state["cols"] * cell + pad * 2
    h = state["rows"] * cell + pad * 2 + 28

    cells_svg = []
    for r in range(state["rows"]):
        for c in range(state["cols"]):
            cx = pad + c * cell
            cy = pad + r * cell
            cells_svg.append(
                f'<rect x="{cx}" y="{cy}" width="{cell-4}" height="{cell-4}" '
                f'rx="6" fill="#161b22" stroke="#30363d" stroke-width="1"/>'
            )

    px = pad + state["x"] * cell + (cell - 4) / 2
    py = pad + state["y"] * cell + (cell - 4) / 2

    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{w}" height="{h}" rx="12" fill="#0d1117"/>
  {"".join(cells_svg)}
  <circle cx="{px}" cy="{py}" r="13" fill="#facc15"/>
  <circle cx="{px + 4}" cy="{py - 5}" r="2.2" fill="#0d1117"/>
  <text x="{w/2}" y="{h - 10}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#8b949e">
    Movimentos: {state["moves"]} | Último jogador: @{state["last_player"]}
  </text>
</svg>'''

    with open(SVG_FILE, "w", encoding="utf-8") as f:
        f.write(svg)

def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/move.py [up|down|left|right]")
        sys.exit(1)

    direction = sys.argv[1].strip().lower()
    player = os.environ.get("GAME_PLAYER", "visitante")
    state = load_state()

    if direction == "up":
        state["y"] = max(0, state["y"] - 1)
    elif direction == "down":
        state["y"] = min(state["rows"] - 1, state["y"] + 1)
    elif direction == "left":
        state["x"] = max(0, state["x"] - 1)
    elif direction == "right":
        state["x"] = min(state["cols"] - 1, state["x"] + 1)

    state["moves"] += 1
    state["last_player"] = player

    save_state(state)
    generate_svg(state)

if __name__ == "__main__":
    main()
