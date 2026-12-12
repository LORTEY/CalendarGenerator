# Calendar Generator

A Python desktop application with a graphical interface for generating customizable monthly calendars. Creates separate `.png` and `.html` files for each month of a user-specified year.

## Features

### Core Calendar & Export
- **Year Selection**: Choose any year (1900-2100)
- **Monday-Start Weeks**: All weeks start on Monday (ISO 8601)
- **Dual Export**: Generate both PNG (images) and HTML (web) files for each month
- **24 Files Per Year**: 12 PNG + 12 HTML files with clear naming (`2026-01_January.png`, `2026-01_January.html`)
- **Live Preview**: See all 12 months in the GUI before exporting

### Cell Sizing & Layout
- **Global Cell Dimensions**: Adjust width/height for all day cells at once
- **Individual Cell Overrides**: Customize specific cells or ranges
- **Responsive Preview**: Previews update in real-time as you change sizes

### Weekend & Day Styling
- **Distinct Weekend Colors**: Separate colors for Saturday and Sunday
- **Customizable Weekday/Weekend Styles**: Different fonts, colors, backgrounds for weekdays vs weekends

### Name Days
- **Built-in Polish Name Days**: Pre-loaded for all months
- **Custom Name Days**: Add/edit name days for any date
- **Separate Font Styling**: Name day text has independent font family, size, color from day numbers

### Categories & Events
- **Named Categories**: Create categories like "Birthdays", "Holidays", "Meetings"
- **Category Styling**: Each category has its own colors, fonts, and icons
- **CSV Import**: Import events from CSV-like format: `dd.mm:"Event Name"` or `dd.mm:"Event Name",Category`
- **Flexible Parsing**: Handles quotes, whitespace, and invalid lines gracefully
- **Event Management**: Add, edit, remove events per day

### Per-Cell Customization
- **Day Number Styling**: Font family, size, color, bold, italic
- **Name Day Styling**: Independent font controls
- **Event Text Styling**: Independent font controls for event labels
- **Icons/Badges**: Emoji, icon fonts, or text badges in cells
- **Copy/Paste Styles**: Copy cell styling to other cells

## Requirements

- **Python 3.8+**
- **tkinter** (usually included with Python, on Arch: `sudo pacman -S tk`)
- **Pillow** (for PNG generation)

## Installation

```bash
# Clone or navigate to the project directory
cd kalendarz

# Run the launcher script (creates venv, installs dependencies)
./run.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# On Arch Linux, ensure tk is installed: sudo pacman -S tk
python -m calendar_app
```

## Usage

### Starting the Application
```bash
./run.sh
# or
venv/bin/python -m calendar_app
```

### Basic Workflow
1. **Select Year**: Use the year dropdown in the toolbar or File → New Year
2. **Customize Styles** (optional):
   - Edit → Global Cell Size: Set default cell width/height
   - Edit → Weekend Colors: Set Saturday/Sunday background colors
   - Styles tab: Configure default weekday/weekend fonts, colors, borders
   - Categories tab: Create event categories with custom styling
3. **Add Events**:
   - Double-click a cell in the Month Editor to add events
   - Or use Events & Import tab to bulk import from CSV
4. **Fine-tune Individual Cells**:
   - Select a cell in the Month Editor
   - Use "Custom Style" button to override that cell's appearance
   - Copy/paste styles between cells
5. **Preview**: All 12 months show in the left panel, updating live
6. **Export**: File → Export PNG/HTML/Both to generate files

### CSV Import Format
```
dd.mm:"Event Name"
dd.mm:"Event Name",Category
# Comments supported
01.01:"New Year's Day",Holidays
14.02:"Valentine's Day"
25.12:"Christmas",Holidays
```

### File Output
Exported files are saved to your chosen directory:
```
output/
├── png/
│   ├── 2026-01_January.png
│   ├── 2026-02_February.png
│   └── ...
└── html/
    ├── 2026-01_January.html
    ├── 2026-02_February.html
    └── ...
```

## Project Structure
```
kalendarz/
├── run.sh                 # Launcher script
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── calendar_app/         # Main package
│   ├── __main__.py       # Entry point
│   ├── core/             # Core logic
│   │   ├── models.py     # Data models (CalendarYear, MonthData, DayCell, etc.)
│   │   └── calendar_logic.py  # Calendar generation, event management
│   ├── export/           # Export functionality
│   │   ├── png_exporter.py    # PNG generation with Pillow
│   │   └── html_exporter.py   # HTML generation
│   ├── data/             # Data persistence
│   │   └── storage.py    # JSON save/load
│   └── gui/              # Graphical interface
│       ├── widgets.py    # Custom tkinter widgets
│       └── main_window.py # Main application window
├── calendar_data/        # Saved calendar data (auto-created)
└── output/               # Default export directory
```

## Keyboard Shortcuts
- `Ctrl+N` - New Year
- `Ctrl+O` - Open Year
- `Ctrl+S` - Save
- `Ctrl+Q` - Quit

## Data Persistence
Calendars are automatically saved to `calendar_data/calendar_YYYY.json` when you:
- Switch years
- Use File → Save
- Export files

Settings (categories, styles, cell sizes) can be exported/imported separately via File → Export/Import Settings.

## Customization Tips

### Fonts
The app uses system fonts. On Linux, install `ttf-dejavu`, `ttf-liberation` for best results.

### Icons in Cells
Use emoji (🎂, 🎄, ⭐) or icon font characters in the "Icon" field for categories or individual cells.

### Printing HTML Exports
HTML files are print-ready with `@media print` styles. Open in browser and print to PDF.

## Troubleshooting

### "No module named _tkinter"
Install tk: `sudo pacman -S tk` (Arch) or `sudo apt install python3-tk` (Ubuntu/Debian)

### Fonts not found / missing characters
Install font packages: `sudo pacman -S ttf-dejavu ttf-liberation noto-fonts-emoji`

### PNG export fails
Ensure Pillow is installed: `pip install Pillow`

### Window too small/large
The app remembers window size. Resize manually or delete `calendar_data/` to reset.

## License
MIT License - Feel free to use and modify.

## Credits
Built with Python, tkinter, and Pillow.