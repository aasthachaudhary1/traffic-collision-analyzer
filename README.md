# Traffic Collision Analyzer

A Python project that cleans and analyses road-collision records from Calderdale, UK (2023) to find patterns in when and how collisions happen.

## What it does
- Loads the collision CSV and removes duplicate or invalid records
- Converts dates and times and extracts hour, weekday and month
- Finds the most serious casualty in each collision (Slight, Serious or Fatal)
- Analyses collisions by hour, weekday, weather, road surface, lighting and road class
- Saves 6 charts as PNG images

## Tech stack
Python, Pandas, Matplotlib

## Dataset
Road collision records for Calderdale (2023): 357 collisions and 423 casualties. Source: Calderdale Metropolitan Borough Council, published on data.gov.uk ("Road Traffic Accidents").

## Key findings (2023)
- Collisions peaked between 3 PM and 4 PM
- Wednesday had the most collisions
- 35.9% of collisions happened on non-dry roads
- 33.3% happened in darkness
- 32.5% involved at least one serious or fatal casualty

## How to run
1. Install Python 3 and the libraries:
   ```
   pip install pandas matplotlib
   ```
2. Keep `main.py` and the CSV file in the same folder.
3. Run:
   ```
   py main.py "Calderdale collisions 2023.csv"
   ```
4. The summary prints in the terminal and the charts are saved as PNG images in an `output` folder.

## Charts
`by_hour.png`, `by_weekday.png`, `by_weather.png`, `by_surface.png`, `by_road_class.png`, `by_severity.png`

## Skills practised
Data cleaning, data analysis, data visualisation, working with real-world datasets
