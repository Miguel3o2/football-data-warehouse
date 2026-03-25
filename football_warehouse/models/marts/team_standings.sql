WITH home AS (
    SELECT
        home_team_id AS team_id,
        COUNT(*)                                           AS home_played,
        SUM(CASE WHEN winner = 'HOME_TEAM' THEN 1 ELSE 0 END) AS home_wins,
        SUM(CASE WHEN winner = 'DRAW'      THEN 1 ELSE 0 END) AS home_draws,
        SUM(CASE WHEN winner = 'AWAY_TEAM' THEN 1 ELSE 0 END) AS home_losses,
        SUM(home_goals)                                    AS home_scored,
        SUM(away_goals)                                    AS home_conceded
    FROM {{ ref('stg_matches') }}
    GROUP BY home_team_id
),
away AS (
    SELECT
        away_team_id AS team_id,
        COUNT(*)                                           AS away_played,
        SUM(CASE WHEN winner = 'AWAY_TEAM' THEN 1 ELSE 0 END) AS away_wins,
        SUM(CASE WHEN winner = 'DRAW'      THEN 1 ELSE 0 END) AS away_draws,
        SUM(CASE WHEN winner = 'HOME_TEAM' THEN 1 ELSE 0 END) AS away_losses,
        SUM(away_goals)                                    AS away_scored,
        SUM(home_goals)                                    AS away_conceded
    FROM {{ ref('stg_matches') }}
    GROUP BY away_team_id
)
SELECT
    t.name,
    t.tla,
    home_played + away_played                              AS played,
    home_wins + away_wins                                  AS wins,
    home_draws + away_draws                                AS draws,
    home_losses + away_losses                              AS losses,
    (home_wins + away_wins) * 3 + (home_draws + away_draws) AS points,
    home_scored + away_scored                              AS goals_scored,
    home_conceded + away_conceded                          AS goals_conceded,
    (home_scored + away_scored) - (home_conceded + away_conceded) AS goal_difference
FROM home h
JOIN away a ON h.team_id = a.team_id
JOIN {{ ref('stg_teams') }} t ON h.team_id = t.team_id
ORDER BY points DESC, goal_difference DESC