import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from functools import partial
from typing import Callable

class SECSearchApp:
    BG_COLOR: str = "#f6faf8"
    SURFACE_COLOR: str = "#e3efe9"
    FONT_COLOR: str = "#12312b"
    ACCENT_COLOR: str = "#10b981"
    FONT_FAMILY: str = "Segoe UI"
    
    def __init__(self, root: tk.Tk, search_functions: dict[str, Callable[[str], list[dict]]]):
        """
        Build the main window and its widgets.
        Args:
            root (tk.Tk): Main Tkinker window.
            search_functions (dict[str, Callable[[str], list[dict]]]): Dropdown label mapped
                to the function that runs that search, e.g. {"BM25": retriever.bm25_retrieve}
        Returns:
            None: Widgets are created.
        """
        self.root = root
        self.search_functions = search_functions

        # Set background color
        root.configure(bg = self.BG_COLOR)
        # Set title
        root.title("SEC Fillings Seach")
        # Set size
        root.geometry("800x500")
        root.resizable(900, 900)
        
        # Set main title
        self.title_label = tk.Label(root, text = "SEC Search Engine", font = (self.FONT_FAMILY, 24, "bold"), fg = self.FONT_COLOR, bg = self.BG_COLOR)
        self.title_label.pack(pady = 30)

        # Tab bar for two windoes
        self.tab_bar = tk.Frame(root, bg = self.BG_COLOR)
        self.tab_bar.pack(fill = "x", padx = 10)
        self.tab_bar.columnconfigure((0,1), weight = 1, uniform = "tabs")

        # Container that holds the pages
        self.content = tk.Frame(root, bg = self.BG_COLOR)
        self.content.pack(fill = "both", expand = True, padx = 10, pady = (0, 10))

        # Dictionaries to find each tab's widgets by name 
        self.tab_buttons = {}
        self.tab_underlines = {}
        self.pages = {}
        for column, name in enumerate(["Search", "Analysis"]):
            self.tab_buttons[name] = ctk.CTkButton(
                self.tab_bar, text = name, font = (self.FONT_FAMILY, 14, "bold"),
                corner_radius = 12, height = 36,
                fg_color = self.SURFACE_COLOR,
                hover_color = self.SURFACE_COLOR,
                text_color = self.FONT_COLOR,
                bg_color = self.BG_COLOR,
                command = partial(self.show_tab, name)
            )
            # Button goes in the first row of the tab bar, one column per tab
            self.tab_buttons[name].grid(row = 0, column = column, sticky = "ew")
            # Show_tab colors it for the active tab
            self.tab_underlines[name] = tk.Frame(self.tab_bar, height = 3)
            self.tab_underlines[name].grid(row = 1, column = column, sticky = "ew")

            # One page per tab
            self.pages[name] = tk.Frame(self.content, bg = self.BG_COLOR)
            self.pages[name].place(relx = 0, rely = 0, relwidth = 1, relheight = 1)

        # Put the widgets of each tab inside these frames
        self.search_tab = self.pages["Search"]
        self.analysis_tab = self.pages["Analysis"]

        # Search bar row
        self.search_bar = tk.Frame(self.search_tab, bg = self.BG_COLOR)
        self.search_bar.pack(fill = "x", padx = 10, pady = 20)
        self.search_bar.columnconfigure(0, weight = 1)

        # Text box for the query
        self.search_input = ctk.CTkEntry(self.search_bar, placeholder_text = "Search fillings....",
                                         height = 36, corner_radius = 12, border_width = 0, 
                                         fg_color = self.SURFACE_COLOR, text_color = self.FONT_COLOR,
                                         bg_color = self.BG_COLOR, font = (self.FONT_FAMILY, 13))
        self.search_input.grid(row = 0, column = 0, sticky = "ew")

        # Dropdown to choose type of search
        self.search_type_menu = ctk.CTkOptionMenu(self.search_bar, values = list(self.search_functions), width = 100,
                                                 height = 36, corner_radius = 12, fg_color = self.SURFACE_COLOR,
                                                 button_color = self.SURFACE_COLOR, text_color = self.FONT_COLOR,
                                                 dropdown_fg_color = self.BG_COLOR, dropdown_text_color = self.FONT_COLOR,
                                                 dropdown_hover_color = self.SURFACE_COLOR, bg_color = self.BG_COLOR,
                                                 font = (self.FONT_FAMILY, 13))
        self.search_type_menu.grid(row = 0, column = 1, padx=(8, 0))

        # Search button 
        self.search_button = ctk.CTkButton(self.search_bar, text = "Search", width = 80,
                                                 height = 36, corner_radius = 12, fg_color = self.ACCENT_COLOR,
                                                 hover_color = self.ACCENT_COLOR, text_color = self.FONT_COLOR,
                                                 bg_color = self.BG_COLOR, font = (self.FONT_FAMILY, 13),
                                                 command = self.on_search)
        
        self.search_button.grid(row = 0, column = 2, padx=(8, 0))
        self.search_input.bind("<Return>", self.on_search)

        # PLACE HOLDERS REMOVE
        tk.Label(self.analysis_tab, text = "Analysis tab", bg = self.BG_COLOR, fg = self.FONT_COLOR).pack(pady = 40)
        self.status_label = tk.Label(self.search_tab, text = "", bg = self.BG_COLOR,
                                     fg = self.FONT_COLOR, font = (self.FONT_FAMILY, 12))
        self.status_label.pack(pady = 10)
        #--------------------------

        # Start on the Search tab
        self.show_tab("Search")


    def show_tab(self, name: str) -> None:
        """Show one tab and style the tab bar.

        Args:
            name (str): Tab to show.

        Returns:
            None: Colors and the visible page are updated in place.
        """
        for tab_name, button in self.tab_buttons.items():
            is_active = False
            if tab_name == name:
                is_active = True
            button.configure(fg_color = self.BG_COLOR if is_active else self.SURFACE_COLOR,
                            hover_color = self.BG_COLOR if is_active else self.SURFACE_COLOR)
            self.tab_underlines[tab_name].configure(bg=self.ACCENT_COLOR if is_active else self.SURFACE_COLOR)
        self.pages[name].tkraise()

    def on_search(self, event: tk.Event | None = None) -> None:
        """Read the query and search type and show them (test only, no retrieval yet).

        Args:
            event (tk.Event | None): Key event when triggered by Enter; None for the button.

        Returns:
            None: The status label and the console are updated.
        """
        
        query = self.search_input.get().strip()
        search_type = self.search_type_menu.get()
        results = self.search_functions[search_type](query)

        message = f"{len(results)} results for '{query}' with {search_type}"
        self.status_label.configure(text = message)
        