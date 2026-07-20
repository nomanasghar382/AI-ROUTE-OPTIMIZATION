# # import tkinter as tk
# # from tkinter import ttk, messagebox
# # import networkx as nx
# # import matplotlib.pyplot as plt
# # import heapq

# # # ==========================================
# # # 1. DATABASE (Expanded 40-City Graph & Heuristics)
# # # ==========================================
# # # Weighted road network representing cities and distances (in km)
# # road_network = {
# #     'Islamabad': {'Rawalpindi': 15, 'Taxila': 35, 'Murree': 60, 'Hasan Abdal': 45, 'Lahore': 380, 'Peshawar': 180, 'Chakwal': 110},
# #     'Rawalpindi': {'Islamabad': 15, 'Jhelum': 110, 'Gujranwala': 220, 'Kohat': 190},
# #     'Abbottabad': {'Haripur': 35, 'Mansehra': 25, 'Nathiagali': 35, 'Muzaffarabad': 70},
# #     'Haripur': {'Abbottabad': 35, 'Hasan Abdal': 40, 'Taxila': 45},
# #     'Hasan Abdal': {'Haripur': 40, 'Islamabad': 45, 'Attock': 50, 'Nowshera': 70},
# #     'Taxila': {'Islamabad': 35, 'Haripur': 45},
# #     'Mansehra': {'Abbottabad': 25, 'Balakot': 40, 'Besham': 120},
# #     'Balakot': {'Mansehra': 40, 'Naran': 85},
# #     'Naran': {'Balakot': 85, 'Kaghan': 20},
# #     'Kaghan': {'Naran': 20},
# #     'Muzaffarabad': {'Abbottabad': 70, 'Murree': 65},
# #     'Nathiagali': {'Abbottabad': 35, 'Murree': 40},
# #     'Murree': {'Islamabad': 60, 'Nathiagali': 40, 'Muzaffarabad': 65},
# #     'Peshawar': {'Islamabad': 180, 'Nowshera': 45, 'Charsadda': 30, 'Kohat': 60},
# #     'Nowshera': {'Peshawar': 45, 'Hasan Abdal': 70, 'Mardan': 25, 'Swabi': 50},
# #     'Mardan': {'Nowshera': 25, 'Swabi': 45},
# #     'Swabi': {'Nowshera': 50, 'Mardan': 45},
# #     'Charsadda': {'Peshawar': 30, 'Mardan': 40},
# #     'Kohat': {'Peshawar': 60, 'Rawalpindi': 190, 'Bannu': 130},
# #     'Bannu': {'Kohat': 130, 'Dera Ismail Khan': 160},
# #     'Dera Ismail Khan': {'Bannu': 160, 'Multan': 280, 'Bhakkar': 80},
# #     'Lahore': {'Islamabad': 380, 'Gujranwala': 70, 'Faisalabad': 180, 'Sahiwal': 170, 'Sialkot': 130},
# #     'Gujranwala': {'Lahore': 70, 'Rawalpindi': 220, 'Gujrat': 50},
# #     'Gujrat': {'Gujranwala': 50, 'Jhelum': 60, 'Sialkot': 60},
# #     'Jhelum': {'Gujrat': 60, 'Rawalpindi': 110},
# #     'Sialkot': {'Gujrat': 60, 'Lahore': 130},
# #     'Faisalabad': {'Lahore': 180, 'Sargodha': 110, 'Multan': 250},
# #     'Sargodha': {'Faisalabad': 110, 'Chakwal': 140, 'Mianwali': 110},
# #     'Chakwal': {'Sargodha': 140, 'Islamabad': 110},
# #     'Multan': {'Faisalabad': 250, 'Sahiwal': 160, 'Bahawalpur': 100, 'Dera Ismail Khan': 280},
# #     'Sahiwal': {'Lahore': 170, 'Multan': 160},
# #     'Bahawalpur': {'Multan': 100, 'Rahim Yar Khan': 200},
# #     'Rahim Yar Khan': {'Bahawalpur': 200, 'Sukkur': 180},
# #     'Sukkur': {'Rahim Yar Khan': 180, 'Hyderabad': 330, 'Quetta': 390},
# #     'Hyderabad': {'Sukkur': 330, 'Karachi': 160},
# #     'Karachi': {'Hyderabad': 160, 'Gwadar': 630},
# #     'Quetta': {'Sukkur': 390, 'Sibi': 160},
# #     'Sibi': {'Quetta': 160, 'Sukkur': 230},
# #     'Attock': {'Hasan Abdal': 50},
# #     'Mianwali': {'Sargodha': 110, 'Bhakkar': 90},
# #     'Bhakkar': {'Mianwali': 90, 'Dera Ismail Khan': 80},
# #     'Besham': {'Mansehra': 120, 'Chilas': 200},
# #     'Chilas': {'Besham': 200, 'Gilgit': 130},
# #     'Gilgit': {'Chilas': 130, 'Hunza': 100},
# #     'Hunza': {'Gilgit': 100},
# #     'Gwadar': {'Karachi': 630}
# # }

# # # Straight-line distance heuristics for A* # (Estimated aerial distances to Islamabad for the heuristic evaluation)
# # heuristics = {
# #     'Islamabad': 0, 'Rawalpindi': 10, 'Taxila': 25, 'Hasan Abdal': 35, 'Attock': 70, 
# #     'Haripur': 50, 'Abbottabad': 65, 'Mansehra': 85, 'Balakot': 110, 'Naran': 160, 'Kaghan': 150,
# #     'Nathiagali': 45, 'Murree': 40, 'Muzaffarabad': 75, 'Peshawar': 140, 'Nowshera': 100, 
# #     'Mardan': 110, 'Swabi': 80, 'Charsadda': 130, 'Kohat': 150, 'Bannu': 230, 'Dera Ismail Khan': 300,
# #     'Chakwal': 90, 'Jhelum': 100, 'Gujrat': 150, 'Sialkot': 180, 'Gujranwala': 190, 'Lahore': 270,
# #     'Sargodha': 170, 'Faisalabad': 240, 'Mianwali': 200, 'Bhakkar': 260, 
# #     'Sahiwal': 320, 'Multan': 400, 'Bahawalpur': 480, 'Rahim Yar Khan': 650, 'Sukkur': 800, 
# #     'Hyderabad': 1050, 'Karachi': 1150, 'Quetta': 700, 'Sibi': 650, 'Besham': 160, 
# #     'Chilas': 250, 'Gilgit': 320, 'Hunza': 380, 'Gwadar': 1500
# # }

# # # ==========================================
# # # 2. AI ALGORITHMS
# # # ==========================================

# # def run_bfs(start, goal):
# #     """Breadth-First Search (Uninformed)"""
# #     queue = [[start]]
# #     visited = set()
# #     nodes_explored = 0

# #     while queue:
# #         path = queue.pop(0)
# #         node = path[-1]
        
# #         if node not in visited:
# #             visited.add(node)
# #             nodes_explored += 1
            
# #             if node == goal:
# #                 cost = calculate_path_cost(path)
# #                 return path, cost, nodes_explored
            
# #             for neighbor in road_network.get(node, {}):
# #                 new_path = list(path)
# #                 new_path.append(neighbor)
# #                 queue.append(new_path)
                
# #     return None, 0, nodes_explored

# # def run_ucs(start, goal):
# #     """Uniform Cost Search (Cost-Based)"""
# #     queue = [(0, [start])]
# #     visited = set()
# #     nodes_explored = 0

# #     while queue:
# #         cost, path = heapq.heappop(queue)
# #         node = path[-1]

# #         if node not in visited:
# #             visited.add(node)
# #             nodes_explored += 1

# #             if node == goal:
# #                 return path, cost, nodes_explored

# #             for neighbor, weight in road_network.get(node, {}).items():
# #                 if neighbor not in visited:
# #                     heapq.heappush(queue, (cost + weight, path + [neighbor]))

# #     return None, 0, nodes_explored

# # def run_astar(start, goal):
# #     """A* Search (Informed)"""
# #     # Note: A* works best when the heuristic is calculated dynamically based on the GOAL. 
# #     # For this simplified static project, we are using a static heuristic map geared towards Islamabad.
# #     # If the goal is not Islamabad, A* will act more like UCS but with slight biases.
    
# #     queue = [(0 + heuristics.get(start, 0), 0, [start])]
# #     visited = set()
# #     nodes_explored = 0

# #     while queue:
# #         estimated_total, cost, path = heapq.heappop(queue)
# #         node = path[-1]

# #         if node not in visited:
# #             visited.add(node)
# #             nodes_explored += 1

# #             if node == goal:
# #                 return path, cost, nodes_explored

# #             for neighbor, weight in road_network.get(node, {}).items():
# #                 if neighbor not in visited:
# #                     new_cost = cost + weight
# #                     priority = new_cost + heuristics.get(neighbor, 0)
# #                     heapq.heappush(queue, (priority, new_cost, path + [neighbor]))

# #     return None, 0, nodes_explored

# # # ==========================================
# # # 3. UTILITY FUNCTIONS
# # # ==========================================

# # def calculate_path_cost(path):
# #     """Calculates total distance of a given path."""
# #     cost = 0
# #     for i in range(len(path) - 1):
# #         cost += road_network[path[i]][path[i+1]]
# #     return cost

# # def calculate_expenses(distance, mileage, petrol_price):
# #     """Estimates fuel consumption and cost."""
# #     if mileage <= 0:
# #         return 0, 0
# #     fuel_consumed = distance / mileage
# #     total_cost = fuel_consumed * petrol_price
# #     return round(fuel_consumed, 2), round(total_cost, 2)

# # def visualize_route(path):
# #     """Draws the network and highlights the chosen route."""
# #     G = nx.Graph()
# #     for city, connections in road_network.items():
# #         for neighbor, weight in connections.items():
# #             G.add_edge(city, neighbor, weight=weight)

# #     pos = nx.spring_layout(G, seed=42, k=0.15) # k controls the distance between nodes
    
# #     # Increased figure size to accommodate 40 cities
# #     plt.figure(figsize=(14, 10))
    
# #     # Draw all nodes and edges (smaller sizes to prevent clutter)
# #     nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=800, font_size=8, font_weight='bold', edge_color='lightgray')
    
# #     # Optional: Draw edge labels (distances). Might be too cluttered, uncomment if needed.
# #     # edge_labels = nx.get_edge_attributes(G, 'weight')
# #     # nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=6)

# #     # Highlight the chosen path
# #     if path:
# #         path_edges = list(zip(path, path[1:]))
# #         nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='lightgreen', node_size=1000)
# #         nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3)

# #     plt.title("Intelligent Route Optimization Network (40 Cities)", fontsize=16)
# #     plt.tight_layout()
# #     plt.show()

# # # ==========================================
# # # 4. GUI SETUP & EVENT HANDLING
# # # ==========================================

# # def on_calculate():
# #     start = source_var.get()
# #     goal = dest_var.get()
# #     algo = algo_var.get()
    
# #     try:
# #         mileage = float(mileage_entry.get())
# #         price = float(price_entry.get())
# #     except ValueError:
# #         messagebox.showerror("Input Error", "Please enter valid numbers for mileage and price.")
# #         return

# #     if start == goal:
# #         messagebox.showinfo("Result", "Source and Destination are the same!")
# #         return

# #     # Execute selected algorithm
# #     if algo == "BFS (Uninformed)":
# #         path, distance, explored = run_bfs(start, goal)
# #     elif algo == "UCS (Cost-Based)":
# #         path, distance, explored = run_ucs(start, goal)
# #     elif algo == "A* Search (Informed)":
# #         path, distance, explored = run_astar(start, goal)
# #     else:
# #         messagebox.showerror("Error", "Algorithm not supported yet.")
# #         return

# #     if not path:
# #         messagebox.showerror("Result", "No route found! Cities might be disconnected.")
# #         return

# #     # Calculate expenses
# #     fuel, cost = calculate_expenses(distance, mileage, price)

# #     # Update Output Labels
# #     path_str = " ➔ ".join(path)
# #     res_path_label.config(text=f"Route: {path_str}")
# #     res_dist_label.config(text=f"Distance: {distance} km")
# #     res_fuel_label.config(text=f"Estimated Fuel: {fuel} Liters")
# #     res_cost_label.config(text=f"Estimated Cost: Rs. {cost}")
# #     res_explored_label.config(text=f"Nodes Explored: {explored}")

# #     # Show Graph
# #     visualize_route(path)

# # # Initialize Tkinter Window
# # window = tk.Tk()
# # window.title("AI Route Optimization System")
# # window.geometry("550x550")
# # window.configure(padx=20, pady=20)

# # # Title Label
# # tk.Label(window, text="AI Route Optimizer", font=("Arial", 16, "bold")).pack(pady=10)

# # # Inputs Frame
# # input_frame = tk.Frame(window)
# # input_frame.pack(fill="x", pady=10)

# # # Sort cities alphabetically for the dropdown menu
# # cities = sorted(list(road_network.keys()))

# # # Source & Destination
# # tk.Label(input_frame, text="Source:").grid(row=0, column=0, sticky="w", pady=5)
# # source_var = tk.StringVar(value="Karachi")
# # ttk.Combobox(input_frame, textvariable=source_var, values=cities, state="readonly", width=25).grid(row=0, column=1, pady=5)

# # tk.Label(input_frame, text="Destination:").grid(row=1, column=0, sticky="w", pady=5)
# # dest_var = tk.StringVar(value="Abbottabad")
# # ttk.Combobox(input_frame, textvariable=dest_var, values=cities, state="readonly", width=25).grid(row=1, column=1, pady=5)

# # # Vehicle Metrics
# # tk.Label(input_frame, text="Vehicle Mileage (km/l):").grid(row=2, column=0, sticky="w", pady=5)
# # mileage_entry = tk.Entry(input_frame, width=28)
# # mileage_entry.insert(0, "15")
# # mileage_entry.grid(row=2, column=1, pady=5)

# # tk.Label(input_frame, text="Petrol Price (Rs/l):").grid(row=3, column=0, sticky="w", pady=5)
# # price_entry = tk.Entry(input_frame, width=28)
# # price_entry.insert(0, "280")
# # price_entry.grid(row=3, column=1, pady=5)

# # # Algorithm Selection
# # tk.Label(input_frame, text="Select Algorithm:").grid(row=4, column=0, sticky="w", pady=5)
# # algo_var = tk.StringVar(value="UCS (Cost-Based)")
# # algo_menu = ttk.Combobox(input_frame, textvariable=algo_var, values=["BFS (Uninformed)", "UCS (Cost-Based)", "A* Search (Informed)"], state="readonly", width=25)
# # algo_menu.grid(row=4, column=1, pady=5)

# # # Calculate Button
# # tk.Button(window, text="Find Optimal Route", bg="blue", fg="white", font=("Arial", 12, "bold"), command=on_calculate).pack(pady=15)

# # # Results Frame
# # res_frame = tk.LabelFrame(window, text="Optimization Results", font=("Arial", 10, "bold"), padx=10, pady=10)
# # res_frame.pack(fill="both", expand=True)

# # res_path_label = tk.Label(res_frame, text="Route: --", wraplength=450, justify="left")
# # res_path_label.pack(anchor="w", pady=2)

# # res_dist_label = tk.Label(res_frame, text="Distance: --")
# # res_dist_label.pack(anchor="w", pady=2)

# # res_explored_label = tk.Label(res_frame, text="Nodes Explored: --")
# # res_explored_label.pack(anchor="w", pady=2)

# # res_fuel_label = tk.Label(res_frame, text="Estimated Fuel: --")
# # res_fuel_label.pack(anchor="w", pady=2)

# # res_cost_label = tk.Label(res_frame, text="Estimated Cost: --", fg="green", font=("Arial", 10, "bold"))
# # res_cost_label.pack(anchor="w", pady=2)

# # # Run the application
# # window.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
import heapq
import random

# ==========================================
# 1. DATABASE (Expanded 40-City Graph & Heuristics)
# ==========================================
road_network = {
    'Islamabad': {'Rawalpindi': 15, 'Taxila': 35, 'Murree': 60, 'Hasan Abdal': 45, 'Lahore': 380, 'Peshawar': 180, 'Chakwal': 110},
    'Rawalpindi': {'Islamabad': 15, 'Jhelum': 110, 'Gujranwala': 220, 'Kohat': 190},
    'Abbottabad': {'Haripur': 35, 'Mansehra': 25, 'Nathiagali': 35, 'Muzaffarabad': 70},
    'Haripur': {'Abbottabad': 35, 'Hasan Abdal': 40, 'Taxila': 45},
    'Hasan Abdal': {'Haripur': 40, 'Islamabad': 45, 'Attock': 50, 'Nowshera': 70},
    'Taxila': {'Islamabad': 35, 'Haripur': 45},
    'Mansehra': {'Abbottabad': 25, 'Balakot': 40, 'Besham': 120},
    'Balakot': {'Mansehra': 40, 'Naran': 85},
    'Naran': {'Balakot': 85, 'Kaghan': 20},
    'Kaghan': {'Naran': 20},
    'Muzaffarabad': {'Abbottabad': 70, 'Murree': 65},
    'Nathiagali': {'Abbottabad': 35, 'Murree': 40},
    'Murree': {'Islamabad': 60, 'Nathiagali': 40, 'Muzaffarabad': 65},
    'Peshawar': {'Islamabad': 180, 'Nowshera': 45, 'Charsadda': 30, 'Kohat': 60},
    'Nowshera': {'Peshawar': 45, 'Hasan Abdal': 70, 'Mardan': 25, 'Swabi': 50},
    'Mardan': {'Nowshera': 25, 'Swabi': 45},
    'Swabi': {'Nowshera': 50, 'Mardan': 45},
    'Charsadda': {'Peshawar': 30, 'Mardan': 40},
    'Kohat': {'Peshawar': 60, 'Rawalpindi': 190, 'Bannu': 130},
    'Bannu': {'Kohat': 130, 'Dera Ismail Khan': 160},
    'Dera Ismail Khan': {'Bannu': 160, 'Multan': 280, 'Bhakkar': 80},
    'Lahore': {'Islamabad': 380, 'Gujranwala': 70, 'Faisalabad': 180, 'Sahiwal': 170, 'Sialkot': 130},
    'Gujranwala': {'Lahore': 70, 'Rawalpindi': 220, 'Gujrat': 50},
    'Gujrat': {'Gujranwala': 50, 'Jhelum': 60, 'Sialkot': 60},
    'Jhelum': {'Gujrat': 60, 'Rawalpindi': 110},
    'Sialkot': {'Gujrat': 60, 'Lahore': 130},
    'Faisalabad': {'Lahore': 180, 'Sargodha': 110, 'Multan': 250},
    'Sargodha': {'Faisalabad': 110, 'Chakwal': 140, 'Mianwali': 110},
    'Chakwal': {'Sargodha': 140, 'Islamabad': 110},
    'Multan': {'Faisalabad': 250, 'Sahiwal': 160, 'Bahawalpur': 100, 'Dera Ismail Khan': 280},
    'Sahiwal': {'Lahore': 170, 'Multan': 160},
    'Bahawalpur': {'Multan': 100, 'Rahim Yar Khan': 200},
    'Rahim Yar Khan': {'Bahawalpur': 200, 'Sukkur': 180},
    'Sukkur': {'Rahim Yar Khan': 180, 'Hyderabad': 330, 'Quetta': 390},
    'Hyderabad': {'Sukkur': 330, 'Karachi': 160},
    'Karachi': {'Hyderabad': 160, 'Gwadar': 630},
    'Quetta': {'Sukkur': 390, 'Sibi': 160},
    'Sibi': {'Quetta': 160, 'Sukkur': 230},
    'Attock': {'Hasan Abdal': 50},
    'Mianwali': {'Sargodha': 110, 'Bhakkar': 90},
    'Bhakkar': {'Mianwali': 90, 'Dera Ismail Khan': 80},
    'Besham': {'Mansehra': 120, 'Chilas': 200},
    'Chilas': {'Besham': 200, 'Gilgit': 130},
    'Gilgit': {'Chilas': 130, 'Hunza': 100},
    'Hunza': {'Gilgit': 100},
    'Gwadar': {'Karachi': 630}
}

heuristics = {
    'Islamabad': 0, 'Rawalpindi': 10, 'Taxila': 25, 'Hasan Abdal': 35, 'Attock': 70, 
    'Haripur': 50, 'Abbottabad': 65, 'Mansehra': 85, 'Balakot': 110, 'Naran': 160, 'Kaghan': 150,
    'Nathiagali': 45, 'Murree': 40, 'Muzaffarabad': 75, 'Peshawar': 140, 'Nowshera': 100, 
    'Mardan': 110, 'Swabi': 80, 'Charsadda': 130, 'Kohat': 150, 'Bannu': 230, 'Dera Ismail Khan': 300,
    'Chakwal': 90, 'Jhelum': 100, 'Gujrat': 150, 'Sialkot': 180, 'Gujranwala': 190, 'Lahore': 270,
    'Sargodha': 170, 'Faisalabad': 240, 'Mianwali': 200, 'Bhakkar': 260, 
    'Sahiwal': 320, 'Multan': 400, 'Bahawalpur': 480, 'Rahim Yar Khan': 650, 'Sukkur': 800, 
    'Hyderabad': 1050, 'Karachi': 1150, 'Quetta': 700, 'Sibi': 650, 'Besham': 160, 
    'Chilas': 250, 'Gilgit': 320, 'Hunza': 380, 'Gwadar': 1500
}

# ==========================================
# 2. AI ALGORITHMS
# ==========================================

def run_bfs(start, goal):
    queue = [[start]]
    visited = set()
    nodes_explored = 0

    while queue:
        path = queue.pop(0)
        node = path[-1]
        
        if node not in visited:
            visited.add(node)
            nodes_explored += 1
            
            if node == goal:
                cost = calculate_path_cost(path)
                return path, cost, nodes_explored
            
            for neighbor in road_network.get(node, {}):
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)
                
    return None, 0, nodes_explored

def run_ucs(start, goal):
    queue = [(0, [start])]
    visited = set()
    nodes_explored = 0

    while queue:
        cost, path = heapq.heappop(queue)
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                return path, cost, nodes_explored

            for neighbor, weight in road_network.get(node, {}).items():
                if neighbor not in visited:
                    heapq.heappush(queue, (cost + weight, path + [neighbor]))

    return None, 0, nodes_explored

def run_astar(start, goal):
    queue = [(0 + heuristics.get(start, 0), 0, [start])]
    visited = set()
    nodes_explored = 0

    while queue:
        estimated_total, cost, path = heapq.heappop(queue)
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                return path, cost, nodes_explored

            for neighbor, weight in road_network.get(node, {}).items():
                if neighbor not in visited:
                    new_cost = cost + weight
                    priority = new_cost + heuristics.get(neighbor, 0)
                    heapq.heappush(queue, (priority, new_cost, path + [neighbor]))

    return None, 0, nodes_explored

def run_dfs(start, goal):
    stack = [[start]]
    visited = set()
    nodes_explored = 0

    while stack:
        path = stack.pop()
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                cost = calculate_path_cost(path)
                return path, cost, nodes_explored

            neighbors = list(road_network.get(node, {}).keys())
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    stack.append(path + [neighbor])

    return None, 0, nodes_explored

def run_iddfs(start, goal, max_depth=20):
    def dls(current_node, current_goal, depth_limit, current_path, current_visited):
        nonlocal nodes_explored
        nodes_explored += 1
        current_visited.add(current_node)

        if current_node == current_goal:
            return current_path

        if depth_limit <= 0:
            return None

        for neighbor in road_network.get(current_node, {}):
            if neighbor not in current_visited:
                result = dls(neighbor, current_goal, depth_limit - 1, current_path + [neighbor], current_visited.copy())
                if result is not None:
                    return result
        return None

    nodes_explored = 0
    
    for depth in range(max_depth):
        visited = set()
        result_path = dls(start, goal, depth, [start], visited)
        
        if result_path is not None:
            cost = calculate_path_cost(result_path)
            return result_path, cost, nodes_explored

    return None, 0, nodes_explored

def run_hill_climbing(start, goal):
    current = start
    path = [current]
    nodes_explored = 1

    while current != goal:
        neighbors = road_network.get(current, {})
        if not neighbors:
            return None, 0, nodes_explored

        best_neighbor = None
        best_h = float('inf')

        for neighbor in neighbors:
            h = heuristics.get(neighbor, float('inf'))
            if h < best_h:
                best_h = h
                best_neighbor = neighbor

        current_h = heuristics.get(current, float('inf'))
        if best_h >= current_h:
            return None, 0, nodes_explored

        current = best_neighbor
        path.append(current)
        nodes_explored += 1

    cost = calculate_path_cost(path)
    return path, cost, nodes_explored

def run_genetic_algorithm(start, goal, pop_size=20, generations=50):
    def generate_random_path(start_node, goal_node, max_steps=30):
        curr = start_node
        rand_path = [curr]
        visited_nodes = {curr}
        
        while curr != goal_node and len(rand_path) < max_steps:
            valid_neighbors = [n for n in road_network.get(curr, {}) if n not in visited_nodes]
            if not valid_neighbors:
                return None
            curr = random.choice(valid_neighbors)
            rand_path.append(curr)
            visited_nodes.add(curr)
            
        return rand_path if curr == goal_node else None

    nodes_explored = 0
    population = []
    
    attempts = 0
    while len(population) < pop_size and attempts < pop_size * 10:
        p = generate_random_path(start, goal)
        nodes_explored += 1
        if p and p not in population:
            population.append(p)
        attempts += 1
        
    if not population:
        return None, 0, nodes_explored

    for _ in range(generations):
        population.sort(key=lambda path: calculate_path_cost(path))
        survivors = population[:pop_size // 2]
        next_generation = survivors.copy()
        
        while len(next_generation) < pop_size:
            parent1, parent2 = random.sample(survivors, 2)
            common_cities = set(parent1) & set(parent2)
            common_cities.discard(start)
            common_cities.discard(goal)
            
            if common_cities:
                intersect = random.choice(list(common_cities))
                idx1 = parent1.index(intersect)
                idx2 = parent2.index(intersect)
                
                child = parent1[:idx1] + parent2[idx2:]
                
                if len(child) == len(set(child)): 
                    next_generation.append(child)
                    nodes_explored += 1
                    continue
                    
            mutant = generate_random_path(start, goal)
            if mutant:
                next_generation.append(mutant)
                nodes_explored += 1
                
        population = next_generation
        
    best_path = min(population, key=lambda path: calculate_path_cost(path))
    return best_path, calculate_path_cost(best_path), nodes_explored

# ==========================================
# 3. UTILITY FUNCTIONS
# ==========================================

def calculate_path_cost(path):
    cost = 0
    for i in range(len(path) - 1):
        cost += road_network[path[i]][path[i+1]]
    return cost

def calculate_expenses(distance, mileage, petrol_price):
    if mileage <= 0:
        return 0, 0
    fuel_consumed = distance / mileage
    total_cost = fuel_consumed * petrol_price
    return round(fuel_consumed, 2), round(total_cost, 2)

def visualize_route(path):
    G = nx.Graph()
    for city, connections in road_network.items():
        for neighbor, weight in connections.items():
            G.add_edge(city, neighbor, weight=weight)

    pos = nx.spring_layout(G, seed=42, k=0.15)
    
    plt.figure(figsize=(14, 10))
    nx.draw(G, pos, with_labels=True, node_color='#85C1E9', node_size=800, font_size=8, font_weight='bold', edge_color='#D5D8DC')
    
    if path:
        path_edges = list(zip(path, path[1:]))
        nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='#2ECC71', node_size=1000)
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='#E74C3C', width=3)

    plt.title("Intelligent Route Optimization Network (40 Cities)", fontsize=16, color="#2C3E50", fontweight='bold')
    plt.tight_layout()
    plt.show()


# ==========================================
# 4. GUI SETUP & EVENT HANDLING
# ==========================================

# --- Professional Color Theme ---
# ==========================================
# 4. GUI SETUP & EVENT HANDLING
# ==========================================

import tkinter as tk
from tkinter import ttk


# =========================================================
# PROFESSIONAL DARK COLOR SCHEME
# Similar to the provided picture
# =========================================================

# Main backgrounds
BG_COLOR = "#06111F"          # Main window background
PANEL_BG = "#0F1F33"          # Input and result panels
CARD_BG = "#15263C"           # Result cards
INPUT_BG = "#071426"          # Entry and Combobox background
GRAPH_BG = "#050F1E"          # Graph area background

# Borders
BORDER_COLOR = "#29415F"
LIGHT_BORDER = "#1E3A56"

# Text colors
FG_COLOR = "#F8FAFC"          # Main white text
MUTED_COLOR = "#94A3B8"       # Secondary gray text

# Main accent colors
CYAN = "#22D3EE"              # Find Route button
CYAN_HOVER = "#0891B2"

ORANGE = "#FF9700"            # Compare Algorithms button
ORANGE_HOVER = "#EA7500"

# Result colors
GREEN = "#34D399"             # Execution time
PURPLE = "#A78BFA"            # Explored nodes
BLUE = "#60A5FA"              # Fuel required
PINK = "#FB7185"              # Estimated cost


# =========================================================
# MAIN WINDOW
# =========================================================

window = tk.Tk()
window.title("AI Route Optimization System")
window.geometry("1250x720")
window.configure(bg=BG_COLOR)


# =========================================================
# TTK COMBOBOX STYLE
# =========================================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Dark.TCombobox",
    fieldbackground=INPUT_BG,
    background=INPUT_BG,
    foreground=FG_COLOR,
    arrowcolor=FG_COLOR,
    bordercolor=BORDER_COLOR,
    lightcolor=BORDER_COLOR,
    darkcolor=BORDER_COLOR,
    padding=8,
    font=("Segoe UI", 10)
)

style.map(
    "Dark.TCombobox",
    fieldbackground=[
        ("readonly", INPUT_BG)
    ],
    foreground=[
        ("readonly", FG_COLOR)
    ],
    selectbackground=[
        ("readonly", INPUT_BG)
    ],
    selectforeground=[
        ("readonly", FG_COLOR)
    ]
)


# =========================================================
# MAIN INPUT PANEL
# =========================================================

input_frame = tk.Frame(
    window,
    bg=PANEL_BG,
    padx=25,
    pady=25,
    highlightbackground=BORDER_COLOR,
    highlightthickness=1
)

input_frame.pack(
    side="left",
    fill="y",
    padx=(25, 10),
    pady=25
)


# Panel heading
tk.Label(
    input_frame,
    text="01",
    bg="#083B52",
    fg=CYAN,
    font=("Segoe UI", 10, "bold"),
    padx=12,
    pady=10
).grid(
    row=0,
    column=0,
    sticky="w"
)

tk.Label(
    input_frame,
    text="Route Inputs",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 16, "bold")
).grid(
    row=0,
    column=1,
    sticky="w",
    padx=12
)

tk.Label(
    input_frame,
    text="Configure your route search.",
    bg=PANEL_BG,
    fg=MUTED_COLOR,
    font=("Segoe UI", 9)
).grid(
    row=1,
    column=1,
    sticky="w",
    padx=12,
    pady=(0, 15)
)


# =========================================================
# SOURCE CITY
# =========================================================

tk.Label(
    input_frame,
    text="Source City",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 9, "bold")
).grid(
    row=2,
    column=0,
    columnspan=2,
    sticky="w",
    pady=(10, 5)
)

source_var = tk.StringVar(value="Abbottabad")

source_menu = ttk.Combobox(
    input_frame,
    textvariable=source_var,
    values=["Abbottabad", "Haripur", "Islamabad", "Mansehra"],
    state="readonly",
    style="Dark.TCombobox",
    width=35
)

source_menu.grid(
    row=3,
    column=0,
    columnspan=2,
    sticky="ew",
    ipady=5
)


# =========================================================
# DESTINATION CITY
# =========================================================

tk.Label(
    input_frame,
    text="Destination City",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 9, "bold")
).grid(
    row=4,
    column=0,
    columnspan=2,
    sticky="w",
    pady=(15, 5)
)

dest_var = tk.StringVar(value="Mansehra")

destination_menu = ttk.Combobox(
    input_frame,
    textvariable=dest_var,
    values=["Abbottabad", "Haripur", "Islamabad", "Mansehra"],
    state="readonly",
    style="Dark.TCombobox",
    width=35
)

destination_menu.grid(
    row=5,
    column=0,
    columnspan=2,
    sticky="ew",
    ipady=5
)


# =========================================================
# ALGORITHM SELECTION
# =========================================================

tk.Label(
    input_frame,
    text="Search Algorithm",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 9, "bold")
).grid(
    row=6,
    column=0,
    columnspan=2,
    sticky="w",
    pady=(15, 5)
)

algo_var = tk.StringVar(value="Depth-First Search")

algo_menu = ttk.Combobox(
    input_frame,
    textvariable=algo_var,
    values=[
        "Breadth-First Search",
        "Depth-First Search",
        "Iterative Deepening DFS",
        "Uniform Cost Search",
        "A* Search",
        "Hill Climbing",
        "Genetic Algorithm"
    ],
    state="readonly",
    style="Dark.TCombobox",
    width=35
)

algo_menu.grid(
    row=7,
    column=0,
    columnspan=2,
    sticky="ew",
    ipady=5
)


# =========================================================
# MILEAGE AND PETROL PRICE
# =========================================================

tk.Label(
    input_frame,
    text="Mileage",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 9, "bold")
).grid(
    row=8,
    column=0,
    sticky="w",
    pady=(15, 5)
)

tk.Label(
    input_frame,
    text="Petrol Price",
    bg=PANEL_BG,
    fg=FG_COLOR,
    font=("Segoe UI", 9, "bold")
).grid(
    row=8,
    column=1,
    sticky="w",
    padx=(10, 0),
    pady=(15, 5)
)

mileage_entry = tk.Entry(
    input_frame,
    bg=INPUT_BG,
    fg=FG_COLOR,
    insertbackground=FG_COLOR,
    highlightbackground=BORDER_COLOR,
    highlightcolor=CYAN,
    highlightthickness=1,
    relief="flat",
    font=("Segoe UI", 11)
)

mileage_entry.insert(0, "15")

mileage_entry.grid(
    row=9,
    column=0,
    sticky="ew",
    ipady=10,
    padx=(0, 5)
)

price_entry = tk.Entry(
    input_frame,
    bg=INPUT_BG,
    fg=FG_COLOR,
    insertbackground=FG_COLOR,
    highlightbackground=BORDER_COLOR,
    highlightcolor=CYAN,
    highlightthickness=1,
    relief="flat",
    font=("Segoe UI", 11)
)

price_entry.insert(0, "360")

price_entry.grid(
    row=9,
    column=1,
    sticky="ew",
    ipady=10,
    padx=(5, 0)
)


# =========================================================
# BUTTONS
# Replace command functions with your own functions
# =========================================================

find_button = tk.Button(
    input_frame,
    text="FIND BEST ROUTE   ➜",
    bg=CYAN,
    fg=BG_COLOR,
    activebackground=CYAN_HOVER,
    activeforeground="white",
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    cursor="hand2",
    padx=20,
    pady=12
)

find_button.grid(
    row=10,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(22, 8)
)

compare_button = tk.Button(
    input_frame,
    text="COMPARE ALL ALGORITHMS",
    bg=ORANGE,
    fg="white",
    activebackground=ORANGE_HOVER,
    activeforeground="white",
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    cursor="hand2",
    padx=20,
    pady=12
)

compare_button.grid(
    row=11,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=5
)

reset_button = tk.Button(
    input_frame,
    text="RESET DASHBOARD",
    bg=PANEL_BG,
    fg=MUTED_COLOR,
    activebackground=INPUT_BG,
    activeforeground=FG_COLOR,
    highlightbackground=BORDER_COLOR,
    highlightthickness=1,
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    cursor="hand2",
    padx=20,
    pady=11
)

reset_button.grid(
    row=12,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(5, 0)
)


# =========================================================
# RESULTS PANEL
# =========================================================

result_frame = tk.Frame(
    window,
    bg=PANEL_BG,
    padx=25,
    pady=25,
    highlightbackground=BORDER_COLOR,
    highlightthickness=1
)

result_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(10, 25),
    pady=25
)


# =========================================================
# RESULT CARD FUNCTION
# =========================================================

def create_result_card(parent, title, value, value_color, row, column):
    card = tk.Frame(
        parent,
        bg=CARD_BG,
        padx=18,
        pady=16,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1
    )

    card.grid(
        row=row,
        column=column,
        sticky="nsew",
        padx=6,
        pady=6
    )

    tk.Label(
        card,
        text=title,
        bg=CARD_BG,
        fg=MUTED_COLOR,
        font=("Segoe UI", 8, "bold")
    ).pack(anchor="w")

    value_label = tk.Label(
        card,
        text=value,
        bg=CARD_BG,
        fg=value_color,
        font=("Segoe UI", 15, "bold"),
        wraplength=180,
        justify="left"
    )

    value_label.pack(
        anchor="w",
        pady=(12, 0)
    )

    return value_label


result_frame.grid_columnconfigure(0, weight=1)
result_frame.grid_columnconfigure(1, weight=1)
result_frame.grid_columnconfigure(2, weight=1)


res_algo_label = create_result_card(
    result_frame,
    "ALGORITHM",
    "Depth-First Search",
    CYAN,
    0,
    0
)

res_dist_label = create_result_card(
    result_frame,
    "TOTAL DISTANCE",
    "315 km",
    ORANGE,
    0,
    1
)

res_explored_label = create_result_card(
    result_frame,
    "EXPLORED NODES",
    "8",
    PURPLE,
    0,
    2
)

res_time_label = create_result_card(
    result_frame,
    "EXECUTION TIME",
    "0.1569 ms",
    GREEN,
    1,
    0
)

res_fuel_label = create_result_card(
    result_frame,
    "FUEL REQUIRED",
    "21 L",
    BLUE,
    1,
    1
)

res_cost_label = create_result_card(
    result_frame,
    "ESTIMATED COST",
    "7,560 PKR",
    PINK,
    1,
    2
)


# =========================================================
# DISCOVERED ROUTE BOX
# =========================================================

route_frame = tk.Frame(
    result_frame,
    bg="#09263A",
    padx=18,
    pady=16,
    highlightbackground="#0E526A",
    highlightthickness=1
)

route_frame.grid(
    row=2,
    column=0,
    columnspan=3,
    sticky="ew",
    padx=6,
    pady=(15, 8)
)

tk.Label(
    route_frame,
    text="DISCOVERED ROUTE",
    bg="#09263A",
    fg=CYAN,
    font=("Segoe UI", 9, "bold")
).pack(anchor="w")

res_path_label = tk.Label(
    route_frame,
    text=(
        "Abbottabad ➜ Haripur ➜ Islamabad ➜ "
        "Rawalpindi ➜ Murree ➜ Mansehra"
    ),
    bg="#09263A",
    fg=FG_COLOR,
    font=("Segoe UI", 10, "bold"),
    wraplength=700,
    justify="left"
)

res_path_label.pack(
    anchor="w",
    pady=(8, 0)
)


window.mainloop()