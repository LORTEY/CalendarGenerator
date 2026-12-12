"""Core data models for the calendar application."""
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any
from enum import Enum
import json
from datetime import date


class DayOfWeek(Enum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


class Language(Enum):
    ENGLISH = "en"
    POLISH = "pl"


class AbbreviationLevel(Enum):
    FULL = 0      # Full name: "January", "Monday"
    SHORT = 1     # Short: "Jan", "Mon"
    MINIMAL = 2   # Minimal: "J", "M"


class CellElement(Enum):
    """Elements that can be arranged in a cell."""
    DAY_NUMBER = "day_number"
    NAME_DAY = "name_day"
    EVENTS = "events"
    ICON = "icon"


class IconPlacement(Enum):
    """Where icons should appear."""
    NONE = "none"                    # No icons anywhere
    CELL_ONLY = "cell_only"          # Only the cell icon (corner badge)
    EVENTS_ONLY = "events_only"      # Only inline with events
    BOTH = "both"                    # Both cell icon and event icons
    CELL_AND_FIRST_EVENT = "cell_and_first_event"  # Cell icon + first event only


# Default layouts for different contexts
DEFAULT_GLOBAL_LAYOUT = [
    CellElement.DAY_NUMBER,
    CellElement.NAME_DAY,
    CellElement.EVENTS,
    CellElement.ICON
]

# Polish month and day names
POLISH_MONTHS = {
    1: "Styczeń", 2: "Luty", 3: "Marzec", 4: "Kwiecień",
    5: "Maj", 6: "Czerwiec", 7: "Lipiec", 8: "Sierpień",
    9: "Wrzesień", 10: "Październik", 11: "Listopad", 12: "Grudzień"
}

POLISH_MONTHS_SHORT = {
    1: "Sty", 2: "Lut", 3: "Mar", 4: "Kwi",
    5: "Maj", 6: "Cze", 7: "Lip", 8: "Sie",
    9: "Wrz", 10: "Paź", 11: "Lis", 12: "Gru"
}

POLISH_MONTHS_MINIMAL = {
    1: "S", 2: "L", 3: "M", 4: "K",
    5: "M", 6: "C", 7: "L", 8: "S",
    9: "W", 10: "P", 11: "L", 12: "G"
}

POLISH_DAYS = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek", "Sobota", "Niedziela"]
POLISH_DAYS_SHORT = ["Pon", "Wto", "Śro", "Czw", "Pią", "Sob", "Nie"]
POLISH_DAYS_MINIMAL = ["P", "W", "Ś", "C", "P", "S", "N"]

ENGLISH_MONTHS = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December"
}

ENGLISH_MONTHS_SHORT = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
    9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
}

ENGLISH_MONTHS_MINIMAL = {
    1: "J", 2: "F", 3: "M", 4: "A",
    5: "M", 6: "J", 7: "J", 8: "A",
    9: "S", 10: "O", 11: "N", 12: "D"
}

ENGLISH_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
ENGLISH_DAYS_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
ENGLISH_DAYS_MINIMAL = ["M", "T", "W", "T", "F", "S", "S"]


@dataclass
class FontStyle:
    """Font styling configuration."""
    family: str = "DejaVu Sans"
    size: int = 10
    color: str = "#000000"
    bold: bool = False
    italic: bool = False

    def to_dict(self) -> dict:
        return {
            "family": self.family,
            "size": self.size,
            "color": self.color,
            "bold": self.bold,
            "italic": self.italic
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'FontStyle':
        return cls(
            family=data.get("family", "DejaVu Sans"),
            size=data.get("size", 10),
            color=data.get("color", "#000000"),
            bold=data.get("bold", False),
            italic=data.get("italic", False)
        )

    def to_css(self) -> str:
        """Convert to CSS font string."""
        style = []
        if self.italic:
            style.append("italic")
        if self.bold:
            style.append("bold")
        style.append(f"{self.size}px")
        style.append(self.family)
        return " ".join(style)


class LayoutMode(Enum):
    """Layout mode: linear (vertical stack) or 2D grid positioning."""
    LINEAR = "linear"      # Traditional vertical stacking
    GRID_2D = "grid_2d"    # 2D grid with explicit positions


class ElementPosition(Enum):
    """Predefined positions for 2D layout."""
    TOP_LEFT = "top_left"
    TOP_CENTER = "top_center"
    TOP_RIGHT = "top_right"
    MIDDLE_LEFT = "middle_left"
    MIDDLE_CENTER = "middle_center"
    MIDDLE_RIGHT = "middle_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_CENTER = "bottom_center"
    BOTTOM_RIGHT = "bottom_right"
    CUSTOM = "custom"


@dataclass
class ElementPlacement:
    """Placement of a single element in 2D layout."""
    element: CellElement
    position: ElementPosition = ElementPosition.CUSTOM
    # Custom coordinates (0-1 relative to cell)
    x: float = 0.0
    y: float = 0.0
    # Alignment within the position
    align_x: str = "left"   # left, center, right
    align_y: str = "top"    # top, center, bottom
    # Size constraints
    max_width_pct: float = 1.0  # Percentage of cell width
    max_height_pct: float = 1.0 # Percentage of cell height
    visible: bool = True

    def to_dict(self) -> dict:
        return {
            "element": self.element.value,
            "position": self.position.value,
            "x": self.x,
            "y": self.y,
            "align_x": self.align_x,
            "align_y": self.align_y,
            "max_width_pct": self.max_width_pct,
            "max_height_pct": self.max_height_pct,
            "visible": self.visible
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ElementPlacement':
        return cls(
            element=CellElement(data.get("element", "day_number")),
            position=ElementPosition(data.get("position", "custom")),
            x=data.get("x", 0.0),
            y=data.get("y", 0.0),
            align_x=data.get("align_x", "left"),
            align_y=data.get("align_y", "top"),
            max_width_pct=data.get("max_width_pct", 1.0),
            max_height_pct=data.get("max_height_pct", 1.0),
            visible=data.get("visible", True)
        )


# Default 2D placements for common layouts
DEFAULT_2D_PLACEMENTS = [
    ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top"),
    ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.15),
    ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.3),
    ElementPlacement(element=CellElement.ICON, position=ElementPosition.TOP_RIGHT, align_x="right", align_y="top"),
]


@dataclass
class CellLayout:
    """Configuration for arranging elements within a cell."""
    # Layout mode
    mode: LayoutMode = LayoutMode.LINEAR
    
    # Linear mode: Order of elements from top to bottom
    element_order: List[CellElement] = field(default_factory=lambda: DEFAULT_GLOBAL_LAYOUT.copy())
    
    # Spacing between elements (in pixels)
    spacing: int = 2
    
    # Padding inside cell
    padding: int = 5
    
    # Alignment of elements: "left", "center", "right"
    alignment: str = "left"
    
    # Whether to show each element type
    show_day_number: bool = True
    show_name_day: bool = True
    show_events: bool = True
    show_icon: bool = True
    
    # 2D Grid mode: explicit placements
    placements: List[ElementPlacement] = field(default_factory=lambda: DEFAULT_2D_PLACEMENTS.copy())

    def to_dict(self) -> dict:
        return {
            "mode": self.mode.value,
            "element_order": [e.value for e in self.element_order],
            "spacing": self.spacing,
            "padding": self.padding,
            "alignment": self.alignment,
            "show_day_number": self.show_day_number,
            "show_name_day": self.show_name_day,
            "show_events": self.show_events,
            "show_icon": self.show_icon,
            "placements": [p.to_dict() for p in self.placements]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'CellLayout':
        return cls(
            mode=LayoutMode(data.get("mode", "linear")),
            element_order=[CellElement(e) for e in data.get("element_order", [e.value for e in DEFAULT_GLOBAL_LAYOUT])],
            spacing=data.get("spacing", 2),
            padding=data.get("padding", 5),
            alignment=data.get("alignment", "left"),
            show_day_number=data.get("show_day_number", True),
            show_name_day=data.get("show_name_day", True),
            show_events=data.get("show_events", True),
            show_icon=data.get("show_icon", True),
            placements=[ElementPlacement.from_dict(p) for p in data.get("placements", [p.to_dict() for p in DEFAULT_2D_PLACEMENTS])]
        )


@dataclass
class CellStyle:
    """Styling for a single day cell."""
    # Background
    bg_color: str = "#FFFFFF"
    weekend_bg_color: str = "#F0F0F0"
    
    # Day number styling
    day_number_font: FontStyle = field(default_factory=FontStyle)
    
    # Name day styling
    name_day_font: FontStyle = field(default_factory=lambda: FontStyle(size=8, color="#666666"))
    
    # Event styling
    event_font: FontStyle = field(default_factory=lambda: FontStyle(size=8, color="#333333"))
    
    # Icon/badge
    icon: str = ""
    icon_size: int = 16
    icon_font: FontStyle = field(default_factory=lambda: FontStyle(family="JetBrainsMono Nerd Font", size=16, color="#666666"))
    icon_placement: IconPlacement = IconPlacement.BOTH
    
    # Border
    border_color: str = "#CCCCCC"
    border_width: int = 1
    
    # Layout configuration
    layout: CellLayout = field(default_factory=CellLayout)

    def to_dict(self) -> dict:
        return {
            "bg_color": self.bg_color,
            "weekend_bg_color": self.weekend_bg_color,
            "day_number_font": self.day_number_font.to_dict(),
            "name_day_font": self.name_day_font.to_dict(),
            "event_font": self.event_font.to_dict(),
            "icon": self.icon,
            "icon_size": self.icon_size,
            "icon_font": self.icon_font.to_dict(),
            "icon_placement": self.icon_placement.value,
            "border_color": self.border_color,
            "border_width": self.border_width,
            "layout": self.layout.to_dict()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'CellStyle':
        return cls(
            bg_color=data.get("bg_color", "#FFFFFF"),
            weekend_bg_color=data.get("weekend_bg_color", "#F0F0F0"),
            day_number_font=FontStyle.from_dict(data.get("day_number_font", {})),
            name_day_font=FontStyle.from_dict(data.get("name_day_font", {})),
            event_font=FontStyle.from_dict(data.get("event_font", {})),
            icon=data.get("icon", ""),
            icon_size=data.get("icon_size", 16),
            icon_font=FontStyle.from_dict(data.get("icon_font", {"family": "JetBrainsMono Nerd Font", "size": 16, "color": "#666666"})),
            icon_placement=IconPlacement(data.get("icon_placement", "both")),
            border_color=data.get("border_color", "#CCCCCC"),
            border_width=data.get("border_width", 1),
            layout=CellLayout.from_dict(data.get("layout", {}))
        )


@dataclass
class Category:
    """Event category with full styling."""
    name: str
    color: str = "#FF6B6B"
    bg_color: str = "#FFF0F0"
    font: FontStyle = field(default_factory=lambda: FontStyle(size=8, color="#CC0000", bold=True))
    icon: str = ""
    
    # Full cell style for this category (overrides global)
    style: Optional[CellStyle] = None
    
    # Category-specific layout (overrides global) - deprecated, use style.layout instead
    layout: Optional[CellLayout] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "color": self.color,
            "bg_color": self.bg_color,
            "font": self.font.to_dict(),
            "icon": self.icon,
            "style": self.style.to_dict() if self.style else None,
            "layout": self.layout.to_dict() if self.layout else None
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Category':
        return cls(
            name=data.get("name", ""),
            color=data.get("color", "#FF6B6B"),
            bg_color=data.get("bg_color", "#FFF0F0"),
            font=FontStyle.from_dict(data.get("font", {})),
            icon=data.get("icon", ""),
            style=CellStyle.from_dict(data["style"]) if data.get("style") else None,
            layout=CellLayout.from_dict(data["layout"]) if data.get("layout") else None
        )
    
    def get_effective_style(self, base_style: CellStyle) -> CellStyle:
        """Get effective style merging base with category style."""
        if not self.style:
            return base_style
        
        # Merge category style with base
        merged = CellStyle.from_dict(base_style.to_dict())
        cat_style = self.style
        
        # Override only non-None values from category
        if cat_style.bg_color != "#FFFFFF":
            merged.bg_color = cat_style.bg_color
        if cat_style.weekend_bg_color != "#F0F0F0":
            merged.weekend_bg_color = cat_style.weekend_bg_color
        # Fonts
        merged.day_number_font = cat_style.day_number_font
        merged.name_day_font = cat_style.name_day_font
        merged.event_font = cat_style.event_font
        # Icon
        if cat_style.icon:
            merged.icon = cat_style.icon
        if cat_style.icon_size != 16:
            merged.icon_size = cat_style.icon_size
        merged.icon_font = cat_style.icon_font
        merged.icon_placement = cat_style.icon_placement
        # Border
        if cat_style.border_color != "#CCCCCC":
            merged.border_color = cat_style.border_color
        if cat_style.border_width != 1:
            merged.border_width = cat_style.border_width
        # Layout
        merged.layout = cat_style.layout
        
        return merged


@dataclass
class DayEvent:
    """An event on a specific day."""
    name: str
    category: str = ""
    custom_style: Optional[CellStyle] = None
    icon: str = ""
    
    # Event-specific layout override
    layout: Optional[CellLayout] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "category": self.category,
            "custom_style": self.custom_style.to_dict() if self.custom_style else None,
            "icon": self.icon,
            "layout": self.layout.to_dict() if self.layout else None
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'DayEvent':
        return cls(
            name=data.get("name", ""),
            category=data.get("category", ""),
            custom_style=CellStyle.from_dict(data["custom_style"]) if data.get("custom_style") else None,
            icon=data.get("icon", ""),
            layout=CellLayout.from_dict(data["layout"]) if data.get("layout") else None
        )


@dataclass
class DayCell:
    """Represents a single day cell in the calendar."""
    date: date
    day_number: int
    is_weekend: bool = False
    is_current_month: bool = True
    name_day: str = ""
    events: List[DayEvent] = field(default_factory=list)
    custom_style: Optional[CellStyle] = None
    
    # Cell-specific layout override
    layout: Optional[CellLayout] = None

    def get_effective_style(self, default_style: CellStyle, weekend_style: CellStyle, 
                            categories: Dict[str, Category]) -> CellStyle:
        """Get the effective style for this cell, merging defaults, category styles, and custom."""
        if self.custom_style:
            return self.custom_style
        
        # Start with base style (weekend or weekday)
        base = weekend_style if self.is_weekend else default_style
        
        # If there are categorized events, apply first category's style
        if self.events and self.events[0].category:
            cat = categories.get(self.events[0].category)
            if cat:
                return cat.get_effective_style(base)
        
        return base

    def get_effective_layout(self, default_layout: CellLayout, weekend_style: CellStyle,
                             categories: Dict[str, Category]) -> CellLayout:
        """Get the effective layout for this cell."""
        # Priority: cell custom > event > category > global
        if self.layout:
            return self.layout
        
        # Check events for layout
        for event in self.events:
            if event.layout:
                return event.layout
        
        # Check category layout (from style.layout)
        if self.events and self.events[0].category:
            cat = categories.get(self.events[0].category)
            if cat and cat.style and cat.style.layout:
                return cat.style.layout
            # Fallback to deprecated layout field
            if cat and cat.layout:
                return cat.layout
        
        return default_layout

    def to_dict(self) -> dict:
        return {
            "date": self.date.isoformat(),
            "day_number": self.day_number,
            "is_weekend": self.is_weekend,
            "is_current_month": self.is_current_month,
            "name_day": self.name_day,
            "events": [e.to_dict() for e in self.events],
            "custom_style": self.custom_style.to_dict() if self.custom_style else None,
            "layout": self.layout.to_dict() if self.layout else None
        }

    @classmethod
    def from_dict(cls, data: dict, categories: Dict[str, Category] = None) -> 'DayCell':
        events = [DayEvent.from_dict(e) for e in data.get("events", [])]
        return cls(
            date=date.fromisoformat(data["date"]),
            day_number=data["day_number"],
            is_weekend=data.get("is_weekend", False),
            is_current_month=data.get("is_current_month", True),
            name_day=data.get("name_day", ""),
            events=events,
            custom_style=CellStyle.from_dict(data["custom_style"]) if data.get("custom_style") else None,
            layout=CellLayout.from_dict(data["layout"]) if data.get("layout") else None
        )


@dataclass
class MonthData:
    """Data for a single month."""
    year: int
    month: int
    cells: List[List[DayCell]] = field(default_factory=list)  # Weeks x Days
    name_days: Dict[int, str] = field(default_factory=dict)  # day -> name

    @property
    def month_name(self) -> str:
        import calendar
        return calendar.month_name[self.month]

    def to_dict(self) -> dict:
        return {
            "year": self.year,
            "month": self.month,
            "cells": [[c.to_dict() for c in week] for week in self.cells],
            "name_days": {str(k): v for k, v in self.name_days.items()}
        }

    @classmethod
    def from_dict(cls, data: dict, categories: Dict[str, Category] = None) -> 'MonthData':
        cells = []
        for week_data in data.get("cells", []):
            week = [DayCell.from_dict(c, categories) for c in week_data]
            cells.append(week)
        return cls(
            year=data["year"],
            month=data["month"],
            cells=cells,
            name_days={int(k): v for k, v in data.get("name_days", {}).items()}
        )


@dataclass
class CalendarYear:
    """Complete calendar data for a year."""
    year: int
    months: Dict[int, MonthData] = field(default_factory=dict)
    categories: Dict[str, Category] = field(default_factory=dict)
    global_cell_width: int = 120
    global_cell_height: int = 100
    weekend_colors: Dict[str, str] = field(default_factory=lambda: {
        "saturday": "#E8F0FE",
        "sunday": "#FCE8E8"
    })
    default_weekday_style: CellStyle = field(default_factory=CellStyle)
    default_weekend_style: CellStyle = field(default_factory=lambda: CellStyle(
        bg_color="#F0F0F0",
        weekend_bg_color="#E8E8E8"
    ))
    
    # Language and localization settings
    language: Language = Language.ENGLISH
    month_abbreviation: AbbreviationLevel = AbbreviationLevel.FULL
    day_abbreviation: AbbreviationLevel = AbbreviationLevel.SHORT
    
    # Global layout configuration
    global_layout: CellLayout = field(default_factory=CellLayout)

    def get_month(self, month: int) -> MonthData:
        if month not in self.months:
            self.months[month] = MonthData(self.year, month)
        return self.months[month]

    def get_month_name(self, month: int) -> str:
        """Get month name based on current language and abbreviation settings."""
        if self.language == Language.POLISH:
            if self.month_abbreviation == AbbreviationLevel.FULL:
                return POLISH_MONTHS.get(month, f"Month {month}")
            elif self.month_abbreviation == AbbreviationLevel.SHORT:
                return POLISH_MONTHS_SHORT.get(month, f"M{month}")
            else:
                return POLISH_MONTHS_MINIMAL.get(month, f"{month}")
        else:
            if self.month_abbreviation == AbbreviationLevel.FULL:
                return ENGLISH_MONTHS.get(month, f"Month {month}")
            elif self.month_abbreviation == AbbreviationLevel.SHORT:
                return ENGLISH_MONTHS_SHORT.get(month, f"M{month}")
            else:
                return ENGLISH_MONTHS_MINIMAL.get(month, f"{month}")

    def get_day_name(self, weekday: int) -> str:
        """Get day name based on current language and abbreviation settings.
        weekday: 0=Monday, 6=Sunday"""
        if self.language == Language.POLISH:
            if self.day_abbreviation == AbbreviationLevel.FULL:
                return POLISH_DAYS[weekday]
            elif self.day_abbreviation == AbbreviationLevel.SHORT:
                return POLISH_DAYS_SHORT[weekday]
            else:
                return POLISH_DAYS_MINIMAL[weekday]
        else:
            if self.day_abbreviation == AbbreviationLevel.FULL:
                return ENGLISH_DAYS[weekday]
            elif self.day_abbreviation == AbbreviationLevel.SHORT:
                return ENGLISH_DAYS_SHORT[weekday]
            else:
                return ENGLISH_DAYS_MINIMAL[weekday]

    def to_dict(self) -> dict:
        return {
            "year": self.year,
            "months": {str(k): v.to_dict() for k, v in self.months.items()},
            "categories": {k: v.to_dict() for k, v in self.categories.items()},
            "global_cell_width": self.global_cell_width,
            "global_cell_height": self.global_cell_height,
            "weekend_colors": self.weekend_colors,
            "default_weekday_style": self.default_weekday_style.to_dict(),
            "default_weekend_style": self.default_weekend_style.to_dict(),
            "language": self.language.value,
            "month_abbreviation": self.month_abbreviation.value,
            "day_abbreviation": self.day_abbreviation.value,
            "global_layout": self.global_layout.to_dict()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'CalendarYear':
        categories = {k: Category.from_dict(v) for k, v in data.get("categories", {}).items()}
        months = {int(k): MonthData.from_dict(v, categories) for k, v in data.get("months", {}).items()}
        return cls(
            year=data["year"],
            months=months,
            categories=categories,
            global_cell_width=data.get("global_cell_width", 120),
            global_cell_height=data.get("global_cell_height", 100),
            weekend_colors=data.get("weekend_colors", {"saturday": "#E8F0FE", "sunday": "#FCE8E8"}),
            default_weekday_style=CellStyle.from_dict(data.get("default_weekday_style", {})),
            default_weekend_style=CellStyle.from_dict(data.get("default_weekend_style", {})),
            language=Language(data.get("language", "en")),
            month_abbreviation=AbbreviationLevel(data.get("month_abbreviation", 0)),
            day_abbreviation=AbbreviationLevel(data.get("day_abbreviation", 1)),
            global_layout=CellLayout.from_dict(data.get("global_layout", {}))
        )


# Default Polish name days (can be extended)
DEFAULT_NAME_DAYS = {
    1: {1: "Marysia", 2: "Bazyl", 3: "Genowefa", 4: "Radosław", 5: "Emilia", 6: "Kazimierz", 7: "Rajmund",
        8: "Severyn", 9: "Julian", 10: "Grzegorz", 11: "Włodzimierz", 12: "Arkadiusz", 13: "Weronika",
        14: "Feliks", 15: "Paweł", 16: "Marcel", 17: "Antoni", 18: "Liber", 19: "Marcin", 20: "Fabian",
        21: "Agnieszka", 22: "Wincenty", 23: "Emeryk", 24: "Franciszek", 25: "Paweł", 26: "Wanda",
        27: "Aniela", 28: "Zdzisław", 29: "Franciszek", 30: "Martyna", 31: "Ignacy"},
    2: {1: "Ignacy", 2: "Maria", 3: "Błażej", 4: "Andrzej", 5: "Agata", 6: "Dorota", 7: "Ryszard",
        8: "Jerzy", 9: "Marek", 10: "Elwira", 11: "Berenika", 12: "Eulalia", 13: "Grzegorz",
        14: "Walenty", 15: "Georg", 16: "Julianna", 17: "Aleksandra", 18: "Klaudia", 19: "Konrad",
        20: "Leon", 21: "Piotr", 22: "Margaret", 23: "Rafał", 24: "Szymon", 25: "Szczepan",
        26: "Aleksander", 27: "Gabriel", 28: "Roman", 29: "Róża"},
    3: {1: "Albina", 2: "Adrian", 3: "Kunegunda", 4: "Adrian", 5: "Oliwia", 6: "Rozalia", 7: "Perpetua",
        8: "Jan", 9: "Franciszka", 10: "Kazimierz", 11: "Konstanty", 12: "Paweł", 13: "Krystyna",
        14: "Matylda", 15: "Longina", 16: "Herbert", 17: "Gertruda", 18: "Edward", 19: "Józef",
        20: "Klaudia", 21: "Benedykt", 22: "Beniamin", 23: "Rafał", 24: "Gabriel", 25: "Anna",
        26: "Brajan", 27: "Zofia", 28: "Kazimierz", 29: "Grzegorz", 30: "Leon", 31: "Balbina"},
    4: {1: "Hugo", 2: "Franciszek", 3: "Benedykt", 4: "Izydor", 5: "Ireneusz", 6: "Marcel", 7: "Herman",
        8: "Redempta", 9: "Marek", 10: "Ezechiel", 11: "Leon", 12: "Juliusz", 13: "Martin",
        14: "Izydor", 15: "Anastazja", 16: "Bernadeta", 17: "Anicet", 18: "Gaja", 19: "Leo",
        20: "Marianna", 21: "Anselm", 22: "Cezary", 23: "Wojciech", 24: "Fidel", 25: "Marek",
        26: "Klemens", 27: "Zita", 28: "Walerian", 29: "Katarzyna", 30: "Piotr"},
    5: {1: "Józef", 2: "Bolesław", 3: "Maria", 4: "Florian", 5: "Gotfryd", 6: "Przybysław", 7: "Stanisław",
        8: "Stanisław", 9: "Beata", 10: "Gordian", 11: "Antoni", 12: "Pancracj", 13: "Serwacy",
        14: "Bonifacy", 15: "Izydor", 16: "Andrzej", 17: "Paschal", 18: "Jan", 19: "Piotr",
        20: "Bernardin", 21: "Konstanty", 22: "Emilia", 23: "Dezydery", 24: "Joanna", 25: "Zofia",
        26: "Filip", 27: "Augustyn", 28: "Maria", 29: "Eleonora", 30: "Kamila", 31: "Petronela"},
    6: {1: "Konstanty", 2: "Eugeniusz", 3: "Kazimierz", 4: "Franciszek", 5: "Bonifacy", 6: "Norbert",
        7: "Robert", 8: "Medyk", 9: "Feliks", 10: "Bogumił", 11: "Barnaba", 12: "Antoni", 13: "Damian",
        14: "Eliza", 15: "Wita", 16: "Aurelia", 17: "Rafał", 18: "Elżbieta", 19: "Gerwazy",
        20: "Florentyn", 21: "Alojzy", 22: "Paulin", 23: "Walentyn", 24: "Jan", 25: "Wawrzyniec",
        26: "Jan", 27: "Cyril", 28: "Irena", 29: "Piotr", 30: "Jan"},
    7: {1: "Halina", 2: "Maria", 3: "Tomasz", 4: "Elżbieta", 5: "Antonina", 6: "Maria", 7: "Cyril",
        8: "Edgar", 9: "Weronika", 10: "Amalia", 11: "Benedykt", 12: "Paweł", 13: "Henryk",
        14: "Kamil", 15: "Henryk", 16: "Karmen", 17: "Aleksandra", 18: "Fryderyk", 19: "Wiktor",
        20: "Eliasz", 21: "Daniel", 22: "Maria", 23: "Kinga", 24: "Jan", 25: "Wojciech",
        26: "Anna", 27: "Lilia", 28: "Natalia", 29: "Marta", 30: "Julita", 31: "Ignacy"},
    8: {1: "Alfons", 2: "Euzebiusz", 3: "Lidia", 4: "Dominik", 5: "Maria", 6: "Cezary", 7: "Cajetan",
        8: "Dominik", 9: "Roman", 10: "Wojciech", 11: "Klaudia", 12: "Jane", 13: "Hipolit",
        14: "Euzebiusz", 15: "Maria", 16: "Roch", 17: "Jacek", 18: "Helena", 19: "Jan", 20: "Bernard",
        21: "Pio", 22: "Maria", 23: "Róża", 24: "Bartłomiej", 25: "Ludwik", 26: "Aleksander",
        27: "Monika", 28: "Augustyn", 29: "Jan", 30: "Róża", 31: "Ramon"},
    9: {1: "Bronisława", 2: "Stefan", 3: "Grzegorz", 4: "Rozalia", 5: "Wawrzyniec", 6: "Bertram",
        7: "Regina", 8: "Marek", 9: "Gaja", 10: "Mikołaj", 11: "Adrian", 12: "Maria", 13: "Marek",
        14: "Krystyna", 15: "Jolanta", 16: "Kornelia", 17: "Róża", 18: "Ryszard", 19: "Jan",
        20: "Eustachy", 21: "Mateusz", 22: "Marek", 23: "Tecla", 24: "Rafał", 25: "Zofia",
        26: "Nil", 27: "Wincenty", 28: "Wacław", 29: "Michał", 30: "Jerzy"},
    10: {1: "Remigiusz", 2: "Leokadia", 3: "Gerard", 4: "Franciszek", 5: "Maria", 6: "Bruno", 7: "Róża",
         8: "Sergiusz", 9: "Dionizy", 10: "Paweł", 11: "Borys", 12: "Maria", 13: "Edward",
         14: "Kalikst", 15: "Teresa", 16: "Jadwiga", 17: "Ignacy", 18: "Łukasz", 19: "Piotr",
         20: "Władysław", 21: "Urszula", 22: "Weronia", 23: "Jan", 24: "Rafał", 25: "Daria",
         26: "Ewa", 27: "Sabina", 28: "Judyta", 29: "Narcyz", 30: "Marcel", 31: "Wolfgang"},
    11: {1: "Wszystkich Świętych", 2: "Zofia", 3: "Hubert", 4: "Karol", 5: "Elżbieta", 6: "Leonard",
         7: "Ernesta", 8: "Bogumił", 9: "Teodor", 10: "Leon", 11: "Marcin", 12: "Renata",
         13: "Stanisław", 14: "Lubomir", 15: "Albert", 16: "Edmund", 17: "Grégorz", 18: "Roman",
         19: "Elżbieta", 20: "Edmund", 21: "Jan", 22: "Cecylia", 23: "Klemens", 24: "Flora",
         25: "Katarzyna", 26: "Konrad", 27: "Aleksander", 28: "Jakub", 29: "Saturnin", 30: "Andrzej"},
    12: {1: "Eligiusz", 2: "Bibiana", 3: "Franciszek", 4: "Barbara", 5: "Gerald", 6: "Nikodem",
         7: "Ambroży", 8: "Maria", 9: "Leokadia", 10: "Juliusz", 11: "Damas", 12: "Walentyna",
         13: "Lucja", 14: "Iwo", 15: "Waleria", 16: "Adelajda", 17: "Lazarz", 18: "Gracjan",
         19: "Urszula", 20: "Dominik", 21: "Piotr", 22: "Francisc", 23: "Jan", 24: "Adam i Ewa",
         25: "Boże Narodzenie", 26: "Święty Szczepan", 27: "Jan", 28: "Niemowlęta", 29: "Dawid",
         30: "Roger", 31: "Sylwester"}
}

# English name days (can be added)
ENGLISH_NAME_DAYS = {
    1: {1: "New Year", 6: "Epiphany"},
    2: {14: "Valentine's", 2: "Groundhog"},
    3: {17: "St. Patrick", 19: "St. Joseph"},
    4: {1: "April Fools", 22: "Earth Day"},
    5: {1: "May Day", 5: "Cinco de Mayo", 8: "VE Day"},
    6: {1: "Children's Day", 14: "Flag Day", 21: "Solstice"},
    7: {4: "Independence (US)", 14: "Bastille Day"},
    8: {15: "Assumption"},
    9: {1: "Labor Day (US)"},
    10: {31: "Halloween"},
    11: {1: "All Saints", 11: "Veterans/Remembrance"},
    12: {6: "St. Nicholas", 25: "Christmas", 31: "New Year's Eve"}
}