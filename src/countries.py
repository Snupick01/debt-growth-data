"""The 30 countries in the sample: 15 advanced and 15 emerging economies (IMF classification)."""

ADVANCED = {
    "USA": "United States", "GBR": "United Kingdom", "DEU": "Germany", "FRA": "France", "JPN": "Japan",
    "CAN": "Canada", "AUS": "Australia", "ITA": "Italy", "ESP": "Spain", "NLD": "Netherlands",
    "SWE": "Sweden", "CHE": "Switzerland", "AUT": "Austria", "BEL": "Belgium", "DNK": "Denmark",
}

EMERGING = {
    "BRA": "Brazil", "IND": "India", "MEX": "Mexico", "ZAF": "South Africa", "IDN": "Indonesia",
    "POL": "Poland", "THA": "Thailand", "MYS": "Malaysia", "PHL": "Philippines", "CHL": "Chile",
    "PER": "Peru", "HUN": "Hungary", "ROU": "Romania", "MAR": "Morocco", "COL": "Colombia",
}

COUNTRIES = {**ADVANCED, **EMERGING}
FIRST_YEAR, LAST_YEAR = 2000, 2024


def group_of(iso3: str) -> str:
    return "Advanced" if iso3 in ADVANCED else "Emerging"
