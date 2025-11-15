# IMPORTS
import duckdb
import pandas as pd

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
    df['Sex-total_births'] = df.groupby(['Year','Sex'])['Number'].transform('sum')
    df['Frequency'] = df['Number'] / df['Sex-total_births']

    df['Male_frequency'] = (df['Number'] / df['Sex-total_births']) \
    .where(df['Sex'].eq('M'), 0.0)

    df['Female_frequency'] = (df['Number'] / df['Sex-total_births']) \
    .where(df['Sex'].eq('F'), 0.0)
    
    df.drop(columns=['Sex-total_births', 'Frequency'], inplace=True)

    return df


df = names_popularity(df)
print(df)

