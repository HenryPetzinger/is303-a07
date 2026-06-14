"""
Country Demographics Analysis Pipeline

Inputs: Public country JSON data from GitHub.
        Main country details come from:
        https://raw.githubusercontent.com/mledoze/countries/master/countries.json

        Population data comes from:
        https://raw.githubusercontent.com/samayo/country-json/master/src/country-by-population.json

Processes: The program sends GET requests, checks status codes, pulls out
           country name, region, subregion, population, area, and languages,
           stores each country in a SQLite database using Peewee, skips
           duplicate country codes, loads the stored records into a Pandas
           DataFrame, groups countries by region, counts languages, and creates
           charts with matplotlib.

Outputs: Summary findings printed to the terminal,
         countries.db SQLite database file,
         population_chart.png chart file,
         area_population_chart.png chart file.
"""

import requests
from requests.exceptions import RequestException
from peewee import SqliteDatabase, Model, CharField, IntegerField, FloatField, IntegrityError
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter


# -------------------- DATABASE SETUP --------------------

db = SqliteDatabase("countries.db")


class Country(Model):
    """One row represents one country or territory."""
    cca3 = CharField(unique=True)
    name = CharField()
    region = CharField()
    subregion = CharField()
    population = IntegerField()
    area = FloatField(null=True)
    languages = CharField()

    class Meta:
        database = db

    def __str__(self):
        return f"{self.name} ({self.region}): {self.population:,} people"


# -------------------- DATA ACQUISITION --------------------

def fetch_json(url):
    """
    Fetch JSON data from a URL.
    Return the JSON data if it works.
    Return None if it fails.
    """
    try:
        response = requests.get(url, timeout=15)
    except RequestException as error:
        print(f"Request failed: {error}")
        return None

    if response.status_code != 200:
        print(f"Request failed. Status code: {response.status_code}")
        return None

    try:
        return response.json()
    except ValueError:
        print("The response was not valid JSON.")
        return None


def fetch_population_lookup():
    """
    Fetch population data and turn it into a dictionary.

    Example:
    {
        "United States": 323947000,
        "Canada": 36155487
    }
    """
    url = "https://raw.githubusercontent.com/samayo/country-json/master/src/country-by-population.json"

    print("Fetching population data...")

    population_data = fetch_json(url)

    if not isinstance(population_data, list):
        print("Population data did not load correctly.")
        return {}

    population_lookup = {}

    for item in population_data:
        country_name = item.get("country")
        population = item.get("population")

        if country_name and population is not None:
            try:
                population_lookup[country_name] = int(population)
            except ValueError:
                population_lookup[country_name] = 0

    return population_lookup


def fetch_countries():
    """
    Fetch country data from a public JSON country dataset.
    Return a list of dictionaries ready to store in the database.
    """
    country_url = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"

    print("Fetching country data...")

    raw_data = fetch_json(country_url)
    population_lookup = fetch_population_lookup()

    if not isinstance(raw_data, list):
        print("Country data did not load correctly.")
        return []

    countries = []

    for entry in raw_data:
        if not isinstance(entry, dict):
            continue

        cca3 = entry.get("cca3", "")

        if not cca3:
            continue

        name = entry.get("name", {}).get("common", "Unknown")
        region = entry.get("region") or "Unknown"
        subregion = entry.get("subregion") or "Unknown"
        area = entry.get("area")

        population = population_lookup.get(name, 0)

        lang_dict = entry.get("languages") or {}

        if lang_dict:
            languages = ", ".join(lang_dict.values())
        else:
            languages = "None"

        countries.append({
            "cca3": cca3,
            "name": name,
            "region": region,
            "subregion": subregion,
            "population": population,
            "area": area,
            "languages": languages,
        })

    print(f"Fetched {len(countries)} countries from the data sources.")
    return countries


# -------------------- DATABASE STORAGE --------------------

def store_countries(country_list):
    """
    Store countries in the database.
    Duplicate countries are skipped because cca3 is unique.
    """
    stored = 0
    skipped = 0

    for country in country_list:
        try:
            Country.create(**country)
            stored += 1
        except IntegrityError:
            skipped += 1

    print(f"Stored {stored} new countries. Skipped {skipped} duplicates.")


# -------------------- DATAFRAME CREATION --------------------

def make_dataframe():
    """
    Query countries from the database and put them into a Pandas DataFrame.
    """
    rows = []

    for country in Country.select():
        rows.append({
            "name": country.name,
            "region": country.region,
            "subregion": country.subregion,
            "population": country.population,
            "area": country.area,
            "languages": country.languages,
        })

    df = pd.DataFrame(rows)
    return df


# -------------------- ANALYSIS --------------------

def analyze_countries():
    """
    Analyze the country data and print meaningful findings.
    Return the DataFrame so the chart functions can use it.
    """
    df = make_dataframe()

    if df.empty:
        print("No data in the database. The data may not have loaded correctly.")
        return df

    print("\n----- Country Demographics Analysis -----")

    print(f"Total countries and territories in database: {len(df)}")
    print(f"Combined population in the dataset: {df['population'].sum():,}")
    print(f"Average population per country/territory: {df['population'].mean():,.0f}")

    most_pop_idx = df["population"].idxmax()

    print(
        f"Most populous country: {df.loc[most_pop_idx, 'name']} "
        f"({df.loc[most_pop_idx, 'population']:,} people)"
    )

    area_df = df.dropna(subset=["area"]).copy()

    if not area_df.empty:
        largest_idx = area_df["area"].idxmax()

        print(
            f"Largest country by area: {area_df.loc[largest_idx, 'name']} "
            f"({area_df.loc[largest_idx, 'area']:,.0f} km2)"
        )

        density_df = area_df[area_df["area"] > 0].copy()
        density_df["population_density"] = density_df["population"] / density_df["area"]

        densest_idx = density_df["population_density"].idxmax()

        print(
            f"Highest population density: {density_df.loc[densest_idx, 'name']} "
            f"({density_df.loc[densest_idx, 'population_density']:,.0f} people per km2)"
        )

    print("\n----- Population by Region -----")

    region_stats = df.groupby("region")["population"].agg(["sum", "count"])
    region_stats.columns = ["total_population", "num_countries"]
    region_stats = region_stats.sort_values("total_population", ascending=False)

    for region, row in region_stats.iterrows():
        print(
            f"{region}: {int(row['total_population']):,} people "
            f"across {int(row['num_countries'])} countries/territories"
        )

    print("\n----- Top 10 Languages by Number of Countries -----")

    all_languages = []

    for language_string in df["languages"]:
        if language_string != "None":
            language_list = language_string.split(", ")

            for language in language_list:
                clean_language = language.strip()

                if clean_language:
                    all_languages.append(clean_language)

    language_counts = Counter(all_languages)

    for language, count in language_counts.most_common(10):
        print(f"{language}: {count} countries/territories")

    return df


# -------------------- VISUALIZATION --------------------

def visualize_regions(df):
    """
    Create a chart with:
    1. Total population by region
    2. Number of countries/territories by region
    """
    if df.empty:
        print("No data to visualize.")
        return

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    region_pop = df.groupby("region")["population"].sum().sort_values()

    axes[0].barh(region_pop.index, region_pop.values / 1_000_000_000)
    axes[0].set_title("Total Population by Region")
    axes[0].set_xlabel("Population in Billions")
    axes[0].set_ylabel("Region")

    region_count = df.groupby("region")["name"].count().sort_values()

    axes[1].barh(region_count.index, region_count.values)
    axes[1].set_title("Number of Countries by Region")
    axes[1].set_xlabel("Number of Countries/Territories")
    axes[1].set_ylabel("Region")

    plt.tight_layout()
    plt.savefig("population_chart.png", dpi=150)
    plt.close()

    print("\nChart saved as population_chart.png")


def visualize_area_population(df):
    """
    Create a scatter chart comparing country area and population.
    """
    if df.empty:
        return

    plot_df = df.dropna(subset=["area"]).copy()
    plot_df = plot_df[(plot_df["area"] > 0) & (plot_df["population"] > 0)]

    if plot_df.empty:
        print("No area/population data to visualize.")
        return

    plt.figure(figsize=(9, 6))

    plt.scatter(plot_df["area"], plot_df["population"])

    plt.title("Area vs Population by Country")
    plt.xlabel("Area in km2")
    plt.ylabel("Population")

    # Log scale makes the chart easier to read because countries vary a lot.
    plt.xscale("log")
    plt.yscale("log")

    plt.tight_layout()
    plt.savefig("area_population_chart.png", dpi=150)
    plt.close()

    print("Chart saved as area_population_chart.png")


# -------------------- MAIN PIPELINE --------------------

def main():
    """
    Run the full pipeline:
    fetch data, store it, analyze it, and make charts.
    """
    db.connect()
    db.create_tables([Country])

    country_list = fetch_countries()

    if country_list:
        store_countries(country_list)

    df = analyze_countries()

    visualize_regions(df)
    visualize_area_population(df)

    db.close()

    print("\nPipeline complete.")


if __name__ == "__main__":
    main()