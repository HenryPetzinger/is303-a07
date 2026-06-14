# Country Demographics Analysis

## 1. Dataset Description

I used two public JSON data sources combined into one country demographics dataset. Country metadata came from the mledoze/countries GitHub dataset, which includes records for 250 countries and territories. This source provided country names, regions, subregions, area, ISO3 country codes, and official languages. Population figures came from the samayo/country-json population dataset, which lists countries and their population totals. Both sources are public, free to access, and do not require an API key. The final database fields are: cca3, name, region, subregion, population, area, and languages.

## 2. Pipeline Description

The pipeline is organized into several functions. `fetch_json()` handles the request and JSON conversion for any URL. `fetch_population_lookup()` gets the population data and builds a dictionary that maps country names to population values. `fetch_countries()` gets the main country metadata, looks up each country’s population, and builds a list of dictionaries. `store_countries()` stores each record in SQLite using Peewee and skips duplicates using the unique `cca3` field. `make_dataframe()` queries all database rows and turns them into a Pandas DataFrame. `analyze_countries()` prints summary statistics, groupby results, and language counts. `visualize_regions()` creates regional bar charts, and `visualize_area_population()` creates a scatter plot comparing area and population.

## 3. Findings

The dataset had 250 countries and territories. The combined population in the database was 7,390,981,711, with an average of about 29.6 million people per country or territory. China was the most populous country in the dataset, and Russia was the largest country by area. Asia had the highest total population by a large margin, even though Africa had more countries and territories. The language analysis showed that English appeared as an official language in 91 countries and territories, far more than any other language. The area versus population chart showed that larger countries are not always more populated, so area alone is not a strong predictor of population.

## 4. Ethical Considerations

Both data sources are public JSON datasets that do not require login credentials, payment, or an API key. The program only makes a small number of requests, so it does not place a heavy load on either source. The data is country-level demographic data, not personal data, so there are no privacy concerns involving individual people. Since the project uses public country and population information for an educational assignment, the data collection is low-risk and appropriate for this class project.

## 5. Limitations

One limitation is that the two sources are matched by country name, which may not be perfect for every territory or alternate country name. Some population values may also be older than others, depending on when the source data was last updated. The dataset includes territories and regions like Antarctica, which can slightly affect regional counts. With more time, I would improve the merge by matching with ISO3 country codes instead of names and add more variables, such as GDP or population density by region, to make the analysis deeper.
