"""
prepare_data.py
---------------
Turns the raw file downloaded from data.gouv.fr (data/dataset.csv) into a clean
table used by the dashboard (data/athletes_clean.csv).

Every cleaning decision is written to data/cleaning_log.csv so that it can be
shown in the "Data quality" page of the app.

Run it once from the project root:
    python src/prepare_data.py

(The app also runs it automatically if the clean file is missing.)
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "dataset.csv"
CLEAN_FILE = ROOT / "data" / "athletes_clean.csv"
LOG_FILE = ROOT / "data" / "cleaning_log.csv"

# Opening ceremony: used as the reference date to compute the age
OPENING_DAY = pd.Timestamp("2024-07-26")

# --- 1. Column names -------------------------------------------------------
# The raw names are in French with accents and spaces, which is annoying to
# type in code. I rename them to short English snake_case names.
RENAME = {
    "nom": "name",
    "Lien vers la source": "source_url",
    "Discipline": "discipline_fr",
    "Date de naissance": "birth_date",
    "Pays": "country_fr",
    "Âge": "age_source",
    "Fonction": "role_raw",
    "Taille (en cm)": "height_cm",
    "Genre": "gender_raw",
    "Site de compétition": "venue",
    "Latitude": "lat",
    "Longitude": "lon",
    "Nombre de compétitions": "n_events",
    "Date de début": "start_date",
    "Date de fin": "end_date",
    "Jours de compétitions": "competition_days",
    "Médailles d'or": "gold",
    "Médailles d'argent": "silver",
    "Médailles de bronze": "bronze",
    "Record": "record_raw",
}

# --- 2. Translations (for the FR/EN switch of the app) ---------------------
DISCIPLINE_EN = {
    "Athlétisme": "Athletics", "Natation": "Swimming", "Football": "Football",
    "Aviron": "Rowing", "Hockey": "Hockey", "Handball": "Handball", "Judo": "Judo",
    "Tir": "Shooting", "Voile": "Sailing", "Rugby à sept": "Rugby sevens",
    "Volleyball": "Volleyball", "Lutte": "Wrestling", "Basketball": "Basketball",
    "Water-polo": "Water polo", "Escrime": "Fencing", "Boxe": "Boxing",
    "Sports équestres": "Equestrian", "Canoë-kayak sprint": "Canoe sprint",
    "Cyclisme sur piste": "Track cycling", "Gymnastique artistique": "Artistic gymnastics",
    "Cyclisme sur route": "Road cycling", "Tennis": "Tennis",
    "Tennis de table": "Table tennis", "Badminton": "Badminton", "Plongeon": "Diving",
    "Taekwondo": "Taekwondo", "Tir à l'arc": "Archery", "Haltérophilie": "Weightlifting",
    "Golf": "Golf", "Triathlon": "Triathlon", "Natation artistique": "Artistic swimming",
    "Volleyball de plage": "Beach volleyball", "Gymnastique rythmique": "Rhythmic gymnastics",
    "Skateboard": "Skateboarding", "Canoë-kayak slalom": "Canoe slalom",
    "Pentathlon moderne": "Modern pentathlon", "Escalade": "Sport climbing",
    "Cyclisme Mountain Bike": "Mountain bike", "Cyclisme BMX Racing": "BMX racing",
    "Basketball 3x3": "3x3 basketball", "Natation, marathon": "Marathon swimming",
    "Surf": "Surfing", "Breaking": "Breaking", "Trampoline": "Trampoline",
    "Cyclisme BMX Freestyle": "BMX freestyle",
}

# Country names are in French. I match them to ISO-3 codes (needed for the
# world map) with the pycountry library + French translations. 27 names did
# not match automatically, so I fixed them by hand below.
MANUAL_ISO3 = {
    "Türkiye": "TUR", "République arabe syrienne": "SYR", "Nigéria": "NGA",
    "Palestine": "PSE", "Guinée équatoriale": "GNQ", "Iraq": "IRQ",
    "Grande-Bretagne": "GBR", "Venezuela": "VEN", "Saint-Kitts-et-Nevis": "KNA",
    "Cabo Verde": "CPV", "République de Corée": "KOR",
    "République populaire démocratique de Corée": "PRK", "El Salvador": "SLV",
    "Hong Kong, Chine": "HKG", "Kosovo": "XKX", "Congo": "COG",
    "Chinese Taipei": "TWN", "Îles Vierges américaines": "VIR",
    "République démocratique populaire lao": "LAO", "Suriname": "SUR",
    "Viet Nam": "VNM", "Îles Salomon": "SLB", "Bolivie": "BOL",
    "République-Unie de Tanzanie": "TZA", "Myanmar": "MMR",
    # Teams that are not a country: no ISO code, they won't appear on the map
    "Équipe olympique des réfugiés": None, "AIN": None,
}
# English names I prefer to write myself (shorter / Olympic usage)
MANUAL_EN = {
    "Équipe olympique des réfugiés": "Refugee Olympic Team",
    "AIN": "Individual Neutral Athletes (AIN)",
    "Grande-Bretagne": "Great Britain", "Chinese Taipei": "Chinese Taipei",
    "Hong Kong, Chine": "Hong Kong, China", "Kosovo": "Kosovo",
    "République de Corée": "South Korea",
    "République populaire démocratique de Corée": "North Korea",
    "République populaire de Chine": "China", "États-Unis d'Amérique": "United States",
    "République islamique d'Iran": "Iran", "Türkiye": "Türkiye",
    "République de Moldova": "Moldova", "Viet Nam": "Vietnam",
    "République démocratique populaire lao": "Laos", "République arabe syrienne": "Syria",
    "République-Unie de Tanzanie": "Tanzania", "Bolivie": "Bolivia",
    "Venezuela": "Venezuela", "République démocratique du Timor-Leste": "Timor-Leste",
    "États fédérés de Micronésie": "Micronesia", "Brunéi Darussalam": "Brunei", "Palestine": "Palestine",
}


def build_country_table(countries_fr):
    """Return a DataFrame country_fr -> iso3, country_en."""
    try:
        import gettext
        import pycountry

        fr = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=["fr"])
        lookup = {}
        for c in pycountry.countries:
            lookup[fr.gettext(c.name)] = c
            if hasattr(c, "official_name"):
                lookup[fr.gettext(c.official_name)] = c
        by_iso = {c.alpha_3: c for c in pycountry.countries}
    except ImportError:  # pycountry is only needed to rebuild the clean file
        lookup, by_iso = {}, {}

    rows = []
    for name in countries_fr:
        if name in MANUAL_ISO3:
            iso3 = MANUAL_ISO3[name]
        elif name in lookup:
            iso3 = lookup[name].alpha_3
        else:
            iso3 = None
        if name in MANUAL_EN:
            en = MANUAL_EN[name]
        elif iso3 in by_iso:
            c = by_iso[iso3]
            en = getattr(c, "common_name", None) or c.name
        else:
            en = name
        rows.append({"country_fr": name, "iso3": iso3, "country_en": en})
    return pd.DataFrame(rows)


def main():
    log = []  # list of dicts: step, rows_affected, decision

    def note(step, rows, decision):
        log.append({"step": step, "rows_affected": int(rows), "decision": decision})
        print(f"[{len(log):02d}] {step}: {rows} -> {decision}")

    # Raw file: ';' separator, UTF-8 with BOM, Windows line endings
    df = pd.read_csv(RAW_FILE, sep=";", encoding="utf-8-sig")
    note("Load raw file", len(df), f"{df.shape[1]} columns read (sep=';', UTF-8 with BOM)")
    df = df.rename(columns=RENAME)

    # --- duplicates
    dup_url = df["source_url"].duplicated().sum()
    dup_person = df.duplicated(["name", "birth_date", "country_fr"]).sum()
    note("Duplicates check", dup_url + dup_person,
         "No duplicated IOC profile URL and no duplicated name+birth date+country: nothing removed")

    # --- text cleaning
    for col in ["name", "discipline_fr", "country_fr", "role_raw", "gender_raw", "venue", "record_raw"]:
        df[col] = df[col].astype("string").str.strip()
    bad_names = df["name"].str.contains('"', na=False)
    df["name"] = df["name"].str.replace('"', "", regex=False)
    note("Stray quotes in names", bad_names.sum(), 'Removed quote characters (e.g. """671""" -> 671, a breaker’s stage name)')

    # --- role: "Athlète remplaçant" and "Athlète Remplaçant" are the same thing
    case_issue = (df["role_raw"] == "Athlète remplaçant").sum()
    df["role"] = np.where(df["role_raw"].str.lower().str.contains("rempla"), "reserve", "athlete")
    note("Inconsistent role labels", case_issue,
         "'Athlète remplaçant' / 'Athlète Remplaçant' merged into one category: reserve")

    df["gender"] = df["gender_raw"].map({"Femme": "F", "Homme": "M"})
    df["record"] = df["record_raw"].eq("oui")

    # --- dates (dd/mm/yy). Two-digit years are ambiguous: pandas reads '55' as
    # 2055. Nobody at the Games was born after 2012, so I remove 100 years.
    birth = pd.to_datetime(df["birth_date"], format="%d/%m/%y", errors="coerce")
    wrong_century = birth.dt.year > 2012
    birth = birth.where(~wrong_century, birth - pd.DateOffset(years=100))
    df["birth_date"] = birth
    note("Two-digit birth years", wrong_century.sum(),
         "Years read in the future (e.g. 2055) corrected to the 1900s (e.g. 1955)")

    df["start_date"] = pd.to_datetime(df["start_date"], format="%d/%m/%y", errors="coerce")
    df["end_date"] = pd.to_datetime(df["end_date"], format="%d/%m/%y", errors="coerce")

    # --- age: recompute at the opening ceremony and compare with the source
    had_bday = (birth.dt.month < OPENING_DAY.month) | (
        (birth.dt.month == OPENING_DAY.month) & (birth.dt.day <= OPENING_DAY.day))
    df["age"] = (OPENING_DAY.year - birth.dt.year - (~had_bday).astype(int)).astype(int)
    diff = (df["age"] != df["age_source"]).sum()
    note("Age consistency", diff,
         "Source age is 1 year higher for these athletes: it matches the age around end of Sept. 2024 "
         "(after the Games, probably the extraction date). "
         "I use my own age at the opening ceremony (26/07/2024) so the definition is the same for everyone")

    # --- outliers on age: real, not errors (checked on olympics.com)
    young, old = (df["age"] < 15).sum(), (df["age"] > 55).sum()
    note("Age outliers (<15 or >55)", young + old,
         "Kept: youngest are skateboarders (11-14), oldest are equestrian riders (up to 69). Real values")

    # --- height: missing for 54% of athletes, but NOT at random
    cover = df.groupby("discipline_fr")["height_cm"].apply(lambda s: s.notna().mean())
    full = cover[cover > 0.9].index
    df["height_available"] = df["discipline_fr"].isin(full)
    note("Missing heights", df["height_cm"].isna().sum(),
         f"Height is only given in {len(full)} disciplines (≈100% there, 0% elsewhere). "
         "Not imputed: height is only analysed inside these disciplines")

    # --- athletes who never competed
    df["competed"] = df["competition_days"] > 0
    non = (~df["competed"]).sum()
    note("Athletes with 0 competition day", non,
         "Mostly reserves, plus some entered athletes who did not start. Flagged with 'competed'; "
         "excluded by default from rates (otherwise reserves lower the medal rate)")

    # --- venues
    multisite = df["venue"].eq("multisite").sum()
    note("Venue = 'multisite' (no coordinates)", multisite,
         "Team sports played in several stadiums. Kept in all analyses but cannot be placed on the venue map")
    df["venue"] = df["venue"].replace("multisite", pd.NA)

    # --- medals
    df["medals"] = df[["gold", "silver", "bronze"]].sum(axis=1)
    df["medallist"] = df["medals"] > 0
    df["best_medal"] = np.select([df["gold"] > 0, df["silver"] > 0, df["bronze"] > 0],
                                 ["gold", "silver", "bronze"], default="none")
    note("Medal unit", df["medals"].sum(),
         "Medals are counted PER ATHLETE: a football gold = ~18 medals here. This is NOT the official "
         "medal table. The main unit of the dashboard is therefore the medallist (athlete with ≥1 medal)")

    # --- translations
    df["discipline_en"] = df["discipline_fr"].map(DISCIPLINE_EN)
    missing_tr = df["discipline_en"].isna().sum()
    df["discipline_en"] = df["discipline_en"].fillna(df["discipline_fr"])
    countries = build_country_table(sorted(df["country_fr"].unique()))
    df = df.merge(countries, on="country_fr", how="left")
    no_iso = df["iso3"].isna().sum()
    note("Country codes (ISO-3)", no_iso,
         "All countries matched to an ISO code, except the Refugee team and the Individual Neutral "
         "Athletes (AIN), which are not territories. They stay in tables but not on the world map")
    if missing_tr:
        note("Missing discipline translation", missing_tr, "Kept the French name")

    keep = ["name", "source_url", "country_fr", "country_en", "iso3", "discipline_fr",
            "discipline_en", "gender", "role", "birth_date", "age", "height_cm",
            "height_available", "venue", "lat", "lon", "n_events", "start_date", "end_date",
            "competition_days", "competed", "gold", "silver", "bronze", "medals",
            "medallist", "best_medal", "record"]
    df = df[keep]
    note("Save", len(df), f"Clean file written: {CLEAN_FILE.name} ({len(keep)} columns)")
    df.to_csv(CLEAN_FILE, index=False)
    pd.DataFrame(log).to_csv(LOG_FILE, index=False)


if __name__ == "__main__":
    main()
