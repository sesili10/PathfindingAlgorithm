import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import math
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx


class PathfindingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Georgia Pathfinder - Algorithm Visualizer")
        self.root.geometry("1200x800")

        # Set dark theme colors
        self.bg_color = '#2d2d2d'
        self.text_color = '#e0e0e0'
        self.node_color = '#3a3a3a'
        self.edge_color = '#555555'
        self.a_star_color = '#00ff88'
        self.iddfs_color = '#00b4ff'

        # Enhanced graph with more alternative routes
        self.georgia_map = {
            'Telavi': {'Tianeti': 65, 'Akhaltsikhe': 200, 'Gurjaani': 30},
            'Tianeti': {'Telavi': 65, 'Mtskheta': 45, 'Signagi': 90},
            'Mtskheta': {'Tianeti': 45, 'Tbilisi': 25},
            'Tbilisi': {'Mtskheta': 25, 'Gori': 80, 'Rustavi': 25, 'Sagarejo': 60},
            'Gori': {'Tbilisi': 80, 'Kutaisi': 120, 'Khashuri': 40},
            'Kutaisi': {'Gori': 120, 'Zugdidi': 100, 'Samtredia': 30, 'Ozurgeti': 80},
            'Zugdidi': {'Kutaisi': 100, 'Sokhumi': 120},
            'Samtredia': {'Kutaisi': 30, 'Batumi': 90},
            'Batumi': {'Samtredia': 90, 'Ozurgeti': 60},
            'Ozurgeti': {'Batumi': 60, 'Kutaisi': 80},
            'Rustavi': {'Tbilisi': 25, 'Marneuli': 35},
            'Marneuli': {'Rustavi': 35, 'Bolnisi': 25},
            'Bolnisi': {'Marneuli': 25, 'Dmanisi': 30},
            'Dmanisi': {'Bolnisi': 30, 'Akhaltsikhe': 70},
            'Akhaltsikhe': {'Dmanisi': 70, 'Telavi': 200, 'Bakuriani': 40},
            'Bakuriani': {'Akhaltsikhe': 40, 'Borjomi': 20},
            'Borjomi': {'Bakuriani': 20, 'Khashuri': 30},
            'Khashuri': {'Borjomi': 30, 'Gori': 40},
            'Gurjaani': {'Telavi': 30, 'Signagi': 25},
            'Signagi': {'Gurjaani': 25, 'Dedoplistskaro': 40},
            'Dedoplistskaro': {'Signagi': 40, 'Sagarejo': 50},
            'Sagarejo': {'Dedoplistskaro': 50, 'Tbilisi': 60},
            'Sokhumi': {'Zugdidi': 120}
        }

        self.city_coordinates = {
            'Telavi': (41.9207, 45.4812),
            'Tianeti': (42.1086, 44.9636),
            'Mtskheta': (41.8451, 44.7188),
            'Tbilisi': (41.7151, 44.8271),
            'Gori': (41.9842, 44.1158),
            'Kutaisi': (42.2483, 42.7097),
            'Zugdidi': (42.5088, 41.8708),
            'Samtredia': (42.1607, 42.3426),
            'Batumi': (41.6458, 41.6417),
            'Ozurgeti': (41.9244, 42.0058),
            'Rustavi': (41.5725, 44.9936),
            'Marneuli': (41.4756, 44.8089),
            'Bolnisi': (41.4479, 44.5381),
            'Dmanisi': (41.3309, 44.2071),
            'Akhaltsikhe': (41.6390, 42.9826),
            'Bakuriani': (41.7497, 43.5325),
            'Borjomi': (41.8397, 43.3942),
            'Khashuri': (41.9941, 43.5999),
            'Gurjaani': (41.7429, 45.8011),
            'Signagi': (41.6189, 45.9217),
            'Dedoplistskaro': (41.4619, 46.1047),
            'Sagarejo': (41.7339, 45.3314),
            'Sokhumi': (43.0015, 41.0234)
        }

        self.setup_ui()
        self.draw_map()

    def setup_ui(self):
        """Create enhanced GUI with improved visuals"""
        main_frame = tk.Frame(self.root, bg=self.bg_color, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        control_frame = tk.LabelFrame(
            main_frame, text=" Controls ",
            font=('Segoe UI', 10, 'bold'),
            padx=10, pady=10,
            bg=self.bg_color, fg=self.text_color
        )
        control_frame.pack(fill=tk.X, pady=(0, 10))

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TCombobox', font=('Segoe UI', 9))

        cities = sorted(self.georgia_map.keys())
        tk.Label(control_frame, text="Start:", font=('Segoe UI', 9),
                 bg=self.bg_color, fg=self.text_color).grid(row=0, column=0, sticky='w', padx=5)
        self.start_var = tk.StringVar(value='Telavi')
        start_menu = ttk.Combobox(control_frame, textvariable=self.start_var,
                                  values=cities, width=15)
        start_menu.grid(row=0, column=1, padx=5)

        tk.Label(control_frame, text="Goal:", font=('Segoe UI', 9),
                 bg=self.bg_color, fg=self.text_color).grid(row=0, column=2, sticky='w', padx=5)
        self.goal_var = tk.StringVar(value='Sokhumi')
        goal_menu = ttk.Combobox(control_frame, textvariable=self.goal_var,
                                 values=cities, width=15)
        goal_menu.grid(row=0, column=3, padx=5)

        tk.Label(control_frame, text="Mode:", font=('Segoe UI', 9),
                 bg=self.bg_color, fg=self.text_color).grid(row=0, column=4, sticky='w', padx=5)
        self.mode_var = tk.StringVar(value='Compare Both')
        mode_menu = ttk.Combobox(control_frame, textvariable=self.mode_var,
                                 values=['A* Only', 'IDDFS Only', 'Compare Both'], width=12)
        mode_menu.grid(row=0, column=5, padx=5)

        style.configure('TButton', font=('Segoe UI', 9))
        self.find_path_btn = ttk.Button(control_frame, text="Find Path",
                                        command=self.execute_selected_algorithm)
        self.find_path_btn.grid(row=0, column=6, padx=10)

        results_frame = tk.Frame(main_frame, bg=self.bg_color)
        results_frame.pack(fill=tk.BOTH, expand=True)

        self.results_text = tk.Text(results_frame, height=12, wrap=tk.WORD,
                                    font=('Consolas', 9), padx=10, pady=10,
                                    bg=self.bg_color, fg=self.text_color,
                                    insertbackground='white')
        self.results_text.pack(fill=tk.BOTH, expand=True)

        plt.style.use('dark_background')
        self.fig, self.ax = plt.subplots(figsize=(12, 8), facecolor=self.bg_color)
        self.canvas = FigureCanvasTkAgg(self.fig, master=main_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # ==== Algorithm Execution ====

    def execute_selected_algorithm(self):
        start = self.start_var.get()
        goal = self.goal_var.get()

        if start == goal:
            messagebox.showerror("Error", "Start and goal must be different!")
            return

        self.results_text.delete(1.0, tk.END)
        self.draw_map()

        mode = self.mode_var.get()

        if mode == 'A* Only':
            time_taken, path = self.run_algorithm('A* Search', start, goal)
            self.show_single_result('A* Search', time_taken, path)
            self.visualize_single_path(path, self.a_star_color)
        elif mode == 'IDDFS Only':
            time_taken, path = self.run_algorithm('IDDFS', start, goal)
            self.show_single_result('IDDFS', time_taken, path)
            self.visualize_single_path(path, self.iddfs_color)
        else:  # Compare Both
            a_star_time, a_star_path = self.run_algorithm('A* Search', start, goal)
            iddfs_time, iddfs_path = self.run_algorithm('IDDFS', start, goal)
            self.show_comparison(a_star_time, a_star_path, iddfs_time, iddfs_path)
            self.visualize_comparison(a_star_path, iddfs_path)

    def run_algorithm(self, algorithm, start, goal):
        start_time = time.time()
        if algorithm == "A* Search":
            path = self.a_star_search(start, goal)
        else:
            path = self.iddfs(start, goal)
        exec_time = time.time() - start_time
        if path:
            return exec_time, path
        return None, None

    # ==== Result Display ====

    def show_single_result(self, algorithm, time_taken, path):
        self.results_text.insert(tk.END, f"=== {algorithm} Results ===\n\n")
        if not path:
            self.results_text.insert(tk.END, "No path found!\n")
            return
        self.results_text.insert(tk.END, f"Path: {' → '.join(path)}\n")
        self.results_text.insert(tk.END, f"Path Cost: {self.calculate_path_cost(path)} km\n")
        self.results_text.insert(tk.END, f"Time: {time_taken:.6f} seconds\n")

    def show_comparison(self, a_star_time, a_star_path, iddfs_time, iddfs_path):
        self.results_text.insert(tk.END, "=== Algorithm Comparison ===\n\n")
        self.results_text.insert(tk.END, "A* Search:\n")
        self.results_text.insert(tk.END, f"Path: {' → '.join(a_star_path)}\n")
        self.results_text.insert(tk.END, f"Path Cost: {self.calculate_path_cost(a_star_path)} km\n")
        self.results_text.insert(tk.END, f"Time: {a_star_time:.6f} seconds\n\n")

        self.results_text.insert(tk.END, "IDDFS:\n")
        self.results_text.insert(tk.END, f"Path: {' → '.join(iddfs_path)}\n")
        self.results_text.insert(tk.END, f"Path Cost: {self.calculate_path_cost(iddfs_path)} km\n")
        self.results_text.insert(tk.END, f"Time: {iddfs_time:.6f} seconds\n\n")

    # ==== Visualization ====

    def visualize_single_path(self, path, color):
        self.ax.clear()
        G = nx.Graph()
        for city, neighbors in self.georgia_map.items():
            for neighbor, dist in neighbors.items():
                G.add_edge(city, neighbor, weight=dist)
        pos = {city: (lon, lat) for city, (lat, lon) in self.city_coordinates.items()}
        nx.draw(G, pos, ax=self.ax, with_labels=True,
                node_size=400, node_color=self.node_color,
                font_size=9, font_weight='bold', font_color='white',
                edge_color=self.edge_color, width=1.5)
        if path:
            path_edges = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=path_edges,
                                   edge_color=color, width=4, alpha=0.9)
            nx.draw_networkx_nodes(G, pos, nodelist=path,
                                   node_color=color, node_size=450)
        self.ax.set_title("Path Visualization", fontsize=12, color='white', pad=20)
        self.ax.set_facecolor(self.bg_color)
        self.fig.set_facecolor(self.bg_color)
        self.canvas.draw()

    def visualize_comparison(self, a_star_path, iddfs_path):
        self.ax.clear()
        G = nx.Graph()
        for city, neighbors in self.georgia_map.items():
            for neighbor, dist in neighbors.items():
                G.add_edge(city, neighbor, weight=dist)
        pos = {city: (lon, lat) for city, (lat, lon) in self.city_coordinates.items()}
        nx.draw(G, pos, ax=self.ax, with_labels=True,
                node_size=400, node_color=self.node_color,
                font_size=9, font_weight='bold', font_color='white',
                edge_color=self.edge_color, width=1.5)
        if a_star_path:
            a_star_edges = [(a_star_path[i], a_star_path[i + 1]) for i in range(len(a_star_path) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=a_star_edges,
                                   edge_color=self.a_star_color, width=4, alpha=0.9, label='A*')
            nx.draw_networkx_nodes(G, pos, nodelist=a_star_path,
                                   node_color=self.a_star_color, node_size=450)
        if iddfs_path:
            iddfs_edges = [(iddfs_path[i], iddfs_path[i + 1]) for i in range(len(iddfs_path) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=iddfs_edges,
                                   edge_color=self.iddfs_color, width=3, alpha=0.8, label='IDDFS', style='dashed')
            nx.draw_networkx_nodes(G, pos, nodelist=iddfs_path,
                                   node_color=self.iddfs_color, node_size=400, alpha=0.8)
        self.ax.set_title("Algorithm Path Comparison", fontsize=12, color='white', pad=20)
        self.ax.legend(fontsize=9, facecolor=self.bg_color, edgecolor='white')
        self.ax.set_facecolor(self.bg_color)
        self.fig.set_facecolor(self.bg_color)
        self.canvas.draw()

    # ==== Algorithms ====

    def calculate_path_cost(self, path):
        return sum(self.georgia_map[path[i]][path[i + 1]] for i in range(len(path) - 1))

    def draw_map(self):
        self.ax.clear()
        G = nx.Graph()
        for city, neighbors in self.georgia_map.items():
            for neighbor, dist in neighbors.items():
                G.add_edge(city, neighbor, weight=dist)
        pos = {city: (lon, lat) for city, (lat, lon) in self.city_coordinates.items()}
        nx.draw(G, pos, ax=self.ax, with_labels=True,
                node_size=400, node_color=self.node_color,
                font_size=9, font_weight='bold', font_color='white',
                edge_color=self.edge_color, width=1.5)
        self.ax.set_title("Georgia City Connections", fontsize=12, color='white', pad=20)
        self.ax.set_facecolor(self.bg_color)
        self.fig.set_facecolor(self.bg_color)
        self.canvas.draw()

    def haversine(self, lat1, lon1, lat2, lon2):
        R = 6371
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def heuristic(self, city1, city2):
        lat1, lon1 = self.city_coordinates[city1]
        lat2, lon2 = self.city_coordinates[city2]
        return self.haversine(lat1, lon1, lat2, lon2)

    def a_star_search(self, start, goal):
        open_set = []
        heapq.heappush(open_set, (0, start))
        came_from = {}
        g_score = {city: float('inf') for city in self.georgia_map}
        g_score[start] = 0
        f_score = {city: float('inf') for city in self.georgia_map}
        f_score[start] = self.heuristic(start, goal)
        open_set_hash = {start}
        while open_set:
            _, current = heapq.heappop(open_set)
            if current == goal:
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                return path[::-1]
            for neighbor, dist in self.georgia_map[current].items():
                tentative_g_score = g_score[current] + dist
                if tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + self.heuristic(neighbor, goal)
                    if neighbor not in open_set_hash:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
                        open_set_hash.add(neighbor)
        return None

    def iddfs(self, start, goal, max_depth=15):
        def dls(node, goal, depth, path, visited):
            if depth == 0 and node == goal:
                return path + [node]
            if depth > 0:
                neighbors = sorted(self.georgia_map[node].items(), key=lambda x: x[1])
                for neighbor, _ in neighbors:
                    if neighbor not in visited:
                        new_path = dls(neighbor, goal, depth - 1, path + [node], visited | {neighbor})
                        if new_path:
                            return new_path
            return None

        for depth in range(max_depth):
            visited = {start}
            path = dls(start, goal, depth, [], visited)
            if path:
                return path
        return None


if __name__ == "__main__":
    root = tk.Tk()
    app = PathfindingApp(root)
    root.mainloop()
