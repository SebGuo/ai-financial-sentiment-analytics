WITH labels(label) AS (VALUES ('bearish'),('bullish'),('neutral')),
counts AS (
 SELECT model,label,sum(actual=label AND predicted=label) AS tp,
 sum(actual=label) AS support,sum(predicted=label) AS calls,
 sum(actual=predicted) AS hits,count(*) AS n,
 sum(predicted='invalid') AS invalid
 FROM predictions CROSS JOIN labels GROUP BY model,label
)
SELECT model, n, invalid, round(1.0*hits/n,4) AS accuracy,
 round(avg(coalesce(2.0*tp/nullif(support+calls,0),0)),4) AS macro_f1
 FROM counts GROUP BY model,n,invalid,hits ORDER BY macro_f1 DESC;
