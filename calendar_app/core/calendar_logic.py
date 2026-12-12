"""Calendar generation logic."""
import calendar
from datetime import date, timedelta
from typing import List, Dict, Optional
from calendar_app.core.models import (
    CalendarYear, MonthData, DayCell, DayEvent, Category, 
    CellStyle, FontStyle, DEFAULT_NAME_DAYS, ENGLISH_NAME_DAYS,
    DayOfWeek, Language, CellLayout, CellElement
)


class CalendarGenerator:
    """Generates calendar data for a given year."""
    
    def __init__(self, cal_year: CalendarYear):
        self.cal_year = cal_year
        self.cal = calendar.Calendar(firstweekday=calendar.MONDAY)
    
    def _get_name_days_for_month(self, month: int) -> Dict[int, str]:
        """Get name days for a month based on current language."""
        if self.cal_year.language == Language.POLISH:
            return DEFAULT_NAME_DAYS.get(month, {})
        else:
            return ENGLISH_NAME_DAYS.get(month, {})
    
    def generate_year(self) -> CalendarYear:
        """Generate all 12 months for the year."""
        for month in range(1, 13):
            self.generate_month(month)
        return self.cal_year
    
    def generate_month(self, month: int) -> MonthData:
        """Generate a single month's calendar data."""
        month_data = self.cal_year.get_month(month)
        month_data.cells = []
        
        # Get weeks for the month (each week is a list of date objects)
        weeks = self.cal.monthdatescalendar(self.cal_year.year, month)
        
        # Get name days for this month based on language
        name_days = self._get_name_days_for_month(month)
        month_data.name_days = name_days.copy()
        
        for week_dates in weeks:
            week_cells = []
            for d in week_dates:
                is_current_month = d.month == month
                day_number = d.day if is_current_month else 0
                is_weekend = d.weekday() >= 5  # Saturday=5, Sunday=6
                
                # Get name day
                name_day = name_days.get(day_number, "") if is_current_month else ""
                
                cell = DayCell(
                    date=d,
                    day_number=day_number,
                    is_weekend=is_weekend,
                    is_current_month=is_current_month,
                    name_day=name_day,
                    events=[]
                )
                week_cells.append(cell)
            month_data.cells.append(week_cells)
        
        return month_data
    
    def regenerate_all_months(self):
        """Regenerate all months (useful after language change)."""
        self.cal_year.months.clear()
        self.generate_year()
    
    def add_event(self, year: int, month: int, day: int, event: DayEvent) -> bool:
        """Add an event to a specific day."""
        if month not in self.cal_year.months:
            self.generate_month(month)
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.events.append(event)
                    return True
        return False
    
    def remove_event(self, year: int, month: int, day: int, event_name: str) -> bool:
        """Remove an event from a specific day."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.events = [e for e in cell.events if e.name != event_name]
                    return True
        return False
    
    def set_name_day(self, month: int, day: int, name: str) -> bool:
        """Set a name day for a specific day."""
        if month not in self.cal_year.months:
            self.generate_month(month)
        
        month_data = self.cal_year.months[month]
        month_data.name_days[day] = name
        
        # Update cells
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.name_day = name
                    return True
        return False
    
    def import_csv_name_days(self, csv_content: str) -> Dict:
        """Import name days from CSV-like content.
        
        Format: dd.mm:"Name Day Name" (can have multiple names separated by comma)
        Example: 01.01:"New Year, Sylvester"
                 14.02:"Valentine's Day"
        Returns dict with imported count and errors.
        """
        imported = 0
        errors = []
        lines = csv_content.strip().split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            try:
                # Parse dd.mm:"Name Day"
                if ':' not in line:
                    errors.append(f"Line {line_num}: Missing colon separator")
                    continue
                
                date_part, rest = line.split(':', 1)
                date_part = date_part.strip()
                rest = rest.strip()
                
                # Parse date
                if '.' not in date_part:
                    errors.append(f"Line {line_num}: Invalid date format (expected dd.mm)")
                    continue
                
                day_str, month_str = date_part.split('.', 1)
                day = int(day_str)
                month = int(month_str)
                
                if not (1 <= month <= 12) or not (1 <= day <= 31):
                    errors.append(f"Line {line_num}: Invalid day/month values")
                    continue
                
                # Parse name day (can have multiple names)
                name_day = rest
                if rest.startswith('"') and '"' in rest[1:]:
                    end_quote = rest.index('"', 1)
                    name_day = rest[1:end_quote]
                
                if not name_day:
                    errors.append(f"Line {line_num}: Empty name day")
                    continue
                
                # Set name day
                if self.set_name_day(month, day, name_day):
                    imported += 1
                else:
                    errors.append(f"Line {line_num}: Could not set name day for {day:02d}.{month:02d}")
                    
            except ValueError as e:
                errors.append(f"Line {line_num}: {str(e)}")
            except Exception as e:
                errors.append(f"Line {line_num}: Unexpected error - {str(e)}")
        
        return {"imported": imported, "errors": errors}
    
    def import_csv_events(self, csv_content: str, default_category: str = "") -> Dict:
        """Import events from CSV-like content.
        
        Format: dd.mm:"Event Name" or dd.mm:"Event Name",Category
        Returns dict with imported count and errors.
        """
        imported = 0
        errors = []
        lines = csv_content.strip().split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            try:
                # Parse dd.mm:"Event Name" or dd.mm:"Event Name",Category
                if ':' not in line:
                    errors.append(f"Line {line_num}: Missing colon separator")
                    continue
                
                date_part, rest = line.split(':', 1)
                date_part = date_part.strip()
                rest = rest.strip()
                
                # Parse date
                if '.' not in date_part:
                    errors.append(f"Line {line_num}: Invalid date format (expected dd.mm)")
                    continue
                
                day_str, month_str = date_part.split('.', 1)
                day = int(day_str)
                month = int(month_str)
                
                if not (1 <= month <= 12) or not (1 <= day <= 31):
                    errors.append(f"Line {line_num}: Invalid day/month values")
                    continue
                
                # Parse event name and optional category
                event_name = rest
                category = default_category
                
                if rest.startswith('"') and '"' in rest[1:]:
                    end_quote = rest.index('"', 1)
                    event_name = rest[1:end_quote]
                    remaining = rest[end_quote + 1:].strip()
                    if remaining.startswith(','):
                        category = remaining[1:].strip()
                elif ',' in rest:
                    parts = rest.split(',', 1)
                    event_name = parts[0].strip()
                    category = parts[1].strip()
                
                if not event_name:
                    errors.append(f"Line {line_num}: Empty event name")
                    continue
                
                # Create event
                event = DayEvent(name=event_name, category=category)
                
                # Add to calendar
                if self.add_event(self.cal_year.year, month, day, event):
                    imported += 1
                else:
                    errors.append(f"Line {line_num}: Could not add event to {day:02d}.{month:02d}")
                    
            except ValueError as e:
                errors.append(f"Line {line_num}: {str(e)}")
            except Exception as e:
                errors.append(f"Line {line_num}: Unexpected error - {str(e)}")
        
        return {"imported": imported, "errors": errors}
    
    def apply_category_style(self, category_name: str, category: Category):
        """Apply a category's style to all events of that category."""
        if category_name not in self.cal_year.categories:
            self.cal_year.categories[category_name] = category
        else:
            self.cal_year.categories[category_name] = category
        
        # Update existing events
        for month_data in self.cal_year.months.values():
            for week in month_data.cells:
                for cell in week:
                    for event in cell.events:
                        if event.category == category_name and not event.custom_style:
                            # Event will use category style via get_effective_style
                            pass
    
    def set_cell_custom_style(self, month: int, day: int, style: CellStyle) -> bool:
        """Set custom style for a specific cell."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.custom_style = style
                    return True
        return False
    
    def set_cell_range_style(self, month: int, start_day: int, end_day: int, style: CellStyle) -> int:
        """Set custom style for a range of cells."""
        count = 0
        if month not in self.cal_year.months:
            return 0
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.is_current_month and start_day <= cell.day_number <= end_day:
                    cell.custom_style = CellStyle.from_dict(style.to_dict())
                    count += 1
        return count
    
    def set_cell_layout(self, month: int, day: int, layout: CellLayout) -> bool:
        """Set custom layout for a specific cell."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.layout = layout
                    return True
        return False
    
    def set_cell_range_layout(self, month: int, start_day: int, end_day: int, layout: CellLayout) -> int:
        """Set custom layout for a range of cells."""
        count = 0
        if month not in self.cal_year.months:
            return 0
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.is_current_month and start_day <= cell.day_number <= end_day:
                    cell.layout = CellLayout.from_dict(layout.to_dict())
                    count += 1
        return count
    
    def set_global_layout(self, layout: CellLayout):
        """Set the global layout for all cells."""
        self.cal_year.global_layout = layout
    
    def set_category_layout(self, category_name: str, layout: CellLayout) -> bool:
        """Set layout for a specific category."""
        if category_name in self.cal_year.categories:
            self.cal_year.categories[category_name].layout = layout
            return True
        return False
    
    def set_event_layout(self, month: int, day: int, event_name: str, layout: CellLayout) -> bool:
        """Set layout for a specific event."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    for event in cell.events:
                        if event.name == event_name:
                            event.layout = layout
                            return True
        return False


def create_default_calendar(year: int) -> CalendarYear:
    """Create a calendar year with default settings."""
    cal_year = CalendarYear(year=year)
    generator = CalendarGenerator(cal_year)
    generator.generate_year()
    return cal_year