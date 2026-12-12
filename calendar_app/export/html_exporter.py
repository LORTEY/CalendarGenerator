"""HTML export functionality."""
from datetime import date
from typing import Dict, List
import os
import calendar

from calendar_app.core.models import (
    CalendarYear, MonthData, DayCell, CellStyle, FontStyle, Category,
    CellLayout, CellElement, Language
)


class HTMLExporter:
    """Exports calendar months to HTML files."""
    
    def __init__(self, cal_year: CalendarYear):
        self.cal_year = cal_year
    
    def _font_to_css(self, font: FontStyle) -> str:
        """Convert FontStyle to CSS."""
        parts = []
        if font.italic:
            parts.append("font-style: italic;")
        if font.bold:
            parts.append("font-weight: bold;")
        parts.append(f"font-size: {font.size}px;")
        parts.append(f"font-family: '{font.family}', sans-serif;")
        parts.append(f"color: {font.color};")
        return " ".join(parts)
    
    def _style_to_css(self, style: CellStyle, is_weekend: bool) -> str:
        """Convert CellStyle to CSS for a cell."""
        bg = style.weekend_bg_color if is_weekend else style.bg_color
        parts = [
            f"background-color: {bg};",
            f"border: {style.border_width}px solid {style.border_color};",
            f"width: {self.cal_year.global_cell_width}px;",
            f"height: {self.cal_year.global_cell_height}px;",
            "box-sizing: border-box;",
            "padding: 5px;",
            "vertical-align: top;",
            "position: relative;"
        ]
        return " ".join(parts)
    
    def _layout_to_css(self, layout: CellLayout) -> str:
        """Convert CellLayout to CSS flexbox styles."""
        # We'll use flexbox for layout
        parts = [
            "display: flex;",
            "flex-direction: column;",
            f"gap: {layout.spacing}px;",
            f"padding: {layout.padding}px;",
            "height: 100%;",
            "box-sizing: border-box;"
        ]
        
        # Alignment
        align_map = {"left": "flex-start", "center": "center", "right": "flex-end"}
        parts.append(f"align-items: {align_map.get(layout.alignment, 'flex-start')};")
        
        return " ".join(parts)
    
    def _cell_html(self, cell: DayCell, weekday_style: CellStyle, weekend_style: CellStyle,
                   categories: Dict[str, Category]) -> str:
        """Generate HTML for a single cell using layout configuration."""
        if not cell.is_current_month:
            return f'<td class="other-month" style="background-color: #F5F5F5; border: 1px solid #CCC; width: {self.cal_year.global_cell_width}px; height: {self.cal_year.global_cell_height}px;"></td>'
        
        style = cell.get_effective_style(weekday_style, weekend_style, categories)
        layout = cell.get_effective_layout(self.cal_year.global_layout, weekend_style, categories)
        is_weekend = cell.is_weekend
        
        cell_style = self._style_to_css(style, is_weekend)
        layout_css = self._layout_to_css(layout)
        cell_class = "weekend" if is_weekend else "weekday"
        
        # Build content based on layout order
        content_parts = []
        
        for element in layout.element_order:
            if element == CellElement.DAY_NUMBER and layout.show_day_number:
                day_num_style = self._font_to_css(style.day_number_font)
                content_parts.append(f'<div class="day-number" style="{day_num_style}">{cell.day_number}</div>')
            
            elif element == CellElement.NAME_DAY and layout.show_name_day and cell.name_day:
                name_style = self._font_to_css(style.name_day_font)
                content_parts.append(f'<div class="name-day" style="{name_style}">{cell.name_day}</div>')
            
            elif element == CellElement.EVENTS and layout.show_events and cell.events:
                events_parts = []
                for event in cell.events:
                    event_font = style.event_font
                    if event.category and event.category in categories:
                        event_font = categories[event.category].font
                    event_style = self._font_to_css(event_font)
                    
                    icon = event.icon or style.icon or ""
                    event_text = f"{icon}{event.name}" if icon else event.name
                    events_parts.append(f'<div class="event" style="{event_style}">{event_text}</div>')
                content_parts.append(f'<div class="events" style="display: flex; flex-direction: column; gap: 2px;">{"".join(events_parts)}</div>')
            
            elif element == CellElement.ICON and layout.show_icon and style.icon:
                icon_style = f"font-size: {style.icon_size}px; color: #666; align-self: {layout.alignment};"
                content_parts.append(f'<div class="cell-icon" style="{icon_style}">{style.icon}</div>')
        
        content = "".join(content_parts)
        
        return f'<td class="{cell_class}" style="{cell_style}"><div style="{layout_css}">{content}</div></td>'
    
    def export_month(self, month: int, output_path: str) -> bool:
        """Export a single month to HTML."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        # Use language-aware month name
        month_name = self.cal_year.get_month_name(month)
        
        # Generate weeks HTML
        weeks_html = []
        for week in month_data.cells:
            cells_html = []
            for cell in week:
                cells_html.append(self._cell_html(cell, 
                    self.cal_year.default_weekday_style,
                    self.cal_year.default_weekend_style,
                    self.cal_year.categories))
            weeks_html.append(f"<tr>{''.join(cells_html)}</tr>")
        
        # Day headers - use language-aware names
        day_headers = "".join([
            f'<th style="width: {self.cal_year.global_cell_width}px; height: 30px; background: #f0f0f0; border: 1px solid #ccc; color: {"#CC0000" if i >= 5 else "#333"};">'
            f'{self.cal_year.get_day_name(i)}</th>'
            for i in range(7)
        ])
        
        # Determine HTML lang attribute
        html_lang = "pl" if self.cal_year.language == Language.POLISH else "en"
        
        html = f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{month_name} {self.cal_year.year}</title>
    <style>
        body {{ font-family: 'DejaVu Sans', Arial, sans-serif; margin: 20px; background: #fafafa; }}
        .calendar {{ border-collapse: collapse; margin: 0 auto; box-shadow: 0 2px 10px rgba(0,0,0,0.1); background: white; }}
        .calendar th, .calendar td {{ border: 1px solid #ddd; }}
        .calendar th {{ background: #f0f0f0; padding: 5px; text-align: center; }}
        .month-header {{ text-align: center; font-size: 28px; font-weight: bold; margin-bottom: 20px; color: #333; }}
        .day-number {{ margin-bottom: 2px; }}
        .name-day {{ margin-bottom: 4px; opacity: 0.8; }}
        .events {{ display: flex; flex-direction: column; gap: 2px; }}
        .event {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .other-month {{ background: #f5f5f5 !important; }}
        .weekend .day-number {{ color: #CC0000; }}
        @media print {{
            body {{ margin: 0; background: white; }}
            .calendar {{ box-shadow: none; }}
        }}
    </style>
</head>
<body>
    <div class="month-header">{month_name} {self.cal_year.year}</div>
    <table class="calendar">
        <thead><tr>{day_headers}</tr></thead>
        <tbody>
            {''.join(weeks_html)}
        </tbody>
    </table>
</body>
</html>"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return True
    
    def export_all_months(self, output_dir: str) -> List[str]:
        """Export all 12 months to HTML files."""
        os.makedirs(output_dir, exist_ok=True)
        saved_files = []
        
        for month in range(1, 13):
            # Use language-aware month name for filename
            month_name = self.cal_year.get_month_name(month)
            # Sanitize filename
            safe_name = month_name.replace(' ', '_').replace('/', '_')
            filename = f"{self.cal_year.year}-{month:02d}_{safe_name}.html"
            filepath = os.path.join(output_dir, filename)
            if self.export_month(month, filepath):
                saved_files.append(filepath)
        
        return saved_files


def export_calendar_html(cal_year: CalendarYear, output_dir: str) -> List[str]:
    """Convenience function to export all months to HTML."""
    exporter = HTMLExporter(cal_year)
    return exporter.export_all_months(output_dir)