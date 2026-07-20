import csv
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, filedialog

import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from data.database import (
    road_network,
    ROAD_TYPES,
    apply_road_filter,
    get_road_label,
)
from algorithms import (
    run_bfs, run_dfs, run_iddfs, run_ucs, run_astar,
    run_hill_climbing, run_genetic_algorithm, calculate_expenses,
)
from smart_features import (
    VEHICLES, TRAFFIC_FACTORS, WEATHER_FACTORS, ROAD_FACTORS, PASSENGER_TRANSPORT,
    calculate_trip, alternative_routes, smart_algorithm,
    get_route_rest_areas, compare_transport_options, recommend_transport_mode,
    get_transport_route, estimate_route_fares, calculate_passenger_fare,
)
from gui.auth_ui import build_auth_background, PANEL as AUTH_PANEL, CARD as AUTH_CARD
from gui.auth_ui import INPUT as AUTH_INPUT, BORDER as AUTH_BORDER, ACCENT as AUTH_ACCENT
from gui.auth_ui import WHITE as AUTH_WHITE, MUTED as AUTH_MUTED, BG as AUTH_BG
from gui.dashboard_ui import (
    create_section_header, create_stat_card, create_action_button,
    build_dashboard_accent, build_top_bar,
)
from gui.theme import get_theme, toggle_theme, theme_label
from database import (
    initialize_database,
    create_user,
    authenticate_user,
    save_route_search,
    fetch_route_history,
    clear_route_history,
    delete_route_history,
    update_user_profile,
    change_password,
    get_user_statistics,
    list_users,
    set_user_role,
    delete_user,
)

BG_COLOR = "#06111F"
PANEL_BG = "#0F1F33"
CARD_BG = "#15263C"
INPUT_BG = "#071426"
GRAPH_BG = "#050F1E"
BORDER_COLOR = "#29415F"
FG_COLOR = "#F8FAFC"
MUTED_COLOR = "#94A3B8"
CYAN = "#22D3EE"
ORANGE = "#FF9700"
GREEN = "#34D399"
PURPLE = "#A78BFA"
BLUE = "#60A5FA"
PINK = "#FB7185"

current_user = None
last_result = None

stat_cards = []
dashboard_status = {}
result_values = {}
preview_viewport = None
preview_inner = None
preview_window_id = None
dashboard_accent_canvas = None
preview_axis = None
preview_canvas = None
preview_figure = None

ALGORITHMS = {
    "BFS": run_bfs,
    "DFS": run_dfs,
    "IDDFS": run_iddfs,
    "UCS": run_ucs,
    "A*": run_astar,
    "Hill Climbing": run_hill_climbing,
    "Genetic Algorithm": run_genetic_algorithm,
}


def get_inputs():
    start, goal = source_var.get(), dest_var.get()
    try:
        mileage = float(mileage_entry.get())
        price = float(price_entry.get())
    except ValueError:
        messagebox.showerror("Input Error", "Mileage and petrol price must be valid numbers.")
        return None
    if start == goal:
        messagebox.showerror("Input Error", "Source and destination cannot be the same.")
        return None
    if mileage <= 0 or price < 0:
        messagebox.showerror("Input Error", "Mileage must be above zero and price cannot be negative.")
        return None
    return start, goal, mileage, price


def build_visible_graph(path=None):
    """Build the graph shown in the result window.

    The result screen intentionally draws only the final discovered route.
    This prevents DFS/IDDFS results from becoming crowded when many cities
    are visited and keeps every city, road and distance readable.
    """
    graph = nx.Graph()
    if not path:
        return graph

    graph.add_nodes_from(path)
    for first, second in zip(path, path[1:]):
        graph.add_edge(first, second, weight=road_network[first][second])
    return graph


def clear_positions(path):
    """Arrange route cities in clean left-to-right serpentine rows."""
    count = len(path)
    if count <= 6:
        columns = count
    elif count <= 12:
        columns = 6
    elif count <= 18:
        columns = 6
    elif count <= 24:
        columns = 6
    else:
        columns = 7

    positions = {}
    for index, city in enumerate(path):
        row = index // columns
        slot = index % columns
        column = slot if row % 2 == 0 else columns - 1 - slot
        positions[city] = (column, -row * 1.72)
    return positions, columns


def render_route_graph(axis, canvas, path=None):
    axis.clear()
    axis.set_facecolor(GRAPH_BG)
    graph = build_visible_graph(path)
    if not path or not graph.nodes:
        axis.set_axis_off()
        canvas.draw_idle()
        return

    positions, columns = clear_positions(path)
    route_edges = list(zip(path, path[1:]))
    count = len(path)

    if count <= 12:
        node_size, number_font, city_font, distance_font = 1450, 11, 9.2, 8.5
    elif count <= 20:
        node_size, number_font, city_font, distance_font = 1120, 10, 8.2, 7.8
    elif count <= 28:
        node_size, number_font, city_font, distance_font = 900, 9, 7.4, 7.1
    else:
        node_size, number_font, city_font, distance_font = 760, 8, 6.8, 6.5

    # Route roads: a neutral base plus an orange highlight, matching the sample.
    nx.draw_networkx_edges(
        graph, positions, edgelist=route_edges, ax=axis,
        edge_color="#5B6778", width=3.0, alpha=0.95
    )
    nx.draw_networkx_edges(
        graph, positions, edgelist=route_edges, ax=axis,
        edge_color=ORANGE, width=4.5, alpha=0.98
    )

    # All normal route nodes.
    nx.draw_networkx_nodes(
        graph, positions, nodelist=path, ax=axis,
        node_color=ORANGE, edgecolors="white", linewidths=2.3,
        node_size=node_size
    )
    nx.draw_networkx_nodes(
        graph, positions, nodelist=[path[0]], ax=axis,
        node_color=GREEN, edgecolors="white", linewidths=2.8,
        node_size=node_size * 1.08
    )
    nx.draw_networkx_nodes(
        graph, positions, nodelist=[path[-1]], ax=axis,
        node_color=PINK, edgecolors="white", linewidths=2.8,
        node_size=node_size * 1.08
    )

    nx.draw_networkx_labels(
        graph, positions,
        labels={city: str(index + 1) for index, city in enumerate(path)},
        ax=axis, font_color="white", font_size=number_font,
        font_weight="bold"
    )

    # City names are always below circles and never overlap the node number.
    city_offset = 0.43 if count <= 20 else 0.39
    for city, (x, y) in positions.items():
        axis.text(
            x, y - city_offset, city,
            color=FG_COLOR, fontsize=city_font, fontweight="bold",
            ha="center", va="top", clip_on=False, zorder=20,
            bbox={"facecolor": GRAPH_BG, "edgecolor": "none", "pad": 0.25}
        )

    # Put each distance in a separate dark box at the middle of its road.
    for first, second in route_edges:
        x1, y1 = positions[first]
        x2, y2 = positions[second]
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        length = max((dx * dx + dy * dy) ** 0.5, 0.001)
        # Horizontal roads: label slightly above. Vertical turns: label to the right.
        if abs(dx) >= abs(dy):
            label_x, label_y = mid_x, mid_y + 0.18
        else:
            label_x, label_y = mid_x + 0.16, mid_y
        axis.text(
            label_x, label_y, get_road_label(first, second),
            color=FG_COLOR, fontsize=distance_font, fontweight="bold",
            ha="center", va="center", zorder=25,
            bbox={"facecolor": INPUT_BG, "edgecolor": BORDER_COLOR,
                  "boxstyle": "round,pad=0.30", "alpha": 1.0}
        )

    rows = (count + columns - 1) // columns
    axis.set_xlim(-0.82, max(columns - 1, 1) + 0.82)
    axis.set_ylim(-(rows - 1) * 1.72 - 0.92, 0.78)
    axis.set_aspect("auto")
    axis.margins(0)
    axis.set_axis_off()
    canvas.draw_idle()

def show_graph_window(path, algorithm_name, distance, explored, elapsed, fuel, cost):
    """Open route output on a separate high-resolution full-screen window."""
    output = tk.Toplevel(window)
    output.title(f"Route Result - {algorithm_name}")
    output.configure(bg=BG_COLOR)
    output.minsize(1200, 760)

    # Open as a completely separate full-screen result screen.
    output.update_idletasks()
    try:
        output.attributes("-fullscreen", True)
    except tk.TclError:
        try:
            output.state("zoomed")
        except tk.TclError:
            output.attributes("-zoomed", True)

    output.bind("<F11>", lambda e: output.attributes(
        "-fullscreen", not bool(output.attributes("-fullscreen"))))
    output.bind("<Escape>", lambda e: output.attributes("-fullscreen", False))
    output.focus_force()

    output.grid_columnconfigure(0, weight=1)
    output.grid_rowconfigure(1, weight=1)

    header = tk.Frame(output, bg=PANEL_BG, padx=28, pady=14,
                      highlightbackground=BORDER_COLOR, highlightthickness=1)
    header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))
    header.grid_columnconfigure(1, weight=1)

    badge = tk.Label(header, text="02", bg="#08334A", fg=CYAN,
                     font=("Segoe UI", 11, "bold"), padx=14, pady=10)
    badge.grid(row=0, column=0, rowspan=2, padx=(0, 14))
    tk.Label(header, text="Weighted Road Network", bg=PANEL_BG, fg=FG_COLOR,
             font=("Segoe UI", 20, "bold")).grid(row=0, column=1, sticky="w")
    tk.Label(header, text="Highlighted roads show the selected route.",
             bg=PANEL_BG, fg=MUTED_COLOR,
             font=("Segoe UI", 10)).grid(row=1, column=1, sticky="w", pady=(2, 0))

    legend = tk.Frame(header, bg=PANEL_BG)
    legend.grid(row=0, column=2, rowspan=2, sticky="e")
    tk.Label(legend, text="━━", bg=PANEL_BG, fg="#52627A",
             font=("Segoe UI", 13, "bold")).pack(side="left")
    tk.Label(legend, text="Road", bg=PANEL_BG, fg=MUTED_COLOR,
             font=("Segoe UI", 9)).pack(side="left", padx=(5, 18))
    tk.Label(legend, text="━━", bg=PANEL_BG, fg=ORANGE,
             font=("Segoe UI", 13, "bold")).pack(side="left")
    tk.Label(legend, text="Selected Route", bg=PANEL_BG, fg=MUTED_COLOR,
             font=("Segoe UI", 9)).pack(side="left", padx=(5, 18))
    tk.Button(legend, text="Route Details", command=lambda: show_route_details(path),
              bg=PURPLE, fg="white", relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left", padx=(0, 8))
    tk.Button(legend, text="Save PDF", command=save_route_pdf,
              bg=GREEN, fg=BG_COLOR, relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left", padx=(0, 8))
    tk.Button(legend, text="Close  ✕", command=output.destroy,
              bg=INPUT_BG, fg=FG_COLOR, activebackground=CARD_BG,
              activeforeground=FG_COLOR, relief="flat", cursor="hand2",
              font=("Segoe UI", 9, "bold"), padx=12, pady=7).pack(side="left")

    graph_holder = tk.Frame(output, bg=GRAPH_BG,
                            highlightbackground=BORDER_COLOR, highlightthickness=1)
    graph_holder.grid(row=1, column=0, sticky="nsew", padx=18, pady=(8, 18))

    # High DPI figure stays crisp on Full HD, 2K, 4K and 8K displays.
    screen_w = max(output.winfo_screenwidth(), 1200)
    screen_h = max(output.winfo_screenheight(), 760)
    figure_dpi = 150 if screen_w >= 2500 else 125
    figure = Figure(figsize=(screen_w / figure_dpi, (screen_h * 0.82) / figure_dpi),
                    dpi=figure_dpi, facecolor=GRAPH_BG)
    axis = figure.add_subplot(111)
    figure.subplots_adjust(left=0.025, right=0.975, top=0.965, bottom=0.045)
    canvas = FigureCanvasTkAgg(figure, master=graph_holder)
    canvas_widget = canvas.get_tk_widget()
    canvas_widget.configure(bg=GRAPH_BG, highlightthickness=0)
    canvas_widget.pack(fill="both", expand=True)
    render_route_graph(axis, canvas, path)

    # The output window intentionally contains only the graph.
    # Removing the lower cards gives long DFS routes maximum clear space.


def format_route_text(path, cities_per_line=5):
    """Format a long discovered route into complete readable lines."""
    if not path:
        return "No route calculated yet."
    lines = []
    for index in range(0, len(path), cities_per_line):
        group = path[index:index + cities_per_line]
        text = "  ➜  ".join(group)
        if index + cities_per_line < len(path):
            text += "  ➜"
        lines.append(text)
    return "\n".join(lines)



def _safe_trip_numbers():
    try:
        return {
            "mileage": float(mileage_entry.get()),
            "price": float(price_entry.get()),
            "passengers": max(1, int(passengers_var.get())),
            "luggage": max(0.0, float(luggage_var.get())),
            "budget": max(0.0, float(budget_var.get())),
            "hour": int(departure_hour_var.get()),
        }
    except ValueError:
        return None


def show_smart_trip_settings(path=None, alternatives=None):
    """Interactive real-life planner. Every setting refreshes the GUI instantly."""
    popup = tk.Toplevel(window)
    popup.title("Interactive Real-Life Trip Planner")
    popup.configure(bg=BG_COLOR)
    popup.minsize(980, 620)
    popup.update_idletasks()
    try:
        popup.state("zoomed")
    except tk.TclError:
        width = max(980, popup.winfo_screenwidth() - 30)
        height = max(620, popup.winfo_screenheight() - 70)
        popup.geometry(f"{width}x{height}+0+0")

    # F11 gives true full-screen; Escape returns to the maximized window.
    popup.bind("<F11>", lambda e: popup.attributes(
        "-fullscreen", not bool(popup.attributes("-fullscreen"))))
    popup.bind("<Escape>", lambda e: popup.attributes("-fullscreen", False))

    popup.grid_columnconfigure(1, weight=1)
    popup.grid_rowconfigure(1, weight=1)

    header = tk.Frame(popup, bg=PANEL_BG, padx=24, pady=16,
                      highlightbackground=BORDER_COLOR, highlightthickness=1)
    header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(16, 8))
    tk.Label(header, text="REAL-LIFE SMART TRIP PLANNER", bg=PANEL_BG, fg=CYAN,
             font=("Segoe UI", 21, "bold")).pack(side="left")
    live_status = tk.Label(header, text="● LIVE OUTPUT", bg=PANEL_BG, fg=GREEN,
                           font=("Segoe UI", 10, "bold"))
    live_status.pack(side="right", padx=12)
    def _close_planner():
        try:
            popup.unbind_all("<MouseWheel>")
            popup.unbind_all("<Button-4>")
            popup.unbind_all("<Button-5>")
        except tk.TclError:
            pass
        popup.destroy()

    popup.protocol("WM_DELETE_WINDOW", _close_planner)
    tk.Button(header, text="CLOSE", command=_close_planner, bg=INPUT_BG, fg=FG_COLOR,
              relief="flat", font=("Segoe UI", 9, "bold"), padx=15, pady=8).pack(side="right")

    # The complete planner body uses one real vertical canvas. This guarantees that
    # every field and button remains reachable even on 1366x768 screens or with
    # Windows display scaling enabled.
    body_shell = tk.Frame(popup, bg=BG_COLOR)
    body_shell.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=16, pady=(8, 16))
    body_shell.grid_rowconfigure(0, weight=1)
    body_shell.grid_columnconfigure(0, weight=1)

    body_canvas = tk.Canvas(body_shell, bg=BG_COLOR, highlightthickness=0, bd=0)
    body_scroll = tk.Scrollbar(
        body_shell, orient="vertical", command=body_canvas.yview,
        bg="#334155", troughcolor="#0b1728", activebackground="#22d3ee", width=18
    )
    body_canvas.configure(yscrollcommand=body_scroll.set)
    body_canvas.grid(row=0, column=0, sticky="nsew")
    body_scroll.grid(row=0, column=1, sticky="ns", padx=(8, 0))

    body_inner = tk.Frame(body_canvas, bg=BG_COLOR)
    body_window = body_canvas.create_window((0, 0), window=body_inner, anchor="nw")
    body_inner.grid_columnconfigure(1, weight=1)

    def _resize_body(event):
        body_canvas.itemconfigure(body_window, width=event.width)

    def _update_body_scroll(_event=None):
        body_canvas.configure(scrollregion=body_canvas.bbox("all"))

    body_canvas.bind("<Configure>", _resize_body)
    body_inner.bind("<Configure>", _update_body_scroll)

    def _scroll_body(event):
        if getattr(event, "delta", 0):
            steps = -1 if event.delta > 0 else 1
        else:
            steps = -1 if getattr(event, "num", 5) == 4 else 1
        body_canvas.yview_scroll(steps * 3, "units")
        return "break"

    # Bind at popup level so scrolling works while the pointer is over labels,
    # comboboxes, entries, cards, or empty space—not only over the canvas itself.
    popup.bind_all("<MouseWheel>", _scroll_body, add="+")
    popup.bind_all("<Button-4>", _scroll_body, add="+")
    popup.bind_all("<Button-5>", _scroll_body, add="+")
    popup.bind("<Prior>", lambda e: body_canvas.yview_scroll(-1, "pages"))
    popup.bind("<Next>", lambda e: body_canvas.yview_scroll(1, "pages"))
    popup.bind("<Home>", lambda e: body_canvas.yview_moveto(0))
    popup.bind("<End>", lambda e: body_canvas.yview_moveto(1))

    controls_shell = tk.Frame(body_inner, bg=PANEL_BG,
                              highlightbackground=BORDER_COLOR, highlightthickness=1)
    controls_shell.grid(row=0, column=0, sticky="new", padx=(0, 8))
    controls = tk.Frame(controls_shell, bg=PANEL_BG, padx=20, pady=18, width=300)
    controls.pack(fill="both", expand=True)
    controls.pack_propagate(True)
    controls.grid_columnconfigure(0, weight=1)

    tk.Label(controls, text="Trip Conditions", bg=PANEL_BG, fg=FG_COLOR,
             font=("Segoe UI", 17, "bold")).grid(row=0, column=0, sticky="w")
    tk.Label(controls, text="Pick travel mode first — own vehicle OR bus/coach ticket.", bg=PANEL_BG,
             fg=MUTED_COLOR, font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", pady=(2, 14))

    watched_widgets = []
    row = 2

    tk.Label(controls, text="Travel Mode", bg=PANEL_BG, fg=FG_COLOR,
             font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(9, 4))
    trip_type_box = ttk.Combobox(
        controls, textvariable=trip_type_var,
        values=["Passenger Transport", "Own Vehicle"],
        state="readonly", style="Dark.TCombobox", width=30,
    )
    trip_type_box.grid(row=row + 1, column=0, sticky="ew", ipady=4)
    watched_widgets.append(trip_type_box)
    row += 2

    vehicle_lbl = tk.Label(controls, text="Your Vehicle", bg=PANEL_BG, fg=FG_COLOR,
                           font=("Segoe UI", 9, "bold"))
    vehicle_box = ttk.Combobox(controls, textvariable=vehicle_var, values=list(VEHICLES),
                               state="readonly", style="Dark.TCombobox", width=30)
    transport_lbl = tk.Label(controls, text="Bus / Coach Type", bg=PANEL_BG, fg=FG_COLOR,
                             font=("Segoe UI", 9, "bold"))
    transport_box = ttk.Combobox(controls, textvariable=transport_mode_var, values=list(PASSENGER_TRANSPORT),
                                 state="readonly", style="Dark.TCombobox", width=30)

    def refresh_trip_fields(*_):
        sync_trip_type()
        if trip_type_var.get() == "Passenger Transport":
            vehicle_lbl.grid_remove()
            vehicle_box.grid_remove()
            transport_lbl.grid(row=row, column=0, sticky="w", pady=(9, 4))
            transport_box.grid(row=row + 1, column=0, sticky="ew", ipady=4)
        else:
            transport_lbl.grid_remove()
            transport_box.grid_remove()
            vehicle_lbl.grid(row=row, column=0, sticky="w", pady=(9, 4))
            vehicle_box.grid(row=row + 1, column=0, sticky="ew", ipady=4)

    trip_type_box.bind("<<ComboboxSelected>>", lambda _e: (refresh_trip_fields(), refresh_live()))
    watched_widgets.extend([vehicle_box, transport_box])
    refresh_trip_fields()
    row += 2

    combo_fields = [
        ("Route Priority", priority_var, ["Shortest", "Fastest", "Cheapest"]),
        ("Traffic Level", traffic_var, list(TRAFFIC_FACTORS)),
        ("Weather", weather_var, list(WEATHER_FACTORS)),
        ("Road Condition", road_condition_var, list(ROAD_FACTORS)),
        ("Departure Hour", departure_hour_var, [str(i) for i in range(24)]),
    ]
    for label, var, values in combo_fields:
        tk.Label(controls, text=label, bg=PANEL_BG, fg=FG_COLOR,
                 font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(9, 4))
        box = ttk.Combobox(controls, textvariable=var, values=values, state="readonly",
                           style="Dark.TCombobox", width=30)
        box.grid(row=row+1, column=0, sticky="ew", ipady=4)
        watched_widgets.append(box)
        row += 2

    entry_fields = [
        ("Passengers", passengers_var), ("Luggage (kg)", luggage_var),
        ("Budget (PKR)", budget_var),
    ]
    for label, var in entry_fields:
        tk.Label(controls, text=label, bg=PANEL_BG, fg=FG_COLOR,
                 font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(9, 4))
        ent = tk.Entry(controls, textvariable=var, bg=INPUT_BG, fg=FG_COLOR,
                       insertbackground=FG_COLOR, relief="flat", font=("Segoe UI", 10))
        ent.grid(row=row+1, column=0, sticky="ew", ipady=8)
        watched_widgets.append(ent)
        row += 2

    checks = tk.Frame(controls, bg=PANEL_BG)
    checks.grid(row=row, column=0, sticky="ew", pady=(14, 8))
    tk.Checkbutton(checks, text="Round Trip", variable=round_trip_var, bg=PANEL_BG, fg=FG_COLOR,
                   selectcolor=INPUT_BG, activebackground=PANEL_BG, activeforeground=FG_COLOR,
                   font=("Segoe UI", 9, "bold")).pack(anchor="w")
    tk.Checkbutton(checks, text="Smart Algorithm", variable=auto_algorithm_var, bg=PANEL_BG, fg=FG_COLOR,
                   selectcolor=INPUT_BG, activebackground=PANEL_BG, activeforeground=FG_COLOR,
                   font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(6, 0))
    row += 1

    tk.Button(controls, text="APPLY & FIND UPDATED ROUTE", command=lambda: (popup.destroy(), on_calculate()),
              bg=GREEN, fg=BG_COLOR, relief="flat", cursor="hand2",
              font=("Segoe UI", 10, "bold"), pady=11).grid(row=row, column=0, sticky="ew", pady=(12, 0))

    content = tk.Frame(body_inner, bg=BG_COLOR)
    content.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
    content.grid_columnconfigure(0, weight=1)
    content.grid_rowconfigure(1, weight=1)

    cards = tk.Frame(content, bg=BG_COLOR)
    cards.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    for i in range(5): cards.grid_columnconfigure(i, weight=1)
    card_specs = [
        ("DISTANCE", CYAN), ("TRAVEL TIME", BLUE), ("FUEL", ORANGE),
        ("TOLL", PURPLE), ("TOTAL COST", GREEN)
    ]
    metric_labels = {}
    for i, (title, color) in enumerate(card_specs):
        card = tk.Frame(cards, bg=CARD_BG, padx=14, pady=13,
                        highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 5, 0))
        tk.Label(card, text=title, bg=CARD_BG, fg=MUTED_COLOR,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        value = tk.Label(card, text="—", bg=CARD_BG, fg=color,
                         font=("Segoe UI", 16, "bold"))
        value.pack(anchor="w", pady=(5, 0))
        metric_labels[title] = value

    notebook = ttk.Notebook(content, height=640)
    notebook.grid(row=1, column=0, sticky="nsew")
    overview_tab = tk.Frame(notebook, bg=PANEL_BG)
    segments_tab = tk.Frame(notebook, bg=PANEL_BG)
    rest_areas_tab = tk.Frame(notebook, bg=PANEL_BG)
    transport_tab = tk.Frame(notebook, bg=PANEL_BG)
    alternatives_tab = tk.Frame(notebook, bg=PANEL_BG)
    safety_tab = tk.Frame(notebook, bg=PANEL_BG)
    notebook.add(overview_tab, text="  Journey Overview  ")
    notebook.add(segments_tab, text="  Road Segments  ")
    notebook.add(rest_areas_tab, text="  Rest Areas & Stops  ")
    notebook.add(transport_tab, text="  Passenger Transport  ")
    notebook.add(alternatives_tab, text="  Alternative Routes  ")
    notebook.add(safety_tab, text="  Safety & Stops  ")

    # Journey Overview is also scrollable, so the lower cards never get cut off.
    overview_tab.grid_rowconfigure(0, weight=1)
    overview_tab.grid_columnconfigure(0, weight=1)
    overview_canvas = tk.Canvas(overview_tab, bg=PANEL_BG, highlightthickness=0, bd=0)
    overview_scroll = ttk.Scrollbar(overview_tab, orient="vertical",
                                    command=overview_canvas.yview)
    overview_canvas.configure(yscrollcommand=overview_scroll.set)
    overview_canvas.grid(row=0, column=0, sticky="nsew")
    overview_scroll.grid(row=0, column=1, sticky="ns")
    overview_inner = tk.Frame(overview_canvas, bg=PANEL_BG)
    overview_window = overview_canvas.create_window((0, 0), window=overview_inner, anchor="nw")
    overview_inner.grid_columnconfigure((0, 1), weight=1)
    overview_canvas.bind("<Configure>", lambda e: overview_canvas.itemconfigure(overview_window, width=e.width))
    overview_inner.bind("<Configure>", lambda e: overview_canvas.configure(scrollregion=overview_canvas.bbox("all")))

    def _wheel_overview(event):
        delta = -1 if event.delta > 0 else 1
        overview_canvas.yview_scroll(delta * 3, "units")

    # The outer planner canvas handles normal mouse-wheel scrolling reliably.

    route_title = tk.Label(overview_inner, text="", bg=PANEL_BG, fg=FG_COLOR,
                           font=("Segoe UI", 17, "bold"), wraplength=900, justify="left")
    route_title.grid(row=0, column=0, columnspan=2, sticky="w", padx=22, pady=(22, 10))
    detail_labels = {}
    details = ["Vehicle", "Transport Mode", "Transport Route", "Priority", "Traffic", "Weather",
               "Road Condition", "Departure", "Passengers / Luggage", "Passenger Fare",
               "Budget Status", "Recommended Algorithm"]
    for idx, name in enumerate(details):
        box = tk.Frame(overview_inner, bg=CARD_BG, padx=14, pady=11,
                       highlightbackground=BORDER_COLOR, highlightthickness=1)
        box.grid(row=1 + idx//2, column=idx%2, sticky="ew", padx=(22 if idx%2==0 else 8, 22), pady=6)
        tk.Label(box, text=name.upper(), bg=CARD_BG, fg=MUTED_COLOR,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        val = tk.Label(box, text="—", bg=CARD_BG, fg=FG_COLOR,
                       font=("Segoe UI", 10, "bold"), wraplength=430, justify="left")
        val.pack(anchor="w", pady=(4, 0))
        detail_labels[name] = val

    segment_table = ttk.Treeview(segments_tab, columns=("No", "From", "To", "Road", "Distance"), show="headings")
    for col, width in zip(("No", "From", "To", "Road", "Distance"), (60, 160, 160, 270, 110)):
        segment_table.heading(col, text=col); segment_table.column(col, width=width, anchor="center")
    segment_table.pack(fill="both", expand=True, padx=18, pady=18)

    rest_table = ttk.Treeview(
        rest_areas_tab,
        columns=("Stop", "City", "Distance", "Rest Area", "Type", "Facilities", "Suggestion"),
        show="headings",
    )
    for col, width in zip(
        ("Stop", "City", "Distance", "Rest Area", "Type", "Facilities", "Suggestion"),
        (55, 120, 90, 220, 130, 260, 180),
    ):
        rest_table.heading(col, text=col)
        rest_table.column(col, width=width, anchor="w" if col in {"Rest Area", "Facilities", "Suggestion"} else "center")
    rest_table.pack(fill="both", expand=True, padx=18, pady=18)

    transport_table = ttk.Treeview(
        transport_tab,
        columns=("Mode", "Tier", "Facilities", "Route", "Per Person", "Total Fare", "Travel Time", "Budget", "Pick"),
        show="headings",
    )
    for col, width in zip(
        ("Mode", "Tier", "Facilities", "Route", "Per Person", "Total Fare", "Travel Time", "Budget", "Pick"),
        (150, 80, 220, 280, 100, 110, 95, 150, 60),
    ):
        transport_table.heading(col, text=col)
        transport_table.column(col, width=width, anchor="w" if col in {"Facilities", "Route"} else "center")
    transport_table.pack(fill="both", expand=True, padx=18, pady=18)

    alt_table = ttk.Treeview(alternatives_tab, columns=("Option", "Route", "Distance", "Est. Cost"), show="headings")
    for col, width in zip(("Option", "Route", "Distance", "Est. Cost"), (90, 650, 120, 130)):
        alt_table.heading(col, text=col); alt_table.column(col, width=width, anchor="w" if col=="Route" else "center")
    alt_table.pack(fill="both", expand=True, padx=18, pady=18)

    safety_tab.grid_columnconfigure((0, 1), weight=1)
    safety_tab.grid_rowconfigure(1, weight=1)
    tk.Label(safety_tab, text="Warnings", bg=PANEL_BG, fg=PINK,
             font=("Segoe UI", 15, "bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 8))
    tk.Label(safety_tab, text="Recommended Stops", bg=PANEL_BG, fg=GREEN,
             font=("Segoe UI", 15, "bold")).grid(row=0, column=1, sticky="w", padx=20, pady=(20, 8))
    warning_list = tk.Listbox(safety_tab, bg=INPUT_BG, fg=FG_COLOR, relief="flat",
                              font=("Segoe UI", 10), selectbackground=CARD_BG)
    stop_list = tk.Listbox(safety_tab, bg=INPUT_BG, fg=FG_COLOR, relief="flat",
                           font=("Segoe UI", 10), selectbackground=CARD_BG)
    warning_list.grid(row=1, column=0, sticky="nsew", padx=(20, 8), pady=(0, 20))
    stop_list.grid(row=1, column=1, sticky="nsew", padx=(8, 20), pady=(0, 20))

    active_path = path or (last_result.get("path") if last_result else None)
    if not active_path:
        preview = alternative_routes(source_var.get(), dest_var.get(), 1)
        active_path = preview[0][0] if preview else None

    def refresh_live(_event=None):
        nonlocal active_path
        numbers = _safe_trip_numbers()
        if not numbers or not active_path:
            live_status.config(text="● CHECK INPUTS", fg=PINK)
            return
        if not 0 <= numbers["hour"] <= 23:
            live_status.config(text="● INVALID HOUR", fg=PINK); return
        try:
            plan = calculate_trip(
                active_path, vehicle=vehicle_var.get(), traffic=traffic_var.get(),
                weather=weather_var.get(), road_condition=road_condition_var.get(),
                fuel_price=numbers["price"], mileage=numbers["mileage"],
                passengers=numbers["passengers"], luggage_kg=numbers["luggage"],
                budget=numbers["budget"], departure_hour=numbers["hour"],
                round_trip=round_trip_var.get(),
                transport_mode=transport_mode_var.get(),
                use_passenger_transport=use_passenger_transport_var.get(),
            )
        except Exception:
            live_status.config(text="● INVALID SETTINGS", fg=PINK); return

        h, m = divmod(int(plan.travel_minutes), 60)
        metric_labels["DISTANCE"].config(text=f"{plan.distance_km:,.0f} km")
        metric_labels["TRAVEL TIME"].config(text=f"{h}h {m}m")
        if use_passenger_transport_var.get():
            metric_labels["FUEL"].config(text=f"Rs {plan.passenger_fare:,.0f}")
            metric_labels["TOLL"].config(text=plan.transport_mode)
            metric_labels["TOTAL COST"].config(text=f"Rs {plan.total_cost:,.0f}")
        else:
            metric_labels["FUEL"].config(text=f"{plan.fuel_litres:,.2f} L")
            metric_labels["TOLL"].config(text=f"Rs {plan.toll_cost:,.0f}")
            metric_labels["TOTAL COST"].config(text=f"Rs {plan.total_cost:,.0f}")
        route_title.config(text="  ➜  ".join(active_path))
        values = {
            "Vehicle": vehicle_var.get(),
            "Transport Mode": f'{plan.transport_mode} ({plan.transport_budget_status})',
            "Transport Route": plan.transport_route_name or "—",
            "Priority": priority_var.get(),
            "Traffic": f"{traffic_var.get()} (delay factor {TRAFFIC_FACTORS[traffic_var.get()]:.2f}x)",
            "Weather": f"{weather_var.get()} ({WEATHER_FACTORS[weather_var.get()]:.2f}x)",
            "Road Condition": road_condition_var.get(), "Departure": plan.departure,
            "Passengers / Luggage": f"{numbers['passengers']} passenger(s), {numbers['luggage']:,.0f} kg",
            "Passenger Fare": f"Rs {plan.passenger_fare:,.2f} for {numbers['passengers']} passenger(s)",
            "Budget Status": plan.budget_status,
            "Recommended Algorithm": smart_algorithm(priority_var.get(), len(road_network)),
        }
        for key, value in values.items(): detail_labels[key].config(text=value)

        for item in segment_table.get_children(): segment_table.delete(item)
        for i, (a, b) in enumerate(zip(active_path, active_path[1:]), 1):
            d = road_network.get(a, {}).get(b, 0)
            segment_table.insert("", "end", values=(i, a, b, get_road_label(a, b), f"{d} km"))

        for item in rest_table.get_children(): rest_table.delete(item)
        for area in plan.detailed_rest_areas:
            rest_table.insert("", "end", values=(
                area.stop_number, area.city, f"{area.distance_from_start_km:,.0f} km",
                area.rest_area_name, area.stop_type, area.facilities, area.suggested_break,
            ))
        if not plan.detailed_rest_areas:
            rest_table.insert("", "end", values=("—", "—", "—", "No rest areas on this short route", "—", "—", "—"))

        for item in transport_table.get_children(): transport_table.delete(item)
        for option in plan.transport_options:
            hours = int(option.estimated_hours)
            minutes = int((option.estimated_hours - hours) * 60)
            tier_label = {"budget": "Cheap", "standard": "Mid", "premium": "Premium"}.get(option.tier, option.tier)
            transport_table.insert("", "end", values=(
                option.label, tier_label, option.facilities, option.route_stops,
                f"Rs {option.fare_per_passenger:,.0f}",
                f"Rs {option.total_fare:,.0f}",
                f"{hours}h {minutes}m",
                option.budget_status,
                "★ Best" if option.recommended else "",
            ))

        alt_data = alternatives or alternative_routes(source_var.get(), dest_var.get(), 3)
        for item in alt_table.get_children(): alt_table.delete(item)
        for i, (alt_path, dist) in enumerate(alt_data, 1):
            alt_plan = calculate_trip(alt_path, vehicle=vehicle_var.get(), traffic=traffic_var.get(),
                                      weather=weather_var.get(), road_condition=road_condition_var.get(),
                                      fuel_price=numbers["price"], mileage=numbers["mileage"],
                                      passengers=numbers["passengers"], luggage_kg=numbers["luggage"],
                                      budget=numbers["budget"], departure_hour=numbers["hour"],
                                      round_trip=round_trip_var.get(),
                                      transport_mode=transport_mode_var.get(),
                                      use_passenger_transport=use_passenger_transport_var.get())
            alt_table.insert("", "end", values=(f"Route {i}", " → ".join(alt_path),
                                                   f"{alt_plan.distance_km:,.0f} km", f"Rs {alt_plan.total_cost:,.0f}"))

        warning_list.delete(0, tk.END); stop_list.delete(0, tk.END)
        for text in (plan.warnings or ["No critical warning for selected conditions."]): warning_list.insert(tk.END, "• " + text)
        for text in (plan.rest_stops or ["No compulsory rest stop for this journey."]): stop_list.insert(tk.END, "• " + text)
        live_status.config(text="● LIVE OUTPUT UPDATED", fg=GREEN)

    for widget in watched_widgets:
        widget.bind("<<ComboboxSelected>>", refresh_live)
        widget.bind("<KeyRelease>", refresh_live)
    round_trace = round_trip_var.trace_add("write", lambda *_: refresh_live())
    auto_trace = auto_algorithm_var.trace_add("write", lambda *_: refresh_live())
    trip_trace = trip_type_var.trace_add("write", lambda *_: refresh_live())

    def cleanup_traces(_event=None):
        try:
            round_trip_var.trace_remove("write", round_trace)
            auto_algorithm_var.trace_remove("write", auto_trace)
            trip_type_var.trace_remove("write", trip_trace)
        except tk.TclError:
            pass

    popup.bind("<Destroy>", cleanup_traces, add="+")
    refresh_live()

def on_calculate():
    global last_result
    data = get_inputs()
    if not data:
        return
    start, goal, mileage, price = data
    selected_road_type = road_type_var.get()
    apply_road_filter(selected_road_type)
    algorithm_name = algo_var.get()
    if auto_algorithm_var.get():
        algorithm_name = smart_algorithm(priority_var.get(), len(road_network))
        algo_var.set(algorithm_name)
    function = ALGORITHMS[algorithm_name]
    try:
        started = time.perf_counter()
        path, distance, explored = function(start, goal)
        elapsed = (time.perf_counter() - started) * 1000
    except Exception as error:
        messagebox.showerror("Algorithm Error", str(error))
        return
    if not path:
        messagebox.showerror(
            "Route Not Found",
            f"No {selected_road_type} route is available between {start} and {goal}."
        )
        return

    try:
        plan = calculate_trip(
            path, vehicle=vehicle_var.get(), traffic=traffic_var.get(), weather=weather_var.get(),
            road_condition=road_condition_var.get(), fuel_price=price, mileage=mileage,
            passengers=int(passengers_var.get()), luggage_kg=float(luggage_var.get()),
            budget=float(budget_var.get()), departure_hour=int(departure_hour_var.get()),
            round_trip=round_trip_var.get(),
            transport_mode=transport_mode_var.get(),
            use_passenger_transport=use_passenger_transport_var.get(),
        )
    except ValueError:
        messagebox.showerror("Input Error", "Passengers, luggage, budget and departure hour must be valid numbers.")
        return
    fuel, cost = plan.fuel_litres, plan.total_cost

    try:
        save_route_search(
            source_city=start,
            destination_city=goal,
            algorithm=algorithm_name,
            road_type=selected_road_type,
            distance_km=distance,
            explored_nodes=explored,
            execution_time_ms=elapsed,
            fuel_litres=fuel,
            total_cost_pkr=cost,
            route=path,
            user_id=current_user["id"] if current_user else None,
        )
    except Exception as error:
        messagebox.showwarning(
            "Database Warning",
            f"Route was calculated, but history could not be saved.\n{error}"
        )

    result_values["Algorithm"].config(text=algorithm_name)
    result_values["Distance"].config(text=f"{distance:,} km")
    result_values["Explored"].config(text=f"{explored:,}")
    result_values["Time"].config(text=f"{elapsed:.4f} ms")
    result_values["Fuel"].config(text=f"{fuel:,.2f} L" if not use_passenger_transport_var.get() else f"Rs {plan.passenger_fare:,.0f}")
    result_values["Cost"].config(text=f"{cost:,.2f} PKR")
    route_label.config(text=format_route_text(path))
    last_result = {
        "path": path, "algorithm": algorithm_name, "road_type": selected_road_type,
        "distance": distance, "explored": explored, "elapsed": elapsed,
        "fuel": fuel, "cost": cost, "source": start, "destination": goal, "trip_plan": plan,
    }
    recommendation_label.config(text=get_algorithm_recommendation(algorithm_name, distance, explored))
    update_dashboard_status(plan=plan, start=start, goal=goal, algorithm_name=algorithm_name)
    render_dashboard_preview(path)
    show_graph_window(path, algorithm_name, distance, explored, elapsed, fuel, cost)
    show_smart_trip_settings(path, alternative_routes(start, goal, 3))


def show_search_history():
    history_window = tk.Toplevel(window)
    history_window.title("Route Search History")
    history_window.configure(bg=BG_COLOR)
    history_window.minsize(1200, 650)
    try:
        history_window.state("zoomed")
    except tk.TclError:
        history_window.geometry("1400x780")

    header = tk.Frame(history_window, bg=PANEL_BG, padx=24, pady=18)
    header.pack(fill="x", padx=18, pady=(18, 10))
    tk.Label(
        header, text="SQLite Route Search History", bg=PANEL_BG, fg=FG_COLOR,
        font=("Segoe UI", 20, "bold")
    ).pack(anchor="w")
    tk.Label(
        header, text="Every successful route calculation is stored automatically.",
        bg=PANEL_BG, fg=MUTED_COLOR, font=("Segoe UI", 9)
    ).pack(anchor="w", pady=(3, 0))

    table_frame = tk.Frame(
        history_window, bg=PANEL_BG, padx=12, pady=12,
        highlightbackground=BORDER_COLOR, highlightthickness=1
    )
    table_frame.pack(fill="both", expand=True, padx=18, pady=(0, 10))

    columns = (
        "ID", "Date", "Source", "Destination", "Algorithm", "Road Type",
        "Distance", "Nodes", "Time", "Fuel", "Cost", "Route"
    )
    table = ttk.Treeview(table_frame, columns=columns, show="headings")
    widths = {
        "ID": 0, "Date": 145, "Source": 105, "Destination": 110, "Algorithm": 110,
        "Road Type": 100, "Distance": 90, "Nodes": 70, "Time": 95,
        "Fuel": 80, "Cost": 105, "Route": 520
    }
    for column in columns:
        table.heading(column, text=column)
        table.column(
            column, width=widths[column], minwidth=0 if column == "ID" else 40,
            anchor="w" if column == "Route" else "center", stretch=(column == "Route")
        )

    vertical = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=table.xview)
    table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    table.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

    search_bar = tk.Frame(history_window, bg=BG_COLOR)
    search_bar.pack(fill="x", padx=18, pady=(0, 10))
    tk.Label(search_bar, text="Search history:", bg=BG_COLOR, fg=FG_COLOR, font=("Segoe UI", 9, "bold")).pack(side="left")
    history_search_var = tk.StringVar()
    history_search_entry = tk.Entry(search_bar, textvariable=history_search_var, bg=INPUT_BG, fg=FG_COLOR, insertbackground=FG_COLOR, relief="flat", font=("Segoe UI", 10))
    history_search_entry.pack(side="left", fill="x", expand=True, padx=(10, 0), ipady=8)

    def refresh_history():
        for item in table.get_children():
            table.delete(item)
        try:
            rows = fetch_route_history(user_id=current_user["id"] if current_user else None, search=history_search_var.get())
        except Exception as error:
            messagebox.showerror("Database Error", str(error), parent=history_window)
            return
        for row in rows:
            table.insert("", "end", values=(
                row["id"], row["searched_at"], row["source_city"], row["destination_city"],
                row["algorithm"], row["road_type"], f'{row["distance_km"]:,.0f} km',
                row["explored_nodes"], f'{row["execution_time_ms"]:.4f} ms',
                f'{row["fuel_litres"]:.2f} L', f'{row["total_cost_pkr"]:.2f} PKR',
                row["route_text"]
            ))

    def clear_history_with_confirmation():
        confirmed = messagebox.askyesno(
            "Clear History",
            "Delete all saved route-search records?",
            parent=history_window
        )
        if not confirmed:
            return
        try:
            clear_route_history(user_id=current_user["id"] if current_user else None)
            refresh_history()
        except Exception as error:
            messagebox.showerror("Database Error", str(error), parent=history_window)

    def delete_selected_history():
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a history record first.", parent=history_window)
            return
        history_id = int(table.item(selected[0], "values")[0])
        if messagebox.askyesno("Delete Record", "Delete the selected history record?", parent=history_window):
            delete_route_history(history_id, current_user["id"] if current_user else None)
            refresh_history()

    def export_history_csv():
        rows = fetch_route_history(user_id=current_user["id"] if current_user else None, search=history_search_var.get())
        if not rows:
            messagebox.showinfo("No Data", "There is no history to export.", parent=history_window)
            return
        filename = filedialog.asksaveasfilename(parent=history_window, defaultextension=".csv", filetypes=[("CSV files", "*.csv")], initialfile="route_history.csv")
        if not filename:
            return
        with open(filename, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Source", "Destination", "Algorithm", "Road Type", "Distance KM", "Nodes", "Time MS", "Fuel L", "Cost PKR", "Route"])
            for row in rows:
                writer.writerow([row["searched_at"], row["source_city"], row["destination_city"], row["algorithm"], row["road_type"], row["distance_km"], row["explored_nodes"], row["execution_time_ms"], row["fuel_litres"], row["total_cost_pkr"], row["route_text"]])
        messagebox.showinfo("Export Complete", "History exported successfully.", parent=history_window)

    history_search_entry.bind("<KeyRelease>", lambda _event: refresh_history())

    controls = tk.Frame(history_window, bg=BG_COLOR)
    controls.pack(fill="x", padx=18, pady=(0, 18))
    tk.Button(
        controls, text="REFRESH HISTORY", command=refresh_history,
        bg=CYAN, fg=BG_COLOR, activebackground=CYAN, activeforeground=BG_COLOR,
        relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
        padx=18, pady=10
    ).pack(side="left")
    tk.Button(
        controls, text="DELETE SELECTED", command=delete_selected_history,
        bg=ORANGE, fg="white", relief="flat", cursor="hand2",
        font=("Segoe UI", 10, "bold"), padx=18, pady=10
    ).pack(side="left", padx=10)
    tk.Button(
        controls, text="EXPORT CSV", command=export_history_csv,
        bg=GREEN, fg=BG_COLOR, relief="flat", cursor="hand2",
        font=("Segoe UI", 10, "bold"), padx=18, pady=10
    ).pack(side="left")
    tk.Button(
        controls, text="CLEAR ALL HISTORY", command=clear_history_with_confirmation,
        bg=PINK, fg="white", activebackground=PINK, activeforeground="white",
        relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
        padx=18, pady=10
    ).pack(side="left", padx=10)
    tk.Button(
        controls, text="CLOSE", command=history_window.destroy,
        bg=INPUT_BG, fg=FG_COLOR, activebackground=CARD_BG, activeforeground=FG_COLOR,
        relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
        padx=18, pady=10
    ).pack(side="right")

    refresh_history()


def sync_theme_globals():
    global BG_COLOR, PANEL_BG, CARD_BG, INPUT_BG, GRAPH_BG, BORDER_COLOR, FG_COLOR, MUTED_COLOR
    theme = get_theme()
    BG_COLOR = theme["bg"]
    PANEL_BG = theme["panel"]
    CARD_BG = theme["card"]
    INPUT_BG = theme["input"]
    GRAPH_BG = theme["graph"]
    BORDER_COLOR = theme["border"]
    FG_COLOR = theme["fg"]
    MUTED_COLOR = theme["muted"]


def apply_app_theme():
    sync_theme_globals()
    theme = get_theme()
    window.configure(bg=theme["bg"])
    top_bar.configure(bg=theme["topbar"], highlightbackground=theme["border"])
    left_shell.configure(bg=theme["panel"], highlightbackground=theme["border"])
    left_canvas.configure(bg=theme["panel"])
    left.configure(bg=theme["panel"])
    right.configure(bg=theme["panel"], highlightbackground=theme["border"])
    head.configure(bg=theme["panel"])
    status_strip.configure(bg=theme["card"], highlightbackground=theme["border"])
    results.configure(bg=theme["panel"])
    preview_shell.configure(bg=theme["panel"], highlightbackground=theme["border"])
    if preview_viewport is not None:
        preview_viewport.configure(bg=theme["graph"])
    if preview_inner is not None:
        preview_inner.configure(bg=theme["graph"])
    route_box.configure(bg=theme["route_box"], highlightbackground=theme["route_border"])
    route_header.configure(bg=theme["route_box"])
    route_label.configure(bg=theme["route_box"], fg=theme["fg"])
    recommendation_label.configure(bg=theme["route_box"])
    route_summary_label.configure(bg=theme["panel"], fg=theme["muted"])
    transport_badge.configure(bg=theme["badge_bg"])
    for entry in (mileage_entry, price_entry, passengers_entry, budget_entry):
        entry.configure(bg=theme["input"], fg=theme["fg"], insertbackground=theme["fg"],
                        highlightbackground=theme["border"])
    theme_toggle_button.configure(text=theme_label(), bg=theme["card"], fg=theme["fg"])
    profile_button.configure(bg=theme["input"], fg=theme["fg"])
    user_status_label.configure(bg=theme["topbar"], fg=CYAN)
    for card in stat_cards:
        card["frame"].configure(bg=theme["panel"], highlightbackground=theme["border"])
        card["card"].configure(bg=theme["card"])
        card["title"].configure(bg=theme["card"], fg=theme["muted"])
        card["subtitle"].configure(bg=theme["card"], fg=theme["muted"])
        card["value"].configure(bg=theme["card"])
    for box in status_strip.winfo_children():
        box.configure(bg=theme["card"])
        for child in box.winfo_children():
            child.configure(bg=theme["card"])
    style.configure("Dark.TCombobox", fieldbackground=theme["input"], background=theme["input"], foreground=theme["fg"])
    style.configure("Treeview", background=theme["card"], fieldbackground=theme["card"], foreground=theme["fg"])
    style.configure("Treeview.Heading", background=theme["panel"], foreground=CYAN)
    if dashboard_accent_canvas and hasattr(dashboard_accent_canvas, "redraw_accent"):
        dashboard_accent_canvas.redraw_accent()
    if preview_axis is not None:
        preview_figure.set_facecolor(theme["graph"])
        render_dashboard_preview((last_result or {}).get("path"))


def toggle_app_theme():
    toggle_theme()
    apply_app_theme()


def render_dashboard_preview(path=None):
    if preview_axis is None:
        return
    theme = get_theme()
    preview_axis.clear()
    preview_axis.set_facecolor(theme["graph"])
    if not path or len(path) < 2:
        preview_figure.set_size_inches(10, 3.2)
        preview_axis.text(
            0.5, 0.5, "Route preview will appear here\nafter you calculate a journey",
            ha="center", va="center", color=theme["muted"], fontsize=10,
            transform=preview_axis.transAxes,
        )
        preview_axis.set_axis_off()
        preview_canvas.draw_idle()
        _update_preview_scrollregion()
        return

    count = len(path)
    columns = 6 if count > 6 else max(count, 1)
    rows = max(1, (count + columns - 1) // columns)
    fig_width = max(10.0, columns * 2.1)
    fig_height = max(3.0, rows * 1.55 + 0.8)
    preview_figure.set_size_inches(fig_width, fig_height)

    graph = build_visible_graph(path)
    positions, _ = clear_positions(path)
    route_edges = list(zip(path, path[1:]))
    edge_color = "#5B6778" if theme["name"] == "dark" else "#9DB9D8"
    nx.draw_networkx_edges(graph, positions, edgelist=route_edges, ax=preview_axis,
                           edge_color=edge_color, width=2.5, alpha=0.9)
    nx.draw_networkx_edges(graph, positions, edgelist=route_edges, ax=preview_axis,
                           edge_color=ORANGE, width=3.5, alpha=0.95)
    nx.draw_networkx_nodes(graph, positions, nodelist=path, ax=preview_axis,
                           node_color=ORANGE, edgecolors="white", linewidths=1.5, node_size=1100)
    nx.draw_networkx_nodes(graph, positions, nodelist=[path[0]], ax=preview_axis,
                           node_color=GREEN, edgecolors="white", linewidths=2, node_size=1200)
    nx.draw_networkx_nodes(graph, positions, nodelist=[path[-1]], ax=preview_axis,
                           node_color=PINK, edgecolors="white", linewidths=2, node_size=1200)
    labels = {city: f"{i + 1}. {city[:10]}" for i, city in enumerate(path)}
    nx.draw_networkx_labels(graph, positions, labels=labels, ax=preview_axis,
                            font_color="white", font_size=7, font_weight="bold")
    preview_axis.set_title(
        f"Mini Route Map — {count} stops  (scroll to view full route)",
        color=theme["fg"], fontsize=10, pad=10,
    )
    preview_axis.set_axis_off()
    preview_figure.subplots_adjust(left=0.03, right=0.97, top=0.86, bottom=0.08)
    preview_canvas.draw_idle()
    _update_preview_scrollregion()


def _update_preview_scrollregion():
    """Keep scrollbars in sync with the rendered matplotlib preview size."""
    if preview_viewport is None or preview_inner is None:
        return
    preview_inner.update_idletasks()
    preview_viewport.configure(scrollregion=preview_viewport.bbox("all"))
    req_w = max(preview_inner.winfo_reqwidth(), preview_viewport.winfo_width())
    preview_viewport.itemconfigure(preview_window_id, width=req_w)



def update_dashboard_status(plan=None, start=None, goal=None, algorithm_name=None):
    """Refresh the top status strip and route summary on the dashboard."""
    if not dashboard_status:
        return
    dashboard_status["Transport"].config(text=transport_mode_var.get())
    budget_text = f"Rs {float(budget_var.get() or 0):,.0f}" if budget_var.get() else "Not set"
    dashboard_status["Budget"].config(text=budget_text)
    trip = "Round Trip" if round_trip_var.get() else "One Way"
    mode = trip_type_var.get()
    dashboard_status["Trip Type"].config(text=f"{mode}  •  {trip}")
    dashboard_status["Road Filter"].config(text=road_type_var.get())

    if start and goal:
        route_summary_label.config(
            text=f"Active journey: {start}  →  {goal}   |   Algorithm: {algorithm_name or algo_var.get()}"
        )
    if plan:
        try:
            transport_badge.config(
                text=f"{plan.transport_mode}  •  {plan.transport_budget_status}",
                fg=GREEN if "Within" in plan.transport_budget_status or plan.transport_budget_status == "No budget set" else PINK,
            )
        except (NameError, tk.TclError):
            pass
    else:
        try:
            transport_badge.config(text="Awaiting search", fg=GREEN)
        except (NameError, tk.TclError):
            pass


def reset_dashboard():
    source_var.set(cities[0])
    dest_var.set(cities[-1])
    algo_var.set("UCS")
    road_type_var.set("All Roads")
    apply_road_filter("All Roads")
    mileage_entry.delete(0, tk.END); mileage_entry.insert(0, "15")
    price_entry.delete(0, tk.END); price_entry.insert(0, "280")
    for label in result_values.values():
        label.config(text="—")
    route_label.config(text="No route calculated yet.\n\nUse the left panel to choose cities, then click Find Best Route.")
    recommendation_label.config(text="Tip: Open Transport & Budget to compare Local, Daewoo and Premium options.")
    route_summary_label.config(text="No active route — configure inputs and press Find Best Route.")
    update_dashboard_status()
    render_dashboard_preview(None)


def compare_all_algorithms():
    data = get_inputs()
    if not data:
        return
    start, goal, mileage, price = data
    selected_road_type = road_type_var.get()
    apply_road_filter(selected_road_type)
    comparison = tk.Toplevel(window)
    comparison.title("Algorithm Comparison")
    comparison.configure(bg=BG_COLOR)
    comparison.state("zoomed")

    tk.Label(comparison, text="Algorithm Performance Comparison", bg=BG_COLOR,
             fg=CYAN, font=("Segoe UI", 22, "bold")).pack(pady=(24, 6))
    tk.Label(comparison, text=f"{start}  →  {goal}", bg=BG_COLOR,
             fg=MUTED_COLOR, font=("Segoe UI", 11)).pack(pady=(0, 18))

    frame = tk.Frame(comparison, bg=PANEL_BG, padx=16, pady=16)
    frame.pack(fill="both", expand=True, padx=25, pady=(0, 25))
    columns = ("Algorithm", "Route", "Distance", "Nodes", "Time", "Fuel", "Cost")
    table = ttk.Treeview(frame, columns=columns, show="headings")
    widths = (210, 550, 100, 90, 130, 100, 140)
    for column, width in zip(columns, widths):
        table.heading(column, text=column)
        table.column(column, width=width, anchor="center" if column != "Route" else "w")
    table.pack(fill="both", expand=True)

    best = None
    for name, function in ALGORITHMS.items():
        started = time.perf_counter()
        try:
            path, distance, explored = function(start, goal)
        except Exception:
            path, distance, explored = None, 0, 0
        elapsed = (time.perf_counter() - started) * 1000
        if path:
            fuel, cost = calculate_expenses(distance, mileage, price)
            table.insert("", "end", values=(name, " → ".join(path), f"{distance} km", explored,
                                               f"{elapsed:.4f} ms", f"{fuel:.2f} L", f"{cost:.2f} PKR"))
            if best is None or distance < best[1]:
                best = (path, distance, name)
        else:
            table.insert("", "end", values=(name, "No route found", "—", explored,
                                               f"{elapsed:.4f} ms", "—", "—"))
    if best:
        tk.Button(comparison, text=f"SHOW BEST ROUTE: {best[2]} ({best[1]} km)",
                  command=lambda: (comparison.destroy(), show_path_from_compare(best[0], best[2])),
                  bg=ORANGE, fg="white", relief="flat", font=("Segoe UI", 11, "bold"),
                  padx=20, pady=12).pack(pady=(0, 22))


def show_path_from_compare(path, name):
    distance = sum(road_network[path[i]][path[i + 1]] for i in range(len(path) - 1))
    mileage = float(mileage_entry.get())
    price = float(price_entry.get())
    try:
        plan = calculate_trip(
            path, vehicle=vehicle_var.get(), traffic=traffic_var.get(), weather=weather_var.get(),
            road_condition=road_condition_var.get(), fuel_price=price, mileage=mileage,
            passengers=int(passengers_var.get()), luggage_kg=float(luggage_var.get()),
            budget=float(budget_var.get()), departure_hour=int(departure_hour_var.get()),
            round_trip=round_trip_var.get(),
            transport_mode=transport_mode_var.get(),
            use_passenger_transport=use_passenger_transport_var.get(),
        )
    except ValueError:
        messagebox.showerror("Input Error", "Passengers, luggage, budget and departure hour must be valid numbers.")
        return
    fuel, cost = plan.fuel_litres, plan.total_cost
    route_label.config(text=format_route_text(path))
    render_dashboard_preview(path)
    show_graph_window(path, name, distance, 0, 0.0, fuel, cost)


def show_rest_stops_window(path=None):
    """Show detailed rest-area information between source and destination."""
    active_path = path or (last_result.get("path") if last_result else None)
    if not active_path:
        preview = alternative_routes(source_var.get(), dest_var.get(), 1)
        active_path = preview[0][0] if preview else None
    if not active_path:
        messagebox.showinfo("No Route", "Please calculate a route first.")
        return

    rest_areas = get_route_rest_areas(active_path)
    popup = tk.Toplevel(window)
    popup.title("Rest Areas & Stops Along Route")
    popup.configure(bg=BG_COLOR)
    popup.minsize(1100, 620)
    try:
        popup.state("zoomed")
    except tk.TclError:
        popup.geometry("1200x700")

    header = tk.Frame(popup, bg=PANEL_BG, padx=24, pady=16,
                      highlightbackground=BORDER_COLOR, highlightthickness=1)
    header.pack(fill="x", padx=18, pady=(18, 10))
    tk.Label(header, text="REST AREAS & STOPS", bg=PANEL_BG, fg=CYAN,
             font=("Segoe UI", 20, "bold")).pack(anchor="w")
    tk.Label(header, text="  ➜  ".join(active_path), bg=PANEL_BG, fg=FG_COLOR,
             font=("Segoe UI", 11, "bold"), wraplength=1000, justify="left").pack(anchor="w", pady=(8, 0))

    frame = tk.Frame(popup, bg=PANEL_BG, padx=12, pady=12,
                     highlightbackground=BORDER_COLOR, highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=18, pady=(0, 18))
    columns = ("Stop", "City", "Distance", "Rest Area", "Type", "Facilities", "Suggestion")
    table = ttk.Treeview(frame, columns=columns, show="headings")
    widths = (60, 130, 100, 240, 140, 300, 200)
    for col, width in zip(columns, widths):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="w" if col in {"Rest Area", "Facilities", "Suggestion"} else "center")
    table.pack(fill="both", expand=True)

    for area in rest_areas:
        table.insert("", "end", values=(
            area.stop_number, area.city, f"{area.distance_from_start_km:,.0f} km",
            area.rest_area_name, area.stop_type, area.facilities, area.suggested_break,
        ))
    if not rest_areas:
        table.insert("", "end", values=("—", "—", "—", "No major rest stop needed on this short route", "—", "—", "—"))


def show_transport_budget_window(path=None):
    """Let passenger compare local, Daewoo and premium transport against budget."""
    active_path = path or (last_result.get("path") if last_result else None)
    if not active_path:
        preview = alternative_routes(source_var.get(), dest_var.get(), 1)
        active_path = preview[0][0] if preview else None
    if not active_path:
        messagebox.showinfo("No Route", "Please calculate a route first.")
        return

    try:
        passengers = max(1, int(passengers_var.get()))
        budget = max(0.0, float(budget_var.get()))
        hour = int(departure_hour_var.get())
    except ValueError:
        messagebox.showerror("Input Error", "Passengers, budget and departure hour must be valid numbers.")
        return

    options = compare_transport_options(
        active_path, passengers, budget, traffic_var.get(), weather_var.get(),
        road_condition_var.get(), hour, round_trip_var.get(),
    )
    recommended = recommend_transport_mode(active_path, passengers, budget, transport_mode_var.get(), round_trip_var.get())
    transport_mode_var.set(recommended)

    popup = tk.Toplevel(window)
    popup.title("Passenger Transport & Budget Planner")
    popup.configure(bg=BG_COLOR)
    popup.minsize(1050, 580)
    try:
        popup.state("zoomed")
    except tk.TclError:
        popup.geometry("1150x650")

    header = tk.Frame(popup, bg=PANEL_BG, padx=24, pady=16,
                      highlightbackground=BORDER_COLOR, highlightthickness=1)
    header.pack(fill="x", padx=18, pady=(18, 10))
    tk.Label(header, text="PASSENGER TRANSPORT OPTIONS", bg=PANEL_BG, fg=CYAN,
             font=("Segoe UI", 20, "bold")).pack(anchor="w")
    tk.Label(
        header,
        text=f"Passengers: {passengers}   |   Budget: Rs {budget:,.0f}   |   Recommended: {recommended}",
        bg=PANEL_BG, fg=GREEN, font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w", pady=(8, 0))

    frame = tk.Frame(popup, bg=PANEL_BG, padx=12, pady=12,
                     highlightbackground=BORDER_COLOR, highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=18, pady=(0, 10))
    columns = ("Mode", "Tier", "Facilities", "Predefined Route", "Per Person", "Total Fare", "Time", "Budget", "Pick")
    table = ttk.Treeview(frame, columns=columns, show="headings")
    for col, width in zip(columns, (150, 70, 210, 320, 100, 110, 90, 150, 60)):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="w" if col in {"Facilities", "Predefined Route"} else "center")
    table.pack(fill="both", expand=True)

    for option in options:
        hours = int(option.estimated_hours)
        minutes = int((option.estimated_hours - hours) * 60)
        tier_label = {"budget": "Cheap", "standard": "Mid", "premium": "Premium"}.get(option.tier, option.tier)
        table.insert("", "end", values=(
            option.label, tier_label, option.facilities, option.route_stops,
            f"Rs {option.fare_per_passenger:,.0f}",
            f"Rs {option.total_fare:,.0f}",
            f"{hours}h {minutes}m",
            option.budget_status,
            "★ Best" if option.recommended else "",
        ))

    def apply_selected():
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Select Option", "Please select a transport option first.", parent=popup)
            return
        mode_text = table.item(selected[0], "values")[0]
        for mode, profile in PASSENGER_TRANSPORT.items():
            if profile["label"] == mode_text:
                transport_mode_var.set(mode)
                trip_type_var.set("Passenger Transport")
                use_passenger_transport_var.set(True)
                update_travel_fields()
                popup.destroy()
                refresh_live_fare_estimate()
                route = get_transport_route(source_var.get(), dest_var.get(), mode)
                route_text = " → ".join(route.path) if route else "Route unavailable"
                messagebox.showinfo(
                    "Transport Updated",
                    f"Selected: {mode}\n\nPredefined Route:\n{route_text}",
                )
                return

    controls = tk.Frame(popup, bg=BG_COLOR)
    controls.pack(fill="x", padx=18, pady=(0, 18))
    tk.Button(controls, text="USE SELECTED TRANSPORT", command=apply_selected,
              bg=GREEN, fg=BG_COLOR, relief="flat", font=("Segoe UI", 10, "bold"),
              padx=18, pady=10).pack(side="left")
    tk.Button(controls, text="CLOSE", command=popup.destroy,
              bg=INPUT_BG, fg=FG_COLOR, relief="flat", font=("Segoe UI", 10, "bold"),
              padx=18, pady=10).pack(side="right")



def get_algorithm_recommendation(algorithm_name, distance, explored):
    if algorithm_name in {"UCS", "A*"}:
        return f"Recommendation: {algorithm_name} is suitable for shortest-distance routing. Route distance: {distance:,.0f} km."
    if algorithm_name == "BFS":
        return "Recommendation: BFS is useful for minimum-hop paths, but UCS/A* is better when road distances matter."
    if algorithm_name in {"DFS", "IDDFS"}:
        return "Recommendation: DFS/IDDFS can find a route, but they do not guarantee the shortest weighted route. Compare with UCS or A*."
    return f"Recommendation: Compare this {algorithm_name} result with UCS and A* before selecting the final route. Explored nodes: {explored}."


TRANSPORT_SHORT = {
    "Local Transport": "Local Wagon",
    "Daewoo Bus": "Daewoo AC",
    "High Standard Vehicle": "Premium Coach",
}


def refresh_live_fare_estimate(*_args):
    """Update fare preview and cost cards when transport or vehicle settings change."""
    start, goal = source_var.get(), dest_var.get()
    if dashboard_status:
        update_dashboard_status()

    if start == goal:
        live_fare_box.config(text="Select different source and destination to preview fares.")
        if result_values and not last_result:
            result_values["Cost"].config(text="—")
            result_values["Fuel"].config(text="—")
        return

    try:
        passengers = max(1, int(passengers_var.get() or 1))
        mileage = float(mileage_entry.get() or VEHICLES[vehicle_var.get()]["mileage"])
        price = float(price_entry.get() or 280)
    except ValueError:
        live_fare_box.config(text="Enter valid passenger count and vehicle fuel settings.")
        return

    fares = estimate_route_fares(start, goal, passengers, round_trip_var.get())

    if not use_passenger_transport_var.get():
        preview = alternative_routes(start, goal, 1)
        if preview:
            _path, distance = preview[0]
            fuel_litres, vehicle_cost = calculate_expenses(distance, mileage, price)
            live_fare_box.config(
                text=(
                    f"Own vehicle ({vehicle_var.get()}): ~Rs {vehicle_cost:,.0f} estimated\n"
                    f"Fuel: {fuel_litres:.1f} L  •  Distance: {distance:,.0f} km  •  "
                    f"Mileage: {mileage} km/L @ Rs {price:.0f}/L"
                )
            )
            if result_values:
                result_values["Cost"].config(text=f"Rs {vehicle_cost:,.0f}")
                result_values["Fuel"].config(text=f"{fuel_litres:.1f} L")
            try:
                transport_badge.config(
                    text=f"{vehicle_var.get()} fuel estimate  •  Rs {vehicle_cost:,.0f}",
                    fg=CYAN,
                )
            except (NameError, tk.TclError):
                pass
        return

    if not fares:
        live_fare_box.config(text="No passenger transport corridor found for this city pair.")
        return

    selected_mode = transport_mode_var.get()
    lines = []
    for mode, info in fares.items():
        marker = "  ◀ selected" if mode == selected_mode else ""
        label = TRANSPORT_SHORT.get(mode, mode)
        lines.append(
            f"{label}: Rs {info['total_fare']:,.0f} total "
            f"(Rs {info['per_passenger']:,.0f}/person, {info['distance_km']:,.0f} km){marker}"
        )
    live_fare_box.config(text="\n".join(lines))

    selected = fares.get(selected_mode) or next(iter(fares.values()))
    if use_passenger_transport_var.get():
        if result_values:
            result_values["Cost"].config(text=f"Rs {selected['total_fare']:,.0f}")
            result_values["Fuel"].config(text=f"Rs {selected['per_passenger']:,.0f}/person")
        try:
            transport_badge.config(
                text=f"{selected_mode}  •  Rs {selected['total_fare']:,.0f} estimated",
                fg=GREEN,
            )
        except (NameError, tk.TclError):
            pass
    elif result_values:
        preview = alternative_routes(start, goal, 1)
        if preview:
            _path, distance = preview[0]
            fuel_litres, vehicle_cost = calculate_expenses(distance, mileage, price)
            result_values["Cost"].config(text=f"Rs {vehicle_cost:,.0f}")
            result_values["Fuel"].config(text=f"{fuel_litres:.1f} L")
            try:
                transport_badge.config(
                    text=f"{vehicle_var.get()} fuel estimate  •  Rs {vehicle_cost:,.0f}",
                    fg=CYAN,
                )
            except (NameError, tk.TclError):
                pass


def on_vehicle_changed(*_args):
    vehicle = vehicle_var.get()
    if vehicle in VEHICLES:
        mileage_entry.delete(0, tk.END)
        mileage_entry.insert(0, str(VEHICLES[vehicle]["mileage"]))
    refresh_live_fare_estimate()


def show_route_details(path=None):
    data = last_result if path is None else {"path": path}
    if not data or not data.get("path"):
        messagebox.showinfo("No Route", "Calculate a route first.")
        return
    route = data["path"]
    popup = tk.Toplevel(window)
    popup.title("Route Details")
    popup.configure(bg=BG_COLOR)
    popup.geometry("900x600")
    tk.Label(popup, text="Route Segment Details", bg=BG_COLOR, fg=CYAN, font=("Segoe UI", 20, "bold")).pack(pady=(20, 12))
    frame = tk.Frame(popup, bg=PANEL_BG, padx=12, pady=12)
    frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    columns = ("No", "From", "To", "Road", "Distance")
    table = ttk.Treeview(frame, columns=columns, show="headings")
    for col, width in zip(columns, (60, 170, 170, 240, 120)):
        table.heading(col, text=col); table.column(col, width=width, anchor="center")
    total = 0
    for i, (a, b) in enumerate(zip(route, route[1:]), 1):
        d = road_network[a][b]; total += d
        table.insert("", "end", values=(i, a, b, get_road_label(a, b), f"{d} km"))
    table.pack(fill="both", expand=True)
    tk.Label(popup, text=f"Total Distance: {total:,.0f} km", bg=BG_COLOR, fg=ORANGE, font=("Segoe UI", 12, "bold")).pack(pady=(0, 18))


def save_route_pdf():
    if not last_result:
        messagebox.showinfo("No Route", "Calculate a route first.")
        return
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas as pdfcanvas
    except ImportError:
        messagebox.showerror("PDF Package Missing", "Install ReportLab first:\n\npip install reportlab")
        return
    filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")], initialfile="route_report.pdf")
    if not filename:
        return
    c = pdfcanvas.Canvas(filename, pagesize=A4)
    width, height = A4
    y = height - 55
    c.setFont("Helvetica-Bold", 20); c.drawString(45, y, "AI Route Optimization Report")
    y -= 32; c.setFont("Helvetica", 11)
    fields = [
        ("User", current_user["full_name"] if current_user else "Guest"),
        ("Source", last_result["source"]), ("Destination", last_result["destination"]),
        ("Algorithm", last_result["algorithm"]), ("Road Type", last_result["road_type"]),
        ("Distance", f'{last_result["distance"]:,.0f} km'),
        ("Explored Nodes", str(last_result["explored"])),
        ("Execution Time", f'{last_result["elapsed"]:.4f} ms'),
        ("Fuel", f'{last_result["fuel"]:.2f} L'), ("Cost", f'{last_result["cost"]:.2f} PKR'),
    ]
    for label, value in fields:
        c.setFont("Helvetica-Bold", 10); c.drawString(45, y, f"{label}:")
        c.setFont("Helvetica", 10); c.drawString(150, y, value); y -= 20
    y -= 8; c.setFont("Helvetica-Bold", 12); c.drawString(45, y, "Route Segments")
    y -= 22
    for i, (a, b) in enumerate(zip(last_result["path"], last_result["path"][1:]), 1):
        line = f"{i}. {a} -> {b} | {get_road_label(a, b)}"
        c.setFont("Helvetica", 9); c.drawString(55, y, line); y -= 17
        if y < 55:
            c.showPage(); y = height - 55
    c.save()
    messagebox.showinfo("PDF Saved", "Route report saved successfully.")


def show_profile():
    if not current_user:
        return
    popup = tk.Toplevel(window); popup.title("User Profile"); popup.configure(bg=BG_COLOR); popup.geometry("520x600")
    tk.Label(popup, text="User Profile", bg=BG_COLOR, fg=CYAN, font=("Segoe UI", 22, "bold")).pack(pady=(24, 18))
    form = tk.Frame(popup, bg=PANEL_BG, padx=28, pady=24); form.pack(fill="both", expand=True, padx=24, pady=(0, 24))
    def entry(label, value="", secret=False):
        tk.Label(form, text=label, bg=PANEL_BG, fg=MUTED_COLOR, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(8, 5))
        e=tk.Entry(form, bg=INPUT_BG, fg=FG_COLOR, insertbackground=FG_COLOR, relief="flat", show="*" if secret else "", font=("Segoe UI", 10)); e.insert(0,value); e.pack(fill="x", ipady=9); return e
    name_e=entry("FULL NAME", current_user.get("full_name", "")); email_e=entry("EMAIL", current_user.get("email", ""))
    stats=get_user_statistics(current_user["id"])
    tk.Label(form, text=f'Total searches: {stats["total_searches"]}   |   Favourite algorithm: {stats["favorite_algorithm"]}\nFavourite road type: {stats["favorite_road"]}', bg=PANEL_BG, fg=GREEN, justify="left", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=16)
    old_e=entry("CURRENT PASSWORD", secret=True); new_e=entry("NEW PASSWORD", secret=True)
    def save_profile():
        global current_user
        try:
            update_user_profile(current_user["id"], name_e.get(), email_e.get())
            current_user["full_name"] = name_e.get().strip(); current_user["email"] = email_e.get().strip()
            user_status_label.config(text=f'Signed in: {current_user["full_name"]}')
            if new_e.get(): change_password(current_user["id"], old_e.get(), new_e.get())
            messagebox.showinfo("Profile Updated", "Profile updated successfully.", parent=popup)
        except Exception as e: messagebox.showerror("Profile Error", str(e), parent=popup)
    tk.Button(form, text="SAVE PROFILE", command=save_profile, bg=CYAN, fg=BG_COLOR, relief="flat", font=("Segoe UI",10,"bold"), pady=10).pack(fill="x", pady=(20,0))


def logout():
    global current_user, last_result
    if messagebox.askyesno("Logout", "Do you want to sign out?"):
        current_user = None; last_result = None
        user_status_label.config(text="")
        reset_dashboard(); show_auth_screen()


def show_admin_panel():
    if not current_user or current_user.get("role") != "admin":
        messagebox.showerror("Access Denied", "Admin access is required."); return
    popup=tk.Toplevel(window); popup.title("Admin Panel"); popup.configure(bg=BG_COLOR); popup.geometry("1100x650")
    tk.Label(popup,text="Admin - User Management",bg=BG_COLOR,fg=CYAN,font=("Segoe UI",22,"bold")).pack(pady=(20,12))
    frame=tk.Frame(popup,bg=PANEL_BG,padx=12,pady=12); frame.pack(fill="both",expand=True,padx=20,pady=(0,12))
    cols=("ID","Name","Username","Email","Role","Searches","Created")
    table=ttk.Treeview(frame,columns=cols,show="headings")
    for col,w in zip(cols,(60,180,130,220,90,90,160)): table.heading(col,text=col); table.column(col,width=w,anchor="center")
    table.pack(fill="both",expand=True)
    def refresh():
        table.delete(*table.get_children())
        for r in list_users(): table.insert("","end",values=(r["id"],r["full_name"],r["username"],r["email"],r["role"],r["searches"],r["created_at"]))
    def selected_id():
        sel=table.selection(); return int(table.item(sel[0],"values")[0]) if sel else None
    def role(role_name):
        uid=selected_id()
        if not uid: messagebox.showwarning("Select User","Select a user first.",parent=popup); return
        set_user_role(uid,role_name); refresh()
    def remove():
        uid=selected_id()
        if not uid: return
        if uid==current_user["id"]: messagebox.showerror("Not Allowed","You cannot delete your own active account.",parent=popup); return
        if messagebox.askyesno("Delete User","Delete this user and their history?",parent=popup): delete_user(uid); refresh()
    controls=tk.Frame(popup,bg=BG_COLOR); controls.pack(fill="x",padx=20,pady=(0,20))
    for text,cmd,color in [("MAKE ADMIN",lambda:role("admin"),PURPLE),("MAKE USER",lambda:role("user"),BLUE),("DELETE USER",remove,PINK),("REFRESH",refresh,CYAN)]:
        tk.Button(controls,text=text,command=cmd,bg=color,fg=BG_COLOR if color in {CYAN,BLUE} else "white",relief="flat",font=("Segoe UI",9,"bold"),padx=14,pady=9).pack(side="left",padx=(0,8))
    refresh()


initialize_database()

window = tk.Tk()
window.title("AI Route Optimization System")
window.configure(bg=BG_COLOR)

# Use the complete monitor area on every platform.  Some Windows/Tk builds
# ignore state("zoomed") when it is called before the first draw, so we apply
# both the screen geometry and a delayed maximize/full-screen request.
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()
window.geometry(f"{screen_width}x{screen_height}+0+0")
window.minsize(960, 620)


def set_fullscreen(enabled=True):
    try:
        window.attributes("-fullscreen", bool(enabled))
    except tk.TclError:
        if enabled:
            try:
                window.state("zoomed")
            except tk.TclError:
                window.attributes("-zoomed", True)


def toggle_fullscreen(_event=None):
    try:
        set_fullscreen(not bool(window.attributes("-fullscreen")))
    except tk.TclError:
        set_fullscreen(True)

window.bind("<F11>", toggle_fullscreen)
window.bind("<Escape>", lambda _event: set_fullscreen(False))
window.after(120, lambda: set_fullscreen(True))

style = ttk.Style(); style.theme_use("clam")
style.configure("Dark.TCombobox", fieldbackground=INPUT_BG, background=INPUT_BG,
                foreground=FG_COLOR, arrowcolor=FG_COLOR, padding=8)
style.map("Dark.TCombobox", fieldbackground=[("readonly", INPUT_BG)],
          foreground=[("readonly", FG_COLOR)])
style.configure("Treeview", background=CARD_BG, fieldbackground=CARD_BG,
                foreground=FG_COLOR, rowheight=38, font=("Segoe UI", 9))
style.configure("Treeview.Heading", background=PANEL_BG, foreground=CYAN,
                font=("Segoe UI", 9, "bold"))

window.grid_columnconfigure(0, weight=0, minsize=350)
window.grid_columnconfigure(1, weight=1)
window.grid_rowconfigure(0, weight=0)
window.grid_rowconfigure(1, weight=1)

top_bar, nav_widgets = build_top_bar(
    window,
    theme_label_text=theme_label(),
    theme_toggle_command=toggle_app_theme,
)
user_status_label = nav_widgets["user_label"]
profile_button = nav_widgets["profile"]
admin_button = nav_widgets["admin"]
logout_button = nav_widgets["logout"]
theme_toggle_button = nav_widgets["theme"]
top_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 0))

# The controls panel is scrollable, so every button remains reachable on
# laptops with short displays or when Windows display scaling is above 100%.
left_shell = tk.Frame(window, bg=PANEL_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
left_shell.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)
left_shell.grid_rowconfigure(0, weight=1)
left_shell.grid_columnconfigure(0, weight=1)

left_canvas = tk.Canvas(left_shell, bg=PANEL_BG, highlightthickness=0, bd=0)
left_scrollbar = ttk.Scrollbar(left_shell, orient="vertical", command=left_canvas.yview)
left_canvas.configure(yscrollcommand=left_scrollbar.set)
left_canvas.grid(row=0, column=0, sticky="nsew")
left_scrollbar.grid(row=0, column=1, sticky="ns")

left = tk.Frame(left_canvas, bg=PANEL_BG, padx=20, pady=18)
left_window = left_canvas.create_window((0, 0), window=left, anchor="nw")
left.grid_columnconfigure(0, weight=1)


def resize_left_panel(event):
    left_canvas.itemconfigure(left_window, width=event.width)


def update_left_scrollregion(_event=None):
    left_canvas.configure(scrollregion=left_canvas.bbox("all"))

left_canvas.bind("<Configure>", resize_left_panel)
left.bind("<Configure>", update_left_scrollregion)
left_canvas.bind_all("<MouseWheel>", lambda e: left_canvas.yview_scroll(int(-e.delta / 120), "units"))

tk.Label(left, text="", bg=PANEL_BG).grid(row=0, column=0)
create_section_header(left, "01", "Route Configuration",
                      "Select cities, algorithm and road category").grid(
    row=1, column=0, sticky="w", pady=(0, 12))

cities = sorted(road_network.keys())
source_var = tk.StringVar(value=cities[0])
dest_var = tk.StringVar(value=cities[-1])
algo_var = tk.StringVar(value="UCS")
road_type_var = tk.StringVar(value="All Roads")
vehicle_var = tk.StringVar(value="Car")
priority_var = tk.StringVar(value="Shortest")
traffic_var = tk.StringVar(value="Moderate")
weather_var = tk.StringVar(value="Clear")
road_condition_var = tk.StringVar(value="Good")
departure_hour_var = tk.StringVar(value="9")
passengers_var = tk.StringVar(value="1")
luggage_var = tk.StringVar(value="0")
budget_var = tk.StringVar(value="0")
round_trip_var = tk.BooleanVar(value=False)
auto_algorithm_var = tk.BooleanVar(value=False)
transport_mode_var = tk.StringVar(value="Daewoo Bus")
use_passenger_transport_var = tk.BooleanVar(value=True)
trip_type_var = tk.StringVar(value="Passenger Transport")


def sync_trip_type(*_args):
    """Own vehicle = fuel cost. Passenger transport = bus/coach ticket fare."""
    use_passenger_transport_var.set(trip_type_var.get() == "Passenger Transport")
    update_travel_fields()


def update_travel_fields():
    is_passenger = trip_type_var.get() == "Passenger Transport"
    if is_passenger:
        vehicle_label.grid_remove()
        vehicle_combo.grid_remove()
        number_frame.grid_remove()
        transport_label.grid(row=13, column=0, sticky="w", pady=(8, 4))
        transport_combo.grid(row=14, column=0, sticky="ew", ipady=5)
    else:
        transport_label.grid_remove()
        transport_combo.grid_remove()
        vehicle_label.grid(row=13, column=0, sticky="w", pady=(8, 4))
        vehicle_combo.grid(row=14, column=0, sticky="ew", ipady=5)
        number_frame.grid(row=15, column=0, sticky="ew")
    refresh_live_fare_estimate()

def field_label(text, row):
    tk.Label(left, text=text, bg=PANEL_BG, fg=FG_COLOR,
             font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(8, 4))

field_label("Source City", 2)
ttk.Combobox(left, textvariable=source_var, values=cities, state="readonly",
             style="Dark.TCombobox").grid(row=3, column=0, sticky="ew", ipady=5)
field_label("Destination City", 4)
ttk.Combobox(left, textvariable=dest_var, values=cities, state="readonly",
             style="Dark.TCombobox").grid(row=5, column=0, sticky="ew", ipady=5)
field_label("Search Algorithm", 6)
ttk.Combobox(left, textvariable=algo_var, values=list(ALGORITHMS), state="readonly",
             style="Dark.TCombobox").grid(row=7, column=0, sticky="ew", ipady=5)
field_label("Road Type", 8)
ttk.Combobox(left, textvariable=road_type_var, values=ROAD_TYPES, state="readonly",
             style="Dark.TCombobox").grid(row=9, column=0, sticky="ew", ipady=5)

create_section_header(left, "02", "Travel & Budget",
                      "Choose how you travel — own vehicle or passenger ticket").grid(
    row=10, column=0, sticky="w", pady=(16, 10))

field_label("Travel Mode", 11)
ttk.Combobox(
    left, textvariable=trip_type_var,
    values=["Passenger Transport", "Own Vehicle"],
    state="readonly", style="Dark.TCombobox",
).grid(row=12, column=0, sticky="ew", ipady=5)

number_frame = tk.Frame(left, bg=PANEL_BG)
number_frame.grid(row=15, column=0, sticky="ew")
number_frame.grid_columnconfigure((0, 1), weight=1)
tk.Label(number_frame, text="Mileage (km/L)", bg=PANEL_BG, fg=FG_COLOR,
         font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w")
tk.Label(number_frame, text="Petrol Price", bg=PANEL_BG, fg=FG_COLOR,
         font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=(8, 0))
mileage_entry = tk.Entry(number_frame, bg=INPUT_BG, fg=FG_COLOR, insertbackground=FG_COLOR,
                         relief="flat", font=("Segoe UI", 11),
                         highlightbackground=BORDER_COLOR, highlightthickness=1)
price_entry = tk.Entry(number_frame, bg=INPUT_BG, fg=FG_COLOR, insertbackground=FG_COLOR,
                       relief="flat", font=("Segoe UI", 11),
                       highlightbackground=BORDER_COLOR, highlightthickness=1)
mileage_entry.insert(0, "15"); price_entry.insert(0, "280")
mileage_entry.grid(row=1, column=0, sticky="ew", ipady=10, padx=(0, 5), pady=(5, 0))
price_entry.grid(row=1, column=1, sticky="ew", ipady=10, padx=(5, 0), pady=(5, 0))

budget_frame = tk.Frame(left, bg=PANEL_BG)
budget_frame.grid(row=16, column=0, sticky="ew", pady=(10, 0))
budget_frame.grid_columnconfigure((0, 1), weight=1)
tk.Label(budget_frame, text="Passengers", bg=PANEL_BG, fg=FG_COLOR,
         font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w")
tk.Label(budget_frame, text="Budget (PKR)", bg=PANEL_BG, fg=FG_COLOR,
         font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=(8, 0))
passengers_entry = tk.Entry(budget_frame, textvariable=passengers_var, bg=INPUT_BG, fg=FG_COLOR,
                            insertbackground=FG_COLOR, relief="flat", font=("Segoe UI", 11),
                            highlightbackground=BORDER_COLOR, highlightthickness=1)
budget_entry = tk.Entry(budget_frame, textvariable=budget_var, bg=INPUT_BG, fg=FG_COLOR,
                        insertbackground=FG_COLOR, relief="flat", font=("Segoe UI", 11),
                        highlightbackground=BORDER_COLOR, highlightthickness=1)
passengers_entry.grid(row=1, column=0, sticky="ew", ipady=10, padx=(0, 5), pady=(5, 0))
budget_entry.grid(row=1, column=1, sticky="ew", ipady=10, padx=(5, 0), pady=(5, 0))

vehicle_label = tk.Label(left, text="Your Vehicle (fuel & toll)", bg=PANEL_BG, fg=FG_COLOR,
                         font=("Segoe UI", 9, "bold"))
vehicle_combo = ttk.Combobox(left, textvariable=vehicle_var, values=list(VEHICLES),
                             state="readonly", style="Dark.TCombobox")

transport_label = tk.Label(left, text="Bus / Coach Type (ticket fare)", bg=PANEL_BG, fg=FG_COLOR,
                           font=("Segoe UI", 9, "bold"))
transport_combo = ttk.Combobox(left, textvariable=transport_mode_var, values=list(PASSENGER_TRANSPORT),
                               state="readonly", style="Dark.TCombobox")

fare_preview_shell = tk.Frame(left, bg=CARD_BG, padx=12, pady=10,
                              highlightbackground=BORDER_COLOR, highlightthickness=1)
fare_preview_shell.grid(row=18, column=0, sticky="ew", pady=(12, 0))
tk.Label(fare_preview_shell, text="LIVE FARE PREVIEW", bg=CARD_BG, fg=CYAN,
         font=("Segoe UI", 8, "bold")).pack(anchor="w")
live_fare_box = tk.Label(
    fare_preview_shell,
    text="Change transport type to see realistic PKR fares instantly.",
    bg=CARD_BG, fg=FG_COLOR, font=("Segoe UI", 9, "bold"),
    justify="left", anchor="w", wraplength=290,
)
live_fare_box.pack(anchor="w", pady=(6, 0))

create_section_header(left, "03", "Quick Actions",
                      "Plan, compare and review your journey").grid(
    row=19, column=0, sticky="w", pady=(18, 10))

for row, (text, command, bg, fg, icon) in enumerate([
    ("Smart Trip Settings", show_smart_trip_settings, GREEN, BG_COLOR, "⚙"),
    ("Rest Areas & Stops", show_rest_stops_window, BLUE, BG_COLOR, "📍"),
    ("Transport & Budget", show_transport_budget_window, PURPLE, "white", "💳"),
    ("Find Best Route", on_calculate, CYAN, BG_COLOR, "➜"),
    ("Compare Algorithms", compare_all_algorithms, ORANGE, "white", "📊"),
    ("Search History", show_search_history, PURPLE, "white", "🕘"),
    ("Reset Dashboard", reset_dashboard, INPUT_BG, MUTED_COLOR, "↺"),
], start=20):
    create_action_button(left, text, command, bg, fg, icon).grid(
        row=row, column=0, sticky="ew", pady=(10 if row == 20 else 6, 0))

hint = tk.Label(left, text="F11 Full Screen  •  Esc Exit  •  Login required for history",
                bg=PANEL_BG, fg=MUTED_COLOR, font=("Segoe UI", 8))
hint.grid(row=28, column=0, sticky="sw", pady=(20, 0))

for widget in (vehicle_combo, transport_combo):
    widget.bind("<<ComboboxSelected>>", lambda _e: refresh_live_fare_estimate())
trip_type_var.trace_add("write", sync_trip_type)
for var in (source_var, dest_var, transport_mode_var, vehicle_var, passengers_var):
    var.trace_add("write", lambda *_: refresh_live_fare_estimate())
round_trip_var.trace_add("write", lambda *_: refresh_live_fare_estimate())
use_passenger_transport_var.trace_add("write", lambda *_: refresh_live_fare_estimate())
vehicle_combo.bind("<<ComboboxSelected>>", on_vehicle_changed, add="+")
mileage_entry.bind("<KeyRelease>", lambda _e: refresh_live_fare_estimate())
price_entry.bind("<KeyRelease>", lambda _e: refresh_live_fare_estimate())
passengers_entry.bind("<KeyRelease>", lambda _e: refresh_live_fare_estimate())
budget_entry.bind("<KeyRelease>", lambda _e: refresh_live_fare_estimate())

right = tk.Frame(window, bg=PANEL_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
right.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=10)
right.grid_columnconfigure(0, weight=1)
right.grid_rowconfigure(4, weight=1)
dashboard_accent_canvas = build_dashboard_accent(right)

head = tk.Frame(right, bg=PANEL_BG, padx=24, pady=18)
head.grid(row=0, column=0, sticky="ew")
tk.Label(head, text="LIVE ROUTE DASHBOARD", bg=PANEL_BG, fg=CYAN,
         font=("Segoe UI", 10, "bold")).pack(anchor="w")
tk.Label(head, text="Results, discovered route and travel recommendations",
         bg=PANEL_BG, fg=FG_COLOR, font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(4, 0))
route_summary_label = tk.Label(
    head, text="No active route — configure inputs and press Find Best Route.",
    bg=PANEL_BG, fg=MUTED_COLOR, font=("Segoe UI", 10), wraplength=900, justify="left",
)
route_summary_label.pack(anchor="w", pady=(6, 0))

status_strip = tk.Frame(right, bg=CARD_BG, padx=16, pady=12,
                        highlightbackground=BORDER_COLOR, highlightthickness=1)
status_strip.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))
for col in range(4):
    status_strip.grid_columnconfigure(col, weight=1)
dashboard_status = {}
for col, (title, color) in enumerate([
    ("Transport", GREEN), ("Budget", ORANGE), ("Trip Type", CYAN), ("Road Filter", PURPLE),
]):
    box = tk.Frame(status_strip, bg=CARD_BG, padx=8)
    box.grid(row=0, column=col, sticky="ew")
    tk.Label(box, text=title.upper(), bg=CARD_BG, fg=MUTED_COLOR,
             font=("Segoe UI", 8, "bold")).pack(anchor="w")
    lbl = tk.Label(box, text="—", bg=CARD_BG, fg=color, font=("Segoe UI", 11, "bold"), anchor="w")
    lbl.pack(anchor="w", pady=(4, 0))
    dashboard_status[title] = lbl

results = tk.Frame(right, bg=PANEL_BG, padx=14, pady=6)
results.grid(row=2, column=0, sticky="ew", padx=8)
for c in range(3):
    results.grid_columnconfigure(c, weight=1)

result_values = {}
card_data = [
    ("Algorithm", CYAN, "Selected search method"),
    ("Distance", ORANGE, "Total route distance"),
    ("Explored", PURPLE, "Nodes visited by AI"),
    ("Time", GREEN, "Execution performance"),
    ("Fuel", BLUE, "Fuel or passenger fare"),
    ("Cost", PINK, "Estimated journey cost"),
]
for i, (title, color, subtitle) in enumerate(card_data):
    card = create_stat_card(results, title, "—", color, subtitle)
    card["frame"].grid(row=i // 3, column=i % 3, sticky="nsew", padx=5, pady=5)
    result_values[title] = card["value"]
    stat_cards.append(card)

preview_shell = tk.Frame(right, bg=PANEL_BG, padx=12, pady=8,
                         highlightbackground=BORDER_COLOR, highlightthickness=1)
preview_shell.grid(row=3, column=0, sticky="ew", padx=16, pady=(4, 8))
preview_shell.grid_columnconfigure(0, weight=1)
preview_shell.grid_rowconfigure(2, weight=1)
tk.Label(preview_shell, text="MINI ROUTE MAP PREVIEW", bg=PANEL_BG, fg=CYAN,
         font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=4, pady=(0, 4))
tk.Label(preview_shell, text="Scroll horizontally and vertically to view the complete route.",
         bg=PANEL_BG, fg=MUTED_COLOR, font=("Segoe UI", 8)).grid(row=1, column=0, sticky="w", padx=4, pady=(0, 6))

preview_viewport = tk.Canvas(
    preview_shell, bg=GRAPH_BG, height=300, highlightthickness=0, bd=0,
    xscrollincrement=1, yscrollincrement=1,
)
preview_v_scroll = ttk.Scrollbar(preview_shell, orient="vertical", command=preview_viewport.yview)
preview_h_scroll = ttk.Scrollbar(preview_shell, orient="horizontal", command=preview_viewport.xview)
preview_viewport.configure(yscrollcommand=preview_v_scroll.set, xscrollcommand=preview_h_scroll.set)
preview_viewport.grid(row=2, column=0, sticky="nsew")
preview_v_scroll.grid(row=2, column=1, sticky="ns")
preview_h_scroll.grid(row=3, column=0, sticky="ew")

preview_inner = tk.Frame(preview_viewport, bg=GRAPH_BG)
preview_window_id = preview_viewport.create_window((0, 0), window=preview_inner, anchor="nw")

preview_figure = Figure(figsize=(10, 3.2), dpi=100, facecolor=GRAPH_BG)
preview_axis = preview_figure.add_subplot(111)
preview_canvas = FigureCanvasTkAgg(preview_figure, master=preview_inner)
preview_widget = preview_canvas.get_tk_widget()
preview_widget.configure(bg=GRAPH_BG, highlightthickness=0)
preview_widget.pack()


def _on_preview_inner_configure(_event=None):
    _update_preview_scrollregion()


def _on_preview_wheel(event):
    if preview_viewport is None:
        return
    if getattr(event, "delta", 0):
        preview_viewport.yview_scroll(int(-event.delta / 120), "units")
    elif getattr(event, "num", None) == 4:
        preview_viewport.yview_scroll(-3, "units")
    elif getattr(event, "num", None) == 5:
        preview_viewport.yview_scroll(3, "units")
    if event.state & 0x0001:  # Shift held — horizontal scroll
        step = -3 if getattr(event, "delta", 0) > 0 or getattr(event, "num", None) == 4 else 3
        preview_viewport.xview_scroll(step, "units")


preview_inner.bind("<Configure>", _on_preview_inner_configure)
preview_viewport.bind("<MouseWheel>", _on_preview_wheel)
preview_viewport.bind("<Button-4>", _on_preview_wheel)
preview_viewport.bind("<Button-5>", _on_preview_wheel)

route_box = tk.Frame(right, bg="#09263A", padx=22, pady=18,
                     highlightbackground="#0E526A", highlightthickness=1)
route_box.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 20))
route_box.grid_columnconfigure(0, weight=1)
route_box.grid_rowconfigure(2, weight=1)

route_header = tk.Frame(route_box, bg="#09263A")
route_header.grid(row=0, column=0, sticky="ew")
tk.Label(route_header, text="DISCOVERED ROUTE", bg="#09263A", fg=CYAN,
         font=("Segoe UI", 9, "bold")).pack(side="left")
transport_badge = tk.Label(route_header, text="Awaiting search", bg="#0d3348", fg=GREEN,
                           font=("Segoe UI", 8, "bold"), padx=10, pady=4)
transport_badge.pack(side="right")

route_label = tk.Label(
    route_box,
    text="No route calculated yet.\n\nUse the left panel to choose cities, then click Find Best Route.",
    bg="#09263A",
    fg=FG_COLOR,
    font=("Segoe UI", 12, "bold"),
    justify="left",
    anchor="nw",
    padx=0,
    pady=0,
)
route_label.grid(row=2, column=0, sticky="nsew", pady=(12, 0))
recommendation_label = tk.Label(
    route_box,
    text="Tip: Open Transport & Budget to compare Local, Daewoo and Premium options.",
    bg="#09263A", fg=GREEN, font=("Segoe UI", 9, "bold"),
    justify="left", anchor="w", wraplength=900,
)
recommendation_label.grid(row=3, column=0, sticky="ew", pady=(14, 0))

# Always wrap according to the real available dashboard width.
def resize_route_text(event):
    route_label.configure(wraplength=max(event.width - 44, 420))

route_box.bind("<Configure>", resize_route_text)


def show_auth_screen():
    """Premium Apple-inspired sign-in screen."""
    global current_user

    auth = tk.Frame(window, bg=AUTH_BG)
    auth.place(relx=0, rely=0, relwidth=1, relheight=1)
    auth.lift()
    build_auth_background(auth)

    # Frosted glass-style card
    outer = tk.Frame(auth, bg=AUTH_BORDER, padx=1, pady=1)
    outer.place(relx=0.82, rely=0.5, anchor="center", width=400)

    shell = tk.Frame(outer, bg=AUTH_PANEL, padx=36, pady=32)
    shell.pack(fill="both", expand=True)

    accent_bar = tk.Frame(shell, bg=AUTH_ACCENT, height=3)
    accent_bar.pack(fill="x", pady=(0, 18))

    tk.Label(shell, text="AI Route System", bg=AUTH_PANEL, fg=AUTH_ACCENT,
             font=("Segoe UI", 11, "bold")).pack(anchor="w")
    tk.Label(shell, text="Premium UI  •  v2.0", bg=AUTH_PANEL, fg=AUTH_MUTED,
             font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 0))

    title = tk.Label(shell, text="Welcome Back", bg=AUTH_PANEL, fg=AUTH_WHITE,
                     font=("Segoe UI", 28, "bold"))
    title.pack(anchor="w", pady=(8, 4))

    subtitle = tk.Label(
        shell,
        text="Sign in to access your live route dashboard.",
        bg=AUTH_PANEL, fg=AUTH_MUTED, font=("Segoe UI", 11), wraplength=330, justify="left",
    )
    subtitle.pack(anchor="w", pady=(0, 22))

    form = tk.Frame(shell, bg=AUTH_PANEL)
    form.pack(fill="x")
    form.grid_columnconfigure(0, weight=1)

    def make_field(row, label_text, secret=False):
        label = tk.Label(form, text=label_text, bg=AUTH_PANEL, fg=AUTH_MUTED,
                         font=("Segoe UI", 9, "bold"))
        label.grid(row=row * 2, column=0, sticky="w", pady=(0 if row == 0 else 14, 6))
        entry = tk.Entry(
            form, bg=AUTH_INPUT, fg=AUTH_WHITE, insertbackground=AUTH_WHITE,
            relief="flat", show="●" if secret else "", font=("Segoe UI", 12),
            highlightbackground=AUTH_BORDER, highlightthickness=1,
        )
        entry.grid(row=row * 2 + 1, column=0, sticky="ew", ipady=11)
        return label, entry

    full_name_label, full_name_entry = make_field(0, "FULL NAME")
    email_label, email_entry = make_field(1, "EMAIL (OPTIONAL)")
    username_label, username_entry = make_field(2, "USERNAME")
    password_label, password_entry = make_field(3, "PASSWORD", secret=True)

    mode = {"signup": False}

    def set_signup_fields_visible(visible):
        for widget in (full_name_label, full_name_entry, email_label, email_entry):
            widget.grid() if visible else widget.grid_remove()

    set_signup_fields_visible(False)

    def complete_login(user):
        global current_user
        if not user:
            raise ValueError("Account was created, but automatic sign in failed.")
        current_user = user
        user_status_label.config(text=f'Signed in: {user["full_name"]}')
        admin_button.pack_forget()
        if user.get("role") == "admin":
            admin_button.pack(side="right", padx=5, before=logout_button)
        auth.destroy()

    def submit():
        username = username_entry.get().strip()
        password = password_entry.get()
        if not username:
            messagebox.showerror("Account Error", "Please enter your username.")
            username_entry.focus_set()
            return
        if not password:
            messagebox.showerror("Account Error", "Please enter your password.")
            password_entry.focus_set()
            return
        try:
            if mode["signup"]:
                full_name = full_name_entry.get().strip()
                email = email_entry.get().strip()
                if not full_name:
                    messagebox.showerror("Account Error", "Please enter your complete name.")
                    full_name_entry.focus_set()
                    return
                create_user(full_name, username, password, email)
                user = authenticate_user(username, password)
                complete_login(user)
                messagebox.showinfo("Account Created", "Your account was created successfully.")
            else:
                user = authenticate_user(username, password)
                if not user:
                    messagebox.showerror("Sign In Failed", "Incorrect username or password.")
                    return
                complete_login(user)
        except ValueError as error:
            messagebox.showerror("Account Error", str(error))
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    action_button = tk.Button(
        shell, text="Sign In", command=submit,
        bg=AUTH_ACCENT, fg=AUTH_WHITE,
        activebackground="#0077ed", activeforeground=AUTH_WHITE,
        relief="flat", cursor="hand2",
        font=("Segoe UI", 12, "bold"),
        padx=16, pady=0, height=1, bd=0,
    )
    action_button.pack(fill="x", ipady=12, pady=(24, 10))

    switch_button = tk.Button(
        shell, text="Create a new account", bg=AUTH_PANEL, fg=AUTH_ACCENT,
        activebackground=AUTH_PANEL, activeforeground="#64d2ff", relief="flat",
        cursor="hand2", font=("Segoe UI", 10, "bold"), bd=0,
    )
    switch_button.pack(pady=(0, 2))

    def switch_mode():
        mode["signup"] = not mode["signup"]
        signup = mode["signup"]
        set_signup_fields_visible(signup)
        if signup:
            title.config(text="Create Account")
            subtitle.config(text="Register to save routes and travel history.")
            action_button.config(text="Create Account")
            switch_button.config(text="Already registered? Sign in")
            full_name_entry.focus_set()
        else:
            title.config(text="Welcome Back")
            subtitle.config(text="Sign in to access your live route dashboard.")
            action_button.config(text="Sign In")
            switch_button.config(text="Create a new account")
            username_entry.focus_set()

    switch_button.config(command=switch_mode)
    username_entry.focus_set()
    password_entry.bind("<Return>", lambda _event: submit())


profile_button.config(command=show_profile)
logout_button.config(command=logout)
admin_button.config(command=show_admin_panel)
update_travel_fields()
render_dashboard_preview(None)

show_auth_screen()
window.mainloop()
