-- Kafejnīcas „Pupiņa” datu bāzes shēma (SQLite).
-- Visas naudas summas glabā centos (veseli skaitļi).

-- Ēdienkarte: visi ēdieni un dzērieni.
CREATE TABLE edieni (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nosaukums   TEXT    NOT NULL UNIQUE,
    kategorija  TEXT    NOT NULL CHECK (kategorija IN ('dzēriens', 'ēdiens', 'deserts')),
    cena_centi  INTEGER NOT NULL CHECK (cena_centi > 0),
    pieejams    INTEGER NOT NULL DEFAULT 1 CHECK (pieejams IN (0, 1))
);

-- Pasūtījumi: kurš pasūtīja, kad un kādā stāvoklī pasūtījums ir.
CREATE TABLE pasutijumi (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    klients     TEXT    NOT NULL,
    izveidots   TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    statuss     TEXT    NOT NULL DEFAULT 'jauns'
                CHECK (statuss IN ('jauns', 'gatavo', 'gatavs', 'izsniegts'))
);

-- Pasūtījuma rindas: viena rinda = viens ēdiens vienā pasūtījumā.
CREATE TABLE pasutijuma_rindas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    pasutijuma_id  INTEGER NOT NULL REFERENCES pasutijumi(id),
    ediena_id      INTEGER NOT NULL REFERENCES edieni(id),
    daudzums       INTEGER NOT NULL CHECK (daudzums BETWEEN 1 AND 10),
    -- Ēdiena cena pasūtīšanas brīdī (vēlāk cena ēdienkartē var mainīties).
    cena_centi     INTEGER NOT NULL
);
