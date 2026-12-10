-- Ukázková data se vloží jen do prázdné tabulky, aby restart nesmazal uživatelské úkoly.
INSERT INTO tasks (title, due_date, priority)
SELECT * FROM (VALUES
    ('Odevzdat 1. etapu semestrálky', CURRENT_DATE + 2, 1),
    ('Zaplatit nájem', CURRENT_DATE - 1, 1),
    ('Zavolat do servisu', CURRENT_DATE, 2),
    ('Koupit dárek k narozeninám', CURRENT_DATE + 4, 2),
    ('Uklidit pracovní stůl', CURRENT_DATE + 7, 3)
) AS data
WHERE NOT EXISTS (SELECT 1 FROM tasks);
