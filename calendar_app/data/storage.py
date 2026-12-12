"""Data persistence for calendar application."""
import json
import os
from typing import Optional, Dict, Any
from datetime import date

from calendar_app.core.models import CalendarYear, Category, CellStyle, FontStyle, Language, AbbreviationLevel, CellLayout


class CalendarStorage:
    """Handles saving and loading calendar data."""
    
    def __init__(self, data_dir: str = "calendar_data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def get_year_filepath(self, year: int) -> str:
        """Get the file path for a year's data."""
        return os.path.join(self.data_dir, f"calendar_{year}.json")
    
    def save(self, cal_year: CalendarYear) -> bool:
        """Save calendar year to file."""
        try:
            filepath = self.get_year_filepath(cal_year.year)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(cal_year.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving calendar: {e}")
            return False
    
    def load(self, year: int) -> Optional[CalendarYear]:
        """Load calendar year from file."""
        try:
            filepath = self.get_year_filepath(year)
            if not os.path.exists(filepath):
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return CalendarYear.from_dict(data)
        except Exception as e:
            print(f"Error loading calendar: {e}")
            return None
    
    def year_exists(self, year: int) -> bool:
        """Check if a year's data file exists."""
        return os.path.exists(self.get_year_filepath(year))
    
    def list_years(self) -> list:
        """List all available years."""
        years = []
        for fname in os.listdir(self.data_dir):
            if fname.startswith("calendar_") and fname.endswith(".json"):
                try:
                    year = int(fname[9:-5])
                    years.append(year)
                except ValueError:
                    pass
        return sorted(years)
    
    def delete_year(self, year: int) -> bool:
        """Delete a year's data file."""
        try:
            filepath = self.get_year_filepath(year)
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error deleting calendar: {e}")
            return False
    
    def export_settings(self, cal_year: CalendarYear, filepath: str) -> bool:
        """Export settings (categories, styles) to a separate file."""
        try:
            settings = {
                "categories": {k: v.to_dict() for k, v in cal_year.categories.items()},
                "global_cell_width": cal_year.global_cell_width,
                "global_cell_height": cal_year.global_cell_height,
                "weekend_colors": cal_year.weekend_colors,
                "default_weekday_style": cal_year.default_weekday_style.to_dict(),
                "default_weekend_style": cal_year.default_weekend_style.to_dict(),
                "language": cal_year.language.value,
                "month_abbreviation": cal_year.month_abbreviation.value,
                "day_abbreviation": cal_year.day_abbreviation.value,
                "global_layout": cal_year.global_layout.to_dict()
            }
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error exporting settings: {e}")
            return False
    
    def import_settings(self, cal_year: CalendarYear, filepath: str) -> bool:
        """Import settings from a file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                settings = json.load(f)
            
            if "categories" in settings:
                cal_year.categories = {k: Category.from_dict(v) for k, v in settings["categories"].items()}
            if "global_cell_width" in settings:
                cal_year.global_cell_width = settings["global_cell_width"]
            if "global_cell_height" in settings:
                cal_year.global_cell_height = settings["global_cell_height"]
            if "weekend_colors" in settings:
                cal_year.weekend_colors = settings["weekend_colors"]
            if "default_weekday_style" in settings:
                cal_year.default_weekday_style = CellStyle.from_dict(settings["default_weekday_style"])
            if "default_weekend_style" in settings:
                cal_year.default_weekend_style = CellStyle.from_dict(settings["default_weekend_style"])
            if "language" in settings:
                cal_year.language = Language(settings["language"])
            if "month_abbreviation" in settings:
                cal_year.month_abbreviation = AbbreviationLevel(settings["month_abbreviation"])
            if "day_abbreviation" in settings:
                cal_year.day_abbreviation = AbbreviationLevel(settings["day_abbreviation"])
            if "global_layout" in settings:
                cal_year.global_layout = CellLayout.from_dict(settings["global_layout"])
            
            return True
        except Exception as e:
            print(f"Error importing settings: {e}")
            return False


# Global storage instance
storage = CalendarStorage()