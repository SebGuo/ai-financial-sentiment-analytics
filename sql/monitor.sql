CREATE VIEW daily AS
SELECT day, brand, topic, count(*) AS posts,
       sum(tone='negative') AS complaints
FROM feedback WHERE tone != 'invalid' GROUP BY day,brand,topic;

-- Pool the prior seven calendar days so low-volume days have less weight.
CREATE VIEW signals AS
WITH windows AS (
 SELECT *, sum(complaints) OVER prior AS previous_bad,
           sum(posts) OVER prior AS previous_n,
           count(*) OVER prior AS days_seen
 FROM daily
 WINDOW prior AS (PARTITION BY brand,topic ORDER BY julianday(day)
                  RANGE BETWEEN 7 PRECEDING AND 1 PRECEDING)
), rates AS (
 SELECT *, 1.0*complaints/posts AS rate,
        1.0*previous_bad/nullif(previous_n,0) AS baseline
 FROM windows
)
SELECT day,brand,topic,posts,complaints, round(100*rate,1) AS negative_pct,
 round(100*baseline,1) AS prior_pct, round(100*(rate-baseline),1) AS change_pp,
 CASE WHEN days_seen<7 OR posts<10 OR previous_n<70 THEN 'Insufficient data'
      WHEN complaints>=5 AND rate-baseline>=0.20-1e-10 THEN 'Review'
      ELSE 'Monitor' END AS action
FROM rates;

CREATE VIEW queue AS
SELECT s.day,s.brand,s.topic,f.id,f.message
FROM signals s JOIN feedback f USING(day,brand,topic)
WHERE action='Review' AND tone='negative';
