## JSONFormater – GeoJSON → prilagođeni JSON/TXT GUI alat

Desktop alat (Python + Tkinter) za masovni export i transformaciju GeoJSON datoteka u uređene `.txt` (JSON) fajlove, prema šablonu koji definiše korisnik.

### Ključne mogućnosti

- **GUI alat za Windows** – nema komandne linije, sve kroz prozor.
- **Odabir ulaznog i izlaznog direktorija**.
- **Učitavanje šablona** iz jedne GeoJSON datoteke (npr. `IndexOdsje_2a.geojson`).
- **Tree prikaz kompletnog JSON stabla** (kao folderi/podfolderi) sa checkboxima:
  - čekirano = ta grana ulazi u export,
  - klik na kvadratić uključuje/isključuje cijelu granu.
- **Dodavanje novih key/value parova bilo gdje u JSON strukturi**:
  - odabereš čvor u stablu (najbliži `dict` roditelj se koristi kao destinacija),
  - uneseš `Key` i `Value` (value može biti čisti tekst ili validan JSON),
  - novi property se dodaje na kraj te grane.
- **Opcija "Zadrži properties u izlazu (ako je grana uključena)"**:
  - isključeno (default): `Feature.properties` se briše iz izlaza,
  - uključeno: `properties` ostaje u izlazu (samo unutar označenih grana).
- **Podesiv naziv izlazne datoteke**:
  - šablon npr. `FIXNI_TEXT_{IndexOdsje}.txt`,
  - placeholderi se pune iz `properties` prvog feature-a,
  - svi `/` i `\` u rezultirajućem nazivu zamjenjuju se sa `_` (da ne nastaju podfolderi).
- **Batch export** – obrada svih fajlova s određenom ekstenzijom (default `.geojson`) u ulaznom direktoriju.

### Struktura projekta

- `app.py` – glavni Tkinter GUI i logika za:
  - učitavanje šablona i GeoJSON datoteka,
  - prikaz i upravljanje JSON stablom,
  - dodavanje custom key/value parova,
  - filtriranje prema selekciji,
  - generisanje naziva fajla i pisanje izlaza.
- `icon.ico` – ikona aplikacije (koristi se i u GUI-ju i u `.exe` buildu).
- `IndexOdsje_2a.geojson` – primjer ulaznog GeoJSON fajla (šablon).
- `SGP_Petrovačko_Grmeč_Bos_Petrovac_2a.txt` – primjer očekivanog izlaza.

### Pokretanje iz izvornog koda

Preduvjet: instaliran Python 3.11+ (na Windowsu).

```bash
git clone https://github.com/<korisnik>/<repo>.git
cd JSONFormater
python app.py
```

### Korištenje aplikacije

1. **Pokreni aplikaciju**  
   - `python app.py` ili `JSONFormater.exe` iz `dist` direktorija.

2. **Učitaj šablon**  
   - Odaberi reprezentativnu GeoJSON datoteku (npr. `IndexOdsje_2a.geojson`), da se popuni stablo i lista `properties`.

3. **Postavi direktorije**  
   - *Ulazni direktorij*: folder sa svim `.geojson` fajlovima za obradu.  
   - *Izlazni direktorij*: folder gdje će `.txt` / `.json` izlazi biti zapisani.

4. **Ekstenzije**  
   - Ulazna ekstenzija (default `.geojson`).  
   - Izlazna ekstenzija (default `.txt`).

5. **Odaberi šta ide u export**  
   - U stablu JSON-a označi/deselektuj grane koje želiš/ne želiš u izlazu.  
   - Po potrebi uključi opciju **"Zadrži properties u izlazu (ako je grana uključena)"** ako želiš i atributne podatke.

6. **Dodaj nove ključeve**  
   - Klikni na granu u stablu gdje želiš dodati novi property (labela ispod stabla prikazuje “Odabrana lokacija”).  
   - Upisi `Key` i `Value` te klikni **"Dodaj"**.

7. **Podesi naziv izlazne datoteke**  
   - Šablon npr. `FIXNI_TEXT_{IndexOdsje}.txt`.  
   - Možeš kombinovati fiksni tekst i placeholder-e (`{NazivParametra}`) iz `properties`.

8. **Pokreni export**  
   - Klik **"Exportuj"**.  
   - Log panel na dnu prikazuje šta je sve obrađeno i eventualne greške.

### Build Windows `.exe` (PyInstaller)

Preduvjet: instaliran Python i `pip`.

Instalacija PyInstaller-a:

```bash
python -m pip install pyinstaller
```

Build `.exe` (iz root direktorija projekta):

```bash
python -m PyInstaller --onefile --windowed --icon=icon.ico --name JSONFormater app.py
```

Gotov `JSONFormater.exe` nalazi se u:

- `dist/JSONFormater.exe`

### Razvoj

- Glavne zavisnosti:
  - standardna Python biblioteka (`tkinter`, `json`, `pathlib`, `copy`),
  - PyInstaller samo za build `.exe`.

Preporuka za razvojni rad:

```bash
python app.py
```

Pull requesti i prijave bugova su dobrodošli.


