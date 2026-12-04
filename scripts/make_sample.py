"""Bangun CSV SINTETIS untuk uji alur, bukan sumber hasil penelitian."""
import csv
import math
from datetime import date, timedelta
from pathlib import Path


def main():
    folder = Path(__file__).resolve().parents[1] / 'data/sample'
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/'owid-covid-data.csv').open('w', newline='', encoding='utf-8') as a, \
         (folder/'country_vaccinations.csv').open('w', newline='', encoding='utf-8') as b:
        cases, vax = csv.writer(a), csv.writer(b)
        cases.writerow(['iso_code','location','continent','date','new_cases',
                        'new_cases_per_million','new_deaths_per_million','population'])
        vax.writerow(['iso_code','date','people_fully_vaccinated_per_hundred'])
        start, end = date(2021,1,1), date(2022,3,29)
        for j, iso in enumerate(['IDN', 'MYS']):
            for i in range((end-start).days+1):
                day = start+timedelta(days=i)
                # Gelombang deterministik; seed tidak diperlukan karena tidak ada angka acak.
                value = round(40 + 20*math.sin(i/19+j) + i/20, 4)
                cases.writerow([iso, f'SINTETIS-{iso}', 'Asia', day, value, value, value/100, 1000000])
                # Observasi vaksin tiap tiga hari sengaja menguji carry-forward.
                vax.writerow([iso, day, round(min(90, 5+i*.18+j),2) if i%3==0 else ''])
    print('Sampel sintetis dibuat. Gunakan --results results_sample saat menguji.')


if __name__ == '__main__':
    main()
