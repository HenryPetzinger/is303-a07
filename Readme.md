# Country Demographics Pipeline

This project is an end-to-end data pipeline built for IS 303. It fetches public country data from online JSON sources, stores the cleaned records in a SQLite database using Peewee ORM, analyzes the stored data with Pandas, and creates charts with matplotlib.

## How to Run

Install the required libraries:

```bash
pip install requests peewee pandas matplotlib
```

Run the program:

```bash
python country_pipeline.py
```

If you are using the same Python path I used while testing, you can also run:

```bash
/usr/local/bin/python3 country_pipeline.py
```

The program will create a database file, print analysis results to the terminal, and save chart images. If you run it again, it will skip duplicate countries automatically because the `cca3` field is unique.

## Files in This Repo

| File                        | Description                                                                  |
| --------------------------- | ---------------------------------------------------------------------------- |
| `country_pipeline.py`       | Main Python pipeline script                                                  |
| `countries.db`              | SQLite database created by the program                                       |
| `population_chart.png`      | Bar charts showing population and country count by region                    |
| `area_population_chart.png` | Scatter plot comparing country area and population                           |
| `analysis.md`               | Written analysis of the dataset, pipeline, findings, ethics, and limitations |

## What the Program Does

The program performs these steps:

1. Fetches country metadata from a public GitHub JSON dataset.
2. Fetches population data from a second public JSON dataset.
3. Combines the data into country records.
4. Stores the records in SQLite using Peewee ORM.
5. Skips duplicate records if the program is run more than once.
6. Loads the stored data into a Pandas DataFrame.
7. Prints summary statistics and groupby results.
8. Saves matplotlib charts to the project folder.

## Analysis Included

The project analyzes:

* Total number of countries and territories
* Combined population
* Average population
* Most populous country
* Largest country by area
* Highest population density
* Population by world region
* Number of countries by region
* Most common official languages
* Relationship between area and population

## Data Sources

* Country metadata: `https://raw.githubusercontent.com/mledoze/countries/master/countries.json`
* Population data: `https://raw.githubusercontent.com/samayo/country-json/master/src/country-by-population.json`
