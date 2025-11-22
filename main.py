# IMPORTS
import duckdb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from typing import Optional

PATH_PATTERN_USA_NAMES_FILES= "data/names/*.txt"
PATH_PL_NAMES_DB = "data/names_pl_2000-24.sqlite"

# ZADANIE 1
def usa_names_import(path_pattern=PATH_PATTERN_USA_NAMES_FILES):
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
    
#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 4
def names_popularity(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Suma urodzeń w poszczególnych latach z podziałem na płeć
    births_per_year_by_sex = df.groupby(['Year','Sex'])['Number'].transform('sum')

    df['Male_frequency'] = (df['Number'] / births_per_year_by_sex).where(df['Sex'].eq('M'), 0.0)

    df['Female_frequency'] = (df['Number'] / births_per_year_by_sex).where(df['Sex'].eq('F'), 0.0)
    
    return df

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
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

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 6
def popular_names(df: pd.DataFrame, num_names: int = 5, year_start: int = None) -> pd.Index:
    df = df.copy()

    if year_start is None:
        years = np.sort(df['Year'].unique())
        year_start = years[0]

    # Wybieranie top N imion (najpopularniejszych) dla każdej płci na podstawie średniej częstotliwości występowania
    # groupby bez Sex bierze 0 frequency dla płci do średniej  
    top_male_names = df.query("Sex == 'M' and Year >= @year_start").groupby(['Name'])['Male_frequency'].mean().nlargest(num_names)
    top_female_names = df.query("Sex == 'F' and Year >= @year_start").groupby(['Name'])['Female_frequency'].mean().nlargest(num_names)
    top_names = top_female_names.add(top_male_names, fill_value=0).nlargest(num_names)
    
    return top_male_names.index, top_female_names.index, top_names.index

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 7
def specific_top_name_stats_over_time(df: pd.DataFrame, male_name: str, female_name: str, start_year: int = None, years_to_mark: Optional[list] = None) -> None:
    df = df.copy()

    if start_year is None:
        years = np.sort(df['Year'].unique())
        start_year = years[0]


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
    l3, = axR.plot(
        years,
        female_name_popularity_over_time,
        label=f"Popularność: {female_name}",
        linestyle='--'
    )
    l4, = axR.plot(
        years,
        male_name_popularity_over_time,
        label=f"Popularność: {male_name}",
        linestyle='--'
    )

    axL.set_title("Liczba nadań (lewa oś) i popularność (prawa oś)")
    axL.set_xlabel("Rok")
    axL.set_ylabel("Liczba nadań")
    axL.xaxis.set_minor_locator(mticker.MultipleLocator(1))
    axL.grid(which='minor', axis='x', linestyle=':', alpha=0.3)
    
    axR.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))  
    axR.set_ylabel('Udział w urodzeniach danej płci (%)')

    # legenda łączona z obu osi
    lines_for_legend = [l1, l2, l3, l4]
    labels_for_legend = [ln.get_label() for ln in lines_for_legend]
    axL.legend(lines_for_legend, labels_for_legend, loc='center left')

    if years_to_mark is not None:

        occ_f = df.query(
            "Name == @female_name and Sex == 'F' and Year in @years_to_mark"
        ).groupby('Year')['Number'].sum()

        occ_m = df.query(
            "Name == @male_name and Sex == 'M' and Year in @years_to_mark"
        ).groupby('Year')['Number'].sum()

        lines = []

        for yr in years_to_mark:
            parts = []

            vf = occ_f.get(yr)
            vm = occ_m.get(yr)

            # pionowa linia w tle
            axL.axvline(x=yr, linestyle=":", alpha=0.5, linewidth=1, zorder=0)

            # punkty scatter (trochę wyżej w z-order niż linie)
            if vf is not None and not np.isnan(vf):
                axL.scatter(yr, vf, color='green', zorder=3)
                vf_str = f"{int(round(vf)):,}".replace(",", " ")
                parts.append(f"{female_name}: {vf_str}")
            else:
                vf_str = "—"
                parts.append(f"{female_name}: —")

            if vm is not None and not np.isnan(vm):
                axL.scatter(yr, vm, color='green', marker='s', zorder=3)
                vm_str = f"{int(round(vm)):,}".replace(",", " ")
                parts.append(f"{male_name}: {vm_str}")
            else:
                vm_str = "—"
                parts.append(f"{male_name}: —")

            numeric_values = [
                v for v in (vf, vm)
                if v is not None and not np.isnan(v)
            ]
            if numeric_values:
                y_anchor = max(numeric_values)
            else:
                y_anchor = 0

            annotation_text = (
                f"{yr}\n"
                f"{female_name}: {vf_str}\n"
                f"{male_name}: {vm_str}"
            )

            axL.annotate(
                annotation_text,
                xy=(yr, y_anchor),
                xytext=(0, 45),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
                bbox=dict(boxstyle="round,pad=0.2",
                          facecolor="white",
                          alpha=0.6),
                arrowprops=dict(
                    arrowstyle="-|>",
                    lw=0.5,
                    alpha=0.6
                ),
                zorder=4
            )

            # linia tekstowa na dół wykresu
            lines.append(f"{yr}: " + "      ".join(parts))

        plt.tight_layout()
        fig.subplots_adjust(bottom=0.25)
        fig.text(
            0.5,
            0.02,
            "\n".join(lines),
            ha='center',
            va='bottom',
            fontsize=10
        )
    
    plt.grid()
    plt.show()

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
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

    #years = np.sort(df['Year'].unique())

    # różnorodność = udział imion z Top w ogólnej liczbie urodzeń
    gap = (top_female_names_ratio - top_male_names_ratio).abs()
    year_gap_max = gap.idxmax()
    gap_val = gap.loc[year_gap_max]

    print(f'Zaobserwowany rok z największą różnicą w różnorodności między imionami męskimi a żeńskimi to {year_gap_max}r. (różnica: {gap_val*100:.2f} p.p)'.replace(",", " "))

    # --- Wykres ---
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(top_male_names_ratio.index, top_male_names_ratio.values, label=f'Mężczyźni: udział imion z Top-{top_m_name.shape[0]}', color='blue')
    ax.plot(top_female_names_ratio.index, top_female_names_ratio.values, label=f'Kobiety: udział imion z Top-{top_m_name.shape[0]}', color='orange')

    ax.set_title('Różnorodność imion w czasie')
    ax.set_xlabel('Rok') 
    ax.xaxis.set_minor_locator(mticker.MultipleLocator(1))           
    ax.set_ylabel('Udział w urodzeniach (%)')
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))

    # Zaznaczenie roku z największą różnicą
    ax.axvline(x=year_gap_max, color='green', linestyle='--', label=f'Rok największej różnicy: {year_gap_max} (różnica: {gap_val*100:.2f} p.p.)'.replace(",", " "))
    ym, yf = top_male_names_ratio.loc[year_gap_max], top_female_names_ratio.loc[year_gap_max]
    ax.scatter(year_gap_max, ym, color='green')
    ax.scatter(year_gap_max, yf, color='green')
    ax.annotate(f"Rok: {year_gap_max}",
            xy=(year_gap_max, max(yf, ym)),
            xytext=(20, 5), textcoords='offset points',
            arrowprops=dict(arrowstyle='->', lw=1), fontsize=9)

    ax.legend(loc='best')
    ax.margins(x=0)
    ax.grid()
    plt.tight_layout()
    plt.show()

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 9
def last_name_letter_distribution(df: pd.DataFrame, gender: str, years_for_analysis: list) -> None:
    df = df.copy()

    # Wyodrębnienie ostatniej litery imienia
    df['Last_letter'] = df['Name'].str[-1]
    ##################
    # Grupowanie według ostatniej litery i płci, sumowanie liczby urodzeń
    letter_counts = df.groupby(['Year', 'Sex', 'Last_letter'])['Number'].sum()

    total_births = df.groupby(['Year', 'Sex'])['Number'].sum()

    normalized = letter_counts / total_births
    df_letter_distribution = normalized.rename('Norm_letter_count').reset_index()
    ########################
    df_whole_period = df_letter_distribution.query(" Sex == @gender ")
    pivot = df_whole_period.pivot_table(index='Last_letter', columns='Year', values='Norm_letter_count') \
                                        .fillna(0)
    #print(pivot)    
    #print(years_for_analysis)
    pivot_spec_yrs = pivot.loc[:,years_for_analysis]
    
    diff = pivot_spec_yrs[years_for_analysis[-1]] - pivot_spec_yrs[years_for_analysis[0]]
    letter_inc = diff.idxmax(); inc_val = diff.max()
    letter_dec = diff.idxmin(); dec_val = diff.min()
    top3_letters = diff.abs().nlargest(3).index.tolist()

    time_period = f"{years_for_analysis[0]}-{years_for_analysis[-1]}"

    print(f"Największy wzrost udziału ({gender}, {time_period}): litera '{letter_inc}' o {inc_val:.2} p.p.")
    print(f"Największy spadek udziału ({gender}, {time_period}): litera '{letter_dec}' o {dec_val:.2} p.p.")

    letters = pivot_spec_yrs.index.tolist()
    x = np.arange(len(letters))
    width = 0.27

    fig, ax = plt.subplots(2, 1, figsize=(16, 8))

    bars = []
    for i, y in enumerate(years_for_analysis):
        bars.append(ax[0].bar(x + (i - (len(years_for_analysis)-1)/2)*width, pivot_spec_yrs[y].values, width, label=str(y)))

    ax[0].set_xticks(x)
    ax[0].set_xticklabels(letters)
    ax[0].set_ylabel('Udział litery w urodzeniach ')
    ax[0].set_xlabel('Ostatnia litera imienia')
    if gender == 'M':
        ax[0].set_title(f'Udział ostatnich liter imion męskich w latach {" ".join(str(x) for x in years_for_analysis)}')
    else:
        ax[0].set_title(f'Udział ostatnich liter imion żeńskich w latach {" ".join(str(x) for x in years_for_analysis)}')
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

    # adnotacje dla największego wzrostu/spadku
    try:
        xi = letters.index(letter_inc)
        yi = pivot_spec_yrs.loc[letter_inc, 2024]
        ax[0].annotate(f"Most inc {letter_inc}: +{inc_val:.1} p.p.", xy=(x[xi], yi),
                    xytext=(70, -20), textcoords='offset points', ha='center',
                    arrowprops=dict(arrowstyle='->', lw=1))
    except ValueError:
        pass

    try:
        xd = letters.index(letter_dec)
        yd = pivot_spec_yrs.loc[letter_dec, 2024]
        ax[0].annotate(f"Most dec {letter_dec}: {dec_val:.1} p.p.", xy=(x[xd], yd),
                    xytext=(50, 20), textcoords='offset points', ha='center',
                    arrowprops=dict(arrowstyle='->', lw=1))
    except ValueError:
        pass

    plt.show()

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 10
def male_female_names_analysis(df: pd.DataFrame, top_m_names: pd.Index, top_f_names: pd.Index, yr_compartment: list) -> None:
    df = df.copy()
    
    common_names = sorted(top_m_names.intersection(top_f_names))
    df_filtered = df[df['Name'].isin(common_names)]

    pivot = df_filtered.pivot_table(index=['Year', 'Name'], 
                                 columns='Sex', 
                                 values='Number', aggfunc='sum', 
                                 fill_value=0).rename(columns={'F': 'F_num', 'M': 'M_num'})  
    #pivot.columns = pivot.columns.droplevel(0)  # Usunięcie poziomu 'sum'
    per_year = pivot.reset_index().rename_axis(columns=None)  # Reset indeksu kolumn

    # Statystyki na przestrzeni lat
    per_year['Total'] = per_year['F_num'] + per_year['M_num']
    per_year['w_m'] = per_year['M_num'] / per_year['Total']
    per_year['w_f'] = per_year['F_num'] / per_year['Total']

    # Statystyki w zależności od podanych przedziałów czasowych
    early = (per_year[per_year['Year'] <= yr_compartment[0]]
             .groupby('Name')[['M_num','F_num']].sum())
    
    late  = (per_year[per_year['Year'] >= yr_compartment[1]]
            .groupby('Name')[['M_num','F_num']].sum())
    
    early['Total'] = early.sum(axis=1)
    late['Total']  = late.sum(axis=1)

    valid = early.index.intersection(late.index)

    scores = pd.DataFrame(index=valid)
    scores['w_m_early'] = early.loc[valid, 'M_num']  / early.loc[valid, 'Total']
    scores['w_f_early'] = early.loc[valid, 'F_num']  / early.loc[valid, 'Total']
    scores['w_m_late']  = late.loc[valid,  'M_num']  / late.loc[valid,  'Total']
    scores['w_f_late']  = late.loc[valid,  'F_num']  / late.loc[valid,  'Total']


    # M→F: było męskie (w_m≈1), teraz żeńskie (w_f=1)
    scores['score_M_to_F'] = 0.5 * (scores['w_m_early'] + scores['w_f_late'])
    # F→M: było żeńskie (w_f=1), teraz męskie (w_m=1)
    scores['score_F_to_M'] = 0.5 * (scores['w_f_early'] + scores['w_m_late'])

    name_M_to_F = scores['score_M_to_F'].idxmax()
    name_F_to_M = scores['score_F_to_M'].idxmax()

    print("Imię M→F:", name_M_to_F,)
        
    print("Imię F→M:", name_F_to_M,)

    print(f'Imię {name_M_to_F} które kiedyś było męskie teraz jest żeńskie, \
          a imię {name_F_to_M} które kiedyś było żeńskie teraz jest męskie.')

    # --- 4) wykres trendu konotacji (w_m) dla obu imion w całym okresie ---
    sel = per_year[per_year['Name'].isin([name_M_to_F, name_F_to_M])].copy()

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    for ax, name in zip(axes, [name_M_to_F, name_F_to_M]):
        t = sel[sel['Name']==name].sort_values('Year')
        ax.plot(t['Year'], t['w_m'], label=f"{name} - w_m = M/(M+F)")
        ax.axhline(0.5, linestyle='--', linewidth=1, label="Granica neutralności")  # granica neutralności
        ax.set_title(f"{name}: zmiana konotacji (0 — czysto żeńskie, 1 — czysto męskie)")
        ax.set_ylabel("w_m")
        ax.legend(loc='best')
        ax.grid()

    axes[-1].set_xlabel("Rok")
    plt.tight_layout()
    plt.show()
        

    #print(common_names)
    #print(valid)

#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# ZADANIE 11
def pl_names_import(path=PATH_PL_NAMES_DB):
    with duckdb.connect(database=':memory:') as con:

        con.execute("INSTALL sqlite;")
        con.execute("LOAD sqlite;")
        con.execute(f"ATTACH '{path}' AS pl_names (TYPE SQLITE);")

        return con.execute(
            """
            SELECT
                "Rok" AS Year,
                "Imię" AS Name,
                'F'    AS Sex,
                "Liczba" AS Number
            FROM pl_names.females

            UNION ALL

            SELECT
                "Rok" AS Year,
                "Imię" AS Name,
                'M'    AS Sex,
                "Liczba" AS Number
            FROM pl_names.males
            """
        ).fetchdf()



# ZADANIE 1
# df = usa_names_import()

# df = df.set_axis(['Name', 'Sex', 'Number', 'Year'], axis='columns')


# # ZADANIE 2
# num_unique_names = df['Name'].nunique()
# print('=================================================================\n')
# print(f"ZADANIE_2 - Liczba unikalnych imion: {num_unique_names}")
# print('\n=================================================================')


# # ZADANIE 3
# num_unique_male_names = df.loc[df['Sex'] == 'M', 'Name'].nunique()
# num_unique_female_names = df.loc[df['Sex'] == 'F', 'Name'].nunique()

# print('=================================================================\n')
# print(f"ZADANIE_3 - Liczba unikalnych imion męskich: {num_unique_male_names}")
# print(f"ZADANIE_3 - Liczba unikalnych imion żenskich: {num_unique_female_names}")
# print('\n=================================================================')


# # ZADANIE 4 - Wywołanie funkcji
# df = names_popularity(df)
# print('=================================================================\n')
# print("ZADANIE_4")
# print(df)
# print('\n=================================================================')


# # ZADANIE 5 - Wywołanie funkcji
# births_stats(df)


# # ZADANIE 6 - Wywołanie funkcji
# top_m, top_f, _ = popular_names(df, num_names=1000)
# print('=================================================================\n')
# print(f"ZADANIE_6 - Top 1000 imion męskich:\n{top_m}\n")
# print(f"ZADANIE_6 - Top 1000 imion żeńskich:\n{top_f}\n")
# #print(f"ZADANIE_6 - Top 1000 imion łącznie:\n{top}\n")
# print('\n=================================================================')


# # ZADANIE 7 - Wywołanie funkcji
# years_to_highlight = [1934, 1980, 2024]
# top_m_2000r, _, _ = popular_names(df, 1000, 2000)

# #print(top_m_2000r)

# specific_top_name_stats_over_time(df, top_m_2000r[1], top_f[0], years_to_mark=years_to_highlight)


# # ZADANIE 8 - Wywołanie funkcji
# print('=================================================================\n')
# print(f'ZADANIE_8: Na przestrzeni ostatnich 144 lat zaobserwowano że różnorodność imion wyraźnie wzrosła, udział nadawanych imion z rankingu Top-1000 systematycznie maleje wraz z upływem czasu.')
# print(f'\nZADANIE_8: Można również zauważyć, że imiona żeńskie zróżnicowały się szybciej niż męskie, więc różnorodność zależy również od płci.\n')
# top_names_over_time(df, top_m, top_f)
# print('=================================================================\n')


# # ZADANIE 9 - Wywołanie funkcji
# print('=================================================================\n')
# print("ZADANIE_9 - Analiza liter końcowych imion męskich:")
# last_name_letter_distribution(df, gender='M', years_for_analysis=[1900, 1975, 2024])
# print("\nZADANIE_9 - Tak prawdą jest że w obserwowanym okresie rozkład ostatnich liter imion męskich uległ istotnej zmianie. Zmiany dotyczą wielu liter jednocześnie i są rzędu wielokrotności wartości z 1900 roku, więc nie można ich tłumaczyć przypadkowymi wahanianiami.") 
# print('=================================================================\n')


# # ZADANIE 10 - Wywołanie funkcji
# print("ZADANIE_10 - Analiza imion używanych przez obie płcie w różnych okresach czasu:")
# print('=================================================================\n')
# male_female_names_analysis(df, top_m, top_f, yr_compartment=[1920, 2000])
# print('=================================================================\n')

print("\nZADANIE_11")
# Wczytanie z bazy imion pl
df_pl = pl_names_import()

# Tworzenie rankingu top 200 imion dla każdej płci
df_pl = names_popularity(df_pl)
top200_m_pl, top200_f_pl, _ = popular_names(df_pl, 200)

print('=================================================================\n')
print(f"Top 200 imion męskich:\n")
print(top200_m_pl)
print(f"Top 200 imion żeńskich:\n")
print(top200_f_pl)
print('\n=================================================================')

print('=================================================================\n')
top_names_over_time(df_pl, top200_m_pl, top200_f_pl)
# print(f'Obserwacje z pkt. 8 dotyczące trendów w nadawaniu imion w USA są również obserwowalne w Polsce. Na przestrzeni ostatnich 24 lat w Polsce zaobserwowano że różnorodność imion także wzrosła, udział nadawanych imion z rankingu Top-200 systematycznie maleje wraz z upływem czasu.')
# print(f'\nRównież zauważalne jest, że imiona żeńskie zróżnicowały się szybciej niż męskie.\n')
print('\n=================================================================')


def plot_quadruple_comparison(df, year1, year2, top_n_rank=1000, tail_cutoff=40):
    # Ustawienie 2x2: 2 wiersze (typy wykresów), 2 kolumny (lata)
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    years = [year1, year2]
    
    # Tytuł główny całej planszy
    fig.suptitle(f"Porównanie struktury imion: {year1} vs {year2}", fontsize=18, y=0.98)

    # Pętla po latach (kolumnach)
    for col_idx, year in enumerate(years):
        
        # --- PRZYGOTOWANIE DANYCH DLA ROKU ---
        df_year = df.query("Year == @year")
        counts_series = df_year.groupby('Name')['Number'].sum().sort_values(ascending=False)
        
        # =========================================================
        # WIERSZ 0: GŁOWA ROZKŁADU (RANKING)
        # =========================================================
        ax_head = axes[0, col_idx]
        top_data = counts_series.head(top_n_rank)
        ranks_x = range(1, len(top_data) + 1)

        ax_head.fill_between(ranks_x, top_data.values, color='#2ca02c', alpha=0.4)
        ax_head.plot(ranks_x, top_data.values, color='#2ca02c', lw=2)
        
        ax_head.set_title(f"Rok {year}: Top {top_n_rank} imion")
        ax_head.set_xlabel("Pozycja w rankingu")
        if col_idx == 0: ax_head.set_ylabel("Liczba nadań") # Opis Y tylko z lewej strony
        ax_head.grid(True, alpha=0.3)

        # =========================================================
        # WIERSZ 1: OGON ROZKŁADU (UNIKATY) - ZAAWANSOWANE
        # =========================================================
        ax_tail = axes[1, col_idx]
        tail_data = counts_series[counts_series <= tail_cutoff]
        
        # Wykrycie pierwszego słupka (min)
        first_bar_x = tail_data.min()
        first_bar_height = (tail_data == first_bar_x).sum()
        
        # Histogram
        bins = np.arange(first_bar_x, tail_cutoff + 2) - 0.5
        ax_tail.hist(tail_data, bins=bins, color='#1f77b4', edgecolor='black', alpha=0.8)
        
        # Oś X: Wymuszenie first_bar_x i skoki
        xticks = [first_bar_x] + list(range(5, tail_cutoff + 1, 5))
        ax_tail.set_xticks(xticks)
        
        # Headroom (miejsce na ramkę)
        current_ymax = ax_tail.get_ylim()[1]
        new_ymax = max(current_ymax, first_bar_height * 1.35)
        ax_tail.set_ylim(0, new_ymax)
        
        # Adnotacja
        percent_first = (first_bar_height / len(tail_data)) * 100
        info_text = (
            f"Liczba zarejestrowancych imion: {first_bar_height}\n"
        )
        
        ax_tail.annotate(info_text,
                         xy=(first_bar_x, first_bar_height),
                         xycoords='data',
                         xytext=(first_bar_x + (tail_cutoff * 0.1), new_ymax * 0.85),
                         textcoords='data',
                         arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=4),
                         fontsize=8,
                         verticalalignment='top',
                         bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="red", alpha=1.0))

        ax_tail.set_title(f"Rok {year}: Struktura ogona (nadania {first_bar_x}-{tail_cutoff})")
        ax_tail.set_xlabel("Liczba nadań")
        if col_idx == 0: ax_tail.set_ylabel("Liczba unikalnych imion")
        ax_tail.grid(axis='y', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.subplots_adjust(top=0.92, hspace=0.3, wspace=0.15)
    plt.show()

# --- URUCHOMIENIE ---
plot_quadruple_comparison(df_pl, 2000, 2013, top_n_rank=200, tail_cutoff=40)






def min_names_for_year(df, year):
    df_year = df[df["Year"] == year]
    counts = df_year.groupby("Name")["Number"].sum()
    min_val = counts.min()
    min_names = counts[counts == min_val].index.tolist()
    return min_val, len(min_names)

for y in [2000, 2013]:
    min_val, len_min_names = min_names_for_year(df_pl, y)
    print(f"Rok {y}: najmniejsza liczba nadań = {min_val}")
    print(f"Ilość imion z tą liczbą nadań: {len_min_names}\n")


print('\nZmiana w trendzie wynika nie tylko z zmiany zwyczajów ale także z innego bardzo ważnego czynnika jakim była zmiana w sposobie' \
' identyfikacji nowych imion. Na histogramie widać że ogon histogramu jest trochę grubszy i dłuższy dla roku 2013. ' \
'Wyświetlając dla tych obu lat najmniejszą ilość nadawanych imion można zauważyć że dla 2000 roku imiona poniżej 5 nadań nie były rejestrowane !' \
' W 2013 roku próg ten rejestracji w bazie się zmniejszył do 2. Weryfikując tą zmiane w identyfikacji imion w internecie hipoteza się potwierdziła, ponieważ' \
' na stronie rządowej gov.pl można znaleźć informacje: "Do roku 2012 imiona z liczbą wystąpień poniżej 5 nie były umieszczane na liście, od 2013 r. granicą tą jest liczba 2."')



print('=================================================================\n')
last_name_letter_distribution(df_pl, gender='M', years_for_analysis=[2000, 2024])
print('\n=================================================================')






