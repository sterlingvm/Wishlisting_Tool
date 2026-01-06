# Marvel Rivals Wishlist Tool

A local, spreadsheet-backed wishlist app for Marvel Rivals cosmetics. Add items, track prices (including sales), filter/sort the data, visualize totals, and get a pie chart breakdown by character. The wishlist is stored locally as a CSV so it persists between sessions.

## Features

- **Spreadsheet storage:** Uses a local CSV file (`data/wishlist.csv`) to persist the wishlist between sessions.
- **Wishlist columns:** Character, Cosmetic/Bundle name, Rarity, Price, On Sale, Sale Price, Character Image, Cosmetic Image.
- **Filtering & sorting:** Filter by any column, sort by clicking column headers.
- **Totals:** Shows total wishlist cost (all items) and total for the filtered view.
- **Pie chart:** Visualize the share of items by character.
- **Image previews:** Paste a URL or a local file path to preview character/cosmetic images.

> Note: The app does not automatically scrape data. You can copy/paste data and image URLs from sources like https://rivalskins.com/.

## Tech Stack

- Python 3 + Tkinter for the UI
- CSV storage for persistence
- Matplotlib for charts
- Pillow + Requests for image previews

## Getting Started

### 1) Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Run the app

```bash
python app.py
```

A local data file will be created at `data/wishlist.csv` and reused across sessions.

## Data Persistence

All wishlist items are stored in `data/wishlist.csv`. The app reads from and writes to this file automatically when you add or delete items. You can also open the file in spreadsheet software (Excel, Google Sheets) to review or edit entries.

### Effective price logic

- If `On Sale` is **yes** and a `Sale Price` is provided, the **sale price** is used for totals.
- Otherwise, the **regular price** is used.

## Building a Windows .exe

Use [PyInstaller](https://pyinstaller.org/) to generate a local executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed app.py
```

The `.exe` will be created in the `dist/` folder. You can distribute it along with your `data/` folder if you want to ship example data.

## Feature Branching Strategy

This repo is set up so you can follow a feature branching workflow:

1. Create a feature branch off `work` or `main`:
   ```bash
   git checkout -b feature/my-new-feature
   ```
2. Implement changes and commit.
3. Merge into the main branch (fast-forward or with a merge commit):
   ```bash
   git checkout work
   git merge feature/my-new-feature
   ```

This keeps features isolated and makes it easier to review and merge changes.

## Project Structure

```
.
├── app.py
├── data/
│   └── wishlist.csv
├── requirements.txt
└── README.md
```

## License

MIT