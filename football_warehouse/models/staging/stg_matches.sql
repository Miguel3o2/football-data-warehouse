SELECT
    match_id,
    match_date,
    matchday,
    season,
    home_team_id,
    away_team_id,
    home_goals,
    away_goals,
    winner,
    home_goals + away_goals AS total_goals,
    CASE
        WHEN winner = 'HOME_TEAM' THEN 'Home Win'
        WHEN winner = 'AWAY_TEAM' THEN 'Away Win'
        ELSE 'Draw'
    END AS result
FROM public.fact_matches