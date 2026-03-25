import requests
import psycopg2
from datetime import datetime

API_KEY = "eb71721e83474d5283d5a419fa042103"
DB = {
    "host": "localhost",
    "dbname": "postgres",
    "user": "postgres",
    "password": "5157776",
    "port": 5432
}

# ── EXTRACT ──────────────────────────────────────────
def extract():
    url = "https://api.football-data.org/v4/competitions/PL/matches"
    headers = {"X-Auth-Token": API_KEY}
    params = {"season": "2024"}
    response = requests.get(url, headers=headers, params=params)
    data = response.json()
    print(data)
    print(f"Extracted {len(data['matches'])} matches")
    return data["matches"]

# ── TRANSFORM ────────────────────────────────────────
def transform(matches):
    teams = {}
    fact_rows = []

    for m in matches:
        if m["status"] != "FINISHED":
            continue

        # collect teams
        for side in ["homeTeam", "awayTeam"]:
            t = m[side]
            teams[t["id"]] = {
                "team_id":    t["id"],
                "name":       t["name"],
                "short_name": t["shortName"],
                "tla":        t["tla"]
            }

        # collect match
        fact_rows.append({
            "match_id":     m["id"],
            "match_date":   m["utcDate"][:10],
            "matchday":     m["matchday"],
            "season":       2024,
            "home_team_id": m["homeTeam"]["id"],
            "away_team_id": m["awayTeam"]["id"],
            "home_goals":   m["score"]["fullTime"]["home"],
            "away_goals":   m["score"]["fullTime"]["away"],
            "winner":       m["score"]["winner"]
        })

    print(f"Transformed {len(teams)} teams and {len(fact_rows)} matches")
    return list(teams.values()), fact_rows

# ── LOAD ─────────────────────────────────────────────
def load(teams, matches):
    conn = psycopg2.connect(**DB)
    cur = conn.cursor()

    # load teams
    for t in teams:
        cur.execute("""
            INSERT INTO dim_teams (team_id, name, short_name, tla)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (team_id) DO NOTHING
        """, (t["team_id"], t["name"], t["short_name"], t["tla"]))

    # load matches
    for m in matches:
        cur.execute("""
            INSERT INTO fact_matches
                (match_id, match_date, matchday, season,
                 home_team_id, away_team_id, home_goals, away_goals, winner)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (match_id) DO NOTHING
        """, (m["match_id"], m["match_date"], m["matchday"], m["season"],
              m["home_team_id"], m["away_team_id"], m["home_goals"],
              m["away_goals"], m["winner"]))

    conn.commit()
    cur.close()
    conn.close()
    print(f"Loaded {len(teams)} teams and {len(matches)} matches into PostgreSQL")

# ── RUN ───────────────────────────────────────────────
matches = extract()
teams, fact_rows = transform(matches)
load(teams, fact_rows)
print("Pipeline complete.")