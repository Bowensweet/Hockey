#Functions for scraping hockey statistics and summarizing the results

import time
import pandas as pd
import requests
from bs4 import BeautifulSoup

from season import Season

base_url = "https://www.scrapethissite.com/pages/forms/"


def to_int(text):
    #Convert table text to an int; blank cells (older seasons) become 0
    text = text.strip()
    return int(text) if text else 0


def to_float(text):
    #Convert table text to a float; blank cells become 0.0
    text = text.strip()
    return float(text) if text else 0.0


def get_page(page_number):
    #Download one page of results and return it as a BeautifulSoup object
    response = requests.get(base_url, params={"page_num": page_number}, timeout=15)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def parse_table(soup):
    #Find the statistics table and build a TeamSeason for each data row
    records = []
    table = soup.find("table", class_="table")
    if table is None:
        return records

    for row in table.find_all("tr", class_="team"):
        cells = {
            "name": row.find("td", class_="name"),
            "year": row.find("td", class_="year"),
            "wins": row.find("td", class_="wins"),
            "losses": row.find("td", class_="losses"),
            "ot": row.find("td", class_="ot-losses"),
            "pct": row.find("td", class_="pct"),
            "gf": row.find("td", class_="gf"),
            "ga": row.find("td", class_="ga"),
        }
        if any(cell is None for cell in cells.values()):
            continue  # skip malformed rows

        records.append(Season(
            team_name=cells["name"].text.strip(),
            year=to_int(cells["year"].text.strip()),
            wins=to_int(cells["wins"].text.strip()),
            losses=to_int(cells["losses"].text.strip()),
            ot_losses=to_int(cells["ot"].text.strip()),
            win_pct=to_float(cells["pct"].text.strip()),
            goals_for=to_int(cells["gf"].text.strip()),
            goals_against=to_int(cells["ga"].text.strip()),
        ))
    return records


def scrape_all_pages():
    #Loop through the paginated results until a page has no data rows
    all_records = []
    page_number = 1

    while True:
        soup = get_page(page_number)
        page_records = parse_table(soup)

        if not page_records:
            break  # past the last page

        all_records.extend(page_records)
        page_number += 1
        time.sleep(0.5)  # be polite to the server

    return all_records


def print_summary(records):
    #Display a brief summary using the TeamSeason methods
    winning = [r for r in records if r.has_winning_record()]
    most_wins = max(records, key=lambda r: r.wins)
    best_pct = max(records, key=lambda r: r.win_pct)
    best_diff = max(records, key=lambda r: r.goal_differential())

    print()
    print("Hockey Statistics Summary")
    print()
    print(f"Records collected:                 {len(records)}")
    print(f"Team-seasons with winning records: {len(winning)}")
    print(f"Most wins:                         {most_wins.label()} - {most_wins.wins} wins")
    print(f"Highest win percentage:            {best_pct.label()} - {best_pct.win_pct:.3f}")
    print(f"Greatest goal differential:        {best_diff.label()} - "
          f"{best_diff.goal_differential():+d}")
    print()

#Main program: scrape hockey statistics, summarize them, and save a CSV.
output = "hockey_team_statistics.csv"

def main():
    records = scrape_all_pages()

    if not records:
        print("No records were collected.")
        return

    print_summary(records)

    df = pd.DataFrame([record.to_dict() for record in records])
    df.to_csv(output, index=False)
    print(f"Saved {len(df)} rows to {output}")


main()