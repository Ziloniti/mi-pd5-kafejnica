# Uzvedņu veidnes (PD5)

Kvadrātiekavās `<...>` ieraksti savu saturu.

## 1. Plāns pirms koda

```text
Izlasi <faili, piem. AGENTS.md un prasibas.md sadaļas …>. NERAKSTI KODU.
Uzraksti plānu:
1) kādas funkcijas / faili būs un ko katrs dara;
2) kādas pārbaudes notiks un kādu statusa kodu katrā gadījumā atgriezīs;
3) kā tiks ievēroti precizējumi <P1–Pn>;
4) <cits būtisks jautājums, piem. kā izveidos datubāzi>.
```

**Pēc atbildes:** salīdzini plānu ar prasībām un testiem; ja kaut kas trūkst, lūdz papildināt plānu un tikai tad ļauj rakstīt kodu.

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

```text
Izveido <fails> pēc <prasību sadaļa / apstiprinātais plāns>.
Nemaini <aizliegtie faili, piem. testi.py, sakuma_dati.sql>.
Palaid <testa komanda, piem. python testi.py api>.
Ja tests neizdodas, labo <fails>, nevis testus.
Beigās uzraksti, kura pārbaude atbilst kuram testam.
```

**Pēc atbildes:** pārbaudi pats ar `git status`, `git diff --stat` un `<testa komanda>`.

## 3. Precīza izmaiņa vienā failā

```text
Maini TIKAI failu <fails>. Prasība: <prasības teksts>.
Nemaini <citi faili, klašu / funkciju nosaukumi>.
Pēc izmaiņas parādi, kuras rindas mainīji.
```

**Pēc atbildes:** `git diff --stat` jārāda tikai `<fails>`; palaid `<testa komanda>` un pārbaudi rezultātu pārlūkā.
