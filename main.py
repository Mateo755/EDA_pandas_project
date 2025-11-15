# IMPORTS
import duckdb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

PATH_PATTERN_USA_NAMES_FILES= "data/names/*.txt"

# ZADANIE 1
def data_import(path_pattern=PATH_PATTERN_USA_NAMES_FILES):
    with duckdb.connect(database=":memory:") as con:
        return con.execute(
                """
                SELECT
                *,
                CAST(regexp_extract(filename, '(18|19|20)\\d{2}', 0) AS INT) 
                FROM read_csv_auto(?)
                """,
                [path_pattern]
            ).fetchdf()


# ZADANIE 1
df = data_import()

df = df.set_axis(['Name', 'Sex', 'Number', 'Year'], axis='columns')

# ZADANIE 2
num_unique_names = df['Name'].nunique()
print(f"ZADANIE_2 - Liczba unikalnych imion: {num_unique_names}")

# ZADANIE 3
num_unique_male_names = df.loc[df['Sex'] == 'M', 'Name'].nunique()
num_unique_female_names = df.loc[df['Sex'] == 'F', 'Name'].nunique()

print(f"ZADANIE_3 - Liczba unikalnych imion męskich: {num_unique_male_names}")
print(f"ZADANIE_3 - Liczba unikalnych imion żenskich: {num_unique_female_names}")

# ZADANIE 4
def names_popularity(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Suma urodzeń w poszczególnych latach z podziałem na płeć
    births_per_year_by_sex = df.groupby(['Year','Sex'])['Number'].transform('sum')

    df['Male_frequency'] = (df['Number'] / births_per_year_by_sex).where(df['Sex'].eq('M'), 0.0)

    df['Female_frequency'] = (df['Number'] / births_per_year_by_sex).where(df['Sex'].eq('F'), 0.0)
    
    return df


df = names_popularity(df)
print(df)


def births_stats(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Suma urodzeń w poszczególnych latach
    births_per_year = df.groupby('Year')['Number'].sum().sort_index()
    # Suma urodzeń w poszczególnych latach z podziałem na płeć
    births_per_year_by_sex = df.groupby(['Year','Sex'])['Number'].sum().unstack('Sex').sort_index()

    # Zabezpieczenie przed dzieleniem przez zero, odfiltrowanie lat bez którejś płci
    births_per_year_by_sex = births_per_year_by_sex[(births_per_year_by_sex['F'] > 0) & (births_per_year_by_sex['M'] > 0)]

    ratio = births_per_year_by_sex ['F'] / births_per_year_by_sex ['M']
    delta = (births_per_year_by_sex['F'] - births_per_year_by_sex['M']).abs() / (births_per_year_by_sex['F'] + births_per_year_by_sex['M'])

    year_min = delta.idxmin()
    year_max = delta.idxmax()
    ratio_min = ratio.loc[year_min]
    ratio_max = ratio.loc[year_max]

    # --- Wykres ---
    fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    # Liczba urodzeń w danym roku (wykres na górze)
    ax[0].plot(births_per_year.index, births_per_year.values, label='total_births', color='blue')
    ax[0].set_title('Liczba urodzeń w USA (1880-2020)')
    ax[0].set_ylabel('Liczba urodzeń')
    ax[0].grid()


    # Stosunek liczby narodzin dziewczynek do liczby narodzin chłopców w każdym roku (wykres na dole)   
    ax[1].plot(ratio.index, ratio.values, label='births_ratio_girls/boys', color='orange')
    ax[1].set_title('Stosunek liczby narodzin dziewczynek do liczby narodzin chłopców (1880-2020)')
    ax[1].set_xlabel('Rok')
    ax[1].set_ylabel('F/M Ratio')
    ax[1].grid()

    ax[1].axhline(y=1.0, color='green', linestyle='--', label=f'F/M = 1.0')

    plt.scatter([year_min, year_max], [ratio_min, ratio_max])
    plt.annotate(
        f"MIN RATIO {ratio_min:.2f}\nROK: {year_min}",
        xy=(year_min, ratio_min), xytext=(10, 15), textcoords='offset points',
        arrowprops=dict(arrowstyle='->', lw=1)
    )

    plt.annotate(
    f"MAX RATIO {ratio_max:.2f}\nROK: {year_max}",
    xy=(year_max, ratio_max), xytext=(40, -17), textcoords='offset points',
    arrowprops=dict(arrowstyle='->', lw=1)
    )

    plt.tight_layout()
    plt.show()

births_stats(df)