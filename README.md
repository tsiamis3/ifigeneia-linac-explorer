# IFIGENEIA LINAC explorer

Διαδραστική σελίδα που εξηγεί τα στοιχεία ενός compact γραμμικού επιταχυντή για παραγωγή ραδιοϊσοτόπων (έργο IFIGENEIA, ΑΠΘ):

Πηγή ιόντων → LEBT → RFQ → MEBT → Quasi‑Alvarez DTL → HEBT → Σταθμός στόχου, μαζί με RF, διαγνωστικά και κενό.

Κάθε στοιχείο ανοίγει με κλικ και δείχνει:
- ρόλο και τρόπο λειτουργίας,
- ενδεικτικά τεχνικά χαρακτηριστικά,
- τι σημαίνει για το matching,
- μια μικρή προσομοίωση (π.χ. matching RFQ→DTL με 4 τετράπολα και mismatch factor, lattice του QA‑DTL, Bateman για ¹⁷⁶Yb(d,p)¹⁷⁷Yb→¹⁷⁷Lu).

## Τρέξιμο

Είναι ένα αυτόνομο `index.html`, χωρίς build:

```bash
# τοπικά
python3 -m http.server 8000
# και άνοιξε http://localhost:8000
```

Ή απλά άνοιξε το `index.html` στον browser.

**GitHub Pages:** Settings → Pages → Source: *Deploy from a branch* → `main` / `(root)`.

## Σημειώσεις

- Οι αριθμοί είναι τυπικές τιμές από συγκρίσιμες μηχανές (HF‑RFQ CERN, LINAC5/BioLEIR), **όχι** οι προδιαγραφές του IFIGENEIA.
- Οι προσομοιώσεις είναι απλοποιημένα μοντέλα (γραμμικοί πίνακες μεταφοράς, εξίσωση περιβάλλουσας, λεπτοί φακοί). Για σχεδιασμό: TRAVEL, PATH, TraceWin.
- Μπορεί να προστεθεί ένα direct link σε στοιχείο με hash, π.χ. `index.html#mebt`, `#dtl`, `#target`.
