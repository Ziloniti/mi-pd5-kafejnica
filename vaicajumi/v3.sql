-- V3: trīs visvairāk pārdotie ēdieni.
SELECT e.nosaukums,                        -- ēdiena nosaukums
       SUM(r.daudzums) AS pardots          -- cik gabalu no šī ēdiena pārdots visos pasūtījumos kopā
FROM pasutijuma_rindas AS r                -- ņem visas pasūtījumu rindas (saīsinātais nosaukums r)
JOIN edieni AS e                           -- pievieno ēdienu tabulu, lai iegūtu nosaukumu (saīsinātais nosaukums e)
  ON e.id = r.ediena_id                    -- rinda atbilst ēdienam, ja tās ediena_id sakrīt ar ēdiena id
GROUP BY e.id, e.nosaukums                 -- sagrupē rindas pa ēdieniem, lai SUM skaitītu katram atsevišķi
ORDER BY pardots DESC, e.nosaukums         -- vispirms visvairāk pārdotie; ja skaits vienāds – pēc nosaukuma alfabētiski
LIMIT 3;                                   -- rāda tikai pirmos trīs
