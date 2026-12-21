# fibernetoverblik.dk

Dansk sammenligning af fibernet. Samme motor som telemobil.dk: Python bygger statisk HTML,
GitHub Actions henter priser, bygger, validerer og uploader til Simply med FTP to gange i døgnet.

## Byg lokalt

```bash
python3 _build/bredbaand.py   # fibertilbud fra Adtraction (kræver ADTRACTION_CHANNEL_ID)
python3 _build/build.py       # alle sider, sitemap, robots, .htaccess
python3 _build/validate.py    # skal sige "Validering OK"
python3 _build/prisrobot.py --test
```

## Data

| Fil | Indhold |
|---|---|
| `data/bredbaand.json` | Fibertilbud fra Adtractions feed. Skrives af `bredbaand.py`, kun fiber gemmes. |
| `data/manuelle_priser.json` | `tilbud`: hele tilbud fra selskaber uden for feedet (`provision: false` giver almindeligt link). `rettelser`: retter feedtilbud, når feedet halter. Alle poster har kilde, url, aflæsningsdato og udløbsdato. |
| `data/selskaber.json` | Selskaber, logoer, provision, net de selv nævner, gebyrer, alt med kilde. |
| `data/netejere.json` | Netejere og fakta med primær kilde. |
| `data/site.json` | Domæne, ejer, CVR. `tjekditnet_api: true` slår opslaget af selskaber pr. adresse til. |

### Nyt tilbud i hånden
Læg en post i `tilbud` med samme felter som feedet, plus `provision`, `kilde`, `url`,
`aflaest`, `udloeber` og `robot_tekst` (de tekststykker, robotten skal finde tæt på hinanden,
fx `["1000/1000", "399"]`).

## Adressetjek
1. Fiberhastighed pr. adresse: Digitaliseringsstyrelsens dataudtræk, bygget af
   `.github/workflows/adressedata.yml` og uploadet direkte (ikke i git). Se `_build/adressedata/LÆS_MIG.md`.
2. Selskaber pr. adresse: Digitaliseringsstyrelsens officielle API gennem `api/udbydere.php`.
   Kræver et bruger-id fra tjekditnet@digst.dk, lagt som secret `TJEKDITNET_UID`, og
   `"tjekditnet_api": true` i `data/site.json`. Tjekditnet.dk må ikke scrapes.

## Secrets i GitHub
`FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`, `ADTRACTION_CHANNEL_ID`, `TJEKDITNET_UID`.

## Regler
Se `_build/validate.py`: titel 30–62 tegn, beskrivelse 90–165, ét H1, »Kort svar« øverst,
FAQ-schema = synlig FAQ, højst to sammenligningsbokse, ingen lange tankestreger, ingen »vi«
uden for privatlivssiden, ingen links til andre sammenligningssider, partnerlinks med
`rel="sponsored nofollow noopener"`, ingen sætninger, der går igen på tværs af sider.
