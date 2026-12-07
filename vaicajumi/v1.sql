-- V1: visi pieejamie ēdieni ēdienkartē.
SELECT nosaukums, kategorija, cena_centi  -- kuras kolonnas rādīt
FROM edieni                               -- ņem datus no tabulas edieni
WHERE pieejams = 1                        -- tikai tie ēdieni, kas pašlaik ir pieejami
ORDER BY kategorija, cena_centi;          -- kārto pēc kategorijas, tajā pašā kategorijā – pēc cenas augošā secībā
