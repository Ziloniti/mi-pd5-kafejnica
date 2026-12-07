# Kafejnīca „Pupiņa”: pasūtījumu lietotne

Vienkārša tīmekļa lietotne kafejnīcai. Klients pārlūkā redz ēdienkarti, izvēlas ēdienus
un daudzumu, ievada vārdu un nosūta pasūtījumu. Pēc pasūtījuma numura var pārbaudīt
tā statusu. Barista maina statusu ar REST API.

Pilnas prasības ir failā [prasibas.md](prasibas.md).

## Uzstādīšana

Vajadzīgs **Python 3** (pārbaudīts ar Python 3.13). Vienīgā ārējā bibliotēka ir Flask.

1. Atver termināli projekta mapē.
2. (Ieteicams) izveido un aktivizē virtuālo vidi:

   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. Instalē Flask:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Palaišana

```bash
python app.py
```

Pēc tam pārlūkā atver <http://127.0.0.1:5000>. Serveri aptur ar `Ctrl+C`.

Pirmajā palaišanas reizē serveris pats izveido datu bāzes failu `kafejnica.db`
no `shema.sql` un `sakuma_dati.sql`. Lai sāktu no jauna ar sākuma datiem,
apturi serveri, izdzēs `kafejnica.db` un palaid serveri vēlreiz.

## Testi

| Komanda | Ko pārbauda |
|---|---|
| `python testi.py` | visus 26 testus |
| `python testi.py db` | datu bāzes shēmu (7 testi) |
| `python testi.py sql` | SQL vaicājumus mapē `vaicajumi` (3 testi) |
| `python testi.py api` | REST API (13 testi) |
| `python testi.py ui` | saskarnes failus (3 testi) |

Testi izmanto savu pagaidu datu bāzi, tāpēc `kafejnica.db` netiek mainīts.

Vienu SQL vaicājumu ar sākuma datiem var izpildīt un apskatīt tā rezultātu:

```bash
python palaist_sql.py vaicajumi/v1.sql
```

## Failu struktūra

```
mi-pd5-kafejnica/
├── app.py              Serveris (Flask): REST API un saskarnes failu atdošana
├── shema.sql           Datu bāzes tabulas un to ierobežojumi
├── sakuma_dati.sql     Sākuma dati: 8 ēdieni, 5 pasūtījumi, 10 rindas
├── vaicajumi/
│   ├── v1.sql          Pieejamie ēdieni pēc kategorijas un cenas
│   ├── v2.sql          Katra pasūtījuma kopsumma
│   └── v3.sql          Trīs visvairāk pārdotie ēdieni
├── static/
│   ├── index.html      Lapas saturs: ēdienkarte, pasūtījuma forma, statusa pārbaude
│   ├── style.css       Lapas izskats (arī telefonam)
│   └── app.js          Lapas loģika: ielādē ēdienkarti, sūta pasūtījumu, pārbauda statusu
├── testi.py            Automātiskie testi
├── palaist_sql.py      Palīgrīks viena SQL vaicājuma izpildei
├── requirements.txt    Vajadzīgās bibliotēkas (Flask)
├── prasibas.md         Lietotnes prasības
└── AGENTS.md           Norādījumi MI aģentam
```

Lietotnei ir trīs slāņi:

- **saskarne** (`static/`) ir tas, ko redz pārlūkā;
- **serveris** (`app.py`) pārbauda pieprasījumus un strādā ar datiem;
- **datu bāze** (SQLite, `kafejnica.db`) glabā datus.

## REST API

Visi pieprasījumi un atbildes ir JSON formātā. Kļūdas gadījumā atbilde ir
`{"kluda": "<paskaidrojums latviski>"}`. Naudas summas ir **centos**.

| Metode | Adrese | Ko dara | Veiksme | Kļūdas |
|---|---|---|---|---|
| `GET` | `/api/edieni` | Ēdienkarte: tikai pieejamie ēdieni, pēc kategorijas un cenas | `200` | – |
| `POST` | `/api/pasutijumi` | Izveido jaunu pasūtījumu | `201` | `400`: nederīgi dati |
| `GET` | `/api/pasutijumi/<id>` | Viens pasūtījums ar rindām un kopsummu | `200` | `404`: pasūtījums nav atrasts |
| `PATCH` | `/api/pasutijumi/<id>` | Maina pasūtījuma statusu | `200` | `400`: neatļauts statuss; `404`: pasūtījums nav atrasts |

### Piemēri

**Jauns pasūtījums.** `POST /api/pasutijumi`:

```json
{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}, {"ediena_id": 7, "daudzums": 1}]}
```

Atbilde `201`:

```json
{"id": 6, "klients": "Marta", "statuss": "jauns", "kopsumma_centi": 1030}
```

`POST` noteikumi:

- vārds nedrīkst būt tukšs un garāks par 40 rakstzīmēm;
- jābūt vismaz vienam ēdienam;
- ēdienam jāeksistē un jābūt pieejamam;
- daudzumam jābūt veselam skaitlim no 1 līdz 10;
- vienāda ēdiena rindas apvieno, un arī kopējam daudzumam jābūt ne vairāk par 10;
- ja kaut viena rinda ir kļūdaina, nekas netiek saglabāts.

**Statusa maiņa.** `PATCH /api/pasutijumi/5`:

```json
{"statuss": "gatavo"}
```

Statuss mainās tikai uz priekšu un tikai par vienu soli:
`jauns` → `gatavo` → `gatavs` → `izsniegts`. Citāda maiņa atgriež `400`.

Statusu var mainīt, piemēram, ar PowerShell, kamēr serveris ir palaists:

```powershell
Invoke-RestMethod -Method Patch -Uri http://127.0.0.1:5000/api/pasutijumi/5 `
  -ContentType "application/json" -Body '{"statuss": "gatavo"}'
```

vai ar `curl`:

```bash
curl -X PATCH http://127.0.0.1:5000/api/pasutijumi/5 \
  -H "Content-Type: application/json" -d '{"statuss": "gatavo"}'
```
