# IMPORTS
import duckdb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from typing import Optional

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

# ZADANIE 4 - Wywołanie funkcji
df = names_popularity(df)
print(df)


# ZADANIE 5
def births_stats(df: pd.DataFrame) -> None:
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

# ZADANIE 5 - Wywołanie funkcji
#births_stats(df)

# ZADANIE 6
def popular_names(df: pd.DataFrame, num_names: int = 5) -> pd.Index:
    df = df.copy()
    #  Wybieranie top N imion (najpopularniejszych) dla każdej płci na podstawie średniej częstotliwości występowania
    top_male_names = df.query("Sex == 'M' ").groupby(['Name'])['Male_frequency'].mean().nlargest(num_names)
    top_female_names = df.query("Sex == 'F' ").groupby(['Name'])['Female_frequency'].mean().nlargest(num_names)
    top_names = top_female_names.add(top_male_names, fill_value=0).nlargest(num_names)
    
    return top_male_names.index, top_female_names.index, top_names.index

# ZADANIE 6 - Wywołanie funkcji
top_m, top_f, _ = popular_names(df, num_names=1000)
print(f"ZADANIE_6 - Top 1000 imion męskich:\n{top_m}\n")
print(f"ZADANIE_6 - Top 1000 imion żeńskich:\n{top_f}\n")
#print(f"ZADANIE_6 - Top 1000 imion łącznie:\n{top}\n") 

# ZADANIE 7
def specific_top_name_stats_over_time(df: pd.DataFrame, male_name: str, female_name: str, start_year: int, years_to_mark: Optional[list] = None) -> None:
    df = df.copy()
    years = df.loc[df['Year'] >= start_year, 'Year'].unique()
    
    female_name_occur_over_time = df.query(
                            "Name == @female_name and Sex == 'F' and Year >= @start_year"
                            )['Number'].to_list()
    
    male_name_occur_over_time = df.query(
                            "Name == @male_name and Sex == 'M' and Year >= @start_year"
                            )['Number'].to_list()

    male_name_popularity_over_time = df[(df['Sex']=='M') & (df['Name']== male_name) & (df['Year'] >= start_year)]['Male_frequency'].tolist()
    female_name_popularity_over_time = df[(df['Sex']=='F') & (df['Name']== female_name) & (df['Year'] >= start_year)]['Female_frequency'].tolist()

    fig, axL = plt.subplots(figsize=(12, 6))
    axR = axL.twinx()

    # plots: liczby (lewa Y)
    l1, = axL.plot(years, female_name_occur_over_time, label=f"Liczba: {female_name}")
    l2, = axL.plot(years, male_name_occur_over_time,  label=f"Liczba: {male_name}")

    # plots: popularność (prawa Y)
    l3, = axR.plot(years, female_name_popularity_over_time, label=f"Popularność: {female_name}", linestyle='--')
    l4, = axR.plot(years, male_name_popularity_over_time,   label=f"Popularność: {male_name}", linestyle='--')

    axL.set_title("Liczba nadań (lewa oś) i popularność (prawa oś)")
    axL.set_xlabel("Rok")
    axL.set_ylabel("Liczba nadań")
    axL.xaxis.set_minor_locator(mticker.MultipleLocator(1))
    axL.grid(which='minor', axis='x', linestyle=':', alpha=0.3)
    
    axR.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))  
    axR.set_ylabel('Udział w urodzeniach danej płci (%)')

    # legenda łączona z obu osi
    lines = [l1, l2, l3, l4]
    labels = [ln.get_label() for ln in lines]
    axL.legend(lines, labels, loc='center left')

    if years_to_mark is not None:

        occ_f = df.query(
                        "Name == @female_name and Sex == 'F' and Year in @years_to_mark "
                        ).groupby('Year')['Number'].sum()
        occ_m = df.query(
                        "Name == @male_name and Sex == 'M' and Year in @years_to_mark "
                        ).groupby('Year')['Number'].sum()
        lines = []
        for yr in years_to_mark:
            parts = []
            vf = occ_f.get(yr)
            vm = occ_m.get(yr)
            if vf is not None and not np.isnan(vf):
                parts.append(f"{female_name}: {int(round(vf)):,}".replace(",", " "))
            else:
                parts.append(f"{female_name}: —")
            if vm is not None and not np.isnan(vm):
                parts.append(f"{male_name}: {int(round(vm)):,}".replace(",", " "))
            else:
                parts.append(f"{male_name}: —")
            lines.append(f"{yr}: " + "      ".join(parts))


        plt.tight_layout()                     # najpierw upakuj
        fig.subplots_adjust(bottom=0.2)       # następnie powiększ dół
        #fig.text(0.5, 0.02,"Ilość nadań w innych latach", ha='center', va='top', fontsize=10)
        fig.text(0.5, 0.02, "\n".join(lines), ha='center', va='bottom', fontsize=10)
    
    plt.grid()
    plt.show()

# ZADANIE 7 - Wywołanie funkcji
years_to_highlight = [1934, 1980, 2024]
#specific_top_name_stats_over_time(df, top_m[1], top_f[0], start_year=2000, years_to_mark=years_to_highlight)

# ZADANIE 8
def top_names_over_time(df: pd.DataFrame, top_m_name: pd.Index, top_f_name: pd.Index) -> None:
    df = df.copy()
    
    births_per_year_by_sex = df.groupby(['Year', 'Sex'])['Number'].sum()

    top_male_names_over_time = df.loc[(df['Sex']=='M') & (df['Name'].isin(top_m_name))]\
                                .groupby(['Year'])['Number'].sum()
    
    top_female_names_over_time = df.loc[(df['Sex']=='F') & (df['Name'].isin(top_f_name))]\
                                .groupby(['Year'])['Number'].sum()
    

    top_male_names_ratio = top_male_names_over_time / births_per_year_by_sex.loc[pd.IndexSlice[:, 'M']]
    top_female_names_ratio = top_female_names_over_time / births_per_year_by_sex.loc[pd.IndexSlice[:, 'F']]

    #print(top_male_names_ratio)
    # print(top_female_names_ratio)

    years = np.sort(df['Year'].unique())

    # Rok największek różnicy w liczbie urodzeń między płciami
    gap = (top_female_names_over_time - top_male_names_over_time).abs()
    year_gap_max = gap.idxmax()
    gap_val = gap.loc[year_gap_max]

    print(f'Zaobserwowany rok z największą różnicą w różnorodności między imionami męskimi a żeńskimi to {year_gap_max} (różnica: {gap_val:,})'.replace(",", " "))

    # --- Wykres ---
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(years, top_male_names_ratio.values, label='Mężczyźni: udział imion z Top-1000', color='blue')
    ax.plot(years, top_female_names_ratio.values, label='Kobiety: udział imion z Top-1000', color='orange')

    ax.set_title('Różnorodność imion w czasie')
    ax.set_xlabel('Rok') 
    ax.xaxis.set_minor_locator(mticker.MultipleLocator(1))           
    ax.set_ylabel('Udział w urodzeniach (%)')
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))

    # Zaznaczenie roku z największą różnicą
    ax.axvline(x=year_gap_max, color='green', linestyle='--', label=f'Rok największej różnicy: {year_gap_max} (różnica: {gap_val:,})'.replace(",", " "))
    ym, yf = top_male_names_ratio.loc[year_gap_max], top_female_names_ratio.loc[year_gap_max]
    ax.scatter(year_gap_max, ym, color='green')
    ax.scatter(year_gap_max, yf, color='green')
    ax.annotate(f"Rok: {year_gap_max}",
            xy=(year_gap_max, max(yf, ym)),
            xytext=(10, 15), textcoords='offset points',
            arrowprops=dict(arrowstyle='->', lw=1), fontsize=9)

    ax.legend(loc='best')
    ax.margins(x=0)
    ax.grid()
    plt.tight_layout()
    plt.show()



# ZADANIE 8 - Wywołanie funkcji
print(f'\nZADANIE_8: Na przestrzeni ostatnich 144 lat zaobserwowano że różnorodność imion wyraźnie wzrosła, udział nadawanych imion z rankingu Top-1000 systematycznie maleje wraz z upływem czasu.')
print(f'\nZADANIE_8: Można również zauważyć, że imiona żeńskie zróżnicowały się szybciej niż męskie, więc różnorodność zależy również od płci.\n')
#top_names_over_time(df, top_m, top_f)


# ZADANIE 9
def last_name_letter_distribution(df: pd.DataFrame, gender: str, years_for_analysis: list) -> None:
    df = df.copy()

    # Wyodrębnienie ostatniej litery imienia
    df['Last_letter'] = df['Name'].str[-1]

    # Grupowanie według ostatniej litery i płci, sumowanie liczby urodzeń
    df_letter_distribution = df.groupby(['Year','Sex','Last_letter'], as_index=False)['Number'].sum().rename(columns={'Number': 'Letter_count'})
    total_births_per_year = df.groupby(['Year'])['Number'].transform('sum')
    df_letter_distribution['total_births'] = df_letter_distribution['Year'].map(total_births_per_year)
    # Znormalizowanie danych względem całkowitej liczby urodzin w danym roku
    df_letter_distribution['Norm_letter_count'] = df_letter_distribution['Letter_count'] / df_letter_distribution['total_births']

    df_some_spec_yr = df_letter_distribution.query(" Year in @years_for_analysis and Sex == @gender ")
    pivot = df_some_spec_yr.pivot_table(index='Last_letter', columns='Year', values='Norm_letter_count') \
                                        .reindex(columns=years_for_analysis) \
                                        .fillna(0)          
    
    
    diff = pivot[years_for_analysis[-1]] - pivot[years_for_analysis[0]]
    letter_inc = diff.idxmax(); inc_val = diff.max()
    letter_dec = diff.idxmin(); dec_val = diff.min()
    top3_letters = diff.abs().nlargest(3).index.tolist()

    time_period = f"{years_for_analysis[0]}-{years_for_analysis[-1]}"

    print(f"Największy wzrost udziału ({gender}, {time_period}): litera '{letter_inc}' o {inc_val:.2%}")
    print(f"Największy spadek udziału ({gender}, {time_period}): litera '{letter_dec}' o {dec_val:.2%}")

    letters = pivot.index.tolist()
    x = np.arange(len(letters))
    width = 0.27

    fig, ax = plt.subplots(2, 1, figsize=(16, 8))

    bars = []
    for i, y in enumerate(years_for_analysis):
        bars.append(ax[0].bar(x + (i - (len(years_for_analysis)-1)/2)*width, pivot[y].values, width, label=str(y)))

    ax[0].set_xticks(x)
    ax[0].set_xticklabels(letters)
    ax[0].set_ylabel('Udział litery w urodzeniach ')
    ax[0].set_xlabel('Ostatnia litera imienia')
    if gender == 'M':
        ax[0].set_title('Udział ostatnich liter imion męskich w latach 1900, 1975, 2024')
    else:
        ax[0].set_title('Udział ostatnich liter imion żeńskich w latach 1900, 1975, 2024')
    ax[0].yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax[0].legend(title='Rok', ncols=3)
    ax[0].margins(x=0.01)
    ax[0].grid()
    
    for letter in top3_letters:
        ax[1].plot(pivot.T.index, pivot.T[letter].values, label=f"Litera '{letter}'")

    ax[1].yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax[1].set_xlabel('Rok')
    ax[1].set_ylabel('Udział w urodzeniach (%)')
    ax[1].set_title(f"Przebieg trendu popularności w całym okresie czasu dla 3 liter z największą zmianą")

    ax[1].legend()
    ax[1].margins(x=0)
    ax[1].grid()
    
    
    plt.tight_layout()

    # # adnotacje dla największego wzrostu/spadku
    # try:
    #     xi = letters.index(letter_inc)
    #     yi = pivot.loc[letter_inc, 2024]
    #     ax.annotate(f"↑ {letter_inc}: +{inc_val:.1%}", xy=(x[xi], yi),
    #                 xytext=(0, 12), textcoords='offset points', ha='center',
    #                 arrowprops=dict(arrowstyle='->', lw=1))
    # except ValueError:
    #     pass

    # try:
    #     xd = letters.index(letter_dec)
    #     yd = pivot.loc[letter_dec, 2024]
    #     ax.annotate(f"↓ {letter_dec}: {dec_val:.1%}", xy=(x[xd], yd),
    #                 xytext=(0, -20), textcoords='offset points', ha='center',
    #                 arrowprops=dict(arrowstyle='->', lw=1))
    # except ValueError:
    #     pass

    plt.show()

# ZADANIE 9 - Wywołanie funkcji
print("\nZADANIE_9 - Analiza liter końcowych imion męskich:")
#last_name_letter_distribution(df, gender='M', years_for_analysis=[1900, 1975, 2024]) 

def male_female_names_analysis(df: pd.DataFrame, top_m_names: pd.Index, top_f_names: pd.Index) -> None:
    df = df.copy()

