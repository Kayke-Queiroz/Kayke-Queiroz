import json
import os
import sys
import urllib.request

STATE_FILE = "game_state.json"
SVG_FILE = "game.svg"
USERNAME = os.environ.get("GITHUB_USER", "Kayke-Queiroz")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

COLORS = {
    "NONE": "#161b22",
    "FIRST_QUARTILE": "#0e4429",
    "SECOND_QUARTILE": "#006d32",
    "THIRD_QUARTILE": "#26a641",
    "FOURTH_QUARTILE": "#39d353",
}

def fetch_contributions():
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                contributionLevel
                date
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "readme-game",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def load_state(cols, rows):
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    else:
        state = {"x": cols // 2, "y": rows // 2, "moves": 0, "last_player": "ninguém"}
    state["cols"] = cols
    state["rows"] = rows
    state["x"] = max(0, min(cols - 1, state.get("x", 0)))
    state["y"] = max(0, min(rows - 1, state.get("y", 0)))
    return state

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def generate_svg(weeks, state):
    cell = 12
    gap = 3
    step = cell + gap
    pad = 14
    cols = len(weeks)
    rows = 7

    w = cols * step - gap + pad * 2
    h = rows * step - gap + pad * 2 + 28

    rects = []
    for c, week in enumerate(weeks):
        for r, day in enumerate(week["contributionDays"]):
            level = day["contributionLevel"]
            color = COLORS.get(level, "#161b22")
            cx = pad + c * step
            cy = pad + r * step
            rects.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2" fill="{color}"/>')

    px = pad + state["x"] * step + cell / 2
    py = pad + state["y"] * step + cell / 2

    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{w}" height="{h}" rx="10" fill="#0d1117"/>
  {"".join(rects)}
  <!-- Pac-Man na célula atual -->
  <circle cx="{px}" cy="{py}" r="6.5" fill="#facc15"/>
  <circle cx="{px + 2}" cy="{py - 2.5}" r="1.2" fill="#0d1117"/>
  <text x="{w/2}" y="{h - 9}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#8b949e">
    Posição: ({state["x"]}, {state["y"]}) | Movimentos: {state["moves"]} | Último jogador: @{state["last_player"]}
  </text>
</svg>'''

    with open(SVG_FILE, "w", encoding="utf-8") as f:
        f.write(svg)

def main():
    direction = sys.argv[1].strip().lower() if len(sys.argv) > 1 else "none"
    player = os.environ.get("GAME_PLAYER", "visitante")

    weeks = fetch_contributions()
    if not weeks:
        print("Erro: não foi possível buscar as contribuições (verifique GITHUB_TOKEN).")
        sys.exit(1)

    cols = len(weeks)
    rows = 7
    state = load_state(cols, rows)

    if direction == "up":
        state["y"] = max(0, state["y"] - 1)
    elif direction == "down":
        state["y"] = min(rows - 1, state["y"] + 1)
    elif direction == "left":
        state["x"] = max(0, state["x"] - 1)
    elif direction == "right":
        state["x"] = min(cols - 1, state["x"] + 1)

    if direction in {"up", "down", "left", "right"}:
        state["moves"] = state.get("moves", 0) + 1
        state["last_player"] = player

    save_state(state)
    generate_svg(weeks, state)

if __name__ == "__main__":
    main()
