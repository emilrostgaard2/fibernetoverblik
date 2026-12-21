# Adressedata

Kilde: Digitaliseringsstyrelsen, tjekditnet.dk → Dataudtræk → »Udbudte hastigheder til privat«
(aktuel fil: `Udbudt_privat_inkl_mobil_nov_2026.csv`). Filen er officielt dataudtræk.
Tjekditnet.dk må ikke scrapes; derfor bruges kun dataudtrækket og den officielle API.

Workflowet `.github/workflows/adressedata.yml` henter filen, kører de to scripts og
uploader `assets/adr/` direkte til webhotellet. Data ligger ikke i git (ca. 100 MB).
Kør det manuelt (Actions → Adressedata → Run workflow), når Digitaliseringsstyrelsen
lægger en ny fil op, og ret `CSV_URL` i workflowet.

Lokalt:

    python3 _build/adressedata/1_postnumre.py udbudt_privat.csv assets/adr
    python3 _build/adressedata/2_vejindeks.py assets/adr/p assets/adr/v
