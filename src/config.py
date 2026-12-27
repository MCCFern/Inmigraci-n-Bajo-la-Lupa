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

# Official 2-digit INE province codes ('01'..'50' provinces, '51' Ceuta, '52' Melilla, 'ES' national)
SPAIN_PROVINCE_NAMES: dict[str, dict[str, str]] = {
    "ES": {"es": "España", "en": "Spain", "nuts2": "ES"},
    "01": {"es": "Araba/Álava", "en": "Álava", "nuts2": "ES21"},
    "02": {"es": "Albacete", "en": "Albacete", "nuts2": "ES42"},
    "03": {"es": "Alicante/Alacant", "en": "Alicante", "nuts2": "ES52"},
    "04": {"es": "Almería", "en": "Almería", "nuts2": "ES61"},
    "05": {"es": "Ávila", "en": "Ávila", "nuts2": "ES41"},
    "06": {"es": "Badajoz", "en": "Badajoz", "nuts2": "ES43"},
    "07": {"es": "Balears, Illes", "en": "Balearic Islands", "nuts2": "ES53"},
    "08": {"es": "Barcelona", "en": "Barcelona", "nuts2": "ES51"},
    "09": {"es": "Burgos", "en": "Burgos", "nuts2": "ES41"},
    "10": {"es": "Cáceres", "en": "Cáceres", "nuts2": "ES43"},
    "11": {"es": "Cádiz", "en": "Cádiz", "nuts2": "ES61"},
    "12": {"es": "Castellón/Castelló", "en": "Castellón", "nuts2": "ES52"},
    "13": {"es": "Ciudad Real", "en": "Ciudad Real", "nuts2": "ES42"},
    "14": {"es": "Córdoba", "en": "Córdoba", "nuts2": "ES61"},
    "15": {"es": "Coruña, A", "en": "A Coruña", "nuts2": "ES11"},
    "16": {"es": "Cuenca", "en": "Cuenca", "nuts2": "ES42"},
    "17": {"es": "Girona", "en": "Girona", "nuts2": "ES51"},
    "18": {"es": "Granada", "en": "Granada", "nuts2": "ES61"},
    "19": {"es": "Guadalajara", "en": "Guadalajara", "nuts2": "ES42"},
    "20": {"es": "Gipuzkoa", "en": "Gipuzkoa", "nuts2": "ES21"},
    "21": {"es": "Huelva", "en": "Huelva", "nuts2": "ES61"},
    "22": {"es": "Huesca", "en": "Huesca", "nuts2": "ES24"},
    "23": {"es": "Jaén", "en": "Jaén", "nuts2": "ES61"},
    "24": {"es": "León", "en": "León", "nuts2": "ES41"},
    "25": {"es": "Lleida", "en": "Lleida", "nuts2": "ES51"},
    "26": {"es": "Rioja, La", "en": "La Rioja", "nuts2": "ES23"},
    "27": {"es": "Lugo", "en": "Lugo", "nuts2": "ES11"},
    "28": {"es": "Madrid", "en": "Madrid", "nuts2": "ES30"},
    "29": {"es": "Málaga", "en": "Málaga", "nuts2": "ES61"},
    "30": {"es": "Murcia", "en": "Murcia", "nuts2": "ES62"},
    "31": {"es": "Navarra", "en": "Navarre", "nuts2": "ES22"},
    "32": {"es": "Ourense", "en": "Ourense", "nuts2": "ES11"},
    "33": {"es": "Asturias", "en": "Asturias", "nuts2": "ES12"},
    "34": {"es": "Palencia", "en": "Palencia", "nuts2": "ES41"},
    "35": {"es": "Palmas, Las", "en": "Las Palmas", "nuts2": "ES70"},
    "36": {"es": "Pontevedra", "en": "Pontevedra", "nuts2": "ES11"},
    "37": {"es": "Salamanca", "en": "Salamanca", "nuts2": "ES41"},
    "38": {"es": "Santa Cruz de Tenerife", "en": "Santa Cruz de Tenerife", "nuts2": "ES70"},
    "39": {"es": "Cantabria", "en": "Cantabria", "nuts2": "ES13"},
    "40": {"es": "Segovia", "en": "Segovia", "nuts2": "ES41"},
    "41": {"es": "Sevilla", "en": "Seville", "nuts2": "ES61"},
    "42": {"es": "Soria", "en": "Soria", "nuts2": "ES41"},
    "43": {"es": "Tarragona", "en": "Tarragona", "nuts2": "ES51"},
    "44": {"es": "Teruel", "en": "Teruel", "nuts2": "ES24"},
    "45": {"es": "Toledo", "en": "Toledo", "nuts2": "ES42"},
    "46": {"es": "Valencia/València", "en": "Valencia", "nuts2": "ES52"},
    "47": {"es": "Valladolid", "en": "Valladolid", "nuts2": "ES41"},
    "48": {"es": "Bizkaia", "en": "Bizkaia", "nuts2": "ES21"},
    "49": {"es": "Zamora", "en": "Zamora", "nuts2": "ES41"},
    "50": {"es": "Zaragoza", "en": "Zaragoza", "nuts2": "ES24"},
    "51": {"es": "Ceuta", "en": "Ceuta", "nuts2": "ES63"},
    "52": {"es": "Melilla", "en": "Melilla", "nuts2": "ES64"},
}

# Canonical 50 mainland/island provinces (excluding Autonomous Cities '51' Ceuta & '52' Melilla)
SPAIN_50_PROVINCE_CODES: tuple[str, ...] = tuple(f"{i:02d}" for i in range(1, 51))

# Normalized Spanish INE province labels -> 2-digit INE code
INE_PROVINCE_TO_CODE: dict[str, str] = {
    "Total Nacional": "ES",
    "Nacional": "ES",
    "España": "ES",
    **{meta["es"]: code for code, meta in SPAIN_PROVINCE_NAMES.items() if code != "ES"},
    # Common alternate INE label spellings
    "Álava": "01",
    "Alicante": "03",
    "Balears (Illes)": "07",
    "Illes Balears": "07",
    "Castellón": "12",
    "A Coruña": "15",
    "Guipúzcoa": "20",
    "La Rioja": "26",
    "Las Palmas": "35",
    "Valencia": "46",
    "Vizcaya": "48",
}

# All 59 Spanish Eurostat NUTS-3 codes (excluding ESZZZ Extra-Regio) -> 2-digit INE province code
EUROSTAT_NUTS3_TO_PROVINCE: dict[str, str] = {
    "ES111": "15", "ES112": "27", "ES113": "32", "ES114": "36",
    "ES120": "33",
    "ES130": "39",
    "ES211": "01", "ES212": "20", "ES213": "48",
    "ES220": "31",
    "ES230": "26",
    "ES241": "22", "ES242": "44", "ES243": "50",
    "ES300": "28",
    "ES411": "05", "ES412": "09", "ES413": "24", "ES414": "34", "ES415": "37",
    "ES416": "40", "ES417": "42", "ES418": "47", "ES419": "49",
    "ES421": "02", "ES422": "13", "ES423": "16", "ES424": "19", "ES425": "45",
    "ES431": "06", "ES432": "10",
    "ES511": "08", "ES512": "17", "ES513": "25", "ES514": "43",
    "ES521": "03", "ES522": "12", "ES523": "46",
    # Island NUTS-3 units aggregated cleanly to their official provinces
    "ES531": "07", "ES532": "07", "ES533": "07",
    "ES611": "04", "ES612": "11", "ES613": "14", "ES614": "18",
    "ES615": "21", "ES616": "23", "ES617": "29", "ES618": "41",
    "ES620": "30",
    "ES630": "51",
    "ES640": "52",
    "ES704": "35", "ES705": "35", "ES708": "35",
    "ES703": "38", "ES706": "38", "ES707": "38", "ES709": "38",
}
