# CitiusAltius_Dataviz

## Paris 2024 – Did France make the most of hosting the Games?

**BDML3 – Individual project · Data Visualization, Data Storytelling & Business Intelligence**
Author: `<!lucie Le Saux>` – Student n° `<20232282>`

An interactive Streamlit dashboard (French / English) that helps France's sports
authorities prepare **Los Angeles 2028** by asking a simple question about Paris 2024:
*did France turn its home team into as many medallists as it should have, and where
should it invest now?*

---

## 1. Problem, user and questions

| | |
|---|---|
| **Decision-maker** | High-Performance unit of the *Agence nationale du Sport* (ANS) and CNOSF analysts, who split public funding between federations |
| **Decisions supported** | Which disciplines to review, where to invest more / less, which countries to take as models |
| **Q1** | Is Olympic success concentrated in a few nations? → *Executive overview* |
| **Q2** | How did France turn athletes into medallists compared with its rivals? → *Countries & benchmark* |
| **Q3** | In which disciplines did France get more / fewer medallists than expected? → *Disciplines & drill-down* |
| **Q4** | What profile (age, gender, height) do medallists have? → *Athlete profiles* |

Story: Hook → Context → Executive KPIs → Analysis → Comparison → Key insight → Decision support.

## 2. Dataset

- **Name:** *Les athlètes des Jeux Olympiques de Paris 2024*
- **Source:** https://www.data.gouv.fr/datasets/les-athletes-des-jeux-olympiques-de-paris-2024
- **Direct CSV:** https://www.data.gouv.fr/api/1/datasets/r/fd60ef34-4976-4d1e-87e9-4b82b09ffa01
- **Producer:** Réseau Canopé (data extracted from the IOC website in November 2024, Paralympic athletes excluded)
- **Licence:** ODbL
- **File used:** `data/dataset.csv` (version updated 2 May 2025, 11,110 rows × 20 columns, `;` separator, UTF-8 with BOM). Included unchanged.

One row = one athlete: discipline, country, birth date, age, gender, role (athlete / reserve),
height, venue + coordinates, number of events, first / last event date, competition days,
gold / silver / bronze medals, world/Olympic record (yes/no).

## 3. Data preparation (`src/prepare_data.py`)

The raw file is never modified. The script writes `data/athletes_clean.csv` and logs every
decision in `data/cleaning_log.csv` (shown in the *Data quality* page).

| Issue | Decision |
|---|---|
| French column names | Renamed to English snake_case |
| Duplicates (IOC URL; name + birth date + country) | None found |
| Stray quotes in one name (`"""671"""`) | Removed |
| Role written two ways ("Athlète Remplaçant" / "Athlète remplaçant") | Merged into `reserve` |
| 2-digit birth years read as 2055 etc. (19 rows) | Moved back to the 1900s |
| Source age off by 1 year for 1,936 athletes | Age recomputed at the opening ceremony (26/07/2024) |
| Ages 11 and 69 | Kept (skateboarders, equestrian riders) |
| Height missing for 54% – but for whole disciplines | Not imputed; analysed only in the 14 disciplines where it exists |
| 346 people with 0 competition days (mostly reserves) | Flag `competed`; excluded from rates by default |
| Venue "multisite" without coordinates (1,369) | Kept, but not on the venue map |
| Medals counted **per athlete** (a team title = 1 medal per player) | Main unit = **medallist** (athlete with ≥1 medal); never presented as the official medal table |
| Country names in French | Matched to ISO-3 codes (pycountry + 27 manual fixes) and English names |

## 4. KPIs (`src/metrics.py`)

| KPI | Definition |
|---|---|
| Athletes, delegations, disciplines | Counts after filters |
| Medallists | Athletes with at least one medal |
| Medallist rate | Medallists / athletes |
| Top-10 share | Share of medallists from the 10 nations with the most medallists |
| Share of women | Women / athletes |
| Olympic champions | Athletes with at least one gold |
| **Expected medallists** | Σ over a country's athletes of the medallist rate of their discipline + gender (all nations) |
| **Performance index (PI)** | Medallists / expected medallists (1 = as expected) |

The PI removes the team-sport bias (25% of basketball players win a medal, 9% of athletes in
athletics). It is an indicator **I built**: descriptive, not causal, based on the same Games.

## 5. The application

| Page | Content |
|---|---|
| 🏠 Executive overview | Hook, target user & questions, world KPIs, focus-country KPIs, top-15 nations, concentration curve |
| 🌍 Countries & benchmark | Focus vs benchmark vs average nation table (actual / benchmark / difference / %), actual-vs-expected scatter, PI ranking (top/bottom N), world choropleth, searchable scorecard + CSV |
| 🏟️ Disciplines & drill-down | France gap vs expected by discipline, treemap discipline → nation, drill-down discipline → nation → athletes + CSV |
| 🧍 Athlete profiles | Age of medallists vs others, age distributions, gender balance, height (where available) |
| 🗺️ Venues & calendar | Venue map, athletes in competition per day (world + focus country) | 
| 🧹 Data quality | Missing values, cleaning log, definitions, downloads |
| 🎯 Decision Support / Recommendations | 3 insights, 2 recommendations, what-if simulation, 1 limitation |

**Warnig the map may not work**
**Global filters (sidebar):** focus country, gender, disciplines, age range, "only athletes who competed", reset.
**⚙️ Settings:** language switch **Français / English** (all texts, country and discipline names, number formats).

Colour code used everywhere: focus country = blue, benchmark country = orange, other nations = grey,
above / below expectation = blue / red.

## 6. Main findings (all athletes who competed)

1. Success is concentrated: 92 of 206 delegations have a medallist; the top 10 nations hold 60% of medallists.
2. France is 2nd in medallists (168) but its PI (1.46) is behind the USA (2.18), Great Britain (2.10), the Netherlands (1.95) and China (1.69).
3. 52% of French medallists come from 5 team sports. Athletics (75 athletes) produced 1 medallist vs 7.0 expected; hockey and water polo 0 vs 15.8. Women are 49% of the French team but 33% of its medallists.

**Recommendations:** (R1) review athletics event by event before LA 2028; (R2) prepare for the end of
host-nation places and protect small, very efficient disciplines (judo, equestrian, BMX, triathlon…), with special attention to women's programmes.
**Limitation:** not the official medal table, no event-level data, one edition only → descriptive, not causal.

## 7. How to run (Ubuntu)

The project was developed and run on **Ubuntu** (24.04 LTS recommended, Python 3.12 by default).

**1. Install Python, venv and pip (once)**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip unzip
python3 --version      # should print 3.10 or higher (3.12 on Ubuntu 24.04)
```

**2. Get the project and go into its folder**

From the Git repository `CitiusAltius_Dataviz`:

```bash
sudo apt install -y git            # if git is not installed yet
git clone https://github.com/Lyukiry/CitiusAltius_Dataviz.git
cd CitiusAltius_Dataviz
```

Or from the submitted ZIP:

```bash
unzip Streamlit_20000_NOM_BDML3.zip
cd CitiusAltius_Dataviz
```

**3. Create a virtual environment and install the libraries**

On Ubuntu 23.04+ `pip install` outside a virtual environment is blocked
("externally-managed-environment"), so the venv is required:

```bash
python3 -m venv .venv
source .venv/bin/activate          # the prompt now starts with (.venv)
pip install --upgrade pip
pip install -r requirements.txt
```

**4. Launch the dashboard**

```bash
streamlit run app.py
```

The app opens at http://localhost:8501 (if the browser does not open by itself, copy this address
into Firefox). Stop it with `Ctrl + C` in the terminal. Next time, only `cd` into the folder,
`source .venv/bin/activate` and `streamlit run app.py`.

**Optional – rebuild the clean file from the raw one** (the app does it automatically if it is missing):

```bash
python3 src/prepare_data.py
```

**Troubleshooting**

- `python3: command not found` or `No module named venv` → redo step 1.
- On Ubuntu 22.04 (Python 3.10), if `pip install` cannot find `streamlit>=1.67`, install a newer Python:
  `sudo add-apt-repository ppa:deadsnakes/ppa && sudo apt install python3.12 python3.12-venv`,
  then use `python3.12 -m venv .venv` in step 3.
- `Port 8501 is already in use` → `streamlit run app.py --server.port 8502`.
- The two maps need an internet connection (map tiles and country borders are downloaded by Plotly).

Tested with Python 3.13 and Streamlit 1.67. Windows / macOS also work: activate the venv with
`.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS).

## 8. Project structure

```
CitiusAltius_Dataviz/
├── app.py                 # entry point: settings (language), sidebar filters, navigation
├── requirements.txt
├── README.md
├── Videofile.mp4          # 2–4 min demo
├── .streamlit/config.toml # theme
├── data/
│   ├── dataset.csv        # raw file from data.gouv.fr (unchanged)
│   ├── athletes_clean.csv # output of src/prepare_data.py
│   └── cleaning_log.csv   # cleaning decisions
└── src/
    ├── prepare_data.py    # cleaning
    ├── metrics.py         # KPI formulas
    ├── data.py            # loading, filters, caching
    ├── i18n.py            # French / English texts and number formats
    ├── style.py           # colours and chart theme
    └── pages/             # the 7 pages
```
