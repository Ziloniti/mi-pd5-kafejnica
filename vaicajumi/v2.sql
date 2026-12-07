-- V2: katra pasūtījuma kopsumma centos.
SELECT p.id,                                          -- pasūtījuma numurs
       p.klients,                                     -- klienta vārds
       SUM(r.daudzums * r.cena_centi) AS kopsumma_centi  -- katrai rindai daudzums × cena, tad visas rindas saskaita
FROM pasutijumi AS p                                  -- ņem pasūtījumus (saīsinātais nosaukums p)
JOIN pasutijuma_rindas AS r                           -- pievieno katra pasūtījuma rindas (saīsinātais nosaukums r)
  ON r.pasutijuma_id = p.id                           -- rinda pieder pasūtījumam, ja tās pasutijuma_id sakrīt ar pasūtījuma id
GROUP BY p.id, p.klients                              -- sagrupē rindas pa pasūtījumiem, lai SUM skaitītu katram atsevišķi
ORDER BY p.id;                                        -- kārto pēc pasūtījuma numura augošā secībā
