WITH scores AS (
 SELECT *, max(CASE WHEN model='Majority baseline' THEN macro_f1 END) OVER () AS baseline
 FROM history
)
SELECT rank() OVER (ORDER BY macro_f1 DESC) AS position, model, accuracy, macro_f1,
round(macro_f1-baseline,4) AS gain_over_majority FROM scores ORDER BY position;
