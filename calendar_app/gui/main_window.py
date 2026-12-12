"""Main application window."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from typing import Optional, List
import os
import calendar
from datetime import date

from calendar_app.core.models import (
    CalendarYear, MonthData, DayCell, DayEvent, Category, 
    CellStyle, FontStyle, DEFAULT_NAME_DAYS, Language, AbbreviationLevel,
    CellLayout, CellElement
)
from calendar_app.core.calendar_logic import CalendarGenerator, create_default_calendar
from calendar_app.export.png_exporter import export_calendar_png
from calendar_app.export.html_exporter import export_calendar_html
from calendar_app.data.storage import storage
from calendar_app.gui.widgets import (
    CellStyleEditor, CategoryEditor, MonthCanvas, MonthPreviewFrame,
    FontSelector, ColorButton, LanguageSelector, CellLayoutEditor
)


class CalendarApp:
    """Main calendar application."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Calendar Generator")
        self.root.geometry("1400x900")
        
        # State
        self.cal_year: Optional[CalendarYear] = None
        self.current_year = date.today().year
        self.current_month = 1
        self.month_canvases: List[MonthCanvas] = []
        self.preview_frames: List[MonthPreviewFrame] = []
        
        # Setup UI
        self._create_menu()
        self._create_toolbar()
        self._create_main_layout()
        self._create_status_bar()
        
        # Load or create default calendar
        self._load_or_create_calendar(self.current_year)
    
    def _create_menu(self):
        menubar = tk.Menu(self.root)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New Year...", command=self._new_year, accelerator="Ctrl+N")
        file_menu.add_command(label="Open Year...", command=self._open_year, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self._save, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self._save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Export PNG...", command=self._export_png)
        file_menu.add_command(label="Export HTML...", command=self._export_html)
        file_menu.add_command(label="Export Both...", command=self._export_both)
        file_menu.add_separator()
        file_menu.add_command(label="Import CSV Events...", command=self._import_csv)
        file_menu.add_command(label="Export Settings...", command=self._export_settings)
        file_menu.add_command(label="Import Settings...", command=self._import_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Year Settings...", command=self._year_settings)
        edit_menu.add_command(label="Global Cell Size...", command=self._global_cell_size)
        edit_menu.add_command(label="Weekend Colors...", command=self._weekend_colors)
        edit_menu.add_separator()
        edit_menu.add_command(label="Default Weekday Style...", command=self._edit_weekday_style)
        edit_menu.add_command(label="Default Weekend Style...", command=self._edit_weekend_style)
        edit_menu.add_command(label="Global Layout...", command=self._edit_global_layout)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Refresh Previews", command=self._refresh_previews)
        view_menu.add_separator()
        view_menu.add_command(label="Show All Months", command=lambda: self._set_view_mode("all"))
        view_menu.add_command(label="Show Current Month", command=lambda: self._set_view_mode("current"))
        menubar.add_cascade(label="View", menu=view_menu)
        
        # Language menu
        lang_menu = tk.Menu(menubar, tearoff=0)
        lang_menu.add_command(label="English (Full)", command=lambda: self._set_language("en", "FULL", "SHORT"))
        lang_menu.add_command(label="English (Short)", command=lambda: self._set_language("en", "SHORT", "SHORT"))
        lang_menu.add_command(label="Polish (Full)", command=lambda: self._set_language("pl", "FULL", "SHORT"))
        lang_menu.add_command(label="Polish (Short)", command=lambda: self._set_language("pl", "SHORT", "SHORT"))
        menubar.add_cascade(label="Language", menu=lang_menu)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        self.root.config(menu=menubar)
        
        # Bind shortcuts
        self.root.bind('<Control-n>', lambda e: self._new_year())
        self.root.bind('<Control-o>', lambda e: self._open_year())
        self.root.bind('<Control-s>', lambda e: self._save())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
    
    def _create_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=5, pady=5)
        
        # Year selector
        ttk.Label(toolbar, text="Year:").pack(side="left", padx=5)
        self.year_var = tk.StringVar(value=str(self.current_year))
        self.year_combo = ttk.Combobox(toolbar, textvariable=self.year_var, width=8)
        self.year_combo['values'] = [str(y) for y in range(2020, 2035)]
        self.year_combo.pack(side="left", padx=5)
        self.year_combo.bind('<<ComboboxSelected>>', self._on_year_change)
        ttk.Button(toolbar, text="Go", command=self._on_year_change).pack(side="left", padx=2)
        
        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=10)
        
        # Language selector in toolbar
        ttk.Label(toolbar, text="Language:").pack(side="left", padx=2)
        self.toolbar_lang_var = tk.StringVar(value="en")
        lang_combo = ttk.Combobox(toolbar, textvariable=self.toolbar_lang_var, width=6, state="readonly")
        lang_combo['values'] = ["en", "pl"]
        lang_combo.pack(side="left", padx=2)
        lang_combo.bind('<<ComboboxSelected>>', self._on_toolbar_lang_change)
        
        ttk.Label(toolbar, text="Month:").pack(side="left", padx=2)
        self.toolbar_month_abbr_var = tk.StringVar(value="FULL")
        month_abbr_combo = ttk.Combobox(toolbar, textvariable=self.toolbar_month_abbr_var, width=8, state="readonly")
        month_abbr_combo['values'] = ["FULL", "SHORT", "MINIMAL"]
        month_abbr_combo.pack(side="left", padx=2)
        month_abbr_combo.bind('<<ComboboxSelected>>', self._on_toolbar_abbr_change)
        
        ttk.Label(toolbar, text="Day:").pack(side="left", padx=2)
        self.toolbar_day_abbr_var = tk.StringVar(value="SHORT")
        day_abbr_combo = ttk.Combobox(toolbar, textvariable=self.toolbar_day_abbr_var, width=8, state="readonly")
        day_abbr_combo['values'] = ["FULL", "SHORT", "MINIMAL"]
        day_abbr_combo.pack(side="left", padx=2)
        day_abbr_combo.bind('<<ComboboxSelected>>', self._on_toolbar_abbr_change)
        
        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=10)
        
        # Global cell size controls
        ttk.Label(toolbar, text="Cell W:").pack(side="left", padx=2)
        self.cell_w_var = tk.IntVar(value=120)
        ttk.Spinbox(toolbar, from_=60, to=300, textvariable=self.cell_w_var, width=6,
                   command=self._on_global_size_change).pack(side="left", padx=2)
        
        ttk.Label(toolbar, text="H:").pack(side="left", padx=2)
        self.cell_h_var = tk.IntVar(value=100)
        ttk.Spinbox(toolbar, from_=50, to=250, textvariable=self.cell_h_var, width=6,
                   command=self._on_global_size_change).pack(side="left", padx=2)
        
        ttk.Button(toolbar, text="Apply to All", command=self._apply_global_size).pack(side="left", padx=5)
        
        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=10)
        
        # Quick actions
        ttk.Button(toolbar, text="Generate All", command=self._generate_all).pack(side="left", padx=5)
        ttk.Button(toolbar, text="Export PNG", command=self._export_png).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Export HTML", command=self._export_html).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Save", command=self._save).pack(side="left", padx=5)
    
    def _create_main_layout(self):
        # Main paned window
        main_paned = ttk.PanedWindow(self.root, orient="horizontal")
        main_paned.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Left panel - Month previews
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Month Previews", font=("DejaVu Sans", 12, "bold")).pack(pady=5)
        
        # Scrollable frame for previews
        self.preview_canvas = tk.Canvas(left_frame, bg="#F0F0F0")
        self.preview_scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.preview_canvas.yview)
        self.preview_canvas.configure(yscrollcommand=self.preview_scrollbar.set)
        
        self.preview_scrollbar.pack(side="right", fill="y")
        self.preview_canvas.pack(side="left", fill="both", expand=True)
        
        self.preview_container = ttk.Frame(self.preview_canvas)
        self.preview_canvas.create_window((0, 0), window=self.preview_container, anchor="nw")
        self.preview_container.bind('<Configure>', 
            lambda e: self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all")))
        
        # Right panel - Editor
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=1)
        
        # Notebook for editor tabs
        self.editor_notebook = ttk.Notebook(right_frame)
        self.editor_notebook.pack(fill="both", expand=True)
        
        # Month editor tab
        self.month_editor_frame = ttk.Frame(self.editor_notebook)
        self.editor_notebook.add(self.month_editor_frame, text="Month Editor")
        self._create_month_editor()
        
        # Styles tab
        self.styles_frame = ttk.Frame(self.editor_notebook)
        self.editor_notebook.add(self.styles_frame, text="Styles")
        self._create_styles_editor()
        
        # Categories tab
        self.categories_frame = ttk.Frame(self.editor_notebook)
        self.editor_notebook.add(self.categories_frame, text="Categories")
        self._create_categories_editor()
        
        # Language & Layout tab (NEW)
        self.layout_frame = ttk.Frame(self.editor_notebook)
        self.editor_notebook.add(self.layout_frame, text="Language & Layout")
        self._create_layout_editor()
        
        # Events/CSV tab
        self.events_frame = ttk.Frame(self.editor_notebook)
        self.editor_notebook.add(self.events_frame, text="Events & Import")
        self._create_events_editor()
    
    def _create_month_editor(self):
        # Month selector
        top_frame = ttk.Frame(self.month_editor_frame)
        top_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(top_frame, text="Month:").pack(side="left", padx=5)
        self.month_var = tk.StringVar(value="January")
        self.month_combo = ttk.Combobox(top_frame, textvariable=self.month_var, width=15, state="readonly")
        # Use language-aware month names
        if self.cal_year:
            self.month_combo['values'] = [self.cal_year.get_month_name(i) for i in range(1, 13)]
        else:
            self.month_combo['values'] = [calendar.month_name[i] for i in range(1, 13)]
        self.month_combo.pack(side="left", padx=5)
        self.month_combo.bind('<<ComboboxSelected>>', self._on_month_change)
        
        ttk.Button(top_frame, text="← Prev", command=self._prev_month).pack(side="left", padx=2)
        ttk.Button(top_frame, text="Next →", command=self._next_month).pack(side="left", padx=2)
        
        # Month canvas
        canvas_frame = ttk.Frame(self.month_editor_frame)
        canvas_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Scrollbars for canvas
        h_scroll = ttk.Scrollbar(canvas_frame, orient="horizontal")
        v_scroll = ttk.Scrollbar(canvas_frame, orient="vertical")
        
        self.month_canvas = MonthCanvas(canvas_frame, None, self.cal_year, 
                                       cell_width=120, cell_height=100,
                                       xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set,
                                       bg="white", highlightthickness=1, highlightbackground="#CCC")
        
        h_scroll.config(command=self.month_canvas.xview)
        v_scroll.config(command=self.month_canvas.yview)
        
        h_scroll.pack(side="bottom", fill="x")
        v_scroll.pack(side="right", fill="y")
        self.month_canvas.pack(side="left", fill="both", expand=True)
        
        self.month_canvas.bind('<<CellSelected>>', self._on_cell_selected)
        self.month_canvas.bind('<<CellDoubleClick>>', self._on_cell_double_click)
        
        # Cell properties panel
        self.cell_props_frame = ttk.LabelFrame(self.month_editor_frame, text="Cell Properties")
        self.cell_props_frame.pack(fill="x", padx=5, pady=5)
        
        self._create_cell_properties()
    
    def _create_cell_properties(self):
        # Clear frame
        for widget in self.cell_props_frame.winfo_children():
            widget.destroy()
        
        # Cell info
        info_frame = ttk.Frame(self.cell_props_frame)
        info_frame.pack(fill="x", padx=5, pady=5)
        
        self.cell_info_var = tk.StringVar(value="No cell selected")
        ttk.Label(info_frame, textvariable=self.cell_info_var, font=("DejaVu Sans", 10)).pack(anchor="w")
        
        # Quick actions for selected cell
        action_frame = ttk.Frame(self.cell_props_frame)
        action_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(action_frame, text="Add Event", command=self._add_event_to_cell).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Edit Name Day", command=self._edit_name_day).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Custom Style", command=self._edit_cell_style).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Custom Layout", command=self._edit_cell_layout).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Clear Custom Style", command=self._clear_cell_style).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Clear Custom Layout", command=self._clear_cell_layout).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Copy Style", command=self._copy_cell_style).pack(side="left", padx=2)
        ttk.Button(action_frame, text="Paste Style", command=self._paste_cell_style).pack(side="left", padx=2)
        
        # Cell style editor (shown when custom style exists)
        self.cell_style_editor_frame = ttk.Frame(self.cell_props_frame)
        self.cell_style_editor_frame.pack(fill="x", padx=5, pady=5)
        
        # Cell layout editor (shown when custom layout exists)
        self.cell_layout_editor_frame = ttk.Frame(self.cell_props_frame)
        self.cell_layout_editor_frame.pack(fill="x", padx=5, pady=5)
        
        self.copied_cell_style: Optional[CellStyle] = None
        self.copied_cell_layout: Optional[CellLayout] = None
    
    def _create_styles_editor(self):
        # Global styles
        global_frame = ttk.LabelFrame(self.styles_frame, text="Global Styles")
        global_frame.pack(fill="x", padx=5, pady=5)
        
        # Weekday style
        ttk.Label(global_frame, text="Default Weekday Style:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.weekday_style_editor = CellStyleEditor(global_frame, "Weekday", 
                                                    on_change=self._on_weekday_style_change)
        self.weekday_style_editor.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        # Weekend style
        ttk.Label(global_frame, text="Default Weekend Style:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.weekend_style_editor = CellStyleEditor(global_frame, "Weekend", 
                                                     on_change=self._on_weekend_style_change)
        self.weekend_style_editor.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        global_frame.columnconfigure(1, weight=1)
        
        # Load current styles
        if self.cal_year:
            self.weekday_style_editor.set_style(self.cal_year.default_weekday_style)
            self.weekend_style_editor.set_style(self.cal_year.default_weekend_style)
    
    def _create_categories_editor(self):
        self.category_editor = CategoryEditor(self.categories_frame, 
                                             self.cal_year.categories if self.cal_year else {},
                                             on_change=self._on_categories_change)
        self.category_editor.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _create_layout_editor(self):
        """Create the Language & Layout editor tab."""
        # Language selector
        self.language_selector = LanguageSelector(self.layout_frame, self.cal_year, 
                                                 on_change=self._on_language_change)
        self.language_selector.pack(fill="x", padx=5, pady=5)
        
        # Global layout editor
        global_layout_frame = ttk.LabelFrame(self.layout_frame, text="Global Cell Layout")
        global_layout_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.global_layout_editor = CellLayoutEditor(global_layout_frame, "Global Layout",
                                                     self.cal_year.global_layout if self.cal_year else None,
                                                     on_change=self._on_global_layout_change)
        self.global_layout_editor.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Category layout editors
        cat_layout_frame = ttk.LabelFrame(self.layout_frame, text="Category Layouts")
        cat_layout_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Category selector
        cat_select_frame = ttk.Frame(cat_layout_frame)
        cat_select_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(cat_select_frame, text="Category:").pack(side="left", padx=5)
        self.cat_layout_var = tk.StringVar()
        self.cat_layout_combo = ttk.Combobox(cat_select_frame, textvariable=self.cat_layout_var, width=20, state="readonly")
        self.cat_layout_combo.pack(side="left", padx=5)
        self.cat_layout_combo.bind('<<ComboboxSelected>>', self._on_cat_layout_select)
        
        # Category layout editor
        self.cat_layout_editor_frame = ttk.Frame(cat_layout_frame)
        self.cat_layout_editor_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Update category combo
        self._update_category_layout_combo()
    
    def _create_events_editor(self):
        # Create notebook for import types
        import_notebook = ttk.Notebook(self.events_frame)
        import_notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Events Import tab
        events_import_frame = ttk.Frame(import_notebook)
        import_notebook.add(events_import_frame, text="Import Events")
        
        # CSV Import for Events
        events_csv_frame = ttk.LabelFrame(events_import_frame, text="Import Events from CSV")
        events_csv_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(events_csv_frame, text="Format: dd.mm:\"Event Name\" or dd.mm:\"Event Name\",Category").pack(anchor="w", padx=5, pady=2)
        
        self.csv_text = tk.Text(events_csv_frame, height=10, width=60, font=("Monospace", 9))
        self.csv_text.pack(fill="x", padx=5, pady=5)
        
        btn_frame = ttk.Frame(events_csv_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(btn_frame, text="Load from File", command=self._load_csv_file).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Import Events", command=self._import_csv_text).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Clear", command=lambda: self.csv_text.delete("1.0", tk.END)).pack(side="left", padx=2)
        
        # Default category for imports
        ttk.Label(btn_frame, text="Default Category:").pack(side="left", padx=10)
        self.import_cat_var = tk.StringVar()
        self.import_cat_combo = ttk.Combobox(btn_frame, textvariable=self.import_cat_var, width=15)
        self.import_cat_combo.pack(side="left", padx=2)
        
        # Name Days Import tab
        namedays_import_frame = ttk.Frame(import_notebook)
        import_notebook.add(namedays_import_frame, text="Import Name Days")
        
        namedays_csv_frame = ttk.LabelFrame(namedays_import_frame, text="Import Name Days from CSV")
        namedays_csv_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(namedays_csv_frame, text="Format: dd.mm:\"Name Day\" (multiple names separated by comma)").pack(anchor="w", padx=5, pady=2)
        ttk.Label(namedays_csv_frame, text="Example: 01.01:\"New Year, Sylvester\"").pack(anchor="w", padx=5, pady=2)
        
        self.namedays_csv_text = tk.Text(namedays_csv_frame, height=10, width=60, font=("Monospace", 9))
        self.namedays_csv_text.pack(fill="x", padx=5, pady=5)
        
        nd_btn_frame = ttk.Frame(namedays_csv_frame)
        nd_btn_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(nd_btn_frame, text="Load from File", command=self._load_namedays_csv_file).pack(side="left", padx=2)
        ttk.Button(nd_btn_frame, text="Import Name Days", command=self._import_namedays_csv_text).pack(side="left", padx=2)
        ttk.Button(nd_btn_frame, text="Clear", command=lambda: self.namedays_csv_text.delete("1.0", tk.END)).pack(side="left", padx=2)
        
        # Events list
        list_frame = ttk.LabelFrame(self.events_frame, text="Events in Current Month")
        list_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Treeview for events
        columns = ("Date", "Event", "Category", "Style")
        self.events_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.events_tree.heading(col, text=col)
            self.events_tree.column(col, width=120)
        self.events_tree.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Event actions
        evt_btn_frame = ttk.Frame(list_frame)
        evt_btn_frame.pack(fill="x", padx=5, pady=5)
        ttk.Button(evt_btn_frame, text="Edit Event", command=self._edit_selected_event).pack(side="left", padx=2)
        ttk.Button(evt_btn_frame, text="Remove Event", command=self._remove_selected_event).pack(side="left", padx=2)
        ttk.Button(evt_btn_frame, text="Refresh", command=self._refresh_events_list).pack(side="left", padx=2)
    
    def _create_status_bar(self):
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(fill="x", side="bottom", padx=5, pady=5)
    
    def _load_or_create_calendar(self, year: int):
        """Load existing calendar or create new one."""
        loaded = storage.load(year)
        if loaded:
            self.cal_year = loaded
            self.status_var.set(f"Loaded calendar for {year}")
        else:
            self.cal_year = create_default_calendar(year)
            self.status_var.set(f"Created new calendar for {year}")
        
        self.current_year = year
        self.year_var.set(str(year))
        self._update_ui_after_load()
    
    def _update_ui_after_load(self):
        """Update all UI elements after loading a calendar."""
        if not self.cal_year:
            return
        
        # Update global size controls
        self.cell_w_var.set(self.cal_year.global_cell_width)
        self.cell_h_var.set(self.cal_year.global_cell_height)
        
        # Update toolbar language controls
        self.toolbar_lang_var.set(self.cal_year.language.value)
        self.toolbar_month_abbr_var.set(self.cal_year.month_abbreviation.name)
        self.toolbar_day_abbr_var.set(self.cal_year.day_abbreviation.name)
        
        # Update style editors
        if hasattr(self, 'weekday_style_editor'):
            self.weekday_style_editor.set_style(self.cal_year.default_weekday_style)
        if hasattr(self, 'weekend_style_editor'):
            self.weekend_style_editor.set_style(self.cal_year.default_weekend_style)
        
        # Update category editor
        if hasattr(self, 'category_editor'):
            self.category_editor.categories = self.cal_year.categories
            self.category_editor._refresh_list()
        
        # Update language selector
        if hasattr(self, 'language_selector'):
            self.language_selector.cal_year = self.cal_year
            self.language_selector.lang_var.set(self.cal_year.language.value)
            self.language_selector.month_abbr_var.set(self.cal_year.month_abbreviation.name)
            self.language_selector.day_abbr_var.set(self.cal_year.day_abbreviation.name)
            self.language_selector._update_preview()
        
        # Update global layout editor
        if hasattr(self, 'global_layout_editor'):
            self.global_layout_editor.set_layout(self.cal_year.global_layout)
        
        # Update category layout combo
        self._update_category_layout_combo()
        
        # Update import category combo
        self._update_import_categories()
        
        # Generate all months
        generator = CalendarGenerator(self.cal_year)
        generator.generate_year()
        
        # Refresh previews and current month
        self._refresh_previews()
        self._on_month_change()
        self._refresh_events_list()
    
    def _refresh_previews(self):
        """Refresh all month preview frames."""
        # Clear existing previews
        for frame in self.preview_frames:
            frame.destroy()
        self.preview_frames.clear()
        
        # Create new previews
        for month in range(1, 13):
            if month in self.cal_year.months:
                month_data = self.cal_year.months[month]
            else:
                generator = CalendarGenerator(self.cal_year)
                month_data = generator.generate_month(month)
            
            preview = MonthPreviewFrame(self.preview_container, month_data, self.cal_year,
                                       cell_width=35, cell_height=30)
            preview.pack(fill="x", padx=5, pady=2)
            self.preview_frames.append(preview)
        
        # Update scroll region
        self.preview_container.update_idletasks()
        self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all"))
    
    def _on_year_change(self, event=None):
        """Handle year change."""
        try:
            year = int(self.year_var.get())
            if year != self.current_year:
                # Save current if modified
                if self.cal_year:
                    storage.save(self.cal_year)
                self._load_or_create_calendar(year)
        except ValueError:
            pass
    
    def _on_toolbar_lang_change(self, event=None):
        """Handle language change from toolbar."""
        if not self.cal_year:
            return
        self.cal_year.language = Language(self.toolbar_lang_var.get())
        self._refresh_previews()
        self._on_month_change()
        if hasattr(self, 'language_selector'):
            self.language_selector.lang_var.set(self.cal_year.language.value)
            self.language_selector._update_preview()
        self.status_var.set(f"Language changed to {self.cal_year.language.value}")
    
    def _on_toolbar_abbr_change(self, event=None):
        """Handle abbreviation change from toolbar."""
        if not self.cal_year:
            return
        self.cal_year.month_abbreviation = AbbreviationLevel[self.toolbar_month_abbr_var.get()]
        self.cal_year.day_abbreviation = AbbreviationLevel[self.toolbar_day_abbr_var.get()]
        self._refresh_previews()
        self._on_month_change()
        if hasattr(self, 'language_selector'):
            self.language_selector.month_abbr_var.set(self.cal_year.month_abbreviation.name)
            self.language_selector.day_abbr_var.set(self.cal_year.day_abbreviation.name)
            self.language_selector._update_preview()
        self.status_var.set("Abbreviation settings updated")
    
    def _on_language_change(self):
        """Handle language change from language selector tab."""
        self._refresh_previews()
        self._on_month_change()
        # Update toolbar
        self.toolbar_lang_var.set(self.cal_year.language.value)
        self.toolbar_month_abbr_var.set(self.cal_year.month_abbreviation.name)
        self.toolbar_day_abbr_var.set(self.cal_year.day_abbreviation.name)
        self.status_var.set("Language settings updated")
    
    def _on_global_layout_change(self, layout: CellLayout):
        """Handle global layout change."""
        self.cal_year.global_layout = layout
        self.month_canvas.draw()
        self._refresh_previews()
        self.status_var.set("Global layout updated")
    
    def _update_category_layout_combo(self):
        """Update category layout combo box."""
        if not self.cal_year:
            self.cat_layout_combo['values'] = [""]
            return
        cats = [""] + sorted(self.cal_year.categories.keys())
        self.cat_layout_combo['values'] = cats
        if self.cat_layout_var.get() not in cats:
            self.cat_layout_var.set("")
            self._on_cat_layout_select(None)
    
    def _on_cat_layout_select(self, event):
        """Handle category layout selection."""
        # Clear existing editor
        for widget in self.cat_layout_editor_frame.winfo_children():
            widget.destroy()
        
        cat_name = self.cat_layout_var.get()
        if not cat_name or cat_name not in self.cal_year.categories:
            return
        
        cat = self.cal_year.categories[cat_name]
        layout = cat.layout or CellLayout()
        
        editor = CellLayoutEditor(self.cat_layout_editor_frame, f"Layout for {cat_name}",
                                  layout, on_change=lambda l: self._on_cat_layout_change(cat_name, l))
        editor.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _on_cat_layout_change(self, cat_name: str, layout: CellLayout):
        """Handle category layout change."""
        if cat_name in self.cal_year.categories:
            self.cal_year.categories[cat_name].layout = layout
            self.month_canvas.draw()
            self._refresh_previews()
            self.status_var.set(f"Layout for {cat_name} updated")
    
    def _on_month_change(self, event=None):
        """Handle month change in editor."""
        month_name = self.month_var.get()
        # Find month index from language-aware name
        month = 1
        for i in range(1, 13):
            if self.cal_year.get_month_name(i) == month_name:
                month = i
                break
        self.current_month = month
        
        if month in self.cal_year.months:
            month_data = self.cal_year.months[month]
        else:
            generator = CalendarGenerator(self.cal_year)
            month_data = generator.generate_month(month)
        
        self.month_canvas.month_data = month_data
        self.month_canvas.cal_year = self.cal_year
        self.month_canvas.update_cell_size(self.cal_year.global_cell_width, self.cal_year.global_cell_height)
        self.month_canvas.draw()
        
        self._refresh_events_list()
        self._update_cell_properties(None)
    
    def _prev_month(self):
        if self.current_month > 1:
            self.current_month -= 1
            self.month_var.set(self.cal_year.get_month_name(self.current_month))
            self._on_month_change()
    
    def _next_month(self):
        if self.current_month < 12:
            self.current_month += 1
            self.month_var.set(self.cal_year.get_month_name(self.current_month))
            self._on_month_change()
    
    def _on_global_size_change(self):
        """Handle global cell size spinbox change."""
        pass
    
    def _apply_global_size(self):
        """Apply global cell size to all months."""
        if not self.cal_year:
            return
        
        w = self.cell_w_var.get()
        h = self.cell_h_var.get()
        
        self.cal_year.global_cell_width = w
        self.cal_year.global_cell_height = h
        
        # Update current canvas
        self.month_canvas.update_cell_size(w, h)
        
        # Update all previews
        for preview in self.preview_frames:
            preview.update_size(w // 3, h // 3)
        
        self.status_var.set(f"Applied global cell size: {w}x{h}")
    
    def _on_cell_selected(self, event):
        """Handle cell selection in month canvas."""
        week_idx = event.x
        day_idx = event.y
        self._update_cell_properties((week_idx, day_idx))
    
    def _on_cell_double_click(self, event):
        """Handle double-click on cell."""
        self._edit_cell_style()
    
    def _update_cell_properties(self, cell_pos):
        """Update the cell properties panel."""
        if cell_pos is None:
            self.cell_info_var.set("No cell selected")
            # Hide style editor
            for widget in self.cell_style_editor_frame.winfo_children():
                widget.destroy()
            for widget in self.cell_layout_editor_frame.winfo_children():
                widget.destroy()
            return
        
        week_idx, day_idx = cell_pos
        month_data = self.cal_year.months[self.current_month]
        
        if 0 <= week_idx < len(month_data.cells) and 0 <= day_idx < 7:
            cell = month_data.cells[week_idx][day_idx]
            if cell.is_current_month:
                self.cell_info_var.set(f"Day {cell.day_number} - {cell.date.strftime('%A, %B %d, %Y')}")
                
                # Show custom style editor if exists
                for widget in self.cell_style_editor_frame.winfo_children():
                    widget.destroy()
                
                if cell.custom_style:
                    ttk.Label(self.cell_style_editor_frame, text="Custom Style:").pack(anchor="w", padx=5)
                    editor = CellStyleEditor(self.cell_style_editor_frame, "Cell Style", 
                                           cell.custom_style, self._on_cell_style_change)
                    editor.pack(fill="x", padx=5, pady=5)
                    self.cell_style_editor_frame.editor = editor
                else:
                    ttk.Label(self.cell_style_editor_frame, text="Using default style (no custom style)").pack(anchor="w", padx=5)
                
                # Show custom layout editor if exists
                for widget in self.cell_layout_editor_frame.winfo_children():
                    widget.destroy()
                
                if cell.layout:
                    ttk.Label(self.cell_layout_editor_frame, text="Custom Layout:").pack(anchor="w", padx=5)
                    editor = CellLayoutEditor(self.cell_layout_editor_frame, "Cell Layout",
                                              cell.layout, self._on_cell_layout_change)
                    editor.pack(fill="x", padx=5, pady=5)
                    self.cell_layout_editor_frame.editor = editor
                else:
                    ttk.Label(self.cell_layout_editor_frame, text="Using global layout (no custom layout)").pack(anchor="w", padx=5)
            else:
                self.cell_info_var.set("Day from adjacent month (not editable)")
        else:
            self.cell_info_var.set("Invalid cell")
    
    def _on_cell_style_change(self, style: CellStyle):
        """Handle cell style change."""
        if self.month_canvas.selected_cell:
            week_idx, day_idx = self.month_canvas.selected_cell
            month_data = self.cal_year.months[self.current_month]
            if 0 <= week_idx < len(month_data.cells):
                cell = month_data.cells[week_idx][day_idx]
                cell.custom_style = style
                self.month_canvas.draw()
                self._refresh_previews()
    
    def _on_cell_layout_change(self, layout: CellLayout):
        """Handle cell layout change."""
        if self.month_canvas.selected_cell:
            week_idx, day_idx = self.month_canvas.selected_cell
            month_data = self.cal_year.months[self.current_month]
            if 0 <= week_idx < len(month_data.cells):
                cell = month_data.cells[week_idx][day_idx]
                cell.layout = layout
                self.month_canvas.draw()
                self._refresh_previews()
    
    def _edit_cell_style(self):
        """Open dialog to edit cell style."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if not cell.is_current_month:
            return
        
        # Create a dialog with style editor
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Cell Style - Day {cell.day_number}")
        dialog.geometry("600x700")
        dialog.transient(self.root)
        
        # Ensure dialog is visible before grabbing
        dialog.wait_visibility()
        dialog.grab_set()
        
        # Start with current custom style or default
        if cell.custom_style:
            style = CellStyle.from_dict(cell.custom_style.to_dict())
        else:
            base_style = (self.cal_year.default_weekend_style if cell.is_weekend 
                         else self.cal_year.default_weekday_style)
            style = CellStyle.from_dict(base_style.to_dict())
        
        editor = CellStyleEditor(dialog, "Cell Style", style, lambda s: self._apply_dialog_style(dialog, cell, s))
        editor.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(dialog, text="Apply", command=lambda: self._apply_dialog_style(dialog, cell, editor.get_style())).pack(pady=10)
    
    def _apply_dialog_style(self, dialog, cell, style):
        cell.custom_style = style
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
        dialog.destroy()
    
    def _edit_cell_layout(self):
        """Open dialog to edit cell layout."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if not cell.is_current_month:
            return
        
        # Create a dialog with layout editor
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Cell Layout - Day {cell.day_number}")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        
        # Ensure dialog is visible before grabbing
        dialog.wait_visibility()
        dialog.grab_set()
        
        # Start with current custom layout or global
        if cell.layout:
            layout = CellLayout.from_dict(cell.layout.to_dict())
        else:
            layout = CellLayout.from_dict(self.cal_year.global_layout.to_dict())
        
        editor = CellLayoutEditor(dialog, "Cell Layout", layout, 
                                  lambda l: self._apply_dialog_layout(dialog, cell, l))
        editor.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(dialog, text="Apply", command=lambda: self._apply_dialog_layout(dialog, cell, editor.get_layout())).pack(pady=10)
    
    def _apply_dialog_layout(self, dialog, cell, layout):
        cell.layout = layout
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
        dialog.destroy()
    
    def _clear_cell_style(self):
        """Clear custom style from selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        cell.custom_style = None
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
    
    def _clear_cell_layout(self):
        """Clear custom layout from selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        cell.layout = None
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
    
    def _copy_cell_style(self):
        """Copy style from selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if cell.custom_style:
            self.copied_cell_style = CellStyle.from_dict(cell.custom_style.to_dict())
        else:
            base = (self.cal_year.default_weekend_style if cell.is_weekend 
                   else self.cal_year.default_weekday_style)
            self.copied_cell_style = CellStyle.from_dict(base.to_dict())
        
        self.status_var.set("Cell style copied")
    
    def _paste_cell_style(self):
        """Paste style to selected cell."""
        if not self.month_canvas.selected_cell or not self.copied_cell_style:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        cell.custom_style = CellStyle.from_dict(self.copied_cell_style.to_dict())
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
        self.status_var.set("Cell style pasted")
    
    def _copy_cell_layout(self):
        """Copy layout from selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if cell.layout:
            self.copied_cell_layout = CellLayout.from_dict(cell.layout.to_dict())
        else:
            self.copied_cell_layout = CellLayout.from_dict(self.cal_year.global_layout.to_dict())
        
        self.status_var.set("Cell layout copied")
    
    def _paste_cell_layout(self):
        """Paste layout to selected cell."""
        if not self.month_canvas.selected_cell or not self.copied_cell_layout:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        cell.layout = CellLayout.from_dict(self.copied_cell_layout.to_dict())
        self.month_canvas.draw()
        self._refresh_previews()
        self._update_cell_properties(self.month_canvas.selected_cell)
        self.status_var.set("Cell layout pasted")
    
    def _add_event_to_cell(self):
        """Add event to selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if not cell.is_current_month:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Add Event - Day {cell.day_number}")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.wait_visibility()
        dialog.grab_set()
        
        ttk.Label(dialog, text="Event Name:").pack(anchor="w", padx=10, pady=5)
        name_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=name_var, width=40).pack(fill="x", padx=10, pady=2)
        
        ttk.Label(dialog, text="Category:").pack(anchor="w", padx=10, pady=5)
        cat_var = tk.StringVar()
        cat_combo = ttk.Combobox(dialog, textvariable=cat_var, width=38)
        cat_combo['values'] = [""] + sorted(self.cal_year.categories.keys())
        cat_combo.pack(fill="x", padx=10, pady=2)
        
        ttk.Label(dialog, text="Icon (emoji):").pack(anchor="w", padx=10, pady=5)
        icon_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=icon_var, width=40).pack(fill="x", padx=10, pady=2)
        
        # Event layout option
        use_custom_layout = tk.BooleanVar(value=False)
        ttk.Checkbutton(dialog, text="Custom layout for this event", variable=use_custom_layout).pack(anchor="w", padx=10, pady=5)
        
        def on_ok():
            name = name_var.get().strip()
            if name:
                event = DayEvent(name=name, category=cat_var.get(), icon=icon_var.get())
                if use_custom_layout.get():
                    # Will open layout editor after adding
                    cell.events.append(event)
                    self.month_canvas.draw()
                    self._refresh_previews()
                    self._refresh_events_list()
                    # Open layout editor for the new event
                    self._edit_event_layout(cell, event)
                else:
                    cell.events.append(event)
                    self.month_canvas.draw()
                    self._refresh_previews()
                    self._refresh_events_list()
            dialog.destroy()
        
        ttk.Button(dialog, text="Add", command=on_ok).pack(pady=10)
        ttk.Button(dialog, text="Cancel", command=dialog.destroy).pack()
    
    def _edit_event_layout(self, cell, event):
        """Open dialog to edit event layout."""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Event Layout - {event.name}")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.wait_visibility()
        dialog.grab_set()
        
        if event.layout:
            layout = CellLayout.from_dict(event.layout.to_dict())
        else:
            layout = CellLayout.from_dict(self.cal_year.global_layout.to_dict())
        
        editor = CellLayoutEditor(dialog, "Event Layout", layout, 
                                  lambda l: self._apply_event_layout(dialog, event, l))
        editor.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(dialog, text="Apply", command=lambda: self._apply_event_layout(dialog, event, editor.get_layout())).pack(pady=10)
    
    def _apply_event_layout(self, dialog, event, layout):
        event.layout = layout
        self.month_canvas.draw()
        self._refresh_previews()
        self._refresh_events_list()
        dialog.destroy()
    
    def _edit_name_day(self):
        """Edit name day for selected cell."""
        if not self.month_canvas.selected_cell:
            return
        
        week_idx, day_idx = self.month_canvas.selected_cell
        month_data = self.cal_year.months[self.current_month]
        cell = month_data.cells[week_idx][day_idx]
        
        if not cell.is_current_month:
            return
        
        name = simpledialog.askstring("Edit Name Day", f"Name day for day {cell.day_number}:",
                                     initialvalue=cell.name_day)
        if name is not None:
            cell.name_day = name
            month_data.name_days[cell.day_number] = name
            self.month_canvas.draw()
            self._refresh_previews()
    
    def _on_weekday_style_change(self, style: CellStyle):
        self.cal_year.default_weekday_style = style
        self.month_canvas.draw()
        self._refresh_previews()
    
    def _on_weekend_style_change(self, style: CellStyle):
        self.cal_year.default_weekend_style = style
        self.month_canvas.draw()
        self._refresh_previews()
    
    def _on_categories_change(self):
        self.month_canvas.draw()
        self._refresh_previews()
        self._refresh_events_list()
        self._update_import_categories()
        self._update_category_layout_combo()
    
    def _update_import_categories(self):
        """Update category combo in import tab."""
        cats = [""] + sorted(self.cal_year.categories.keys())
        self.import_cat_combo['values'] = cats
    
    def _set_language(self, lang: str, month_abbr: str, day_abbr: str):
        """Set language from menu."""
        if not self.cal_year:
            return
        self.cal_year.language = Language(lang)
        self.cal_year.month_abbreviation = AbbreviationLevel[month_abbr]
        self.cal_year.day_abbreviation = AbbreviationLevel[day_abbr]
        self._refresh_previews()
        self._on_month_change()
        # Update toolbar
        self.toolbar_lang_var.set(lang)
        self.toolbar_month_abbr_var.set(month_abbr)
        self.toolbar_day_abbr_var.set(day_abbr)
        # Update language selector tab
        if hasattr(self, 'language_selector'):
            self.language_selector.lang_var.set(lang)
            self.language_selector.month_abbr_var.set(month_abbr)
            self.language_selector.day_abbr_var.set(day_abbr)
            self.language_selector._update_preview()
        self.status_var.set(f"Language set to {lang.upper()}")
    
    def _edit_global_layout(self):
        """Open global layout editor dialog."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Global Cell Layout")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.wait_visibility()
        dialog.grab_set()
        
        editor = CellLayoutEditor(dialog, "Global Layout", self.cal_year.global_layout, 
                                  lambda l: self._apply_global_layout_dialog(dialog, l))
        editor.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(dialog, text="Apply", command=lambda: self._apply_global_layout_dialog(dialog, editor.get_layout())).pack(pady=10)
    
    def _apply_global_layout_dialog(self, dialog, layout):
        self.cal_year.global_layout = layout
        self.global_layout_editor.set_layout(layout)
        self.month_canvas.draw()
        self._refresh_previews()
        dialog.destroy()
        self.status_var.set("Global layout updated")
    
    # Menu actions
    def _new_year(self):
        year = simpledialog.askinteger("New Year", "Enter year:", 
                                      initialvalue=self.current_year + 1, minvalue=1900, maxvalue=2100)
        if year:
            self._load_or_create_calendar(year)
    
    def _open_year(self):
        years = storage.list_years()
        if not years:
            messagebox.showinfo("No Data", "No saved calendars found.")
            return
        
        year = simpledialog.askinteger("Open Year", f"Available years: {years}\nEnter year:",
                                      minvalue=min(years), maxvalue=max(years))
        if year and year in years:
            self._load_or_create_calendar(year)
    
    def _save(self):
        if self.cal_year:
            if storage.save(self.cal_year):
                self.status_var.set(f"Saved calendar for {self.cal_year.year}")
            else:
                messagebox.showerror("Error", "Failed to save calendar")
    
    def _save_as(self):
        if not self.cal_year:
            return
        year = simpledialog.askinteger("Save As", "Enter year:", 
                                      initialvalue=self.cal_year.year, minvalue=1900, maxvalue=2100)
        if year and year != self.cal_year.year:
            # Create copy
            old_year = self.cal_year.year
            self.cal_year.year = year
            for month_data in self.cal_year.months.values():
                month_data.year = year
                for week in month_data.cells:
                    for cell in week:
                        cell.date = cell.date.replace(year=year)
            if storage.save(self.cal_year):
                self.status_var.set(f"Saved calendar as {year}")
                self._load_or_create_calendar(year)
            else:
                self.cal_year.year = old_year
                messagebox.showerror("Error", "Failed to save calendar")
    
    def _export_png(self):
        if not self.cal_year:
            return
        
        dir_path = filedialog.askdirectory(title="Select Output Directory for PNG")
        if dir_path:
            self.status_var.set("Exporting PNG...")
            self.root.update()
            files = export_calendar_png(self.cal_year, dir_path)
            self.status_var.set(f"Exported {len(files)} PNG files to {dir_path}")
            messagebox.showinfo("Export Complete", f"Exported {len(files)} PNG files to:\n{dir_path}")
    
    def _export_html(self):
        if not self.cal_year:
            return
        
        dir_path = filedialog.askdirectory(title="Select Output Directory for HTML")
        if dir_path:
            self.status_var.set("Exporting HTML...")
            self.root.update()
            files = export_calendar_html(self.cal_year, dir_path)
            self.status_var.set(f"Exported {len(files)} HTML files to {dir_path}")
            messagebox.showinfo("Export Complete", f"Exported {len(files)} HTML files to:\n{dir_path}")
    
    def _export_both(self):
        if not self.cal_year:
            return
        
        dir_path = filedialog.askdirectory(title="Select Output Directory")
        if dir_path:
            png_dir = os.path.join(dir_path, "png")
            html_dir = os.path.join(dir_path, "html")
            
            self.status_var.set("Exporting PNG...")
            self.root.update()
            png_files = export_calendar_png(self.cal_year, png_dir)
            
            self.status_var.set("Exporting HTML...")
            self.root.update()
            html_files = export_calendar_html(self.cal_year, html_dir)
            
            self.status_var.set(f"Exported {len(png_files)} PNG + {len(html_files)} HTML files")
            messagebox.showinfo("Export Complete", 
                f"Exported to:\n{png_dir} ({len(png_files)} files)\n{html_dir} ({len(html_files)} files)")
    
    def _import_csv(self):
        filepath = filedialog.askopenfilename(
            title="Import CSV Events",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.csv_text.delete("1.0", tk.END)
            self.csv_text.insert("1.0", content)
            self._import_csv_text()
    
    def _import_csv_text(self):
        """Import events from CSV text widget."""
        if not self.cal_year:
            return
        
        content = self.csv_text.get("1.0", tk.END).strip()
        if not content:
            return
        
        generator = CalendarGenerator(self.cal_year)
        default_cat = self.import_cat_var.get() if self.import_cat_var.get() else ""
        result = generator.import_csv_events(content, default_cat)
        
        self._refresh_previews()
        self._on_month_change()
        self._refresh_events_list()
        
        msg = f"Imported {result['imported']} events"
        if result['errors']:
            msg += f"\nErrors: {len(result['errors'])}"
            for err in result['errors'][:5]:
                msg += f"\n  - {err}"
            if len(result['errors']) > 5:
                msg += f"\n  ... and {len(result['errors']) - 5} more"
        
        messagebox.showinfo("Import Result", msg)
        self.status_var.set(f"Imported {result['imported']} events")
    
    def _load_csv_file(self):
        filepath = filedialog.askopenfilename(
            title="Load CSV File",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.csv_text.delete("1.0", tk.END)
            self.csv_text.insert("1.0", content)
    
    def _load_namedays_csv_file(self):
        filepath = filedialog.askopenfilename(
            title="Load Name Days CSV File",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.namedays_csv_text.delete("1.0", tk.END)
            self.namedays_csv_text.insert("1.0", content)
    
    def _import_namedays_csv_text(self):
        """Import name days from CSV text widget."""
        if not self.cal_year:
            return
        
        content = self.namedays_csv_text.get("1.0", tk.END).strip()
        if not content:
            return
        
        generator = CalendarGenerator(self.cal_year)
        result = generator.import_csv_name_days(content)
        
        self._refresh_previews()
        self._on_month_change()
        self._refresh_events_list()
        
        msg = f"Imported {result['imported']} name days"
        if result['errors']:
            msg += f"\nErrors: {len(result['errors'])}"
            for err in result['errors'][:5]:
                msg += f"\n  - {err}"
            if len(result['errors']) > 5:
                msg += f"\n  ... and {len(result['errors']) - 5} more"
        
        messagebox.showinfo("Import Result", msg)
        self.status_var.set(f"Imported {result['imported']} name days")
    
    def _export_settings(self):
        if not self.cal_year:
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Export Settings",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            if storage.export_settings(self.cal_year, filepath):
                self.status_var.set(f"Settings exported to {filepath}")
            else:
                messagebox.showerror("Error", "Failed to export settings")
    
    def _import_settings(self):
        if not self.cal_year:
            return
        
        filepath = filedialog.askopenfilename(
            title="Import Settings",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            if storage.import_settings(self.cal_year, filepath):
                self._update_ui_after_load()
                self.status_var.set(f"Settings imported from {filepath}")
            else:
                messagebox.showerror("Error", "Failed to import settings")
    
    def _year_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Year Settings")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.wait_visibility()
        dialog.grab_set()
        
        ttk.Label(dialog, text="Year:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        year_var = tk.StringVar(value=str(self.cal_year.year))
        ttk.Entry(dialog, textvariable=year_var, width=10).grid(row=0, column=1, padx=10, pady=10)
        
        ttk.Label(dialog, text="Global Cell Width:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        w_var = tk.IntVar(value=self.cal_year.global_cell_width)
        ttk.Spinbox(dialog, from_=60, to=300, textvariable=w_var, width=10).grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(dialog, text="Global Cell Height:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        h_var = tk.IntVar(value=self.cal_year.global_cell_height)
        ttk.Spinbox(dialog, from_=50, to=250, textvariable=h_var, width=10).grid(row=2, column=1, padx=10, pady=10)
        
        def apply():
            try:
                new_year = int(year_var.get())
                self.cal_year.year = new_year
                self.cal_year.global_cell_width = w_var.get()
                self.cal_year.global_cell_height = h_var.get()
                
                # Update month data years
                for month_data in self.cal_year.months.values():
                    month_data.year = new_year
                    for week in month_data.cells:
                        for cell in week:
                            cell.date = cell.date.replace(year=new_year)
                
                self._update_ui_after_load()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Invalid year")
        
        ttk.Button(dialog, text="Apply", command=apply).grid(row=3, column=0, columnspan=2, pady=20)
    
    def _global_cell_size(self):
        self._year_settings()
    
    def _weekend_colors(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Weekend Colors")
        dialog.geometry("350x200")
        dialog.transient(self.root)
        dialog.wait_visibility()
        dialog.grab_set()
        
        ttk.Label(dialog, text="Saturday Background:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        sat_btn = ColorButton(dialog, color=self.cal_year.weekend_colors.get("saturday", "#E8F0FE"))
        sat_btn.grid(row=0, column=1, padx=10, pady=10)
        
        ttk.Label(dialog, text="Sunday Background:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        sun_btn = ColorButton(dialog, color=self.cal_year.weekend_colors.get("sunday", "#FCE8E8"))
        sun_btn.grid(row=1, column=1, padx=10, pady=10)
        
        def apply():
            self.cal_year.weekend_colors["saturday"] = sat_btn.get_color()
            self.cal_year.weekend_colors["sunday"] = sun_btn.get_color()
            # Update weekend style background
            self.cal_year.default_weekend_style.bg_color = sat_btn.get_color()
            self.cal_year.default_weekend_style.weekend_bg_color = sun_btn.get_color()
            self.weekend_style_editor.set_style(self.cal_year.default_weekend_style)
            self.month_canvas.draw()
            self._refresh_previews()
            dialog.destroy()
        
        ttk.Button(dialog, text="Apply", command=apply).grid(row=2, column=0, columnspan=2, pady=20)
    
    def _edit_weekday_style(self):
        self.editor_notebook.select(self.styles_frame)
    
    def _edit_weekend_style(self):
        self.editor_notebook.select(self.styles_frame)
    
    def _set_view_mode(self, mode):
        pass
    
    def _refresh_events_list(self):
        """Refresh the events list for current month."""
        for item in self.events_tree.get_children():
            self.events_tree.delete(item)
        
        if not self.cal_year or self.current_month not in self.cal_year.months:
            return
        
        month_data = self.cal_year.months[self.current_month]
        for week in month_data.cells:
            for cell in week:
                if cell.is_current_month and cell.events:
                    for event in cell.events:
                        style_str = "Custom" if cell.custom_style else "Default"
                        if cell.layout:
                            style_str += " + Layout"
                        if event.category:
                            style_str += f" + Cat:{event.category}"
                        if event.layout:
                            style_str += " + EvLayout"
                        self.events_tree.insert("", "end", values=(
                            f"{cell.day_number:02d}.{self.current_month:02d}",
                            event.name,
                            event.category or "-",
                            style_str
                        ))
    
    def _edit_selected_event(self):
        selection = self.events_tree.selection()
        if not selection:
            return
        
        item = self.events_tree.item(selection[0])
        values = item['values']
        date_str, event_name, category, _ = values
        day = int(date_str.split('.')[0])
        
        # Find the event
        month_data = self.cal_year.months[self.current_month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    for event in cell.events:
                        if event.name == event_name:
                            self._edit_event_dialog(cell, event)
                            return
    
    def _edit_event_dialog(self, cell, event):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Edit Event - Day {cell.day_number}")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Event Name:").pack(anchor="w", padx=10, pady=5)
        name_var = tk.StringVar(value=event.name)
        ttk.Entry(dialog, textvariable=name_var, width=40).pack(fill="x", padx=10, pady=2)
        
        ttk.Label(dialog, text="Category:").pack(anchor="w", padx=10, pady=5)
        cat_var = tk.StringVar(value=event.category)
        cat_combo = ttk.Combobox(dialog, textvariable=cat_var, width=38)
        cat_combo['values'] = [""] + sorted(self.cal_year.categories.keys())
        cat_combo.pack(fill="x", padx=10, pady=2)
        
        ttk.Label(dialog, text="Icon (emoji):").pack(anchor="w", padx=10, pady=5)
        icon_var = tk.StringVar(value=event.icon)
        ttk.Entry(dialog, textvariable=icon_var, width=40).pack(fill="x", padx=10, pady=2)
        
        # Custom style checkbox
        use_custom = tk.BooleanVar(value=event.custom_style is not None)
        ttk.Checkbutton(dialog, text="Use custom cell style for this event", variable=use_custom).pack(anchor="w", padx=10, pady=5)
        
        # Custom layout checkbox
        use_custom_layout = tk.BooleanVar(value=event.layout is not None)
        ttk.Checkbutton(dialog, text="Use custom layout for this event", variable=use_custom_layout).pack(anchor="w", padx=10, pady=5)
        
        def on_ok():
            event.name = name_var.get().strip()
            event.category = cat_var.get()
            event.icon = icon_var.get()
            if not use_custom.get():
                event.custom_style = None
            if not use_custom_layout.get():
                event.layout = None
            else:
                # Open layout editor
                self._edit_event_layout(cell, event)
            self.month_canvas.draw()
            self._refresh_previews()
            self._refresh_events_list()
            dialog.destroy()
        
        ttk.Button(dialog, text="Save", command=on_ok).pack(pady=10)
        ttk.Button(dialog, text="Cancel", command=dialog.destroy).pack()
    
    def _remove_selected_event(self):
        selection = self.events_tree.selection()
        if not selection:
            return
        
        item = self.events_tree.item(selection[0])
        values = item['values']
        date_str, event_name, _, _ = values
        day = int(date_str.split('.')[0])
        
        month_data = self.cal_year.months[self.current_month]
        for week in month_data.cells:
            for cell in week:
                if cell.day_number == day and cell.is_current_month:
                    cell.events = [e for e in cell.events if e.name != event_name]
                    self.month_canvas.draw()
                    self._refresh_previews()
                    self._refresh_events_list()
                    return
    
    def _generate_all(self):
        """Generate all months for the year."""
        if not self.cal_year:
            return
        
        generator = CalendarGenerator(self.cal_year)
        generator.generate_year()
        self._refresh_previews()
        self._on_month_change()
        self.status_var.set("Generated all 12 months")
    
    def _show_about(self):
        messagebox.showinfo("About", 
            "Calendar Generator\n\n"
            "A desktop application for creating customizable monthly calendars.\n\n"
            "Features:\n"
            "• PNG and HTML export\n"
            "• Custom cell styling\n"
            "• Name days support\n"
            "• Event categories\n"
            "• CSV import\n"
            "• Per-cell overrides\n"
            "• Language support (English/Polish)\n"
            "• Configurable abbreviation levels\n"
            "• Flexible cell layout (global, category, cell, event)\n\n"
            "Built with Python & Tkinter")


def main():
    root = tk.Tk()
    app = CalendarApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()