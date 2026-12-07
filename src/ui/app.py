import tkinter as tk
import customtkinter as ctk
from functools import partial
from typing import Callable
import plotly.graph_objects as go
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from src.postprocessing.sentiment import extract_sentiments, get_sentiment_label

class SECSearchApp:
    BG_COLOR: str = "#f6faf8"
    SURFACE_COLOR: str = "#e3efe9"
    FONT_COLOR: str = "#12312b"
    ACCENT_COLOR: str = "#10b981"
    ACCENT_LIGHT_COLOR: str = "#6ee7b7"
    FONT_FAMILY: str = "Segoe UI"
    SNIPPET_WRAP: int = 600

    SCORE_STYLES: dict[str, dict[str, str]] = {
        "BM25": {"label": "BM25", "format": "{:.2f}"},
        "Semantic": {"label": "Similarity", "format": "{:.2f}"},
        "Hybrid": {"label": "Hybrid", "format": "{:.3f}"},
    }

    SENTIMENT_COLORS: dict[str, str] = {"Negative": "#fca5a5", "Neutral": "#d1d5db", "Positive": "#6ee7b7"}
    
    def __init__(self, root: tk.Tk, 
                 search_functions: dict[str, Callable[[str], list[dict]]], 
                 analysis_functions: dict[str, Callable[[], Figure]]):
        """
        Build the main window and its widgets.
        Args:
            root (tk.Tk): Main Tkinker window.
            search_functions (dict[str, Callable[[str], list[dict]]]): Dropdown label mapped
                to the function that runs that search, e.g. {"BM25": retriever.bm25_retrieve}
            analysis_functions: dict[str, Callable[[], Figure]]: Dropdown label mapped
                to the function that builds that plot, e.g. {"Topics 2D": partial(plot_topics, dims = 2)}
        Returns:
            None: Widgets are created.
        """
        self.root = root
        self.search_functions = search_functions
        self.analysis_functions = analysis_functions
        self.last_results = []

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

        # Dropdown to choose how many results to show
        self.k_menu = ctk.CTkOptionMenu(self.search_bar, values = ["5", "10", "20", "50"], width = 70,
                                        height = 36, corner_radius = 12, fg_color = self.SURFACE_COLOR,
                                        button_color = self.SURFACE_COLOR, text_color = self.FONT_COLOR,
                                        dropdown_fg_color = self.BG_COLOR, dropdown_text_color = self.FONT_COLOR,
                                        dropdown_hover_color = self.SURFACE_COLOR, bg_color = self.BG_COLOR,
                                        font = (self.FONT_FAMILY, 13))
        self.k_menu.set("10")
        self.k_menu.grid(row = 0, column = 2, padx = (8, 0))

        # Search button 
        self.search_button = ctk.CTkButton(self.search_bar, text = "Search", width = 80,
                                                 height = 36, corner_radius = 12, fg_color = self.ACCENT_COLOR,
                                                 hover_color = self.ACCENT_COLOR, text_color = self.FONT_COLOR,
                                                 bg_color = self.BG_COLOR, font = (self.FONT_FAMILY, 13),
                                                 command = self.on_search)
        
        self.search_button.grid(row = 0, column = 3, padx=(8, 0))
        self.search_input.bind("<Return>", self.on_search)

        # Scrollable area where the result cards are placed
        self.results_frame = ctk.CTkScrollableFrame(
            self.search_tab, fg_color = self.BG_COLOR, corner_radius = 0,
            scrollbar_button_color = self.SURFACE_COLOR,
            scrollbar_button_hover_color = self.ACCENT_COLOR
        )
        self.results_frame.pack(fill = "both", expand = True, padx = 10, pady = (0,10))

        # Detail view
        self.detail_frame = ctk.CTkFrame(self.search_tab, fg_color = self.BG_COLOR, corner_radius = 0)

        # Status line to show number of results
        self.status_label = tk.Label(self.search_tab, text = "", bg = self.BG_COLOR,
                                     fg = self.FONT_COLOR, font = (self.FONT_FAMILY, 12))
        self.status_label.pack(pady = 10)

        # Start on the Search tab
        self.show_tab("Search")

        # Analysis tab: pick a plot and open it
        self.analysis_bar = tk.Frame(self.analysis_tab, bg = self.BG_COLOR)
        self.analysis_bar.pack(fill = "x", padx = 10, pady = 20)
        self.analysis_bar.columnconfigure(0, weight = 1)

        self.analysis_menu = ctk.CTkOptionMenu(self.analysis_bar, values = list(self.analysis_functions),
                                               height = 36, corner_radius = 12, fg_color = self.SURFACE_COLOR,
                                               button_color = self.SURFACE_COLOR, text_color = self.FONT_COLOR,
                                               dropdown_fg_color = self.BG_COLOR, dropdown_text_color = self.FONT_COLOR,
                                               dropdown_hover_color = self.SURFACE_COLOR, bg_color = self.BG_COLOR,
                                               font = (self.FONT_FAMILY, 13))
        self.analysis_menu.grid(row = 0, column = 0, sticky = "ew")

        self.analysis_button = ctk.CTkButton(self.analysis_bar, text = "Show plot", width = 100,
                                             height = 36, corner_radius = 12, fg_color = self.ACCENT_COLOR,
                                             hover_color = self.ACCENT_COLOR, text_color = self.FONT_COLOR,
                                             bg_color = self.BG_COLOR, font = (self.FONT_FAMILY, 13),
                                             command = self.on_show_plot)
        self.analysis_button.grid(row = 0, column = 1, padx = (8, 0))

        self.analysis_status = tk.Label(self.analysis_tab, text = "", bg = self.BG_COLOR,
                                        fg = self.FONT_COLOR, font = (self.FONT_FAMILY, 12))
        self.analysis_status.pack(pady = 10)

        # Area where the selected plot is embedded
        self.plot_frame = tk.Frame(self.analysis_tab, bg = self.BG_COLOR)
        self.plot_frame.pack(fill = "both", expand = True, padx = 10, pady = (0, 10))


    def show_tab(self, name: str) -> None:
        """Show one tab and style the tab bar.

        Args:
            name (str): Tab to show.

        Returns:
            None: Colors and the visible page are updated in place.
        """
        # Configure buttons for each tab
        for tab_name, button in self.tab_buttons.items():
            is_active = False
            if tab_name == name:
                is_active = True
            button.configure(fg_color = self.BG_COLOR if is_active else self.SURFACE_COLOR,
                            hover_color = self.BG_COLOR if is_active else self.SURFACE_COLOR)
            self.tab_underlines[tab_name].configure(bg=self.ACCENT_COLOR if is_active else self.SURFACE_COLOR)
        self.pages[name].tkraise()

    def create_result_header(self, parent: ctk.CTkFrame, result: dict, search_type: str) -> ctk.CTkFrame:
        """Build the header of a result: document name, score pill and tags.

        Args:
            parent (ctk.CTkFrame): Frame that will contain the header.
            result (dict): Chunk with id, company, industry, year and score.
                For Hybrid it may also include bm25_rank and semantic_rank.
            search_type (str): "BM25", "Semantic" or "Hybrid".

        Returns:
            ctk.CTkFrame: Header ready to be placed with pack or grid.
        """
        # Creates header
        header = ctk.CTkFrame(parent, fg_color = "transparent")
        header.columnconfigure(0, weight = 1) 

        # Document name
        ctk.CTkLabel(header, text = result["id"], anchor = "w", text_color = self.FONT_COLOR,
                     font = (self.FONT_FAMILY, 14, "bold")).grid(row = 0, column = 0, sticky = "w", pady = (0, 4))

        # Score pill
        style = self.SCORE_STYLES.get(search_type, {"label": "Score", "format": "{:.2f}"})
        score_text = f"{style['label']} {style['format'].format(result['score'])}"
        ctk.CTkLabel(header, text = score_text, width = 120, height = 24,
                     corner_radius = 8, fg_color = self.ACCENT_LIGHT_COLOR, text_color = self.FONT_COLOR,
                     font = (self.FONT_FAMILY, 12, "bold")).grid(row = 0, column = 1, pady = (0, 4))

        # Tags with company, industry and year
        tag_texts = [result["company"], result["industry"].capitalize(), str(result["year"])]
        if search_type == "Hybrid":
            # Show the position each method gave this chunk, when the retriever provides it
            for key, label in (("bm25_rank", "BM25"), ("semantic_rank", "Semantic")):
                if key in result:
                    tag_texts.append(f"{label} rank {result[key]}")

        tags = ctk.CTkFrame(header, fg_color = "transparent")
        tags.grid(row = 1, column = 0, columnspan = 2, sticky = "w")
        for text in tag_texts:
            ctk.CTkLabel(tags, text = text, height = 22, corner_radius = 8,
                         fg_color = self.BG_COLOR, text_color = self.FONT_COLOR,
                         font = (self.FONT_FAMILY, 11)).pack(side = "left", padx = (0, 6))

        # Sentiment tag of the chunk: negative, neutral or positive
        polarity = extract_sentiments(result["contents"])
        sentiment_label = get_sentiment_label(polarity)
        ctk.CTkLabel(tags, text = f"{sentiment_label} ({polarity:+.2f})", height = 22, corner_radius = 8,
                     fg_color = self.SENTIMENT_COLORS[sentiment_label], text_color = self.FONT_COLOR,
                     font = (self.FONT_FAMILY, 11)).pack(side = "left", padx = (0, 6))

        return header
        

    def on_search(self, event: tk.Event | None = None) -> None:
        """Read the query and search type and show them (test only, no retrieval yet).

        Args:
            event (tk.Event | None): Key event when triggered by Enter; None for the button.

        Returns:
            None: The status label and the console are updated.
        """
        query = self.search_input.get().strip()
        search_type = self.search_type_menu.get()
        k = int(self.k_menu.get())
        results = self.search_functions[search_type](query, k = k)

        message = f"{len(results)} results for '{query}' with {search_type}"
        self.status_label.configure(text = message)
        self.last_results = results
        self.show_results(results, search_type)

    def show_results(self, results: list[dict], search_type: str) -> None:
        """Replace the cards in the scrollable area with the new results.

        Args:
            results (list[dict]): Chunks with id, contents, company, industry, year and score.
            search_type (str): Search used ("BM25", "Semantic" or "Hybrid"); changes how cards look.

        Returns:
            None: The results area is redrawn in place.
        """
        self.show_results_view()
        
        # Remove the cards from the previous search
        for child in self.results_frame.winfo_children():
            child.destroy()

        if not results:
            return

        for result in results:
            self.create_result_card(result, search_type).pack(fill = "x", pady = (0, 10))

    def create_result_card(self, result: dict, search_type: str) -> ctk.CTkFrame:
        """Build one result card with a button to open the full text.

        Args:
            result (dict): Chunk with id, contents, company, industry, year and score.
            search_type (str): "BM25", "Semantic" or "Hybrid".

        Returns:
            ctk.CTkFrame: Card ready to be placed with pack or grid.
        """
        card = ctk.CTkFrame(self.results_frame, corner_radius = 12, fg_color = self.SURFACE_COLOR)
        card.columnconfigure(0, weight = 1)

        # Shared header
        header = self.create_result_header(card, result, search_type)
        header.grid(row = 0, column = 0, sticky = "ew", padx = 14, pady = (12, 0))

        # Short preview of the chunk text
        snippet = result["contents"][:220].strip()
        if len(result["contents"]) > 220:
            snippet += "…"
        ctk.CTkLabel(card, text = snippet, anchor = "w", justify = "left",
                     wraplength = self.SNIPPET_WRAP, text_color = self.FONT_COLOR,
                     font = (self.FONT_FAMILY, 12)).grid(
            row = 1, column = 0, sticky = "w", padx = 14, pady = (8, 8))

        # Button that opens the detail view for this result
        ctk.CTkButton(card, text = "View text", width = 120, height = 30, corner_radius = 10,
                      fg_color = self.BG_COLOR, hover_color = self.ACCENT_COLOR,
                      text_color = self.FONT_COLOR, bg_color = self.SURFACE_COLOR,
                      font = (self.FONT_FAMILY, 12, "bold"),
                      command = partial(self.show_detail, result, search_type),
                      ).grid(row = 2, column = 0, sticky = "e", padx = 14, pady = (0, 12))

        return card
        
    def show_detail(self, result: dict, search_type: str) -> None:
        """Hide the results list and show the full text of one result.

        Args:
            result (dict): Chunk with id, contents, company, industry, year and score.
            search_type (str): "BM25", "Semantic" or "Hybrid".

        Returns:
            None: The detail view replaces the results list.
        """
        # Hide the list 
        self.results_frame.pack_forget()  
        for child in self.detail_frame.winfo_children():
            child.destroy() 

        # Back button
        ctk.CTkButton(self.detail_frame, text = "← Back to results", width = 150, height = 32,
                      corner_radius = 10, fg_color = self.SURFACE_COLOR, hover_color = self.ACCENT_COLOR,
                      text_color = self.FONT_COLOR, bg_color = self.BG_COLOR,
                      font = (self.FONT_FAMILY, 12, "bold"),
                      command = self.show_results_view).pack(anchor = "w", pady = (0, 10))

        # Card with the header and the full text
        detail_card = ctk.CTkFrame(self.detail_frame, corner_radius = 12, fg_color = self.SURFACE_COLOR)
        detail_card.pack(fill = "both", expand = True)
        detail_card.columnconfigure(0, weight = 1)
        detail_card.rowconfigure(1, weight = 1)

        header = self.create_result_header(detail_card, result, search_type)
        header.grid(row = 0, column = 0, sticky = "ew", padx = 14, pady = (12, 8))

        textbox = ctk.CTkTextbox(detail_card, wrap = "word", corner_radius = 8,
                                 fg_color = self.BG_COLOR, text_color = self.FONT_COLOR,
                                 font = (self.FONT_FAMILY, 13))
        textbox.grid(row = 1, column = 0, sticky = "nsew", padx = 14, pady = (0, 14))
        
        # replace with the whole filing text
        textbox.insert("1.0", result["contents"])  
        textbox.configure(state = "disabled")

        self.detail_frame.pack(fill = "both", expand = True, padx = 10, pady = (0, 10))

    def show_results_view(self) -> None:
        """Hide the detail view and show the results list again.

        Returns:
            None: The results list is visible again, with its previous scroll position.
        """
        self.detail_frame.pack_forget()
        self.results_frame.pack(fill = "both", expand = True, padx = 10, pady = (0, 10))

    def on_show_plot(self) -> None:
        """Build the selected plot and embed it in the Analysis tab.

        Returns:
            None
        """
        name = self.analysis_menu.get()
        self.analysis_status.configure(text = f"Building '{name}'...")
        self.root.update_idletasks()

        figure = self.analysis_functions[name](self.last_results)

        # Remove the previous plot
        for child in self.plot_frame.winfo_children():
            child.destroy()
        # Embed new one
        canvas = FigureCanvasTkAgg(figure, master = self.plot_frame)
        toolbar = NavigationToolbar2Tk(canvas, self.plot_frame, pack_toolbar = False)
        toolbar.update()
        toolbar.pack(side = "bottom", fill = "x")
        canvas.get_tk_widget().pack(fill = "both", expand = True)
        canvas.draw()
        self.analysis_status.configure(text = "")
