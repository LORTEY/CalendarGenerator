"""Custom GUI widgets for the calendar application."""
import tkinter as tk
from tkinter import ttk, colorchooser, font as tkfont
from typing import Callable, Optional, List, Dict, Any
from datetime import date

from calendar_app.core.models import (
    CellStyle, FontStyle, Category, DayEvent, 
    CellLayout, CellElement, Language, AbbreviationLevel, IconPlacement,
    LayoutMode, ElementPosition, ElementPlacement
)


class ColorButton(tk.Button):
    """Button that shows a color and opens color chooser on click."""
    
    def __init__(self, parent, color: str = "#FFFFFF", command: Callable = None, **kwargs):
        self.color = color
        self.command_callback = command
        super().__init__(parent, bg=color, width=3, height=1, command=self._choose_color, **kwargs)
    
    def _choose_color(self):
        color = colorchooser.askcolor(color=self.color, title="Choose Color")
        if color[1]:
            self.color = color[1]
            self.config(bg=self.color)
            if self.command_callback:
                self.command_callback(self.color)
    
    def get_color(self) -> str:
        return self.color
    
    def set_color(self, color: str):
        self.color = color
        self.config(bg=color)


class FontSelector(ttk.Frame):
    """Widget for selecting font family, size, weight, style, and color."""
    
    def __init__(self, parent, font_style: FontStyle = None, on_change: Callable = None, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_change = on_change
        self.font_style = font_style or FontStyle()
        
        # Font family
        ttk.Label(self, text="Font:").grid(row=0, column=0, sticky="w", padx=2, pady=2)
        self.family_var = tk.StringVar(value=self.font_style.family)
        self.family_combo = ttk.Combobox(self, textvariable=self.family_var, width=18)
        self.family_combo['values'] = self._get_available_fonts()
        self.family_combo.grid(row=0, column=1, sticky="ew", padx=2, pady=2)
        self.family_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        # Font size
        ttk.Label(self, text="Size:").grid(row=0, column=2, sticky="w", padx=2, pady=2)
        self.size_var = tk.IntVar(value=self.font_style.size)
        self.size_spin = ttk.Spinbox(self, from_=6, to=72, textvariable=self.size_var, width=5)
        self.size_spin.grid(row=0, column=3, sticky="ew", padx=2, pady=2)
        self.size_spin.bind('<KeyRelease>', self._on_change)
        
        # Font color
        ttk.Label(self, text="Color:").grid(row=0, column=4, sticky="w", padx=2, pady=2)
        self.color_btn = ColorButton(self, color=self.font_style.color, command=self._on_color_change)
        self.color_btn.grid(row=0, column=5, padx=2, pady=2)
        
        # Bold/Italic
        self.bold_var = tk.BooleanVar(value=self.font_style.bold)
        self.italic_var = tk.BooleanVar(value=self.font_style.italic)
        ttk.Checkbutton(self, text="Bold", variable=self.bold_var, command=self._on_change).grid(row=0, column=6, padx=2)
        ttk.Checkbutton(self, text="Italic", variable=self.italic_var, command=self._on_change).grid(row=0, column=7, padx=2)
        
        self.columnconfigure(1, weight=1)
    
    def _get_available_fonts(self) -> List[str]:
        """Get list of available system fonts."""
        try:
            families = list(tkfont.families())
            # Filter to common fonts, including Nerd Fonts
            preferred = [
                "JetBrainsMono Nerd Font", "JetBrainsMono Nerd Font Mono", "JetBrainsMono Nerd Font Propo",
                "JetBrainsMonoNL Nerd Font", "JetBrainsMonoNL Nerd Font Mono", "JetBrainsMonoNL Nerd Font Propo",
                "DejaVu Sans", "DejaVu Serif", "DejaVu Sans Mono", 
                "Liberation Sans", "Liberation Serif", "Liberation Mono",
                "Arial", "Helvetica", "Times New Roman", "Courier New",
                "Verdana", "Tahoma", "Georgia", "Trebuchet MS",
                "Noto Sans", "Noto Serif", "Noto Mono",
                "Fira Code", "Fira Sans", "Fira Mono",
                "Hack", "Source Code Pro", "Ubuntu Mono"
            ]
            result = [f for f in preferred if f in families]
            result.extend([f for f in families if f not in result])
            return result[:60]  # Limit for performance
        except:
            return ["DejaVu Sans", "Arial", "Helvetica", "Times New Roman", "JetBrainsMono Nerd Font"]
    
    def _on_change(self, event=None):
        if self.on_change:
            self.on_change(self.get_font_style())
    
    def _on_color_change(self, color: str):
        if self.on_change:
            self.on_change(self.get_font_style())
    
    def get_font_style(self) -> FontStyle:
        return FontStyle(
            family=self.family_var.get(),
            size=self.size_var.get(),
            color=self.color_btn.get_color(),
            bold=self.bold_var.get(),
            italic=self.italic_var.get()
        )
    
    def set_font_style(self, style: FontStyle):
        self.font_style = style
        self.family_var.set(style.family)
        self.size_var.set(style.size)
        self.color_btn.set_color(style.color)
        self.bold_var.set(style.bold)
        self.italic_var.set(style.italic)


class CellStyleEditor(ttk.LabelFrame):
    """Editor for cell style properties."""
    
    def __init__(self, parent, title: str, style: CellStyle = None, on_change: Callable = None, **kwargs):
        super().__init__(parent, text=title, **kwargs)
        self.on_change = on_change
        self.style = style or CellStyle()
        
        # Background color
        ttk.Label(self, text="Background:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.bg_color_btn = ColorButton(self, color=self.style.bg_color, command=self._on_change)
        self.bg_color_btn.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(self, text="Weekend BG:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
        self.weekend_bg_btn = ColorButton(self, color=self.style.weekend_bg_color, command=self._on_change)
        self.weekend_bg_btn.grid(row=0, column=3, padx=5, pady=2)
        
        # Border
        ttk.Label(self, text="Border:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.border_color_btn = ColorButton(self, color=self.style.border_color, command=self._on_change)
        self.border_color_btn.grid(row=1, column=1, padx=5, pady=2)
        
        self.border_width_var = tk.IntVar(value=self.style.border_width)
        ttk.Spinbox(self, from_=0, to=5, textvariable=self.border_width_var, width=5, command=self._on_change).grid(row=1, column=2, padx=5, pady=2)
        
        # Icon
        ttk.Label(self, text="Icon:").grid(row=1, column=3, sticky="w", padx=5, pady=2)
        self.icon_var = tk.StringVar(value=self.style.icon)
        ttk.Entry(self, textvariable=self.icon_var, width=10).grid(row=1, column=4, padx=5, pady=2)
        self.icon_var.trace_add('write', lambda *args: self._on_change())
        
        self.icon_size_var = tk.IntVar(value=self.style.icon_size)
        ttk.Spinbox(self, from_=8, to=48, textvariable=self.icon_size_var, width=5, command=self._on_change).grid(row=1, column=5, padx=5, pady=2)
        
        # Icon Placement
        ttk.Label(self, text="Icon Placement:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.icon_placement_var = tk.StringVar(value=self.style.icon_placement.value)
        icon_placement_combo = ttk.Combobox(self, textvariable=self.icon_placement_var, width=18, state="readonly")
        icon_placement_combo['values'] = [p.value for p in IconPlacement]
        icon_placement_combo.grid(row=2, column=1, columnspan=2, sticky="ew", padx=5, pady=2)
        icon_placement_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        # Icon Font
        ttk.Label(self, text="Icon Font:").grid(row=3, column=0, sticky="nw", padx=5, pady=5)
        self.icon_font = FontSelector(self, self.style.icon_font, self._on_change)
        self.icon_font.grid(row=3, column=1, columnspan=5, sticky="ew", padx=5, pady=2)
        
        # Font styles
        ttk.Label(self, text="Day Number:").grid(row=4, column=0, sticky="nw", padx=5, pady=5)
        self.day_font = FontSelector(self, self.style.day_number_font, self._on_change)
        self.day_font.grid(row=4, column=1, columnspan=5, sticky="ew", padx=5, pady=2)
        
        ttk.Label(self, text="Name Day:").grid(row=5, column=0, sticky="nw", padx=5, pady=5)
        self.name_font = FontSelector(self, self.style.name_day_font, self._on_change)
        self.name_font.grid(row=5, column=1, columnspan=5, sticky="ew", padx=5, pady=2)
        
        ttk.Label(self, text="Events:").grid(row=6, column=0, sticky="nw", padx=5, pady=5)
        self.event_font = FontSelector(self, self.style.event_font, self._on_change)
        self.event_font.grid(row=6, column=1, columnspan=5, sticky="ew", padx=5, pady=2)
        
        self.columnconfigure(1, weight=1)
    
    def _on_change(self, *args):
        if self.on_change:
            self.on_change(self.get_style())
    
    def get_style(self) -> CellStyle:
        return CellStyle(
            bg_color=self.bg_color_btn.get_color(),
            weekend_bg_color=self.weekend_bg_btn.get_color(),
            day_number_font=self.day_font.get_font_style(),
            name_day_font=self.name_font.get_font_style(),
            event_font=self.event_font.get_font_style(),
            icon=self.icon_var.get(),
            icon_size=self.icon_size_var.get(),
            icon_font=self.icon_font.get_font_style(),
            icon_placement=IconPlacement(self.icon_placement_var.get()),
            border_color=self.border_color_btn.get_color(),
            border_width=self.border_width_var.get()
        )
    
    def set_style(self, style: CellStyle):
        self.style = style
        self.bg_color_btn.set_color(style.bg_color)
        self.weekend_bg_btn.set_color(style.weekend_bg_color)
        self.border_color_btn.set_color(style.border_color)
        self.border_width_var.set(style.border_width)
        self.icon_var.set(style.icon)
        self.icon_size_var.set(style.icon_size)
        self.icon_placement_var.set(style.icon_placement.value)
        self.icon_font.set_font_style(style.icon_font)
        self.day_font.set_font_style(style.day_number_font)
        self.name_font.set_font_style(style.name_day_font)
        self.event_font.set_font_style(style.event_font)


class CategoryEditor(ttk.LabelFrame):
    """Editor for event categories."""
    
    def __init__(self, parent, categories: Dict[str, Category], on_change: Callable = None, **kwargs):
        super().__init__(parent, text="Categories", **kwargs)
        self.categories = categories
        self.on_change = on_change
        self.selected_category: Optional[str] = None
        
        # Category list
        list_frame = ttk.Frame(self)
        list_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(list_frame, text="Categories:").pack(side="left")
        self.cat_listbox = tk.Listbox(list_frame, height=6, exportselection=False)
        self.cat_listbox.pack(side="left", fill="x", expand=True, padx=5)
        self.cat_listbox.bind('<<ListboxSelect>>', self._on_select)
        
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side="left", fill="y")
        ttk.Button(btn_frame, text="Add", command=self._add_category).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Remove", command=self._remove_category).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Duplicate", command=self._duplicate_category).pack(fill="x", pady=2)
        
        # Category properties
        prop_frame = ttk.LabelFrame(self, text="Category Properties")
        prop_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(prop_frame, text="Name:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(prop_frame, textvariable=self.name_var, width=20)
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        self.name_var.trace_add('write', lambda *args: self._on_prop_change())
        
        ttk.Label(prop_frame, text="Color:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
        self.color_btn = ColorButton(prop_frame, color="#FF6B6B", command=self._on_prop_change)
        self.color_btn.grid(row=0, column=3, padx=5, pady=2)
        
        ttk.Label(prop_frame, text="BG Color:").grid(row=0, column=4, sticky="w", padx=5, pady=2)
        self.bg_color_btn = ColorButton(prop_frame, color="#FFF0F0", command=self._on_prop_change)
        self.bg_color_btn.grid(row=0, column=5, padx=5, pady=2)
        
        ttk.Label(prop_frame, text="Icon:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.icon_var = tk.StringVar()
        ttk.Entry(prop_frame, textvariable=self.icon_var, width=10).grid(row=1, column=1, padx=5, pady=2)
        self.icon_var.trace_add('write', lambda *args: self._on_prop_change())
        
        # Category font
        self.font_selector = FontSelector(prop_frame, FontStyle(size=8, color="#CC0000", bold=True), self._on_prop_change)
        self.font_selector.grid(row=2, column=0, columnspan=6, sticky="ew", padx=5, pady=5)
        
        prop_frame.columnconfigure(1, weight=1)
        
        self._refresh_list()
    
    def _refresh_list(self):
        self.cat_listbox.delete(0, tk.END)
        for name in sorted(self.categories.keys()):
            self.cat_listbox.insert(tk.END, name)
    
    def _on_select(self, event):
        selection = self.cat_listbox.curselection()
        if selection:
            self.selected_category = self.cat_listbox.get(selection[0])
            cat = self.categories[self.selected_category]
            self.name_var.set(cat.name)
            self.color_btn.set_color(cat.color)
            self.bg_color_btn.set_color(cat.bg_color)
            self.icon_var.set(cat.icon)
            self.font_selector.set_font_style(cat.font)
    
    def _add_category(self):
        name = f"Category{len(self.categories) + 1}"
        while name in self.categories:
            name = f"Category{len(self.categories) + 1}"
        cat = Category(name=name)
        self.categories[name] = cat
        self._refresh_list()
        # Select new category
        idx = sorted(self.categories.keys()).index(name)
        self.cat_listbox.selection_clear(0, tk.END)
        self.cat_listbox.selection_set(idx)
        self._on_select(None)
        if self.on_change:
            self.on_change()
    
    def _remove_category(self):
        if self.selected_category and self.selected_category in self.categories:
            del self.categories[self.selected_category]
            self.selected_category = None
            self._refresh_list()
            self.name_var.set("")
            self.color_btn.set_color("#FF6B6B")
            self.bg_color_btn.set_color("#FFF0F0")
            self.icon_var.set("")
            self.font_selector.set_font_style(FontStyle(size=8, color="#CC0000", bold=True))
            if self.on_change:
                self.on_change()
    
    def _duplicate_category(self):
        if self.selected_category and self.selected_category in self.categories:
            cat = self.categories[self.selected_category]
            new_name = f"{cat.name} (copy)"
            while new_name in self.categories:
                new_name = f"{new_name} (copy)"
            new_cat = Category(
                name=new_name,
                color=cat.color,
                bg_color=cat.bg_color,
                font=FontStyle.from_dict(cat.font.to_dict()),
                icon=cat.icon
            )
            self.categories[new_name] = new_cat
            self._refresh_list()
            if self.on_change:
                self.on_change()
    
    def _on_prop_change(self, *args):
        if self.selected_category and self.selected_category in self.categories:
            cat = self.categories[self.selected_category]
            old_name = cat.name
            new_name = self.name_var.get().strip()
            
            if new_name and new_name != old_name:
                if new_name in self.categories:
                    return  # Don't allow duplicate names
                del self.categories[old_name]
                cat.name = new_name
                self.categories[new_name] = cat
                self.selected_category = new_name
                self._refresh_list()
            
            cat.color = self.color_btn.get_color()
            cat.bg_color = self.bg_color_btn.get_color()
            cat.icon = self.icon_var.get()
            cat.font = self.font_selector.get_font_style()
            
            if self.on_change:
                self.on_change()


class MonthCanvas(tk.Canvas):
    """Canvas widget for displaying a single month calendar."""
    
    def __init__(self, parent, month_data, cal_year, cell_width=120, cell_height=100, **kwargs):
        super().__init__(parent, **kwargs)
        self.month_data = month_data
        self.cal_year = cal_year
        self.cell_width = cell_width
        self.cell_height = cell_height
        self.selected_cell: Optional[tuple] = None  # (week_idx, day_idx)
        
        self.bind('<Button-1>', self._on_click)
        self.bind('<Double-Button-1>', self._on_double_click)
        self.bind('<Configure>', self._on_resize)
        
        # Enable scrolling
        self.scrollregion = (0, 0, 7 * cell_width, 6 * cell_height + 80)
        self.config(scrollregion=self.scrollregion)
    
    def _on_resize(self, event):
        # Update scrollregion based on content
        if self.month_data is None:
            return
        weeks = len(self.month_data.cells)
        width = 7 * self.cell_width
        height = 80 + weeks * self.cell_height
        self.config(scrollregion=(0, 0, width, height))
    
    def _on_click(self, event):
        # Convert canvas coordinates to cell coordinates
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)
        
        week_idx = int((y - 80) // self.cell_height)
        day_idx = int(x // self.cell_width)
        
        if 0 <= week_idx < len(self.month_data.cells) and 0 <= day_idx < 7:
            self.selected_cell = (week_idx, day_idx)
            self.draw()
            self.event_generate('<<CellSelected>>', x=week_idx, y=day_idx)
    
    def _on_double_click(self, event):
        if self.selected_cell:
            self.event_generate('<<CellDoubleClick>>', 
                              x=self.selected_cell[0], y=self.selected_cell[1])
    
    def draw(self):
        self.delete("all")
        
        if not self.month_data:
            return
        
        weeks = len(self.month_data.cells)
        cw = self.cell_width
        ch = self.cell_height
        
        # Month header
        header_text = f"{self.month_data.month_name} {self.cal_year.year}"
        self.create_text(7 * cw // 2, 25, text=header_text, font=("DejaVu Sans", 18, "bold"), fill="#333")
        
        # Day headers
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, name in enumerate(day_names):
            x = i * cw + cw // 2
            y = 55
            color = "#CC0000" if i >= 5 else "#333333"
            self.create_text(x, y, text=name, font=("DejaVu Sans", 10, "bold"), fill=color)
        
        # Horizontal line
        self.create_line(0, 70, 7 * cw, 70, fill="#CCC")
        
        # Cells
        for week_idx, week in enumerate(self.month_data.cells):
            for day_idx, cell in enumerate(week):
                x = day_idx * cw
                y = 80 + week_idx * ch
                
                self._draw_cell(cell, x, y, cw, ch, week_idx, day_idx)
    
    def _draw_cell(self, cell, x: int, y: int, w: int, h: int, week_idx: int, day_idx: int):
        # Determine style
        weekday_style = self.cal_year.default_weekday_style
        weekend_style = self.cal_year.default_weekend_style
        style = cell.get_effective_style(weekday_style, weekend_style, self.cal_year.categories)
        
        # Background
        bg_color = style.bg_color if cell.is_current_month else "#F5F5F5"
        if cell.is_weekend and cell.is_current_month:
            bg_color = style.weekend_bg_color
        
        # Selection highlight
        outline = "#CCCCCC"
        outline_width = 1
        if self.selected_cell == (week_idx, day_idx):
            outline = "#0078D7"
            outline_width = 3
        
        self.create_rectangle(x, y, x + w, y + h, fill=bg_color, outline=outline, width=outline_width)
        
        if not cell.is_current_month:
            return
        
        padding = 5
        cx = x + padding
        cy = y + padding
        content_w = w - 2 * padding
        
        # Day number
        day_font = (style.day_number_font.family, style.day_number_font.size, 
                   "bold" if style.day_number_font.bold else "",
                   "italic" if style.day_number_font.italic else "")
        day_font = tuple(f for f in day_font if f)
        self.create_text(cx, cy, text=str(cell.day_number), font=day_font, 
                        fill=style.day_number_font.color, anchor="nw")
        
        # Name day
        text_y = cy + style.day_number_font.size + 2
        if cell.name_day:
            name_font = (style.name_day_font.family, style.name_day_font.size,
                        "bold" if style.name_day_font.bold else "",
                        "italic" if style.name_day_font.italic else "")
            name_font = tuple(f for f in name_font if f)
            self.create_text(cx, text_y, text=cell.name_day, font=name_font,
                            fill=style.name_day_font.color, anchor="nw", width=content_w)
            # Estimate height
            text_y += style.name_day_font.size + 4
        
        # Events
        for event in cell.events:
            event_font_style = style.event_font
            if event.category and event.category in self.cal_year.categories:
                event_font_style = self.cal_year.categories[event.category].font
            
            event_font = (event_font_style.family, event_font_style.size,
                         "bold" if event_font_style.bold else "",
                         "italic" if event_font_style.italic else "")
            event_font = tuple(f for f in event_font if f)
            
            icon = event.icon or style.icon or ""
            event_text = f"{icon}{event.name}" if icon else event.name
            
            self.create_text(cx, text_y, text=event_text, font=event_font,
                            fill=event_font_style.color, anchor="nw", width=content_w)
            text_y += event_font_style.size + 4
            
            if text_y > y + h - padding:
                break
        
        # Cell icon
        if style.icon:
            icon_font = ("DejaVu Sans", style.icon_size)
            self.create_text(x + w - padding, y + h - padding, text=style.icon,
                            font=icon_font, fill="#666666", anchor="se")
    
    def update_cell_size(self, width: int, height: int):
        self.cell_width = width
        self.cell_height = height
        weeks = len(self.month_data.cells) if self.month_data else 6
        self.config(scrollregion=(0, 0, 7 * width, 80 + weeks * height))
        self.draw()
    
    def get_selected_cell(self):
        if self.selected_cell:
            week_idx, day_idx = self.selected_cell
            if 0 <= week_idx < len(self.month_data.cells):
                return self.month_data.cells[week_idx][day_idx]
        return None


class MonthPreviewFrame(ttk.Frame):
    """Frame showing a compact preview of a month."""
    
    def __init__(self, parent, month_data, cal_year, cell_width=40, cell_height=35, **kwargs):
        super().__init__(parent, **kwargs)
        self.month_data = month_data
        self.cal_year = cal_year
        self.cell_width = cell_width
        self.cell_height = cell_height
        
        self.canvas = tk.Canvas(self, width=7 * cell_width, height=6 * cell_height + 40,
                               bg="white", highlightthickness=1, highlightbackground="#CCC")
        self.canvas.pack(padx=2, pady=2)
        
        self.draw()
    
    def draw(self):
        self.canvas.delete("all")
        
        if not self.month_data:
            return
        
        cw = self.cell_width
        ch = self.cell_height
        
        # Month name
        self.canvas.create_text(7 * cw // 2, 12, text=self.month_data.month_name[:3], 
                               font=("DejaVu Sans", 8, "bold"), fill="#333")
        
        # Day headers
        day_names = ["M", "T", "W", "T", "F", "S", "S"]
        for i, name in enumerate(day_names):
            x = i * cw + cw // 2
            y = 25
            color = "#CC0000" if i >= 5 else "#666"
            self.canvas.create_text(x, y, text=name, font=("DejaVu Sans", 6), fill=color)
        
        # Cells
        for week_idx, week in enumerate(self.month_data.cells):
            for day_idx, cell in enumerate(week):
                x = day_idx * cw
                y = 35 + week_idx * ch
                
                weekday_style = self.cal_year.default_weekday_style
                weekend_style = self.cal_year.default_weekend_style
                style = cell.get_effective_style(weekday_style, weekend_style, self.cal_year.categories)
                
                bg_color = style.bg_color if cell.is_current_month else "#F5F5F5"
                if cell.is_weekend and cell.is_current_month:
                    bg_color = style.weekend_bg_color
                
                self.canvas.create_rectangle(x, y, x + cw, y + ch, 
                                           fill=bg_color, outline="#DDD", width=1)
                
                if cell.is_current_month:
                    # Day number
                    self.canvas.create_text(x + 2, y + 1, text=str(cell.day_number),
                                           font=("DejaVu Sans", 7), fill=style.day_number_font.color, anchor="nw")
                    
                    # Event indicator
                    if cell.events:
                        self.canvas.create_text(x + cw - 2, y + ch - 2, text="●",
                                               font=("DejaVu Sans", 6), fill="#FF6B6B", anchor="se")
    
    def update_size(self, width: int, height: int):
        self.cell_width = width
        self.cell_height = height
        self.canvas.config(width=7 * width, height=6 * height + 40)
        self.draw()


class LanguageSelector(ttk.LabelFrame):
    """Widget for selecting language and abbreviation levels."""
    
    def __init__(self, parent, cal_year, on_change: Callable = None, **kwargs):
        super().__init__(parent, text="Language & Localization", **kwargs)
        self.cal_year = cal_year
        self.on_change = on_change
        
        # Default values if cal_year is None
        lang_value = cal_year.language.value if cal_year else "en"
        month_abbr_value = cal_year.month_abbreviation.name if cal_year else "FULL"
        day_abbr_value = cal_year.day_abbreviation.name if cal_year else "SHORT"
        
        # Language selection
        ttk.Label(self, text="Language:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.lang_var = tk.StringVar(value=lang_value)
        lang_combo = ttk.Combobox(self, textvariable=self.lang_var, width=10, state="readonly")
        lang_combo['values'] = [lang.value for lang in Language]
        lang_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        lang_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        # Month abbreviation
        ttk.Label(self, text="Month format:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.month_abbr_var = tk.StringVar(value=month_abbr_value)
        month_abbr_combo = ttk.Combobox(self, textvariable=self.month_abbr_var, width=10, state="readonly")
        month_abbr_combo['values'] = [abbr.name for abbr in AbbreviationLevel]
        month_abbr_combo.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        month_abbr_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        # Day abbreviation
        ttk.Label(self, text="Day format:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.day_abbr_var = tk.StringVar(value=day_abbr_value)
        day_abbr_combo = ttk.Combobox(self, textvariable=self.day_abbr_var, width=10, state="readonly")
        day_abbr_combo['values'] = [abbr.name for abbr in AbbreviationLevel]
        day_abbr_combo.grid(row=2, column=1, sticky="w", padx=5, pady=5)
        day_abbr_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        # Preview
        self.preview_var = tk.StringVar()
        self.preview_label = ttk.Label(self, textvariable=self.preview_var, foreground="#666")
        self.preview_label.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=5)
        self._update_preview()
    
    def _on_change(self, event=None):
        if self.cal_year:
            self.cal_year.language = Language(self.lang_var.get())
            self.cal_year.month_abbreviation = AbbreviationLevel[self.month_abbr_var.get()]
            self.cal_year.day_abbreviation = AbbreviationLevel[self.day_abbr_var.get()]
        self._update_preview()
        if self.on_change:
            self.on_change()
    
    def _update_preview(self):
        if self.cal_year:
            month_name = self.cal_year.get_month_name(1)
            day_names = [self.cal_year.get_day_name(i) for i in range(7)]
        else:
            month_name = "January"
            day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        self.preview_var.set(f"Example: {month_name} | {' '.join(day_names)}")


class CellLayoutEditor(ttk.LabelFrame):
    """Editor for cell layout configuration (Linear and 2D Grid modes)."""
    
    def __init__(self, parent, title: str, layout: CellLayout = None, on_change: Callable = None, **kwargs):
        super().__init__(parent, text=title, **kwargs)
        self.on_change = on_change
        self.layout = layout or CellLayout()
        
        # Mode selector
        mode_frame = ttk.Frame(self)
        mode_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(mode_frame, text="Layout Mode:").pack(side="left", padx=5)
        self.mode_var = tk.StringVar(value=self.layout.mode.value)
        mode_combo = ttk.Combobox(mode_frame, textvariable=self.mode_var, width=12, state="readonly")
        mode_combo['values'] = [m.value for m in LayoutMode]
        mode_combo.pack(side="left", padx=5)
        mode_combo.bind('<<ComboboxSelected>>', self._on_mode_change)
        
        # Notebook for mode-specific editors
        self.mode_notebook = ttk.Notebook(self)
        self.mode_notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Linear mode tab
        self.linear_frame = ttk.Frame(self.mode_notebook)
        self.mode_notebook.add(self.linear_frame, text="Linear (Vertical)")
        self._create_linear_editor()
        
        # 2D Grid mode tab
        self.grid_frame = ttk.Frame(self.mode_notebook)
        self.mode_notebook.add(self.grid_frame, text="2D Grid")
        self._create_grid_editor()
        
        # Show/hide tabs based on mode
        self._update_mode_visibility()
    
    def _create_linear_editor(self):
        """Create the linear (vertical stack) layout editor."""
        # Element order - using a listbox with up/down buttons
        ttk.Label(self.linear_frame, text="Element Order (top to bottom):").grid(row=0, column=0, columnspan=3, sticky="w", padx=5, pady=5)
        
        self.order_listbox = tk.Listbox(self.linear_frame, height=5, exportselection=False)
        self.order_listbox.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=2)
        
        # Populate with current order
        self._refresh_order_list()
        
        # Up/Down buttons
        btn_frame = ttk.Frame(self.linear_frame)
        btn_frame.grid(row=1, column=2, sticky="ns", padx=5, pady=2)
        ttk.Button(btn_frame, text="▲ Up", command=self._move_up).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="▼ Down", command=self._move_down).pack(fill="x", pady=2)
        
        # Element visibility checkboxes
        ttk.Label(self.linear_frame, text="Show Elements:").grid(row=2, column=0, columnspan=3, sticky="w", padx=5, pady=5)
        
        self.show_day_var = tk.BooleanVar(value=self.layout.show_day_number)
        self.show_name_var = tk.BooleanVar(value=self.layout.show_name_day)
        self.show_events_var = tk.BooleanVar(value=self.layout.show_events)
        self.show_icon_var = tk.BooleanVar(value=self.layout.show_icon)
        
        ttk.Checkbutton(self.linear_frame, text="Day Number", variable=self.show_day_var, command=self._on_change).grid(row=3, column=0, sticky="w", padx=5, pady=2)
        ttk.Checkbutton(self.linear_frame, text="Name Day", variable=self.show_name_var, command=self._on_change).grid(row=3, column=1, sticky="w", padx=5, pady=2)
        ttk.Checkbutton(self.linear_frame, text="Events", variable=self.show_events_var, command=self._on_change).grid(row=4, column=0, sticky="w", padx=5, pady=2)
        ttk.Checkbutton(self.linear_frame, text="Icon", variable=self.show_icon_var, command=self._on_change).grid(row=4, column=1, sticky="w", padx=5, pady=2)
        
        # Spacing and padding
        ttk.Label(self.linear_frame, text="Spacing:").grid(row=5, column=0, sticky="w", padx=5, pady=2)
        self.spacing_var = tk.IntVar(value=self.layout.spacing)
        ttk.Spinbox(self.linear_frame, from_=0, to=20, textvariable=self.spacing_var, width=5, command=self._on_change).grid(row=5, column=1, sticky="w", padx=5, pady=2)
        
        ttk.Label(self.linear_frame, text="Padding:").grid(row=6, column=0, sticky="w", padx=5, pady=2)
        self.padding_var = tk.IntVar(value=self.layout.padding)
        ttk.Spinbox(self.linear_frame, from_=0, to=20, textvariable=self.padding_var, width=5, command=self._on_change).grid(row=6, column=1, sticky="w", padx=5, pady=2)
        
        # Alignment
        ttk.Label(self.linear_frame, text="Alignment:").grid(row=7, column=0, sticky="w", padx=5, pady=2)
        self.align_var = tk.StringVar(value=self.layout.alignment)
        align_combo = ttk.Combobox(self.linear_frame, textvariable=self.align_var, width=10, state="readonly")
        align_combo['values'] = ["left", "center", "right"]
        align_combo.grid(row=7, column=1, sticky="w", padx=5, pady=2)
        align_combo.bind('<<ComboboxSelected>>', self._on_change)
        
        self.linear_frame.columnconfigure(0, weight=1)
        self.linear_frame.rowconfigure(1, weight=1)
    
    def _create_grid_editor(self):
        """Create the 2D grid layout editor."""
        # Instructions
        ttk.Label(self.grid_frame, text="Configure element positions in 2D grid:", 
                 font=("DejaVu Sans", 9, "italic")).grid(row=0, column=0, columnspan=4, sticky="w", padx=5, pady=5)
        
        # Table header
        headers = ["Element", "Position", "X Offset", "Y Offset", "Align X", "Align Y", "Max Width %", "Max Height %", "Visible"]
        for i, header in enumerate(headers):
            ttk.Label(self.grid_frame, text=header, font=("DejaVu Sans", 9, "bold")).grid(row=1, column=i, padx=3, pady=2)
        
        # Element rows
        self.grid_vars = {}
        elements = [CellElement.DAY_NUMBER, CellElement.NAME_DAY, CellElement.EVENTS, CellElement.ICON]
        positions = [p.value for p in ElementPosition]
        alignments = ["left", "center", "right"]
        align_y_options = ["top", "center", "bottom"]
        
        for row_idx, element in enumerate(elements):
            r = row_idx + 2
            
            # Element name (read-only)
            ttk.Label(self.grid_frame, text=element.value.replace('_', ' ').title()).grid(row=r, column=0, padx=3, pady=2, sticky="w")
            
            # Get or create placement for this element
            placement = self._get_placement_for_element(element)
            
            # Position dropdown
            pos_var = tk.StringVar(value=placement.position.value)
            pos_combo = ttk.Combobox(self.grid_frame, textvariable=pos_var, width=12, state="readonly")
            pos_combo['values'] = positions
            pos_combo.grid(row=r, column=1, padx=3, pady=2)
            pos_combo.bind('<<ComboboxSelected>>', lambda e, el=element: self._on_grid_change(el))
            
            # X offset
            x_var = tk.DoubleVar(value=placement.x)
            ttk.Spinbox(self.grid_frame, from_=0.0, to=1.0, increment=0.05, textvariable=x_var, width=8, command=lambda el=element: self._on_grid_change(el)).grid(row=r, column=2, padx=3, pady=2)
            
            # Y offset
            y_var = tk.DoubleVar(value=placement.y)
            ttk.Spinbox(self.grid_frame, from_=0.0, to=1.0, increment=0.05, textvariable=y_var, width=8, command=lambda el=element: self._on_grid_change(el)).grid(row=r, column=3, padx=3, pady=2)
            
            # Align X
            align_x_var = tk.StringVar(value=placement.align_x)
            align_x_combo = ttk.Combobox(self.grid_frame, textvariable=align_x_var, width=8, state="readonly")
            align_x_combo['values'] = alignments
            align_x_combo.grid(row=r, column=4, padx=3, pady=2)
            align_x_combo.bind('<<ComboboxSelected>>', lambda e, el=element: self._on_grid_change(el))
            
            # Align Y
            align_y_var = tk.StringVar(value=placement.align_y)
            align_y_combo = ttk.Combobox(self.grid_frame, textvariable=align_y_var, width=8, state="readonly")
            align_y_combo['values'] = align_y_options
            align_y_combo.grid(row=r, column=5, padx=3, pady=2)
            align_y_combo.bind('<<ComboboxSelected>>', lambda e, el=element: self._on_grid_change(el))
            
            # Max Width %
            max_w_var = tk.DoubleVar(value=placement.max_width_pct)
            ttk.Spinbox(self.grid_frame, from_=0.1, to=1.0, increment=0.1, textvariable=max_w_var, width=8, command=lambda el=element: self._on_grid_change(el)).grid(row=r, column=6, padx=3, pady=2)
            
            # Max Height %
            max_h_var = tk.DoubleVar(value=placement.max_height_pct)
            ttk.Spinbox(self.grid_frame, from_=0.1, to=1.0, increment=0.1, textvariable=max_h_var, width=8, command=lambda el=element: self._on_grid_change(el)).grid(row=r, column=7, padx=3, pady=2)
            
            # Visible
            visible_var = tk.BooleanVar(value=placement.visible)
            ttk.Checkbutton(self.grid_frame, variable=visible_var, command=lambda el=element: self._on_grid_change(el)).grid(row=r, column=8, padx=3, pady=2)
            
            self.grid_vars[element] = {
                'position': pos_var, 'x': x_var, 'y': y_var,
                'align_x': align_x_var, 'align_y': align_y_var,
                'max_width': max_w_var, 'max_height': max_h_var,
                'visible': visible_var
            }
        
        # Preset buttons
        preset_frame = ttk.Frame(self.grid_frame)
        preset_frame.grid(row=7, column=0, columnspan=9, pady=10)
        ttk.Button(preset_frame, text="Default Layout", command=self._apply_default_preset).pack(side="left", padx=5)
        ttk.Button(preset_frame, text="Icon Top-Right", command=self._apply_icon_top_right_preset).pack(side="left", padx=5)
        ttk.Button(preset_frame, text="Icon Bottom-Right", command=self._apply_icon_bottom_right_preset).pack(side="left", padx=5)
        ttk.Button(preset_frame, text="Compact", command=self._apply_compact_preset).pack(side="left", padx=5)
        
        # Common settings
        common_frame = ttk.LabelFrame(self.grid_frame, text="Common Settings")
        common_frame.grid(row=8, column=0, columnspan=9, sticky="ew", padx=5, pady=10)
        
        ttk.Label(common_frame, text="Padding:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.grid_padding_var = tk.IntVar(value=self.layout.padding)
        ttk.Spinbox(common_frame, from_=0, to=20, textvariable=self.grid_padding_var, width=5, command=self._on_change).grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        ttk.Label(common_frame, text="Default Align X:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
        self.grid_align_x_var = tk.StringVar(value="left")
        ttk.Combobox(common_frame, textvariable=self.grid_align_x_var, width=8, state="readonly", values=["left", "center", "right"]).grid(row=0, column=3, padx=5, pady=2)
        
        ttk.Label(common_frame, text="Default Align Y:").grid(row=0, column=4, sticky="w", padx=5, pady=2)
        self.grid_align_y_var = tk.StringVar(value="top")
        ttk.Combobox(common_frame, textvariable=self.grid_align_y_var, width=8, state="readonly", values=["top", "center", "bottom"]).grid(row=0, column=5, padx=5, pady=2)
    
    def _get_placement_for_element(self, element: CellElement) -> ElementPlacement:
        """Get placement for element, or create default."""
        for p in self.layout.placements:
            if p.element == element:
                return p
        # Return default based on element
        defaults = {
            CellElement.DAY_NUMBER: ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top"),
            CellElement.NAME_DAY: ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.15),
            CellElement.EVENTS: ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.3),
            CellElement.ICON: ElementPlacement(element=CellElement.ICON, position=ElementPosition.TOP_RIGHT, align_x="right", align_y="top"),
        }
        return defaults.get(element, ElementPlacement(element=element))
    
    def _on_mode_change(self, event=None):
        self.layout.mode = LayoutMode(self.mode_var.get())
        self._update_mode_visibility()
        self._on_change()
    
    def _update_mode_visibility(self):
        """Show/hide appropriate tab based on mode."""
        if self.layout.mode == LayoutMode.LINEAR:
            self.mode_notebook.select(self.linear_frame)
        else:
            self.mode_notebook.select(self.grid_frame)
    
    def _refresh_order_list(self):
        self.order_listbox.delete(0, tk.END)
        for element in self.layout.element_order:
            self.order_listbox.insert(tk.END, element.value.replace('_', ' ').title())
    
    def _move_up(self):
        selection = self.order_listbox.curselection()
        if selection and selection[0] > 0:
            idx = selection[0]
            self.layout.element_order[idx], self.layout.element_order[idx-1] = \
                self.layout.element_order[idx-1], self.layout.element_order[idx]
            self._refresh_order_list()
            self.order_listbox.selection_clear(0, tk.END)
            self.order_listbox.selection_set(idx-1)
            self._on_change()
    
    def _move_down(self):
        selection = self.order_listbox.curselection()
        if selection and selection[0] < len(self.layout.element_order) - 1:
            idx = selection[0]
            self.layout.element_order[idx], self.layout.element_order[idx+1] = \
                self.layout.element_order[idx+1], self.layout.element_order[idx]
            self._refresh_order_list()
            self.order_listbox.selection_clear(0, tk.END)
            self.order_listbox.selection_set(idx+1)
            self._on_change()
    
    def _on_grid_change(self, element: CellElement):
        """Update placement from grid editor."""
        vars_dict = self.grid_vars[element]
        # Find or create placement
        placement = None
        for i, p in enumerate(self.layout.placements):
            if p.element == element:
                placement = p
                break
        if not placement:
            placement = ElementPlacement(element=element)
            self.layout.placements.append(placement)
        
        # Update placement
        placement.position = ElementPosition(vars_dict['position'].get())
        placement.x = vars_dict['x'].get()
        placement.y = vars_dict['y'].get()
        placement.align_x = vars_dict['align_x'].get()
        placement.align_y = vars_dict['align_y'].get()
        placement.max_width_pct = vars_dict['max_width'].get()
        placement.max_height_pct = vars_dict['max_height'].get()
        placement.visible = vars_dict['visible'].get()
        
        self._on_change()
    
    def _apply_default_preset(self):
        """Apply default 2D layout preset."""
        self.layout.placements = [
            ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top"),
            ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.15),
            ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.3),
            ElementPlacement(element=CellElement.ICON, position=ElementPosition.TOP_RIGHT, align_x="right", align_y="top"),
        ]
        self._refresh_grid_ui()
        self._on_change()
    
    def _apply_icon_top_right_preset(self):
        """Apply preset with icon in top-right corner."""
        self.layout.placements = [
            ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top"),
            ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.12),
            ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.25),
            ElementPlacement(element=CellElement.ICON, position=ElementPosition.TOP_RIGHT, align_x="right", align_y="top", max_width_pct=0.3),
        ]
        self._refresh_grid_ui()
        self._on_change()
    
    def _apply_icon_bottom_right_preset(self):
        """Apply preset with icon in bottom-right corner."""
        self.layout.placements = [
            ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top"),
            ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.12),
            ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.25),
            ElementPlacement(element=CellElement.ICON, position=ElementPosition.BOTTOM_RIGHT, align_x="right", align_y="bottom", max_width_pct=0.3),
        ]
        self._refresh_grid_ui()
        self._on_change()
    
    def _apply_compact_preset(self):
        """Apply compact layout preset."""
        self.layout.placements = [
            ElementPlacement(element=CellElement.DAY_NUMBER, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", max_height_pct=0.2),
            ElementPlacement(element=CellElement.NAME_DAY, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.18, max_height_pct=0.15),
            ElementPlacement(element=CellElement.EVENTS, position=ElementPosition.TOP_LEFT, align_x="left", align_y="top", y=0.35, max_height_pct=0.5),
            ElementPlacement(element=CellElement.ICON, position=ElementPosition.TOP_RIGHT, align_x="right", align_y="top", max_width_pct=0.2, max_height_pct=0.2),
        ]
        self._refresh_grid_ui()
        self._on_change()
    
    def _refresh_grid_ui(self):
        """Refresh grid editor UI from layout."""
        for element, vars_dict in self.grid_vars.items():
            placement = self._get_placement_for_element(element)
            vars_dict['position'].set(placement.position.value)
            vars_dict['x'].set(placement.x)
            vars_dict['y'].set(placement.y)
            vars_dict['align_x'].set(placement.align_x)
            vars_dict['align_y'].set(placement.align_y)
            vars_dict['max_width'].set(placement.max_width_pct)
            vars_dict['max_height'].set(placement.max_height_pct)
            vars_dict['visible'].set(placement.visible)
    
    def _on_change(self, *args):
        # Update layout from UI
        self.layout.mode = LayoutMode(self.mode_var.get())
        
        if self.layout.mode == LayoutMode.LINEAR:
            self.layout.show_day_number = self.show_day_var.get()
            self.layout.show_name_day = self.show_name_var.get()
            self.layout.show_events = self.show_events_var.get()
            self.layout.show_icon = self.show_icon_var.get()
            self.layout.spacing = self.spacing_var.get()
            self.layout.padding = self.padding_var.get()
            self.layout.alignment = self.align_var.get()
        else:
            self.layout.padding = self.grid_padding_var.get()
            # Grid placements are updated via _on_grid_change
        
        if self.on_change:
            self.on_change(self.layout)
    
    def get_layout(self) -> CellLayout:
        if self.layout.mode == LayoutMode.LINEAR:
            return CellLayout(
                mode=LayoutMode.LINEAR,
                element_order=self.layout.element_order,
                spacing=self.spacing_var.get(),
                padding=self.padding_var.get(),
                alignment=self.align_var.get(),
                show_day_number=self.show_day_var.get(),
                show_name_day=self.show_name_var.get(),
                show_events=self.show_events_var.get(),
                show_icon=self.show_icon_var.get(),
                placements=self.layout.placements
            )
        else:
            return CellLayout(
                mode=LayoutMode.GRID_2D,
                element_order=self.layout.element_order,
                spacing=self.spacing_var.get(),
                padding=self.grid_padding_var.get(),
                alignment=self.align_var.get(),
                show_day_number=self.show_day_var.get(),
                show_name_day=self.show_name_var.get(),
                show_events=self.show_events_var.get(),
                show_icon=self.show_icon_var.get(),
                placements=self.layout.placements
            )
    
    def set_layout(self, layout: CellLayout):
        self.layout = layout
        self.mode_var.set(layout.mode.value)
        self._refresh_order_list()
        self.show_day_var.set(layout.show_day_number)
        self.show_name_var.set(layout.show_name_day)
        self.show_events_var.set(layout.show_events)
        self.show_icon_var.set(layout.show_icon)
        self.spacing_var.set(layout.spacing)
        self.padding_var.set(layout.padding)
        self.align_var.set(layout.alignment)
        self.grid_padding_var.set(layout.padding)
        self._refresh_grid_ui()
        self._update_mode_visibility()


# Update MonthCanvas to use language-aware names
class MonthCanvas(tk.Canvas):
    """Canvas widget for displaying a single month calendar."""
    
    def __init__(self, parent, month_data, cal_year, cell_width=120, cell_height=100, **kwargs):
        super().__init__(parent, **kwargs)
        self.month_data = month_data
        self.cal_year = cal_year
        self.cell_width = cell_width
        self.cell_height = cell_height
        self.selected_cell: Optional[tuple] = None  # (week_idx, day_idx)
        
        self.bind('<Button-1>', self._on_click)
        self.bind('<Double-Button-1>', self._on_double_click)
        self.bind('<Configure>', self._on_resize)
        
        # Enable scrolling
        self.scrollregion = (0, 0, 7 * cell_width, 6 * cell_height + 80)
        self.config(scrollregion=self.scrollregion)
    
    def _on_resize(self, event):
        # Update scrollregion based on content
        if self.month_data is None:
            return
        weeks = len(self.month_data.cells)
        width = 7 * self.cell_width
        height = 80 + weeks * self.cell_height
        self.config(scrollregion=(0, 0, width, height))
    
    def _on_click(self, event):
        # Convert canvas coordinates to cell coordinates
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)
        
        week_idx = int((y - 80) // self.cell_height)
        day_idx = int(x // self.cell_width)
        
        if 0 <= week_idx < len(self.month_data.cells) and 0 <= day_idx < 7:
            self.selected_cell = (week_idx, day_idx)
            self.draw()
            self.event_generate('<<CellSelected>>', x=week_idx, y=day_idx)
    
    def _on_double_click(self, event):
        if self.selected_cell:
            self.event_generate('<<CellDoubleClick>>', 
                              x=self.selected_cell[0], y=self.selected_cell[1])
    
    def draw(self):
        self.delete("all")
        
        if not self.month_data:
            return
        
        weeks = len(self.month_data.cells)
        cw = self.cell_width
        ch = self.cell_height
        
        # Month header - use language-aware name
        header_text = f"{self.cal_year.get_month_name(self.month_data.month)} {self.cal_year.year}"
        self.create_text(7 * cw // 2, 25, text=header_text, font=("DejaVu Sans", 18, "bold"), fill="#333")
        
        # Day headers - use language-aware names
        for i in range(7):
            day_name = self.cal_year.get_day_name(i)
            x = i * cw + cw // 2
            y = 55
            color = "#CC0000" if i >= 5 else "#333333"
            self.create_text(x, y, text=day_name, font=("DejaVu Sans", 10, "bold"), fill=color)
        
        # Horizontal line
        self.create_line(0, 70, 7 * cw, 70, fill="#CCC")
        
        # Cells
        for week_idx, week in enumerate(self.month_data.cells):
            for day_idx, cell in enumerate(week):
                x = day_idx * cw
                y = 80 + week_idx * ch
                
                self._draw_cell(cell, x, y, cw, ch, week_idx, day_idx)
    
    def _draw_cell(self, cell, x: int, y: int, w: int, h: int, week_idx: int, day_idx: int):
        # Determine style
        weekday_style = self.cal_year.default_weekday_style
        weekend_style = self.cal_year.default_weekend_style
        style = cell.get_effective_style(weekday_style, weekend_style, self.cal_year.categories)
        layout = cell.get_effective_layout(self.cal_year.global_layout, weekend_style, self.cal_year.categories)
        
        # Background
        bg_color = style.bg_color if cell.is_current_month else "#F5F5F5"
        if cell.is_weekend and cell.is_current_month:
            bg_color = style.weekend_bg_color
        
        # Selection highlight
        outline = "#CCCCCC"
        outline_width = 1
        if self.selected_cell == (week_idx, day_idx):
            outline = "#0078D7"
            outline_width = 3
        
        self.create_rectangle(x, y, x + w, y + h, fill=bg_color, outline=outline, width=outline_width)
        
        if not cell.is_current_month:
            return
        
        padding = layout.padding
        cx = x + padding
        cy = y + padding
        content_w = w - 2 * padding
        
        # Draw elements in layout order
        current_y = cy
        
        for element in layout.element_order:
            if element == CellElement.DAY_NUMBER and layout.show_day_number:
                current_y = self._draw_day_number(cell, style, layout, cx, current_y, content_w)
            elif element == CellElement.NAME_DAY and layout.show_name_day:
                current_y = self._draw_name_day(cell, style, layout, cx, current_y, content_w)
            elif element == CellElement.EVENTS and layout.show_events:
                current_y = self._draw_events(cell, style, layout, cx, current_y, content_w)
            elif element == CellElement.ICON and layout.show_icon:
                current_y = self._draw_cell_icon(cell, style, layout, cx, current_y, content_w)
            
            # Add spacing between elements
            current_y += layout.spacing
            
            # Stop if we run out of space
            if current_y > y + h - padding:
                break
        
        # Draw cell icon/badge (bottom-right) if not drawn in layout
        if style.icon and (CellElement.ICON not in layout.element_order or not layout.show_icon):
            self._draw_corner_icon(style, x, y, w, h, padding)
    
    def _draw_day_number(self, cell, style, layout, x, y, max_width):
        day_font = (style.day_number_font.family, style.day_number_font.size, 
                   "bold" if style.day_number_font.bold else "",
                   "italic" if style.day_number_font.italic else "")
        day_font = tuple(f for f in day_font if f)
        
        day_text = str(cell.day_number)
        # Get text width for alignment
        bbox = self.bbox(self.create_text(0, 0, text=day_text, font=day_font)) or (0,0,0,0)
        text_w = bbox[2] - bbox[0] if bbox else len(day_text) * style.day_number_font.size // 2
        self.delete(self.find_overlapping(0, 0, 1, 1)[0]) if self.find_overlapping(0, 0, 1, 1) else None
        
        # Calculate alignment
        if layout.alignment == "center":
            draw_x = x + (max_width - text_w) // 2
        elif layout.alignment == "right":
            draw_x = x + max_width - text_w
        else:
            draw_x = x
        
        self.create_text(draw_x, y, text=day_text, font=day_font, 
                        fill=style.day_number_font.color, anchor="nw")
        
        return y + style.day_number_font.size + 2
    
    def _draw_name_day(self, cell, style, layout, x, y, max_width):
        if not cell.name_day:
            return y
        
        name_font = (style.name_day_font.family, style.name_day_font.size,
                    "bold" if style.name_day_font.bold else "",
                    "italic" if style.name_day_font.italic else "")
        name_font = tuple(f for f in name_font if f)
        
        # Calculate alignment
        bbox = self.bbox(self.create_text(0, 0, text=cell.name_day, font=name_font)) or (0,0,0,0)
        text_w = bbox[2] - bbox[0] if bbox else len(cell.name_day) * style.name_day_font.size // 2
        self.delete(self.find_overlapping(0, 0, 1, 1)[0]) if self.find_overlapping(0, 0, 1, 1) else None
        
        if layout.alignment == "center":
            draw_x = x + (max_width - text_w) // 2
        elif layout.alignment == "right":
            draw_x = x + max_width - text_w
        else:
            draw_x = x
        
        self.create_text(draw_x, y, text=cell.name_day, font=name_font,
                        fill=style.name_day_font.color, anchor="nw", width=max_width)
        
        return y + style.name_day_font.size + 4
    
    def _draw_events(self, cell, style, layout, x, y, max_width):
        if not cell.events:
            return y
        
        current_y = y
        
        for event in cell.events:
            event_font_style = style.event_font
            if event.category and event.category in self.cal_year.categories:
                event_font_style = self.cal_year.categories[event.category].font
            
            event_font = (event_font_style.family, event_font_style.size,
                         "bold" if event_font_style.bold else "",
                         "italic" if event_font_style.italic else "")
            event_font = tuple(f for f in event_font if f)
            
            icon = event.icon or style.icon or ""
            event_text = f"{icon}{event.name}" if icon else event.name
            
            self.create_text(x, current_y, text=event_text, font=event_font,
                            fill=event_font_style.color, anchor="nw", width=max_width)
            current_y += event_font_style.size + 4
            
            if current_y > y + max_width:
                break
        
        return current_y
    
    def _draw_cell_icon(self, cell, style, layout, x, y, max_width):
        icon_to_draw = style.icon
        if not icon_to_draw:
            return y
        
        icon_font = ("DejaVu Sans", style.icon_size)
        self.create_text(x, y, text=icon_to_draw, font=icon_font, fill="#666666", anchor="nw")
        
        return y + style.icon_size + 2
    
    def _draw_corner_icon(self, style, x, y, w, h, padding):
        icon_font = ("DejaVu Sans", style.icon_size)
        self.create_text(x + w - padding, y + h - padding, text=style.icon,
                        font=icon_font, fill="#666666", anchor="se")
    
    def update_cell_size(self, width: int, height: int):
        self.cell_width = width
        self.cell_height = height
        weeks = len(self.month_data.cells) if self.month_data else 6
        self.config(scrollregion=(0, 0, 7 * width, 80 + weeks * height))
        self.draw()
    
    def get_selected_cell(self):
        if self.selected_cell:
            week_idx, day_idx = self.selected_cell
            if 0 <= week_idx < len(self.month_data.cells):
                return self.month_data.cells[week_idx][day_idx]
        return None


# Update MonthPreviewFrame to use language-aware names
class MonthPreviewFrame(ttk.Frame):
    """Frame showing a compact preview of a month."""
    
    def __init__(self, parent, month_data, cal_year, cell_width=40, cell_height=35, **kwargs):
        super().__init__(parent, **kwargs)
        self.month_data = month_data
        self.cal_year = cal_year
        self.cell_width = cell_width
        self.cell_height = cell_height
        
        self.canvas = tk.Canvas(self, width=7 * cell_width, height=6 * cell_height + 40,
                               bg="white", highlightthickness=1, highlightbackground="#CCC")
        self.canvas.pack(padx=2, pady=2)
        
        self.draw()
    
    def draw(self):
        self.canvas.delete("all")
        
        if not self.month_data:
            return
        
        cw = self.cell_width
        ch = self.cell_height
        
        # Month name - use language-aware name
        month_name = self.cal_year.get_month_name(self.month_data.month)
        self.canvas.create_text(7 * cw // 2, 12, text=month_name[:3], 
                               font=("DejaVu Sans", 8, "bold"), fill="#333")
        
        # Day headers - use language-aware names
        for i in range(7):
            day_name = self.cal_year.get_day_name(i)
            # Use first letter for minimal, or short form
            if self.cal_year.day_abbreviation == AbbreviationLevel.MINIMAL:
                display_name = day_name[0]
            else:
                display_name = day_name[:3]
            x = i * cw + cw // 2
            y = 25
            color = "#CC0000" if i >= 5 else "#666"
            self.canvas.create_text(x, y, text=display_name, font=("DejaVu Sans", 6), fill=color)
        
        # Cells
        for week_idx, week in enumerate(self.month_data.cells):
            for day_idx, cell in enumerate(week):
                x = day_idx * cw
                y = 35 + week_idx * ch
                
                weekday_style = self.cal_year.default_weekday_style
                weekend_style = self.cal_year.default_weekend_style
                style = cell.get_effective_style(weekday_style, weekend_style, self.cal_year.categories)
                
                bg_color = style.bg_color if cell.is_current_month else "#F5F5F5"
                if cell.is_weekend and cell.is_current_month:
                    bg_color = style.weekend_bg_color
                
                self.canvas.create_rectangle(x, y, x + cw, y + ch, 
                                           fill=bg_color, outline="#DDD", width=1)
                
                if cell.is_current_month:
                    # Day number
                    self.canvas.create_text(x + 2, y + 1, text=str(cell.day_number),
                                           font=("DejaVu Sans", 7), fill=style.day_number_font.color, anchor="nw")
                    
                    # Event indicator
                    if cell.events:
                        self.canvas.create_text(x + cw - 2, y + ch - 2, text="●",
                                               font=("DejaVu Sans", 6), fill="#FF6B6B", anchor="se")
    
    def update_size(self, width: int, height: int):
        self.cell_width = width
        self.cell_height = height
        self.canvas.config(width=7 * width, height=6 * height + 40)
        self.draw()