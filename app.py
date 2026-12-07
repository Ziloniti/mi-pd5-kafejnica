"""Kafejnīcas „Pupiņa” serveris: REST API un saskarnes failu atdošana."""
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

# Mape, kurā atrodas šis fails. No tās meklē SQL failus un mapi static.
MAPE = Path(__file__).resolve().parent
STATIC_MAPE = MAPE / "static"

# static_folder=None: statiskos failus atdodam paši ar savām funkcijām zemāk.
app = Flask(__name__, static_folder=None)
app.config["KAFEJNICA_DB"] = "kafejnica.db"

# P1: kurš statuss drīkst sekot kuram. Pēc „izsniegts” vairs nekā nav.
NAKAMAIS_STATUSS = {
    "jauns": "gatavo",
    "gatavo": "gatavs",
    "gatavs": "izsniegts",
}


# ---------- Palīgfunkcijas ----------

def izveidot_db(cels):
    """Izveido jaunu datubāzi no shema.sql un sakuma_dati.sql."""
    db = sqlite3.connect(cels)
    try:
        db.executescript((MAPE / "shema.sql").read_text(encoding="utf-8"))
        db.executescript((MAPE / "sakuma_dati.sql").read_text(encoding="utf-8"))
        db.commit()
        db.close()
    except Exception:
        # Ja kaut kas neizdevās, izdzēšam pusgatavo failu, lai nākamreiz mēģinātu no jauna.
        db.close()
        Path(cels).unlink(missing_ok=True)
        raise


def savienojums():
    """Atver savienojumu ar datubāzi; ja faila nav, vispirms to izveido."""
    # Ceļu nolasa katru reizi no jauna (testi to maina).
    cels = Path(app.config["KAFEJNICA_DB"])
    if not cels.is_absolute():
        cels = MAPE / cels
    # Pārbaude jāveic PIRMS connect, jo connect pats izveido tukšu failu.
    if not cels.exists():
        izveidot_db(cels)
    db = sqlite3.connect(cels)
    db.row_factory = sqlite3.Row  # ļauj rakstīt rinda["nosaukums"]
    db.execute("PRAGMA foreign_keys = ON")
    return db


def kluda(teksts, kods):
    """Kļūdas atbilde formātā {"kluda": "..."} ar norādīto statusa kodu."""
    return jsonify({"kluda": teksts}), kods


def ir_vesels_skaitlis(vertiba):
    """True tikai veseliem skaitļiem. true/false neder, lai gan Python tos uzskata par 1 un 0."""
    return isinstance(vertiba, int) and not isinstance(vertiba, bool)


def nolasit_pasutijumu(db, pasutijuma_id):
    """Nolasa pasūtījumu ar rindām un kopsummu. Ja pasūtījuma nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, izveidots, statuss FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if p is None:
        return None
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pasutijuma_id,),
    ).fetchall()
    rindu_saraksts = [
        {"nosaukums": r["nosaukums"], "daudzums": r["daudzums"], "cena_centi": r["cena_centi"]}
        for r in rindas
    ]
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": rindu_saraksts,
        "kopsumma_centi": sum(r["daudzums"] * r["cena_centi"] for r in rindu_saraksts),
    }


# ---------- Saskarnes faili ----------

@app.route("/")
def sakums():
    return send_from_directory(STATIC_MAPE, "index.html")


@app.route("/style.css")
def stils():
    return send_from_directory(STATIC_MAPE, "style.css")


@app.route("/app.js")
def skripts():
    return send_from_directory(STATIC_MAPE, "app.js")


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """Ēdienkarte: tikai pieejamie ēdieni (P3), pēc kategorijas un cenas."""
    db = savienojums()
    try:
        rindas = db.execute(
            "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
            "WHERE pieejams = 1 ORDER BY kategorija, cena_centi"
        ).fetchall()
    finally:
        db.close()
    return jsonify([dict(r) for r in rindas]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """Pārbauda un saglabā jaunu pasūtījumu."""
    # silent=True: ja tas nav JSON, saņemam None, nevis Flask angļu kļūdas lapu.
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Nepareizs pieprasījuma formāts.", 400)

    # Klienta vārds: obligāts, atstarpes neskaitās, ne garāks par 40 rakstzīmēm.
    klients = dati.get("klients")
    if not isinstance(klients, str) or not klients.strip():
        return kluda("Ievadiet vārdu.", 400)
    klients = klients.strip()
    if len(klients) > 40:
        return kluda("Vārds nedrīkst būt garāks par 40 rakstzīmēm.", 400)

    # Rindas: saraksts ar vismaz vienu rindu.
    rindas = dati.get("rindas")
    if not isinstance(rindas, list) or len(rindas) == 0:
        return kluda("Pasūtījumā nav neviena ēdiena.", 400)

    # Katras rindas pārbaude; vienādus ēdienus uzreiz apvieno (P2).
    apvienots = {}  # ediena_id -> kopējais daudzums
    for rinda in rindas:
        if not isinstance(rinda, dict):
            return kluda("Nepareizs pasūtījuma rindas formāts.", 400)
        ediena_id = rinda.get("ediena_id")
        daudzums = rinda.get("daudzums")
        if not ir_vesels_skaitlis(ediena_id):
            return kluda("Nepareizs ēdiena numurs.", 400)
        if not ir_vesels_skaitlis(daudzums) or not 1 <= daudzums <= 10:
            return kluda("Daudzumam jābūt veselam skaitlim no 1 līdz 10.", 400)
        apvienots[ediena_id] = apvienots.get(ediena_id, 0) + daudzums

    # P2: arī apvienotajam daudzumam jābūt ne lielākam par 10.
    for daudzums in apvienots.values():
        if daudzums > 10:
            return kluda("Viena ēdiena kopējais daudzums nedrīkst pārsniegt 10.", 400)

    db = savienojums()
    try:
        # Katram ēdienam pārbauda, vai tas eksistē un ir pieejams, un paņem pašreizējo cenu.
        cenas = {}
        for ediena_id in apvienots:
            e = db.execute(
                "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?",
                (ediena_id,),
            ).fetchone()
            if e is None:
                return kluda(f"Ēdiens Nr. {ediena_id} neeksistē.", 400)
            if e["pieejams"] != 1:
                return kluda(f"Ēdiens „{e['nosaukums']}” pašlaik nav pieejams.", 400)
            cenas[ediena_id] = e["cena_centi"]

        # P4: pasūtījumu un visas rindas saglabā vienā transakcijā – viss vai nekas.
        with db:
            kursors = db.execute("INSERT INTO pasutijumi (klients) VALUES (?)", (klients,))
            pasutijuma_id = kursors.lastrowid
            for ediena_id, daudzums in apvienots.items():
                db.execute(
                    "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
                    "VALUES (?, ?, ?, ?)",
                    (pasutijuma_id, ediena_id, daudzums, cenas[ediena_id]),
                )

        p = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()

    return jsonify({
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "kopsumma_centi": p["kopsumma_centi"],
    }), 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def iegut_pasutijumu(pasutijuma_id):
    """Viens pasūtījums ar rindām un kopsummu."""
    db = savienojums()
    try:
        p = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    if p is None:
        return kluda("Pasūtījums nav atrasts.", 404)
    return jsonify(p), 200


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    """Maina pasūtījuma statusu tikai par vienu soli uz priekšu (P1)."""
    # 1. Vispirms pārbauda pašu pieprasījumu.
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Nepareizs pieprasījuma formāts.", 400)
    jaunais = dati.get("statuss")
    if not isinstance(jaunais, str):
        return kluda("Nav norādīts statuss.", 400)

    db = savienojums()
    try:
        # 2. Vai pasūtījums eksistē?
        p = nolasit_pasutijumu(db, pasutijuma_id)
        if p is None:
            return kluda("Pasūtījums nav atrasts.", 404)

        # 3. Vai jaunais statuss ir tieši nākamais pēc pašreizējā?
        if NAKAMAIS_STATUSS.get(p["statuss"]) != jaunais:
            return kluda(f"Statusu „{p['statuss']}” nevar mainīt uz „{jaunais}”.", 400)

        # 4. Saglabā un atgriež atjaunoto pasūtījumu.
        with db:
            db.execute("UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jaunais, pasutijuma_id))
        p = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    return jsonify(p), 200


@app.errorhandler(404)
def nav_atrasts(e):
    """Nezināma adrese (piem. /api/pasutijumi/abc) – arī kļūda JSON formātā."""
    return kluda("Lapa nav atrasta.", 404)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
