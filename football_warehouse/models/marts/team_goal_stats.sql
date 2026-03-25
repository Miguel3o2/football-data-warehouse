SELECT
    t.name,
    t.tla,
    SUM(home_goals)  AS home_goals_scored,
    SUM(away_goals)  AS away_goals_scored,
    AVG(total_goals) AS avg_goals_per_game,
    MAX(total_goals) AS highest_scoring_game
FROM {{ ref('stg_matches') }} m
JOIN {{ ref('stg_teams') }} t ON m.home_team_id = t.team_id
GROUP BY t.name, t.tla
ORDER BY home_goals_scored DESC