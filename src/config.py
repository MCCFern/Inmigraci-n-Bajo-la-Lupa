"""Project-wide paths, official geographic mappings, and historical break markers."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

REPORT_DIR = PROJECT_ROOT / "report"
REPORT_EN_DIR = REPORT_DIR / "en"
REPORT_ES_DIR = REPORT_DIR / "es"
FIGURES_EN_DIR = REPORT_EN_DIR / "figures"
FIGURES_ES_DIR = REPORT_ES_DIR / "figures"

# Official NUTS-2 codes for Spain's 17 Autonomous Communities + 2 Autonomous Cities
SPAIN_NUTS2_NAMES: dict[str, dict[str, str]] = {
    "ES": {"en": "Spain", "es": "España"},
    "ES11": {"en": "Galicia", "es": "Galicia"},
    "ES12": {"en": "Asturias", "es": "Principado de Asturias"},
    "ES13": {"en": "Cantabria", "es": "Cantabria"},
    "ES21": {"en": "Basque Country", "es": "País Vasco"},
    "ES22": {"en": "Navarre", "es": "Comunidad Foral de Navarra"},
    "ES23": {"en": "La Rioja", "es": "La Rioja"},
    "ES24": {"en": "Aragon", "es": "Aragón"},
    "ES30": {"en": "Madrid", "es": "Comunidad de Madrid"},
    "ES41": {"en": "Castile and León", "es": "Castilla y León"},
    "ES42": {"en": "Castilla-La Mancha", "es": "Castilla-La Mancha"},
    "ES43": {"en": "Extremadura", "es": "Extremadura"},
    "ES51": {"en": "Catalonia", "es": "Cataluña"},
    "ES52": {"en": "Valencian Community", "es": "Comunitat Valenciana"},
    "ES53": {"en": "Balearic Islands", "es": "Illes Balears"},
    "ES61": {"en": "Andalusia", "es": "Andalucía"},
    "ES62": {"en": "Murcia", "es": "Región de Murcia"},
    "ES63": {"en": "Ceuta", "es": "Ceuta"},
    "ES64": {"en": "Melilla", "es": "Melilla"},
    "ES70": {"en": "Canary Islands", "es": "Canarias"},
}

# Common INE label variants -> NUTS-2 lookup
INE_CCAA_TO_NUTS2: dict[str, str] = {
    "Total Nacional": "ES",
    "Nacional": "ES",
    "España": "ES",
    "Galicia": "ES11",
    "12 Galicia": "ES11",
    "Asturias, Principado de": "ES12",
    "Principado de Asturias": "ES12",
    "03 Asturias, Principado de": "ES12",
    "Cantabria": "ES13",
    "06 Cantabria": "ES13",
    "País Vasco": "ES21",
    "16 País Vasco": "ES21",
    "Navarra, Comunidad Foral de": "ES22",
    "Comunidad Foral de Navarra": "ES22",
    "15 Navarra, Comunidad Foral de": "ES22",
    "Rioja, La": "ES23",
    "La Rioja": "ES23",
    "17 Rioja, La": "ES23",
    "Aragón": "ES24",
    "02 Aragón": "ES24",
    "Madrid, Comunidad de": "ES30",
    "Comunidad de Madrid": "ES30",
    "13 Madrid, Comunidad de": "ES30",
    "Castilla y León": "ES41",
    "07 Castilla y León": "ES41",
    "Castilla - La Mancha": "ES42",
    "Castilla-La Mancha": "ES42",
    "08 Castilla - La Mancha": "ES42",
    "Extremadura": "ES43",
    "11 Extremadura": "ES43",
    "Cataluña": "ES51",
    "09 Cataluña": "ES51",
    "Comunitat Valenciana": "ES52",
    "Comunidad Valenciana": "ES52",
    "10 Comunitat Valenciana": "ES52",
    "Balears, Illes": "ES53",
    "Illes Balears": "ES53",
    "04 Balears, Illes": "ES53",
    "Andalucía": "ES61",
    "01 Andalucía": "ES61",
    "Murcia, Región de": "ES62",
    "Región de Murcia": "ES62",
    "14 Murcia, Región de": "ES62",
    "Ceuta": "ES63",
    "18 Ceuta": "ES63",
    "Melilla": "ES64",
    "19 Melilla": "ES64",
    "Canarias": "ES70",
    "05 Canarias": "ES70",
}

# International peer codes for macro counterfactuals
EU_COUNTERFACTUAL_PEERS: dict[str, dict[str, str]] = {
    "ES": {"en": "Spain", "es": "España"},
    "EU27_2020": {"en": "EU-27", "es": "UE-27"},
    "EA20": {"en": "Euro Area (20)", "es": "Eurozona (20)"},
    "IT": {"en": "Italy", "es": "Italia"},
    "FR": {"en": "France", "es": "Francia"},
    "DE": {"en": "Germany", "es": "Alemania"},
    "PT": {"en": "Portugal", "es": "Portugal"},
}

# Canonical 17 Autonomous Communities (excluding Autonomous Cities Ceuta ES63 & Melilla ES64)
# Used for balanced econometric panels where INE IPVA rents and EAES wages are published.
SPAIN_17_CCAA_CODES: tuple[str, ...] = (
    "ES11",
    "ES12",
    "ES13",
    "ES21",
    "ES22",
    "ES23",
    "ES24",
    "ES30",
    "ES41",
    "ES42",
    "ES43",
    "ES51",
    "ES52",
    "ES53",
    "ES61",
    "ES62",
    "ES70",
)

# Structural regional clusters for H8 typology and aggregation / Simpson's Paradox audits
# Grouped by baseline productivity, industrial structure, tourism intensity, and aging profile.
REGIONAL_CLUSTER_MAP: dict[str, str] = {
    "ES30": "METRO_INDUSTRIAL_HUBS",
    "ES51": "METRO_INDUSTRIAL_HUBS",
    "ES21": "METRO_INDUSTRIAL_HUBS",
    "ES22": "METRO_INDUSTRIAL_HUBS",
    "ES24": "METRO_INDUSTRIAL_HUBS",
    "ES53": "TOURISM_AGRO_COASTS_ISLANDS",
    "ES70": "TOURISM_AGRO_COASTS_ISLANDS",
    "ES52": "TOURISM_AGRO_COASTS_ISLANDS",
    "ES62": "TOURISM_AGRO_COASTS_ISLANDS",
    "ES61": "TOURISM_AGRO_COASTS_ISLANDS",
    "ES11": "AGING_INTERIOR_NORTHWEST",
    "ES12": "AGING_INTERIOR_NORTHWEST",
    "ES13": "AGING_INTERIOR_NORTHWEST",
    "ES23": "AGING_INTERIOR_NORTHWEST",
    "ES41": "AGING_INTERIOR_NORTHWEST",
    "ES42": "AGING_INTERIOR_NORTHWEST",
    "ES43": "AGING_INTERIOR_NORTHWEST",
}

REGIONAL_CLUSTER_LABELS: dict[str, dict[str, str]] = {
    "METRO_INDUSTRIAL_HUBS": {
        "en": "Metro & Industrial Hubs",
        "es": "Polos metropolitanos e industriales",
    },
    "TOURISM_AGRO_COASTS_ISLANDS": {
        "en": "Tourism & Agro Coasts/Islands",
        "es": "Costas e islas turísticas/agrícolas",
    },
    "AGING_INTERIOR_NORTHWEST": {
        "en": "Aging Interior & Northwest",
        "es": "Interior y noroeste envejecido",
    },
}

# Canonical structural & methodological break markers for long-horizon charts/models
STRUCTURAL_BREAKS: dict[str, dict[str, str | int]] = {
    "wave1_takeoff": {
        "year": 1998,
        "en": "Wave 1 immigration takeoff (~1998–2008)",
        "es": "Despegue de la 1.ª ola migratoria (~1998–2008)",
    },
    "financial_crisis": {
        "year": 2008,
        "en": "Global Financial & Eurozone Crisis (2008–2013)",
        "es": "Crisis financiera e inmobiliaria (2008–2013)",
    },
    "covid_shock": {
        "year": 2020,
        "en": "COVID-19 pandemic shock (2020)",
        "es": "Shock pandémico COVID-19 (2020)",
    },
    "ine_emcr_break": {
        "year": 2021,
        "en": "INE methodological break: EM -> EMCR (2021)",
        "es": "Cambio metodológico INE: EM -> EMCR (2021)",
    },
}
