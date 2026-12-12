"""PNG export functionality using Pillow."""
from PIL import Image, ImageDraw, ImageFont
from datetime import date
from typing import Dict, List, Optional, Tuple
import os
import calendar

from calendar_app.core.models import (
    CalendarYear, MonthData, DayCell, CellStyle, FontStyle, Category,
    CellLayout, CellElement, Language, IconPlacement, LayoutMode, ElementPosition, ElementPlacement
)


class PNGExporter:
    """Exports calendar months to PNG images."""
    
    def __init__(self, cal_year: CalendarYear):
        self.cal_year = cal_year
        self.font_cache: Dict[Tuple[str, int, bool, bool], ImageFont.FreeTypeFont] = {}
    
    def _get_font(self, font_style: FontStyle) -> ImageFont.FreeTypeFont:
        """Get or create a font from cache."""
        key = (font_style.family, font_style.size, font_style.bold, font_style.italic)
        if key not in self.font_cache:
            try:
                # Try to load the font
                font_path = self._find_font_path(font_style.family)
                if font_path:
                    font = ImageFont.truetype(font_path, font_style.size)
                else:
                    font = ImageFont.load_default()
            except:
                # Fallback to default
                font = ImageFont.load_default()
            self.font_cache[key] = font
        return self.font_cache[key]
    
    def _find_font_path(self, family: str) -> Optional[str]:
        """Find system font path for a family name."""
        font_dirs = [
            "/usr/share/fonts/TTF/",
            "/usr/share/fonts/truetype/dejavu/",
            "/usr/share/fonts/truetype/liberation/",
            "/usr/share/fonts/nerd-fonts/",
            "/usr/local/share/fonts/",
        ]
        
        family_lower = family.lower().replace(" ", "")
        mappings = {
            "dejavusans": "DejaVuSans.ttf",
            "dejavusansmono": "DejaVuSansMono.ttf",
            "dejavuserif": "DejaVuSerif.ttf",
            "liberationsans": "LiberationSans-Regular.ttf",
            "liberationserif": "LiberationSerif-Regular.ttf",
            "liberationmono": "LiberationMono-Regular.ttf",
            "jetbrainsmononerdfont": "JetBrainsMonoNerdFont-Regular.ttf",
            "jetbrainsmononlnerdfont": "JetBrainsMonoNLNerdFont-Regular.ttf",
        }
        
        if family_lower in mappings:
            filename = mappings[family_lower]
            for font_dir in font_dirs:
                path = os.path.join(font_dir, filename)
                if os.path.exists(path):
                    return path
        
        # Try to find any matching font
        for font_dir in font_dirs:
            if os.path.exists(font_dir):
                for f in os.listdir(font_dir):
                    if f.endswith('.ttf') and family_lower in f.lower():
                        return os.path.join(font_dir, f)
        
        return None
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join([c*2 for c in hex_color])
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _draw_text_wrapped(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont,
                          x: int, y: int, max_width: int, color: Tuple[int, int, int],
                          align: str = "left", line_spacing: int = 2) -> int:
        """Draw wrapped text and return the height used."""
        if not text:
            return 0
        
        # Split text into lines that fit
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw each line
        total_height = 0
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            if align == "center":
                line_x = x + (max_width - line_width) // 2
            elif align == "right":
                line_x = x + max_width - line_width
            else:
                line_x = x
            
            draw.text((line_x, y + total_height), line, font=font, fill=color)
            total_height += line_height + line_spacing
        
        return total_height
    
    def _get_alignment_x(self, x: int, max_width: int, text_width: int, alignment: str) -> int:
        """Calculate x position based on alignment."""
        if alignment == "center":
            return x + (max_width - text_width) // 2
        elif alignment == "right":
            return x + max_width - text_width
        return x
    
    def export_month(self, month: int, output_path: str) -> bool:
        """Export a single month to PNG."""
        if month not in self.cal_year.months:
            return False
        
        month_data = self.cal_year.months[month]
        
        # Calculate image dimensions
        cell_w = self.cal_year.global_cell_width
        cell_h = self.cal_year.global_cell_height
        header_h = 50
        day_header_h = 30
        padding = 10
        
        weeks = len(month_data.cells)
        img_width = 7 * cell_w + 2 * padding
        img_height = header_h + day_header_h + weeks * cell_h + 2 * padding
        
        # Create image
        img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw month header - use language-aware name
        month_name = self.cal_year.get_month_name(month)
        year_str = str(self.cal_year.year)
        header_font = self._get_font(FontStyle(family="DejaVu Sans", size=24, bold=True))
        header_text = f"{month_name} {year_str}"
        bbox = draw.textbbox((0, 0), header_text, font=header_font)
        text_w = bbox[2] - bbox[0]
        draw.text((padding + (7 * cell_w - text_w) // 2, padding), header_text, 
                 font=header_font, fill=self._hex_to_rgb("#333333"))
        
        # Draw day headers (Mon-Sun) - use language-aware names
        day_font = self._get_font(FontStyle(family="DejaVu Sans", size=12, bold=True))
        day_header_y = header_h + padding
        
        for i in range(7):
            day_name = self.cal_year.get_day_name(i)
            x = padding + i * cell_w
            # Weekend headers in different color
            color = self._hex_to_rgb("#CC0000") if i >= 5 else self._hex_to_rgb("#333333")
            bbox = draw.textbbox((0, 0), day_name, font=day_font)
            text_w = bbox[2] - bbox[0]
            draw.text((x + (cell_w - text_w) // 2, day_header_y), day_name, 
                     font=day_font, fill=color)
        
        # Draw horizontal line under day headers
        line_y = day_header_y + day_header_h - 5
        draw.line([(padding, line_y), (img_width - padding, line_y)], 
                 fill=self._hex_to_rgb("#CCCCCC"), width=1)
        
        # Draw cells
        cell_start_y = day_header_y + day_header_h
        
        for week_idx, week in enumerate(month_data.cells):
            for day_idx, cell in enumerate(week):
                x = padding + day_idx * cell_w
                y = cell_start_y + week_idx * cell_h
                
                self._draw_cell(draw, cell, x, y, cell_w, cell_h, 
                               self.cal_year.default_weekday_style,
                               self.cal_year.default_weekend_style,
                               self.cal_year.categories)
        
        # Save
        img.save(output_path, 'PNG', quality=95)
        return True
    
    def _draw_cell(self, draw: ImageDraw.Draw, cell: DayCell, x: int, y: int, 
                   w: int, h: int, weekday_style: CellStyle, weekend_style: CellStyle,
                   categories: Dict[str, Category]):
        """Draw a single day cell using layout configuration."""
        # Determine effective style
        style = cell.get_effective_style(weekday_style, weekend_style, categories)
        layout = cell.get_effective_layout(self.cal_year.global_layout, weekend_style, categories)
        
        # Background
        bg_color = self._hex_to_rgb(style.bg_color if cell.is_current_month else "#F5F5F5")
        draw.rectangle([x, y, x + w, y + h], fill=bg_color, outline=self._hex_to_rgb(style.border_color), 
                      width=style.border_width)
        
        if not cell.is_current_month:
            return
        
        # Handle different layout modes
        if layout.mode == LayoutMode.GRID_2D:
            self._draw_cell_2d(draw, cell, style, layout, x, y, w, h, categories)
        else:
            self._draw_cell_linear(draw, cell, style, layout, x, y, w, h, categories)
        
        # Draw cell icon/badge (bottom-right) based on icon_placement (for linear mode)
        if layout.mode == LayoutMode.LINEAR:
            self._draw_corner_icon_if_needed(draw, style, x, y, w, h, layout.padding, layout)
    
    def _draw_cell_linear(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                          layout: CellLayout, x: int, y: int, w: int, h: int,
                          categories: Dict[str, Category]):
        """Draw cell using linear (vertical stack) layout."""
        padding = layout.padding
        content_x = x + padding
        content_y = y + padding
        content_w = w - 2 * padding
        
        # Calculate positions for each element based on layout order
        current_y = content_y
        
        # Process elements in order
        for element in layout.element_order:
            if element == CellElement.DAY_NUMBER and layout.show_day_number:
                current_y = self._draw_day_number(draw, cell, style, content_x, current_y, content_w, layout)
            elif element == CellElement.NAME_DAY and layout.show_name_day:
                current_y = self._draw_name_day(draw, cell, style, content_x, current_y, content_w, layout)
            elif element == CellElement.EVENTS and layout.show_events:
                current_y = self._draw_events(draw, cell, style, content_x, current_y, content_w, layout, categories)
            elif element == CellElement.ICON and layout.show_icon:
                current_y = self._draw_cell_icon(draw, cell, style, content_x, current_y, content_w, layout)
            
            # Add spacing between elements
            current_y += layout.spacing
            
            # Stop if we run out of space
            if current_y > y + h - padding:
                break
    
    def _draw_cell_2d(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                      layout: CellLayout, x: int, y: int, w: int, h: int,
                      categories: Dict[str, Category]):
        """Draw cell using 2D grid layout with explicit positions."""
        padding = layout.padding
        content_x = x + padding
        content_y = y + padding
        content_w = w - 2 * padding
        content_h = h - 2 * padding
        
        # Draw each element at its specified position
        for placement in layout.placements:
            if not placement.visible:
                continue
            
            element = placement.element
            
            # Check if element should be shown
            show = True
            if element == CellElement.DAY_NUMBER and not layout.show_day_number:
                show = False
            elif element == CellElement.NAME_DAY and not layout.show_name_day:
                show = False
            elif element == CellElement.EVENTS and not layout.show_events:
                show = False
            elif element == CellElement.ICON and not layout.show_icon:
                show = False
            
            if not show:
                continue
            
            # Calculate position
            pos_x, pos_y = self._calculate_2d_position(
                placement, content_x, content_y, content_w, content_h, w, h, padding
            )
            
            # Calculate max width/height for this element
            max_w = content_w * placement.max_width_pct
            max_h = content_h * placement.max_height_pct
            
            # Draw the element
            if element == CellElement.DAY_NUMBER:
                self._draw_element_at(draw, cell, style, placement, pos_x, pos_y, max_w, max_h, 
                                     lambda d, c, s, px, py, mw, mh: self._draw_day_number_at(d, c, s, px, py, mw, placement))
            elif element == CellElement.NAME_DAY:
                self._draw_element_at(draw, cell, style, placement, pos_x, pos_y, max_w, max_h,
                                     lambda d, c, s, px, py, mw, mh: self._draw_name_day_at(d, c, s, px, py, mw, placement))
            elif element == CellElement.EVENTS:
                self._draw_element_at(draw, cell, style, placement, pos_x, pos_y, max_w, max_h,
                                     lambda d, c, s, px, py, mw, mh: self._draw_events_at(d, c, s, px, py, mw, placement, categories))
            elif element == CellElement.ICON:
                self._draw_element_at(draw, cell, style, placement, pos_x, pos_y, max_w, max_h,
                                     lambda d, c, s, px, py, mw, mh: self._draw_cell_icon_at(d, c, s, px, py, mw, placement))
    
    def _calculate_2d_position(self, placement: ElementPlacement, content_x: int, content_y: int,
                               content_w: int, content_h: int, cell_w: int, cell_h: int, padding: int) -> tuple:
        """Calculate absolute position for 2D placement."""
        # Predefined positions
        if placement.position != ElementPosition.CUSTOM:
            positions = {
                ElementPosition.TOP_LEFT: (0, 0),
                ElementPosition.TOP_CENTER: (0.5, 0),
                ElementPosition.TOP_RIGHT: (1, 0),
                ElementPosition.MIDDLE_LEFT: (0, 0.5),
                ElementPosition.MIDDLE_CENTER: (0.5, 0.5),
                ElementPosition.MIDDLE_RIGHT: (1, 0.5),
                ElementPosition.BOTTOM_LEFT: (0, 1),
                ElementPosition.BOTTOM_CENTER: (0.5, 1),
                ElementPosition.BOTTOM_RIGHT: (1, 1),
            }
            rel_x, rel_y = positions.get(placement.position, (0, 0))
            base_x = content_x + content_w * rel_x
            base_y = content_y + content_h * rel_y
        else:
            # Custom coordinates (relative to cell)
            base_x = content_x + content_w * placement.x
            base_y = content_y + content_h * placement.y
        
        return (base_x, base_y)
    
    def _draw_element_at(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                         placement: ElementPlacement, x: int, y: int, max_w: int, max_h: int,
                         draw_func):
        """Draw an element at a specific position with alignment."""
        # Save current position and draw
        draw_func(draw, cell, style, x, y, max_w, placement)
    
    def _draw_day_number_at(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                            x: int, y: int, max_width: int, placement: ElementPlacement) -> int:
        """Draw day number at specific position."""
        day_font = self._get_font(style.day_number_font)
        day_color = self._hex_to_rgb(style.day_number_font.color)
        day_text = str(cell.day_number)
        
        bbox = draw.textbbox((0, 0), day_text, font=day_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        # Apply alignment
        draw_x = self._get_alignment_x(x, max_width, text_w, placement.align_x)
        draw_y = self._get_alignment_y(y, max_width, text_h, placement.align_y)
        
        draw.text((draw_x, draw_y), day_text, font=day_font, fill=day_color)
        return draw_y + text_h
    
    def _get_alignment_y(self, y: int, max_height: int, text_height: int, alignment: str) -> int:
        """Calculate y position based on vertical alignment."""
        if alignment == "center":
            return y + (max_height - text_height) // 2
        elif alignment == "bottom":
            return y + max_height - text_height
        return y
    
    def _draw_name_day_at(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                          x: int, y: int, max_width: int, placement: ElementPlacement) -> int:
        """Draw name day at specific position."""
        if not cell.name_day:
            return y
        
        name_font = self._get_font(style.name_day_font)
        name_color = self._hex_to_rgb(style.name_day_font.color)
        
        used_h = self._draw_text_wrapped_at(draw, cell.name_day, name_font, x, y, 
                                           max_width, name_color, align=placement.align_x)
        return y + used_h
    
    def _draw_text_wrapped_at(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont,
                             x: int, y: int, max_width: int, color: Tuple[int, int, int],
                             align: str = "left", line_spacing: int = 2) -> int:
        """Draw wrapped text at specific position."""
        if not text:
            return 0
        
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        total_height = 0
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            if align == "center":
                line_x = x + (max_width - line_width) // 2
            elif align == "right":
                line_x = x + max_width - line_width
            else:
                line_x = x
            
            draw.text((line_x, y + total_height), line, font=font, fill=color)
            total_height += line_height + line_spacing
        
        return total_height
    
    def _draw_events_at(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                        x: int, y: int, max_width: int, placement: ElementPlacement,
                        categories: Dict[str, Category]) -> int:
        """Draw events at specific position."""
        if not cell.events:
            return y
        
        current_y = y
        icon_placement = style.icon_placement
        
        for i, event in enumerate(cell.events):
            event_font_style = style.event_font
            if event.category and event.category in categories:
                event_font_style = categories[event.category].font
            
            event_font = self._get_font(event_font_style)
            event_color = self._hex_to_rgb(event_font_style.color)
            
            show_event_icon = False
            event_icon = ""
            
            if icon_placement == IconPlacement.EVENTS_ONLY or icon_placement == IconPlacement.BOTH:
                show_event_icon = True
                event_icon = event.icon or style.icon or ""
            elif icon_placement == IconPlacement.CELL_AND_FIRST_EVENT and i == 0:
                show_event_icon = True
                event_icon = event.icon or style.icon or ""
            
            if show_event_icon and event_icon:
                event_text = f"{event_icon} {event.name}"
            else:
                event_text = event.name
            
            used_h = self._draw_text_wrapped_at(draw, event_text, event_font, x, current_y, 
                                               max_width, event_color, align=placement.align_x)
            current_y += used_h + 2  # small spacing
            
            # Rough space check
            if current_y > y + max_width:
                break
        
        return current_y
    
    def _draw_cell_icon_at(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                           x: int, y: int, max_width: int, placement: ElementPlacement) -> int:
        """Draw cell icon at specific position."""
        icon_to_draw = style.icon
        if not icon_to_draw:
            return y
        
        icon_font = self._get_font(style.icon_font)
        icon_color = self._hex_to_rgb(style.icon_font.color)
        
        bbox = draw.textbbox((0, 0), icon_to_draw, font=icon_font)
        icon_w = bbox[2] - bbox[0]
        icon_h = bbox[3] - bbox[1]
        
        draw_x = self._get_alignment_x(x, max_width, icon_w, placement.align_x)
        draw_y = self._get_alignment_y(y, max_width, icon_h, placement.align_y)
        
        draw.text((draw_x, draw_y), icon_to_draw, font=icon_font, fill=icon_color)
        
        return y + icon_h
    
    def _draw_day_number(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                         x: int, y: int, max_width: int, layout: CellLayout) -> int:
        """Draw day number and return new y position."""
        day_font = self._get_font(style.day_number_font)
        day_color = self._hex_to_rgb(style.day_number_font.color)
        day_text = str(cell.day_number)
        
        bbox = draw.textbbox((0, 0), day_text, font=day_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        draw_x = self._get_alignment_x(x, max_width, text_w, layout.alignment)
        draw.text((draw_x, y), day_text, font=day_font, fill=day_color)
        
        return y + text_h
    
    def _draw_name_day(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                       x: int, y: int, max_width: int, layout: CellLayout) -> int:
        """Draw name day and return new y position."""
        if not cell.name_day:
            return y
        
        name_font = self._get_font(style.name_day_font)
        name_color = self._hex_to_rgb(style.name_day_font.color)
        
        used_h = self._draw_text_wrapped(draw, cell.name_day, name_font, x, y, 
                                        max_width, name_color, align=layout.alignment)
        return y + used_h
    
    def _draw_events(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                     x: int, y: int, max_width: int, layout: CellLayout,
                     categories: Dict[str, Category]) -> int:
        """Draw events and return new y position."""
        if not cell.events:
            return y
        
        current_y = y
        icon_placement = style.icon_placement
        
        for i, event in enumerate(cell.events):
            # Use event font from style or category
            event_font_style = style.event_font
            if event.category and event.category in categories:
                event_font_style = categories[event.category].font
            
            event_font = self._get_font(event_font_style)
            event_color = self._hex_to_rgb(event_font_style.color)
            
            # Determine if we should show icon with this event
            show_event_icon = False
            event_icon = ""
            
            if icon_placement == IconPlacement.EVENTS_ONLY or icon_placement == IconPlacement.BOTH:
                show_event_icon = True
                event_icon = event.icon or style.icon or ""
            elif icon_placement == IconPlacement.CELL_AND_FIRST_EVENT and i == 0:
                show_event_icon = True
                event_icon = event.icon or style.icon or ""
            
            if show_event_icon and event_icon:
                event_text = f"{event_icon} {event.name}"
            else:
                event_text = event.name
            
            used_h = self._draw_text_wrapped(draw, event_text, event_font, x, current_y, 
                                            max_width, event_color, align=layout.alignment)
            current_y += used_h + layout.spacing
            
            # Stop if we run out of space (estimate remaining space)
            if current_y > y + max_width:  # rough check
                break
        
        return current_y
    
    def _draw_cell_icon(self, draw: ImageDraw.Draw, cell: DayCell, style: CellStyle,
                        x: int, y: int, max_width: int, layout: CellLayout) -> int:
        """Draw cell icon in layout flow and return new y position."""
        icon_to_draw = style.icon
        if not icon_to_draw:
            return y
        
        # Use the icon_font from style (supports Nerd Fonts)
        icon_font = self._get_font(style.icon_font)
        icon_color = self._hex_to_rgb(style.icon_font.color)
        
        bbox = draw.textbbox((0, 0), icon_to_draw, font=icon_font)
        icon_w = bbox[2] - bbox[0]
        icon_h = bbox[3] - bbox[1]
        
        draw_x = self._get_alignment_x(x, max_width, icon_w, layout.alignment)
        draw.text((draw_x, y), icon_to_draw, font=icon_font, fill=icon_color)
        
        return y + icon_h
    
    def _draw_corner_icon_if_needed(self, draw: ImageDraw.Draw, style: CellStyle,
                           x: int, y: int, w: int, h: int, padding: int, layout: CellLayout):
        """Draw icon in bottom-right corner based on icon_placement setting."""
        icon_placement = style.icon_placement
        
        # Check if we should draw corner icon
        should_draw_corner = False
        
        if icon_placement == IconPlacement.CELL_ONLY:
            should_draw_corner = True
        elif icon_placement == IconPlacement.BOTH:
            should_draw_corner = True
        elif icon_placement == IconPlacement.NONE:
            should_draw_corner = False
        elif icon_placement == IconPlacement.EVENTS_ONLY:
            should_draw_corner = False
        elif icon_placement == IconPlacement.CELL_AND_FIRST_EVENT:
            should_draw_corner = True
        
        # Also check if icon is already drawn in layout
        if CellElement.ICON in layout.element_order and layout.show_icon:
            should_draw_corner = False
        
        if should_draw_corner and style.icon:
            self._draw_corner_icon(draw, style, x, y, w, h, padding)
    
    def _draw_corner_icon(self, draw: ImageDraw.Draw, style: CellStyle,
                          x: int, y: int, w: int, h: int, padding: int):
        """Draw icon in bottom-right corner using icon_font."""
        # Use the icon_font from style (supports Nerd Fonts)
        icon_font = self._get_font(style.icon_font)
        icon_color = self._hex_to_rgb(style.icon_font.color)
        bbox = draw.textbbox((0, 0), style.icon, font=icon_font)
        icon_w = bbox[2] - bbox[0]
        icon_h = bbox[3] - bbox[1]
        draw.text((x + w - icon_w - padding, y + h - icon_h - padding), 
                 style.icon, font=icon_font, fill=icon_color)
    
    def export_all_months(self, output_dir: str) -> List[str]:
        """Export all 12 months to PNG files."""
        os.makedirs(output_dir, exist_ok=True)
        saved_files = []
        
        for month in range(1, 13):
            # Use language-aware month name for filename
            month_name = self.cal_year.get_month_name(month)
            # Sanitize filename
            safe_name = month_name.replace(' ', '_').replace('/', '_')
            filename = f"{self.cal_year.year}-{month:02d}_{safe_name}.png"
            filepath = os.path.join(output_dir, filename)
            if self.export_month(month, filepath):
                saved_files.append(filepath)
        
        return saved_files


def export_calendar_png(cal_year: CalendarYear, output_dir: str) -> List[str]:
    """Convenience function to export all months to PNG."""
    exporter = PNGExporter(cal_year)
    return exporter.export_all_months(output_dir)