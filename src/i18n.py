"""
i18n.py
-------
French / English texts of the dashboard.

How it works: every text in the app is written as t("key"). The function looks
at st.session_state["lang"] (set by the ⚙️ Settings radio in the sidebar) and
returns the text in the right language. Country and discipline names are
translated with the columns created in prepare_data.py.

Numbers are also formatted the French way in French (1 234,5 and 18,6 %)
and the English way in English (1,234.5 and 18.6%).
"""

import math

import streamlit as st


def lang():
    return st.session_state.get("lang", "fr")


def t(key, **kw):
    entry = TEXT.get(key)
    if entry is None:          # forgotten key: show it instead of crashing
        return key
    txt = entry.get(lang(), entry.get("en", key))
    return txt.format(**kw) if kw else txt


# ---------------------------------------------------------------- numbers
def fmt_num(x, d=1, sign=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    s = f"{x:+,.{d}f}" if sign else f"{x:,.{d}f}"
    if lang() == "fr":
        s = s.replace(",", " ").replace(".", ",")
    return s


def fmt_int(x):
    return fmt_num(x, 0)


def fmt_pct(x, d=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return fmt_num(x * 100, d) + (" %" if lang() == "fr" else "%")


# ---------------------------------------------------------------- names
@st.cache_data
def _names():
    from src.data import load_data
    df = load_data()
    c = df[["country_fr", "country_en"]].drop_duplicates()
    d = df[["discipline_fr", "discipline_en"]].drop_duplicates()
    return (dict(zip(c["country_fr"].astype(str), c["country_en"].astype(str))),
            dict(zip(d["discipline_fr"].astype(str), d["discipline_en"].astype(str))))


def country(name_fr):
    return name_fr if lang() == "fr" else _names()[0].get(name_fr, name_fr)


def discipline(name_fr):
    return name_fr if lang() == "fr" else _names()[1].get(name_fr, name_fr)


def localize(df):
    """Add display columns 'country' and 'discipline' in the current language."""
    df = df.copy()
    if "country_fr" in df:
        df["country"] = df["country_fr"].astype(str).map(country)
    if "discipline_fr" in df:
        df["discipline"] = df["discipline_fr"].astype(str).map(discipline)
    return df


# ---------------------------------------------------------------- cleaning log in French
LOG_FR = {
    "Load raw file": ("Chargement du fichier brut",
                      "20 colonnes lues (séparateur ';', UTF-8 avec BOM)"),
    "Duplicates check": ("Contrôle des doublons",
                         "Aucun doublon sur l'URL CIO ni sur nom + date de naissance + pays : rien supprimé"),
    "Stray quotes in names": ("Guillemets parasites dans les noms",
                              'Guillemets supprimés (ex. """671""" → 671, nom de scène d\'une breakeuse)'),
    "Inconsistent role labels": ("Libellés de fonction incohérents",
                                 "« Athlète remplaçant » et « Athlète Remplaçant » fusionnés en une catégorie : remplaçant"),
    "Two-digit birth years": ("Années de naissance sur 2 chiffres",
                              "Années lues dans le futur (ex. 2055) corrigées en 19xx (ex. 1955)"),
    "Age consistency": ("Cohérence de l'âge",
                        "L'âge source est supérieur d'1 an pour ces athlètes : il correspond à l'âge fin septembre 2024 "
                        "(après les Jeux, probablement la date d'extraction). J'utilise l'âge à la cérémonie "
                        "d'ouverture (26/07/2024) pour avoir la même définition pour tout le monde"),
    "Age outliers (<15 or >55)": ("Âges extrêmes (<15 ou >55)",
                                  "Conservés : les plus jeunes sont des skateurs (11-14 ans), les plus âgés des "
                                  "cavaliers (jusqu'à 69 ans). Valeurs réelles"),
    "Missing heights": ("Tailles manquantes",
                        "La taille n'est renseignée que dans 14 disciplines (≈100 % dans celles-ci, 0 % ailleurs). "
                        "Pas d'imputation : la taille n'est analysée que dans ces disciplines"),
    "Athletes with 0 competition day": ("Athlètes avec 0 jour de compétition",
                                        "Surtout des remplaçants + quelques inscrits non partants. Marqués avec "
                                        "'competed' et exclus par défaut des taux (sinon les remplaçants font baisser "
                                        "le taux de médaillés)"),
    "Venue = 'multisite' (no coordinates)": ("Site = « multisite » (pas de coordonnées)",
                                             "Sports collectifs joués dans plusieurs stades. Gardés dans toutes les "
                                             "analyses mais absents de la carte des sites"),
    "Medal unit": ("Unité de comptage des médailles",
                   "Les médailles sont comptées PAR ATHLÈTE : un titre en football = ~18 médailles ici. Ce n'est PAS "
                   "le tableau officiel des médailles. L'unité principale du tableau de bord est donc le médaillé "
                   "(athlète avec ≥1 médaille)"),
    "Country codes (ISO-3)": ("Codes pays (ISO-3)",
                              "Tous les pays ont un code ISO, sauf l'équipe des réfugiés et les Athlètes Individuels "
                              "Neutres (AIN), qui ne sont pas des territoires. Présents dans les tableaux, pas sur la carte"),
    "Save": ("Enregistrement", "Fichier propre écrit : athletes_clean.csv (28 colonnes)"),
}


# ---------------------------------------------------------------- texts
TEXT = {
    # ---------- app / sidebar
    "settings": {"fr": "Paramètres", "en": "Settings"},
    "language": {"fr": "Langue", "en": "Language"},
    "filters": {"fr": "Filtres", "en": "Filters"},
    "focus_country": {"fr": "Pays analysé", "en": "Focus country"},
    "focus_help": {"fr": "Le pays mis en évidence (en bleu) dans tout le tableau de bord.",
                   "en": "The country highlighted (in blue) across the whole dashboard."},
    "gender": {"fr": "Genre", "en": "Gender"},
    "women": {"fr": "Femmes", "en": "Women"},
    "men": {"fr": "Hommes", "en": "Men"},
    "disciplines": {"fr": "Disciplines", "en": "Disciplines"},
    "all_disciplines": {"fr": "Toutes les disciplines", "en": "All disciplines"},
    "age": {"fr": "Âge", "en": "Age"},
    "competed_only": {"fr": "Seulement les athlètes ayant concouru", "en": "Only athletes who competed"},
    "competed_help": {"fr": "Exclut les remplaçants et inscrits qui n'ont disputé aucune épreuve (346 personnes).",
                      "en": "Excludes reserves and entered athletes who never competed (346 people)."},
    "reset": {"fr": "Réinitialiser les filtres", "en": "Reset filters"},
    "no_gender": {"fr": "Choisissez au moins un genre.", "en": "Select at least one gender."},
    "source_caption": {"fr": "Source : Réseau Canopé / CIO via data.gouv.fr (licence ODbL), extraction nov. 2024.",
                       "en": "Source: Réseau Canopé / IOC via data.gouv.fr (ODbL licence), extracted Nov. 2024."},
    "p_overview": {"fr": "Vue d'ensemble", "en": "Executive overview"},
    "p_benchmark": {"fr": "Pays & benchmark", "en": "Countries & benchmark"},
    "p_disciplines": {"fr": "Disciplines & drill-down", "en": "Disciplines & drill-down"},
    "p_profiles": {"fr": "Profils des athlètes", "en": "Athlete profiles"},
    "p_venues": {"fr": "Sites & calendrier", "en": "Venues & calendar"},
    "p_quality": {"fr": "Qualité des données", "en": "Data quality"},
    "p_decision": {"fr": "Aide à la décision / Recommandations", "en": "Decision Support / Recommendations"},
    "empty": {"fr": "Aucune donnée avec ces filtres. Élargissez la sélection.",
              "en": "No data with these filters. Widen the selection."},

    # ---------- overview
    "app_title": {"fr": "Paris 2024 : la France a-t-elle transformé l'avantage du pays hôte ?",
                  "en": "Paris 2024: did France make the most of hosting the Games?"},
    "hook": {
        "fr": "Paris 2024 a réuni <b>plus de 10 000 athlètes de 206 délégations</b>. En tant que pays hôte, la France "
              "a aligné la <b>2<sup>e</sup> plus grande équipe</b> derrière les États-Unis. Mais une grande équipe ne "
              "garantit pas des médailles. À moins de quatre ans de Los Angeles 2028, la question est simple : "
              "<b>où la France a-t-elle gagné plus que prévu, où a-t-elle perdu, et où investir maintenant ?</b>",
        "en": "Paris 2024 brought together <b>more than 10,000 athletes from 206 delegations</b>. As host, France "
              "fielded the <b>2nd-largest team</b> after the United States. But a big team does not guarantee "
              "medals. With less than four years to Los Angeles 2028, the question is simple: <b>where did France "
              "win more than expected, where did it fall short, and where should it invest now?</b>"},
    "audience_title": {"fr": "Pour qui est ce tableau de bord, et quelles questions ?",
                       "en": "Who is this dashboard for, and which questions?"},
    "audience_text": {
        "fr": "**Utilisateur cible :** la cellule *Haute performance* de l'**Agence nationale du Sport (ANS)** "
              "et les analystes du CNOSF, qui répartissent les financements entre fédérations pour LA 2028.\n\n"
              "**Décisions possibles :** quelles disciplines auditer, où renforcer ou réduire l'investissement, "
              "quels pays prendre comme modèles.\n\n"
              "**Questions analytiques :**\n"
              "1. Le succès olympique est-il concentré sur quelques nations ? *(Vue d'ensemble)*\n"
              "2. Comment la France a-t-elle transformé ses athlètes en médaillés par rapport à ses rivaux ? "
              "*(Pays & benchmark)*\n"
              "3. Dans quelles disciplines la France a-t-elle eu plus / moins de médaillés que prévu ? "
              "*(Disciplines)*\n"
              "4. Quel profil (âge, genre, taille) ont les médaillés selon la discipline ? *(Profils)*\n\n"
              "**Parcours :** Vue d'ensemble → Benchmark → Disciplines → Profils → Sites → Qualité → Décision.",
        "en": "**Target user:** the *High-Performance* unit of France's **National Sports Agency (ANS)** and the "
              "French Olympic Committee analysts, who split funding between federations for LA 2028.\n\n"
              "**Possible decisions:** which disciplines to review, where to increase or reduce investment, which "
              "countries to use as role models.\n\n"
              "**Analytical questions:**\n"
              "1. Is Olympic success concentrated in a few nations? *(Overview)*\n"
              "2. How did France turn athletes into medallists compared with its rivals? *(Countries & benchmark)*\n"
              "3. In which disciplines did France get more / fewer medallists than expected? *(Disciplines)*\n"
              "4. What profile (age, gender, height) do medallists have in each discipline? *(Profiles)*\n\n"
              "**Path:** Overview → Benchmark → Disciplines → Profiles → Venues → Quality → Decision."},
    "exec_world": {"fr": "Les Jeux en chiffres (selon les filtres)", "en": "The Games in numbers (with filters)"},
    "exec_focus": {"fr": "Pays analysé", "en": "Focus country"},
    "kpi_athletes": {"fr": "Athlètes", "en": "Athletes"},
    "kpi_athletes_help": {"fr": "Nombre d'athlètes dans la sélection.", "en": "Number of athletes in the selection."},
    "kpi_nations": {"fr": "Délégations", "en": "Delegations"},
    "with_medallist": {"fr": "avec ≥1 médaillé", "en": "with ≥1 medallist"},
    "kpi_medallists": {"fr": "Médaillés", "en": "Medallists"},
    "of_athletes": {"fr": "des athlètes", "en": "of athletes"},
    "kpi_medallists_help": {"fr": "Athlètes ayant gagné au moins une médaille. Un athlète = 1, même s'il a 3 médailles.",
                            "en": "Athletes who won at least one medal. One athlete counts once, even with 3 medals."},
    "kpi_top10": {"fr": "Poids du top 10", "en": "Top-10 share"},
    "kpi_top10_help": {"fr": "Part des médaillés venant des 10 pays qui en ont le plus. Mesure la concentration du succès.",
                       "en": "Share of all medallists coming from the 10 nations with the most. Measures how concentrated success is."},
    "kpi_women": {"fr": "Part de femmes", "en": "Share of women"},
    "kpi_women_help": {"fr": "Paris 2024 était annoncé comme les premiers Jeux paritaires.",
                       "en": "Paris 2024 was announced as the first gender-equal Games."},
    "focus_absent": {"fr": "Le pays analysé n'a aucun athlète avec ces filtres.",
                     "en": "The focus country has no athlete with these filters."},
    "of_total": {"fr": "du total", "en": "of total"},
    "rank": {"fr": "Rang", "en": "Rank"},
    "kpi_rate": {"fr": "Taux de médaillés", "en": "Medallist rate"},
    "vs_world": {"fr": "vs moyenne mondiale", "en": "vs world average"},
    "kpi_rate_help": {"fr": "Médaillés / athlètes. Attention : favorise les pays forts en sports collectifs.",
                      "en": "Medallists / athletes. Careful: it favours countries strong in team sports."},
    "kpi_pi": {"fr": "Indice de performance", "en": "Performance index"},
    "vs_expected": {"fr": "vs attendu", "en": "vs expected"},
    "kpi_pi_help": {"fr": "Médaillés réels / médaillés attendus. Les attendus = ce qu'une nation moyenne obtiendrait avec "
                          "les mêmes athlètes dans les mêmes disciplines (et genre). 1 = conforme, >1 = surperformance.",
                    "en": "Actual medallists / expected medallists. Expected = what an average nation would get with "
                          "the same athletes in the same disciplines (and gender). 1 = as expected, >1 = over-performance."},
    "kpi_gold": {"fr": "Champions olympiques", "en": "Olympic champions"},
    "of_its_medallists": {"fr": "de ses médaillés", "en": "of its medallists"},
    "gold": {"fr": "Or", "en": "Gold"},
    "silver": {"fr": "Argent", "en": "Silver"},
    "bronze": {"fr": "Bronze", "en": "Bronze"},
    "chart_top15": {"fr": "Top 15 des nations par nombre de médaillés (meilleure médaille de chaque athlète)",
                    "en": "Top 15 nations by number of medallists (best medal of each athlete)"},
    "medallists_axis": {"fr": "Nombre de médaillés", "en": "Number of medallists"},
    "chart_top15_note": {"fr": "★ = pays analysé. Ceci compte des athlètes, pas le tableau officiel des médailles : "
                               "un titre en équipe compte autant de fois qu'il y a de joueurs.",
                         "en": "★ = focus country. This counts athletes, not the official medal table: a team title "
                               "counts once per player."},
    "chart_concentration": {"fr": "Le succès est très concentré", "en": "Success is highly concentrated"},
    "nations_ranked": {"fr": "Nations classées par nombre de médaillés", "en": "Nations ranked by number of medallists"},
    "cum_share": {"fr": "Part cumulée des médaillés", "en": "Cumulative share of medallists"},
    "chart_concentration_note": {"fr": "Seules {n} délégations sur {tot} ont au moins un médaillé.",
                                 "en": "Only {n} delegations out of {tot} have at least one medallist."},
    "overview_takeaway": {
        "fr": "<b>À retenir :</b> une poignée de nations concentre la majorité des médaillés. La France est 2<sup>e</sup> "
              "en volume, mais le volume vient surtout de la taille de l'équipe. La page <b>Pays & benchmark</b> "
              "répond à la vraie question : <b>a-t-elle gagné autant qu'elle aurait dû avec les athlètes qu'elle avait ?</b>",
        "en": "<b>Key point:</b> a handful of nations hold most of the medallists. France is 2nd in volume, but volume "
              "mostly comes from team size. The <b>Countries & benchmark</b> page answers the real question: "
              "<b>did it win as much as it should have with the athletes it had?</b>"},

    # ---------- benchmark
    "bench_question": {"fr": "<b>Question :</b> comment le pays analysé transforme-t-il ses athlètes en médaillés, "
                             "comparé à un pays de référence et à la nation moyenne ?",
                       "en": "<b>Question:</b> how does the focus country turn its athletes into medallists, compared "
                             "with a benchmark country and the average nation?"},
    "bench_country": {"fr": "Pays de référence (benchmark)", "en": "Benchmark country"},
    "bench_country_help": {"fr": "Affiché en orange.", "en": "Shown in orange."},
    "min_athletes": {"fr": "Taille minimale de délégation", "en": "Minimum delegation size"},
    "min_athletes_help": {"fr": "Évite que de toutes petites délégations (1 athlète = 1 médaille = 100 %) faussent les classements.",
                          "en": "Stops tiny delegations (1 athlete = 1 medal = 100%) from distorting the rankings."},
    "bench_table_title": {"fr": "{f} vs {b} : tableau de comparaison", "en": "{f} vs {b}: comparison table"},
    "indicator": {"fr": "Indicateur", "en": "Indicator"},
    "m_athletes": {"fr": "Athlètes", "en": "Athletes"},
    "m_medallists": {"fr": "Médaillés", "en": "Medallists"},
    "m_gold_medallists": {"fr": "Champions olympiques", "en": "Olympic champions"},
    "m_medallist_rate": {"fr": "Taux de médaillés", "en": "Medallist rate"},
    "m_expected": {"fr": "Médaillés attendus", "en": "Expected medallists"},
    "m_performance_index": {"fr": "Indice de performance", "en": "Performance index"},
    "m_women_share": {"fr": "Part de femmes", "en": "Share of women"},
    "m_median_age": {"fr": "Âge médian", "en": "Median age"},
    "m_disciplines": {"fr": "Disciplines engagées", "en": "Disciplines entered"},
    "difference": {"fr": "Écart", "en": "Difference"},
    "pct_change": {"fr": "Écart %", "en": "% difference"},
    "avg_nation": {"fr": "Nation moyenne (≥{n} athl.)", "en": "Average nation (≥{n} athl.)"},
    "bench_table_note": {"fr": "Écart = pays analysé − pays de référence. Pour les taux, l'écart est en points de pourcentage.",
                         "en": "Difference = focus country − benchmark country. For rates, the difference is in percentage points."},
    "scatter_title": {"fr": "Médaillés réels vs attendus", "en": "Actual vs expected medallists"},
    "other_nations": {"fr": "Autres nations", "en": "Other nations"},
    "log_scale": {"fr": "Échelle logarithmique (mieux voir les petites nations)",
                  "en": "Log scale (to see small nations better)"},
    "as_expected_line": {"fr": "Conforme aux attentes", "en": "As expected"},
    "scatter_note": {
        "fr": "<b>Lecture :</b> chaque bulle est une nation (taille = nombre d'athlètes). Au-dessus de la diagonale, "
              "la nation a eu <b>plus de médaillés que ce que ses disciplines laissaient attendre</b>. Les États-Unis, "
              "la Grande-Bretagne et les Pays-Bas sont loin au-dessus. La France est au-dessus aussi, mais moins.",
        "en": "<b>How to read:</b> each bubble is a nation (size = number of athletes). Above the diagonal, the "
              "nation got <b>more medallists than its disciplines would predict</b>. The United States, Great Britain "
              "and the Netherlands are far above it. France is above too, but by less."},
    "ranking_title": {"fr": "Classement par indice de performance", "en": "Ranking by performance index"},
    "ranking_sub": {"fr": "Nations avec au moins {n} athlètes", "en": "Nations with at least {n} athletes"},
    "top_n": {"fr": "Nombre de pays", "en": "Number of countries"},
    "show": {"fr": "Afficher", "en": "Show"},
    "top": {"fr": "Les meilleurs", "en": "Top"},
    "bottom": {"fr": "Les moins bons", "en": "Bottom"},
    "map_title": {"fr": "Carte du monde", "en": "World map"},
    "map_metric": {"fr": "Indicateur affiché", "en": "Indicator shown"},
    "map_note": {"fr": "Nations avec au moins {n} athlètes. L'équipe des réfugiés et les AIN n'ont pas de territoire.",
                 "en": "Nations with at least {n} athletes. The Refugee team and AIN have no territory."},
    "scorecard_title": {"fr": "Tableau de bord par pays (interactif, triable)", "en": "Country scorecard (interactive, sortable)"},
    "search_country": {"fr": "Rechercher un pays", "en": "Search a country"},
    "country": {"fr": "Pays", "en": "Country"},
    "download_csv": {"fr": "Télécharger en CSV", "en": "Download as CSV"},

    # ---------- disciplines
    "disc_question": {"fr": "<b>Question :</b> dans quelles disciplines le pays analysé ({f}) a-t-il eu plus ou moins de médaillés "
                            "que ce qu'une nation moyenne aurait obtenu avec les mêmes athlètes ?",
                      "en": "<b>Question:</b> in which disciplines did {f} get more or fewer medallists than an "
                            "average nation would have with the same athletes?"},
    "gap_title": {"fr": "{f} : écart aux attentes par discipline", "en": "{f}: gap to expectation by discipline"},
    "min_athletes_disc": {"fr": "Disciplines avec au moins N athlètes", "en": "Disciplines with at least N athletes"},
    "gap": {"fr": "Écart", "en": "Gap"},
    "gap_axis": {"fr": "Médaillés réels − attendus", "en": "Actual − expected medallists"},
    "gap_sub": {"fr": "Bleu = plus de médaillés que prévu · Rouge = moins", "en": "Blue = more medallists than expected · Red = fewer"},
    "gap_note": {"fr": "<b>À retenir :</b> {f} : les plus fortes surperformances sont en {best}. Les plus gros manques sont en {worst}.",
                 "en": "<b>Key point:</b> {f} mostly over-performed in {best}. The largest shortfalls are in {worst}."},
    "treemap_title": {"fr": "Qui gagne quoi ? (cliquez pour zoomer : discipline → nation)",
                      "en": "Who wins what? (click to zoom: discipline → nation)"},
    "treemap_note": {"fr": "Taille = nombre de médaillés. Couleur = indice de performance de la nation dans la discipline "
                           "(bleu = au-dessus des attentes, rouge = en dessous).",
                     "en": "Size = number of medallists. Colour = performance index of the nation in the discipline "
                           "(blue = above expectation, red = below)."},
    "drill_title": {"fr": "Drill-down : discipline → nation → athlètes", "en": "Drill-down: discipline → nation → athletes"},
    "choose_discipline": {"fr": "Choisir une discipline", "en": "Choose a discipline"},
    "non_medallists": {"fr": "Non médaillés", "en": "Non-medallists"},
    "drill_chart": {"fr": "{d} : les 15 nations avec le plus de médaillés", "en": "{d}: the 15 nations with the most medallists"},
    "athletes_table": {"fr": "Liste des athlètes", "en": "List of athletes"},
    "nation": {"fr": "Nation", "en": "Nation"},
    "all_nations": {"fr": "Toutes les nations", "en": "All nations"},
    "only_medallists": {"fr": "Seulement les médaillés", "en": "Medallists only"},
    "athlete": {"fr": "Athlète", "en": "Athlete"},
    "height": {"fr": "Taille (cm)", "en": "Height (cm)"},
    "n_events": {"fr": "Épreuves", "en": "Events"},
    "comp_days": {"fr": "Jours de compét.", "en": "Competition days"},
    "record": {"fr": "Record", "en": "Record"},
    "ioc_profile": {"fr": "Fiche CIO", "en": "IOC profile"},

    # ---------- profiles
    "prof_question": {"fr": "<b>Question :</b> quel profil ont les médaillés ? Utile pour la détection : à quel âge "
                            "gagne-t-on dans chaque discipline, et la parité est-elle réelle ?",
                      "en": "<b>Question:</b> what profile do medallists have? Useful for talent identification: at "
                            "what age do athletes win in each discipline, and is gender parity real?"},
    "age_title": {"fr": "Âge médian : médaillés vs non médaillés", "en": "Median age: medallists vs non-medallists"},
    "age_sub": {"fr": "Disciplines triées par âge médian des médaillés", "en": "Disciplines sorted by the medallists' median age"},
    "years": {"fr": "ans", "en": "years"},
    "median_age_axis": {"fr": "Âge médian (ans)", "en": "Median age (years)"},
    "age_note": {"fr": "<b>À retenir :</b> l'âge dépend énormément de la discipline (≈20 ans en gymnastique rythmique "
                       "et skateboard, ≈39 ans en équitation). À l'intérieur d'une discipline, les médaillés n'ont "
                       "en général qu'un an d'écart avec les autres : l'âge n'explique pas la victoire, mais il dit "
                       "<b>quand</b> un athlète atteint son pic, donc quand le soutenir.",
                 "en": "<b>Key point:</b> age depends hugely on the discipline (≈20 in rhythmic gymnastics and "
                       "skateboarding, ≈39 in equestrian). Inside a discipline, medallists are usually within a year "
                       "of the others: age does not explain winning, but it tells <b>when</b> an athlete peaks, so "
                       "when to support them."},
    "age_dist_title": {"fr": "Distribution des âges dans quelques disciplines", "en": "Age distribution in a few disciplines"},
    "compare_disciplines": {"fr": "Disciplines à comparer (max 6)", "en": "Disciplines to compare (max 6)"},
    "gender_title": {"fr": "Parité : les délégations sont-elles équilibrées ?", "en": "Parity: are delegations balanced?"},
    "gender_sub": {"fr": "Répartition des nations selon leur part de femmes (≥5 athlètes)",
                   "en": "Nations by share of women in their team (≥5 athletes)"},
    "parity": {"fr": "Parité", "en": "Parity"},
    "nb_nations": {"fr": "Nombre de nations", "en": "Number of nations"},
    "women_among_medallists": {"fr": "Part de femmes parmi les médaillés", "en": "Share of women among medallists"},
    "no_women_list": {"fr": "{n} délégation(s) sans aucune femme : {l}.", "en": "{n} delegation(s) with no women at all: {l}."},
    "gender_gap_note": {"fr": "<b>{f}</b> : {team} de femmes dans l'équipe, mais {med} parmi ses médaillés.",
                        "en": "<b>{f}</b>: {team} women in the team, but {med} among its medallists."},
    "height_title": {"fr": "Taille : les médaillés sont-ils plus grands ?", "en": "Height: are medallists taller?"},
    "height_warning": {"fr": "⚠️ La taille n'est renseignée que pour {p} des athlètes, et seulement dans {n} disciplines. "
                             "Ce graphique ne dit rien des autres disciplines.",
                       "en": "⚠️ Height is only available for {p} of athletes, and only in {n} disciplines. This chart "
                             "says nothing about the other disciplines."},
    "height_note": {"fr": "{n} athlètes avec une taille. En basket, volley et hand, les médaillés sont un peu plus grands "
                          "(≈+2 cm de médiane) ; ailleurs, pas de différence nette.",
                    "en": "{n} athletes with a height. In basketball, volleyball and handball, medallists are slightly "
                          "taller (≈+2 cm median); elsewhere, no clear difference."},

    # ---------- venues
    "venues_question": {"fr": "<b>Contexte :</b> où et quand les athlètes ont-ils concouru ? Utile pour comprendre "
                              "l'organisation des Jeux et la charge sur chaque site.",
                        "en": "<b>Context:</b> where and when did athletes compete? Useful to understand how the Games "
                              "were organised and the load on each venue."},
    "map_venues_title": {"fr": "Carte des sites de compétition", "en": "Map of competition venues"},
    "zone": {"fr": "Zone", "en": "Area"},
    "zone_idf": {"fr": "Île-de-France", "en": "Paris region"},
    "zone_metro": {"fr": "France métropolitaine", "en": "Mainland France"},
    "zone_all": {"fr": "Tout (dont Tahiti)", "en": "All (incl. Tahiti)"},
    "map_who": {"fr": "Athlètes", "en": "Athletes"},
    "map_venues_note": {"fr": "Taille = athlètes, couleur = médaillés. {n} athlètes de sports collectifs « multisite » "
                              "n'ont pas de coordonnées et ne sont pas sur la carte.",
                        "en": "Size = athletes, colour = medallists. {n} team-sport athletes listed as \"multisite\" "
                              "have no coordinates and are not on the map."},
    "venues_takeaway": {"fr": "<b>À retenir :</b> « {v1} » accueille {n1} athlètes, "
                              "et les 5 plus gros sites concentrent {share} des athlètes affichés.",
                        "en": "<b>Key point:</b> \"{v1}\" hosts {n1} athletes, and the 5 biggest venues gather {share} "
                              "of the athletes shown."},
    "calendar_title": {"fr": "Calendrier : athlètes en compétition chaque jour", "en": "Calendar: athletes in competition each day"},
    "split_gender": {"fr": "Séparer femmes / hommes", "en": "Split women / men"},
    "opening": {"fr": "Cérémonie d'ouverture", "en": "Opening ceremony"},
    "athletes_in_window": {"fr": "Athlètes dans leur période de compétition", "en": "Athletes within their competition window"},
    "calendar_focus": {"fr": "{f} : athlètes en compétition chaque jour", "en": "{f}: athletes in competition each day"},
    "calendar_note": {"fr": "Période = de la première à la dernière épreuve de l'athlète (les jours de repos au milieu "
                            "sont comptés). Le football et le rugby commencent le 24 juillet, avant la cérémonie.",
                      "en": "Window = from the athlete's first to last event (rest days in between are counted). "
                            "Football and rugby start on 24 July, before the opening ceremony."},

    # ---------- quality
    "quality_intro": {"fr": "Avant d'analyser, j'ai vérifié le fichier brut. Cette page montre <b>ce qui posait problème, "
                            "ce que j'ai fait et pourquoi</b>. Tout est fait dans <code>src/prepare_data.py</code>.",
                      "en": "Before analysing, I checked the raw file. This page shows <b>what was wrong, what I did "
                            "and why</b>. Everything is done in <code>src/prepare_data.py</code>."},
    "raw_rows": {"fr": "Lignes brutes", "en": "Raw rows"},
    "raw_cols": {"fr": "Colonnes brutes", "en": "Raw columns"},
    "duplicates": {"fr": "Doublons", "en": "Duplicates"},
    "missing_cells": {"fr": "Cellules vides", "en": "Empty cells"},
    "not_competed": {"fr": "N'ont pas concouru", "en": "Did not compete"},
    "missing_title": {"fr": "Valeurs manquantes par colonne (fichier brut)", "en": "Missing values per column (raw file)"},
    "missing_share": {"fr": "Part manquante", "en": "Share missing"},
    "missing_note": {"fr": "<b>Taille (54 % vide)</b> : manque par discipline entière, donc pas d'imputation. "
                           "<b>Latitude/Longitude (15 %)</b> : sports collectifs « multisite ». "
                           "<b>Site / dates (3 %)</b> : athlètes qui n'ont jamais concouru (surtout des remplaçants).",
                     "en": "<b>Height (54% empty)</b>: missing for whole disciplines, so no imputation. "
                           "<b>Latitude/Longitude (15%)</b>: \"multisite\" team sports. "
                           "<b>Venue / dates (3%)</b>: athletes who never competed (mostly reserves)."},
    "height_cover_title": {"fr": "Voir le taux de remplissage de la taille par discipline",
                           "en": "See height coverage by discipline"},
    "coverage": {"fr": "Taux de remplissage", "en": "Coverage"},
    "log_title": {"fr": "Journal de nettoyage", "en": "Cleaning log"},
    "step": {"fr": "Étape", "en": "Step"},
    "rows_affected": {"fr": "Lignes concernées", "en": "Rows affected"},
    "decision": {"fr": "Décision", "en": "Decision"},
    "defs_title": {"fr": "Définitions et hypothèses", "en": "Definitions and assumptions"},
    "defs_text": {
        "fr": "- **Médaillé** : athlète avec au moins une médaille. C'est l'unité principale, car les médailles du "
              "fichier sont comptées par athlète (un titre en équipe = une médaille par joueur).\n"
              "- **Taux de médaillés** = médaillés / athlètes.\n"
              "- **Médaillés attendus** : pour chaque athlète, on prend le taux de médaillés de sa discipline et de "
              "son genre (toutes nations confondues), puis on fait la somme par pays. C'est ce qu'une nation "
              "« moyenne » aurait obtenu avec exactement les mêmes athlètes.\n"
              "- **Indice de performance** = médaillés réels / attendus. 1 = conforme. *C'est un indicateur que j'ai "
              "construit : il décrit, il n'explique pas.*\n"
              "- **Âge** : recalculé à la cérémonie d'ouverture (26/07/2024).\n"
              "- **Par défaut**, les 346 personnes qui n'ont disputé aucune épreuve sont exclues (filtre modifiable).",
        "en": "- **Medallist**: athlete with at least one medal. It is the main unit, because medals in the file are "
              "counted per athlete (a team title = one medal per player).\n"
              "- **Medallist rate** = medallists / athletes.\n"
              "- **Expected medallists**: for each athlete, take the medallist rate of their discipline and gender "
              "(all nations), then sum by country. It is what an \"average\" nation would get with exactly the same "
              "athletes.\n"
              "- **Performance index** = actual / expected medallists. 1 = as expected. *I built this indicator: it "
              "describes, it does not explain.*\n"
              "- **Age**: recomputed at the opening ceremony (26/07/2024).\n"
              "- **By default**, the 346 people who never competed are excluded (filter can be changed)."},
    "downloads": {"fr": "Téléchargements", "en": "Downloads"},
    "dl_clean": {"fr": "Données nettoyées (CSV)", "en": "Clean data (CSV)"},
    "dl_log": {"fr": "Journal de nettoyage (CSV)", "en": "Cleaning log (CSV)"},
    "raw_preview": {"fr": "Aperçu du fichier brut (50 lignes)", "en": "Raw file preview (50 rows)"},

    # ---------- decision
    "decision_scope": {"fr": "Les preuves de cette page sont calculées sur tous les athlètes ayant concouru (les filtres "
                             "de la barre latérale ne s'appliquent pas), pour que les recommandations restent stables. "
                             "Elles concernent la France.",
                       "en": "Evidence on this page is computed on all athletes who competed (sidebar filters do not "
                             "apply), so the recommendations stay stable. They are about France."},
    "three_insights": {"fr": "Trois constats clés", "en": "Three key insights"},
    "ins1_title": {"fr": "Le succès olympique est concentré", "en": "Olympic success is concentrated"},
    "ins1_text": {"fr": "Seules **{n} délégations sur {tot}** ont au moins un médaillé, et les **10 premières nations "
                        "regroupent {top10} des médaillés**. Se comparer à la moyenne mondiale n'a donc pas beaucoup de "
                        "sens pour la France : il faut se comparer aux nations de tête.",
                  "en": "Only **{n} delegations out of {tot}** have at least one medallist, and the **top 10 nations "
                        "hold {top10} of all medallists**. Comparing France with the world average is therefore not "
                        "very useful: it must be compared with the leading nations."},
    "ins2_title": {"fr": "La France est 2ᵉ en volume, mais derrière ses rivaux en efficacité",
                   "en": "France is 2nd in volume, but behind its rivals in efficiency"},
    "ins2_text": {"fr": "Avec {ath} athlètes, la France a eu **{med} médaillés (rang {rank})**. Son indice de performance "
                        "est de **{pi}** : {over} de médaillés de plus que prévu, ce qui est bien. Mais ses rivaux directs "
                        "font mieux : {rivals}.",
                  "en": "With {ath} athletes, France had **{med} medallists (rank {rank})**. Its performance index is "
                        "**{pi}**: {over} more medallists than expected, which is good. But its direct rivals do better: "
                        "{rivals}."},
    "ins3_title": {"fr": "Le résultat français repose sur les sports collectifs ; l'athlétisme est le grand manque",
                   "en": "France's result relies on team sports; athletics is the big shortfall"},
    "ins3_text": {"fr": "**{share} des médaillés français** viennent de 5 sports collectifs ({list}). À l'inverse, "
                        "l'**athlétisme**, la plus grosse équipe française ({a_n} athlètes), n'a produit que **{a_m} "
                        "médaillé** pour {a_e} attendus. Le **hockey et le water-polo** ({hw_n} athlètes) n'ont aucun "
                        "médaillé pour {hw_e} attendus. Enfin, les femmes font {w_team} de l'équipe de France mais "
                        "seulement **{w_med} de ses médaillés**, contre {w_riv} chez ses rivaux.",
                  "en": "**{share} of French medallists** come from 5 team sports ({list}). On the other hand, "
                        "**athletics**, France's biggest squad ({a_n} athletes), produced only **{a_m} medallist** "
                        "against {a_e} expected. **Hockey and water polo** ({hw_n} athletes) have no medallist against "
                        "{hw_e} expected. Finally, women are {w_team} of the French team but only **{w_med} of its "
                        "medallists**, against {w_riv} for its rivals."},
    "ins3_chart": {"fr": "France : médaillés réels vs attendus (disciplines clés)",
                   "en": "France: actual vs expected medallists (key disciplines)"},
    "two_recos": {"fr": "Deux recommandations", "en": "Two recommendations"},
    "reco1_title": {"fr": "Lancer un audit de la performance en athlétisme avant LA 2028",
                    "en": "Launch a performance review of athletics before LA 2028"},
    "reco1_text": {"fr": "L'athlétisme représente **{share} de l'équipe de France** ({a_n} athlètes) mais seulement "
                         "{a_m} médaillé pour {a_e} attendus : c'est le plus gros écart en volume. Avant de changer les "
                         "budgets, l'ANS devrait **analyser épreuve par épreuve** (données non présentes ici) en se "
                         "comparant à la Grande-Bretagne et aux Pays-Bas, qui convertissent mieux avec des équipes plus "
                         "petites.",
                   "en": "Athletics is **{share} of the French team** ({a_n} athletes) but only {a_m} medallist against "
                         "{a_e} expected: the largest gap in volume. Before changing budgets, ANS should **analyse it "
                         "event by event** (data not available here) and compare with Great Britain and the "
                         "Netherlands, who convert better with smaller teams."},
    "reco2_title": {"fr": "Préparer l'après « pays hôte » : protéger les petites disciplines très efficaces",
                    "en": "Prepare for life after hosting: protect small, very efficient disciplines"},
    "reco2_text": {"fr": "Le hockey et le water-polo ({hw_n} athlètes, 0 médaillé pour {hw_e} attendus) étaient "
                         "probablement qualifiés grâce aux places réservées au pays hôte *(hypothèse à vérifier : la "
                         "méthode de qualification n'est pas dans les données)*. Ces places n'existeront pas à LA 2028. "
                         "À l'inverse, plusieurs disciplines à petit effectif ont un indice ≥ 2 : {small}. "
                         "**Recommandation :** garantir le financement de ces disciplines et étudier comment reproduire "
                         "leur modèle, plutôt que de répartir les moyens selon la taille des équipes, avec une "
                         "attention particulière aux **programmes féminins**, où l'écart avec les rivaux est le plus net.",
                   "en": "Hockey and water polo ({hw_n} athletes, 0 medallists against {hw_e} expected) were probably "
                         "qualified thanks to host-nation places *(assumption to check: qualification route is not in "
                         "the data)*. These places will not exist in LA 2028. On the other hand, several small "
                         "disciplines have an index ≥ 2: {small}. **Recommendation:** secure funding for these "
                         "disciplines and study how to replicate their model, rather than sharing resources according "
                         "to team size, with special attention to **women's programmes**, where the gap with rivals is "
                         "the clearest."},
    "whatif_title": {"fr": "Simulation : et si certaines disciplines atteignaient leur niveau attendu ?",
                     "en": "Simulation: what if some disciplines reached their expected level?"},
    "whatif_warning": {"fr": "⚠️ <b>Simulation, pas un résultat observé.</b> On suppose qu'une discipline sous-performante "
                             "atteint X % de ses médaillés attendus, toutes choses égales par ailleurs.",
                       "en": "⚠️ <b>Simulation, not an observed outcome.</b> We assume an under-performing discipline "
                             "reaches X% of its expected medallists, everything else unchanged."},
    "whatif_pick": {"fr": "Disciplines sous-performantes à améliorer", "en": "Under-performing disciplines to improve"},
    "whatif_level": {"fr": "Niveau atteint (en % des médaillés attendus)", "en": "Level reached (% of expected medallists)"},
    "observed": {"fr": "observé", "en": "observed"},
    "simulated": {"fr": "simulé", "en": "simulated"},
    "one_limitation": {"fr": "Une limite importante", "en": "One important limitation"},
    "limitation_text": {
        "fr": "<b>Ne pas conclure que ce tableau de bord reflète le tableau officiel des médailles, ni qu'il explique "
              "pourquoi un pays gagne.</b> Les {total} médailles du fichier sont comptées par athlète (un titre en "
              "équipe compte une fois par joueur), il n'y a pas d'information par épreuve, et il n'y a qu'une seule "
              "édition des Jeux : impossible de mesurer une tendance ou d'isoler l'« effet pays hôte ». L'indice de "
              "performance est une comparaison descriptive, pas une relation de cause à effet.",
        "en": "<b>Do not conclude that this dashboard reflects the official medal table, or that it explains why a "
              "country wins.</b> The {total} medals in the file are counted per athlete (a team title counts once per "
              "player), there is no event-level information, and there is only one edition of the Games: it is "
              "impossible to measure a trend or isolate the \"host effect\". The performance index is a descriptive "
              "comparison, not a cause-and-effect relationship."},
}
