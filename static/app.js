// Kafejnīcas „Pupiņa” lapas loģika: ēdienkarte, pasūtīšana un statusa pārbaude.

// Kategoriju virsraksti un secība, kādā tās rāda lapā.
const KATEGORIJAS = [
  { kods: "dzēriens", virsraksts: "Dzērieni" },
  { kods: "ēdiens", virsraksts: "Ēdieni" },
  { kods: "deserts", virsraksts: "Deserti" },
];

// Ēdienu cenas centos pēc id – vajadzīgas kopsummas aprēķinam.
const cenas = {};

// Elementi, ar kuriem strādājam.
const edienuSaraksts = document.getElementById("edienu-saraksts");
const edienkartesZinojums = document.getElementById("edienkartes-zinojums");
const forma = document.getElementById("pasutijuma-forma");
const klientaLauks = document.getElementById("klients");
const kopsummasTeksts = document.getElementById("kopsumma");
const pasutitPoga = document.getElementById("pasutit-poga");
const pasutijumaZinojums = document.getElementById("pasutijuma-zinojums");
const statusaForma = document.getElementById("statusa-forma");
const numuraLauks = document.getElementById("pasutijuma-nr");
const statusaRezultats = document.getElementById("statusa-rezultats");

// Pārvērš centus tekstā „12,34 €”. Rēķina ar veseliem skaitļiem, lai nebūtu noapaļošanas kļūdu.
function formatetCenu(centi) {
  const eiro = Math.floor(centi / 100);
  const atlikums = String(centi % 100).padStart(2, "0");
  return eiro + "," + atlikums + " €";
}

// Parāda paziņojumu elementā; veids ir "veiksme" (zaļš) vai "kluda" (sarkans).
function radit(elements, teksts, veids) {
  elements.textContent = teksts;
  elements.className = veids;
}

// Nolasa daudzumu no lauka; tukšs vai nederīgs lauks skaitās 0.
function nolasitDaudzumu(lauks) {
  const skaitlis = parseInt(lauks.value, 10);
  return Number.isNaN(skaitlis) ? 0 : skaitlis;
}

// Visi ēdienkartes daudzuma lauki.
function daudzumaLauki() {
  return edienuSaraksts.querySelectorAll("input[data-id]");
}

// Pārrēķina un parāda „Kopā: …”.
function atjaunotKopsummu() {
  let kopa = 0;
  for (const lauks of daudzumaLauki()) {
    const daudzums = nolasitDaudzumu(lauks);
    if (daudzums > 0) {
      kopa += daudzums * cenas[lauks.dataset.id];
    }
  }
  kopsummasTeksts.textContent = formatetCenu(kopa);
}

// Izveido vienu ēdiena rindu: nosaukums, cena un daudzuma lauks.
function izveidotEdienaRindu(ediens) {
  const rinda = document.createElement("div");
  rinda.className = "ediens";

  const lauks = document.createElement("input");
  lauks.type = "number";
  lauks.id = "daudzums-" + ediens.id;
  lauks.min = "0";
  lauks.max = "10";
  lauks.step = "1";
  lauks.value = "0";
  lauks.inputMode = "numeric";
  lauks.dataset.id = ediens.id;
  lauks.addEventListener("input", atjaunotKopsummu);

  const nosaukums = document.createElement("label");
  nosaukums.htmlFor = lauks.id;
  nosaukums.textContent = ediens.nosaukums;

  const cena = document.createElement("span");
  cena.className = "cena";
  cena.textContent = formatetCenu(ediens.cena_centi);

  rinda.append(nosaukums, cena, lauks);
  return rinda;
}

// Ielādē ēdienkarti no servera un sagrupē pa kategorijām.
async function ieladetEdienkarti() {
  try {
    const atbilde = await fetch("/api/edieni");
    if (!atbilde.ok) {
      throw new Error("servera kļūda");
    }
    const edieni = await atbilde.json();

    // Kategorijas no saraksta KATEGORIJAS un vēl citas, ja serveris tādas atgriež.
    const kategorijas = [...KATEGORIJAS];
    for (const e of edieni) {
      if (!kategorijas.some((k) => k.kods === e.kategorija)) {
        kategorijas.push({ kods: e.kategorija, virsraksts: e.kategorija });
      }
    }

    for (const kategorija of kategorijas) {
      const sajas = edieni.filter((e) => e.kategorija === kategorija.kods);
      if (sajas.length === 0) {
        continue;
      }
      const virsraksts = document.createElement("h3");
      virsraksts.textContent = kategorija.virsraksts;
      edienuSaraksts.append(virsraksts);
      for (const ediens of sajas) {
        cenas[ediens.id] = ediens.cena_centi;
        edienuSaraksts.append(izveidotEdienaRindu(ediens));
      }
    }
    edienkartesZinojums.remove();
  } catch (e) {
    radit(edienkartesZinojums, "Neizdevās ielādēt ēdienkarti. Mēģiniet pārlādēt lapu.", "kluda");
  }
}

// Nospiežot „Pasūtīt”: nosūta pasūtījumu serverim un parāda atbildi.
async function pasutit(notikums) {
  notikums.preventDefault(); // neļauj pārlūkam pārlādēt lapu

  // Tikai ēdieni, kuru daudzums ir lielāks par 0.
  const rindas = [];
  for (const lauks of daudzumaLauki()) {
    const daudzums = nolasitDaudzumu(lauks);
    if (daudzums > 0) {
      rindas.push({ ediena_id: Number(lauks.dataset.id), daudzums: daudzums });
    }
  }

  pasutitPoga.disabled = true; // lai nenosūtītu divreiz
  try {
    const atbilde = await fetch("/api/pasutijumi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ klients: klientaLauks.value, rindas: rindas }),
    });
    const dati = await atbilde.json();

    if (atbilde.ok) {
      radit(
        pasutijumaZinojums,
        "Pasūtījums Nr. " + dati.id + " pieņemts. Kopā " + formatetCenu(dati.kopsumma_centi) + ".",
        "veiksme"
      );
      // Notīra formu.
      klientaLauks.value = "";
      for (const lauks of daudzumaLauki()) {
        lauks.value = "0";
      }
      atjaunotKopsummu();
      // Ērtībai ieliek numuru statusa pārbaudes laukā.
      numuraLauks.value = dati.id;
    } else {
      radit(pasutijumaZinojums, dati.kluda || "Pasūtījumu neizdevās nosūtīt.", "kluda");
    }
  } catch (e) {
    radit(pasutijumaZinojums, "Neizdevās sazināties ar serveri.", "kluda");
  } finally {
    pasutitPoga.disabled = false;
  }
}

// Nospiežot „Pārbaudīt”: nolasa pasūtījumu un parāda statusu, rindas un kopsummu.
async function parbauditStatusu(notikums) {
  notikums.preventDefault();
  statusaRezultats.textContent = "";

  const numurs = numuraLauks.value.trim();
  if (numurs === "") {
    const p = document.createElement("p");
    radit(p, "Ievadiet pasūtījuma numuru.", "kluda");
    statusaRezultats.append(p);
    return;
  }

  try {
    const atbilde = await fetch("/api/pasutijumi/" + encodeURIComponent(numurs));
    const dati = await atbilde.json();

    if (atbilde.status === 404) {
      const p = document.createElement("p");
      radit(p, "Pasūtījums nav atrasts", "kluda");
      statusaRezultats.append(p);
      return;
    }
    if (!atbilde.ok) {
      const p = document.createElement("p");
      radit(p, dati.kluda || "Neizdevās pārbaudīt pasūtījumu.", "kluda");
      statusaRezultats.append(p);
      return;
    }

    // Statuss tieši tāds, kā datubāzē (P5).
    const statusaRinda = document.createElement("p");
    statusaRinda.append("Pasūtījums Nr. " + dati.id + " (" + dati.klients + "): ");
    const statusaVertiba = document.createElement("span");
    statusaVertiba.className = "statusa-vertiba";
    statusaVertiba.textContent = dati.statuss;
    statusaRinda.append(statusaVertiba);

    // Rindas: nosaukums × daudzums – rindas summa.
    const saraksts = document.createElement("ul");
    for (const r of dati.rindas) {
      const li = document.createElement("li");
      li.textContent =
        r.nosaukums + " × " + r.daudzums + " – " + formatetCenu(r.daudzums * r.cena_centi);
      saraksts.append(li);
    }

    const kopa = document.createElement("p");
    kopa.className = "kopa";
    kopa.textContent = "Kopā: " + formatetCenu(dati.kopsumma_centi);

    statusaRezultats.append(statusaRinda, saraksts, kopa);
  } catch (e) {
    const p = document.createElement("p");
    radit(p, "Neizdevās sazināties ar serveri.", "kluda");
    statusaRezultats.append(p);
  }
}

forma.addEventListener("submit", pasutit);
statusaForma.addEventListener("submit", parbauditStatusu);
ieladetEdienkarti();
