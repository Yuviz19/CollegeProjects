import heapq
import math
import random
import tkinter as tk
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from tkinter import messagebox, ttk
ROWS = 12
COLS = 16


@dataclass
class ParkingSlot:
    slot_id: str
    row: int
    col: int
    status: str = "free"
    reserved: bool = False
    accessible: bool = False
    vehicle_type: str = "car"
    fee: int = 20

    @property
    def position(self):
        return self.row, self.col


class ParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Intelligent Parking Search Agent")
        self.root.geometry("1280x760")
        self.root.minsize(1100, 680)

        self.start = (0, 0)
        self.route = []
        self.selected_slot = None
        self.last_open = []
        self.last_closed = []
        self.live_running = False
        self.live_job = None
        self.last_update = "Not started"

        self.blocked_cells = {
            (2, 7), (3, 7), (4, 7),
            (7, 7), (8, 7), (9, 7),
        }

        # These lane edges can be blocked/unblocked while the program runs.
        self.blocked_lane_edges = {
            self.edge_key((5, 7), (5, 8)),
        }
        self.lane_edges = [
            self.edge_key((5, 7), (5, 8)),
            self.edge_key((8, 7), (8, 8)),
            self.edge_key((3, 10), (4, 10)),
        ]

        # One-way rows: row 5 moves left-to-right and row 8 right-to-left.
        self.one_way_rules = {}
        for c in range(COLS):
            if c < COLS - 1:
                self.one_way_rules[(5, c)] = {(5, c + 1)}
            if c > 0:
                self.one_way_rules[(8, c)] = {(8, c - 1)}

        self.slots = self.make_slots()
        self.slot_by_position = {slot.position: slot for slot in self.slots.values()}

        self.algorithm_var = tk.StringVar(value="A*")
        self.vehicle_var = tk.StringVar(value="car")
        self.accessible_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Choose an algorithm and press Find Parking.")
        self.selected_var = tk.StringVar(value="Selected space: -")
        self.cost_var = tk.StringVar(value="Path cost: -")
        self.update_var = tk.StringVar(value="Live data: stopped")
        self.start_var = tk.StringVar(value="Start: (0, 0)")

        self.build_ui()
        self.refresh_grid()

    @staticmethod
    def edge_key(a, b):
        return tuple(sorted((a, b)))

    def make_slots(self):
        positions = [
            (1, 2), (1, 5), (1, 9), (1, 13),
            (4, 2), (4, 5), (4, 9), (4, 13),
            (7, 2), (7, 5), (7, 9), (7, 13),
            (10, 2), (10, 5), (10, 9), (10, 13),
        ]
        slots = {}
        for index, (row, col) in enumerate(positions, start=1):
            slots[f"P{index}"] = ParkingSlot(
                slot_id=f"P{index}",
                row=row,
                col=col,
                status="occupied" if index in {3, 8, 11} else "free",
                reserved=index in {6, 14},
                accessible=index in {4, 10, 16},
                vehicle_type="bike" if index in {2, 9} else "car",
                fee=10 + (index % 4) * 10,
            )
        return slots

    def build_ui(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="Algorithm:").grid(row=0, column=0, padx=4)
        ttk.Combobox(
            top, textvariable=self.algorithm_var,
            values=["A*", "BFS", "DFS"], width=7, state="readonly"
        ).grid(row=0, column=1, padx=4)

        ttk.Label(top, text="Vehicle:").grid(row=0, column=2, padx=4)
        ttk.Combobox(
            top, textvariable=self.vehicle_var,
            values=["car", "bike", "van"], width=7, state="readonly"
        ).grid(row=0, column=3, padx=4)

        ttk.Checkbutton(
            top, text="Accessible space required", variable=self.accessible_var
        ).grid(row=0, column=4, padx=8)

        ttk.Button(top, text="Find Parking", command=self.run_search).grid(
            row=0, column=5, padx=4
        )
        self.live_button = ttk.Button(
            top, text="Start Live Data", command=self.toggle_live_data
        )
        self.live_button.grid(row=0, column=6, padx=4)
        ttk.Button(top, text="Block/Unblock Lane", command=self.toggle_lane).grid(
            row=0, column=7, padx=4
        )
        ttk.Button(top, text="Reset", command=self.reset).grid(
            row=0, column=8, padx=4
        )

        ttk.Label(top, textvariable=self.start_var).grid(row=1, column=0, columnspan=2,
                                                         sticky="w", padx=4, pady=5)
        ttk.Label(top, textvariable=self.update_var).grid(row=1, column=2, columnspan=4,
                                                          sticky="w", padx=4, pady=5)
        ttk.Label(top, text="Left-click a cell to set vehicle start; right-click a slot to toggle it.",
                  foreground="#555555").grid(row=1, column=6, columnspan=3,
                                              sticky="e", padx=4, pady=5)

        body = ttk.Frame(self.root, padding=(8, 0, 8, 8))
        body.pack(fill="both", expand=True)

        map_frame = ttk.LabelFrame(body, text="Parking Map", padding=6)
        map_frame.pack(side="left", fill="both", expand=True)
        self.grid_frame = ttk.Frame(map_frame)
        self.grid_frame.pack(expand=True)
        self.cell_buttons = {}

        for row in range(ROWS):
            for col in range(COLS):
                button = tk.Button(
                    self.grid_frame,
                    text="",
                    width=4,
                    height=2,
                    font=("Arial", 8, "bold"),
                    relief="raised",
                    command=lambda r=row, c=col: self.set_start(r, c),
                )
                button.grid(row=row, column=col, padx=1, pady=1)
                button.bind("<Button-3>", lambda event, r=row, c=col: self.right_click(r, c))
                self.cell_buttons[(row, col)] = button

        side = ttk.Frame(body, width=370)
        side.pack(side="right", fill="y", padx=(8, 0))
        side.pack_propagate(False)

        info = ttk.LabelFrame(side, text="Agent Result", padding=8)
        info.pack(fill="x", pady=(0, 8))
        ttk.Label(info, textvariable=self.selected_var, wraplength=330).pack(anchor="w")
        ttk.Label(info, textvariable=self.cost_var).pack(anchor="w", pady=2)
        ttk.Label(info, textvariable=self.status_var, wraplength=330).pack(anchor="w", pady=2)

        self.open_text = self.make_text_box(side, "Open List")
        self.closed_text = self.make_text_box(side, "Closed List")
        self.route_text = self.make_text_box(side, "Final Route")

        legend = ttk.LabelFrame(side, text="Legend", padding=6)
        legend.pack(fill="x", pady=8)
        ttk.Label(legend, text="Green = free, Red = occupied, Purple = reserved").pack(anchor="w")
        ttk.Label(legend, text="Blue = accessible, Orange = one-way lane").pack(anchor="w")
        ttk.Label(legend, text="Cyan = selected route, Yellow = vehicle").pack(anchor="w")
        ttk.Label(legend, text="Right-click a parking slot to change live status").pack(anchor="w")

    def make_text_box(self, parent, title):
        frame = ttk.LabelFrame(parent, text=title, padding=4)
        frame.pack(fill="both", expand=True, pady=(0, 8))
        text = tk.Text(frame, height=5, width=42, wrap="word", font=("Consolas", 8))
        text.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(frame, command=text.yview)
        scroll.pack(side="right", fill="y")
        text.configure(yscrollcommand=scroll.set, state="disabled")
        return text

    def set_text(self, widget, value):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        widget.configure(state="disabled")

    def set_start(self, row, col):
        if (row, col) in self.blocked_cells:
            self.status_var.set("That cell is a blocked lane. Choose another start cell.")
            return
        self.start = row, col
        self.start_var.set(f"Start: {self.start}")
        self.route = []
        self.selected_slot = None
        self.refresh_grid()

    def right_click(self, row, col):
        slot = self.slot_by_position.get((row, col))
        if slot is None:
            return
        if slot.reserved:
            self.status_var.set(f"{slot.slot_id} is reserved and cannot be changed.")
            return
        slot.status = "occupied" if slot.status == "free" else "free"
        self.last_update = datetime.now().strftime("%H:%M:%S")
        self.update_var.set(f"Live data: updated manually at {self.last_update}")
        self.refresh_grid()
        if self.selected_slot == slot.slot_id or self.last_closed:
            self.run_search(silent=True)

    def neighbors(self, node):
        row, col = node
        candidates = [
            (row - 1, col), (row + 1, col),
            (row, col - 1), (row, col + 1),
        ]
        allowed = self.one_way_rules.get(node)
        result = []
        for nxt in candidates:
            nr, nc = nxt
            if not (0 <= nr < ROWS and 0 <= nc < COLS):
                continue
            if nxt in self.blocked_cells:
                continue
            if allowed is not None and nxt not in allowed:
                continue
            if self.edge_key(node, nxt) in self.blocked_lane_edges:
                continue
            result.append(nxt)
        return result

    @staticmethod
    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def search_path(self, start, goal, algorithm):
        if start in self.blocked_cells or goal in self.blocked_cells:
            return None

        parent = {start: None}
        distance = {start: 0}
        open_trace = [start]
        closed_trace = []

        if algorithm == "BFS":
            frontier = deque([start])
            visited = {start}
            while frontier:
                current = frontier.popleft()
                closed_trace.append(current)
                if current == goal:
                    break
                for nxt in self.neighbors(current):
                    if nxt not in visited:
                        visited.add(nxt)
                        parent[nxt] = current
                        distance[nxt] = distance[current] + 1
                        frontier.append(nxt)
                        open_trace.append(nxt)

        elif algorithm == "DFS":
            frontier = [start]
            visited = {start}
            while frontier:
                current = frontier.pop()
                closed_trace.append(current)
                if current == goal:
                    break
                for nxt in reversed(self.neighbors(current)):
                    if nxt not in visited:
                        visited.add(nxt)
                        parent[nxt] = current
                        distance[nxt] = distance[current] + 1
                        frontier.append(nxt)
                        open_trace.append(nxt)

        else:  # A*
            counter = 0
            frontier = [(self.heuristic(start, goal), 0, counter, start)]
            visited_closed = set()
            while frontier:
                _, current_distance, _, current = heapq.heappop(frontier)
                if current in visited_closed:
                    continue
                visited_closed.add(current)
                closed_trace.append(current)
                if current == goal:
                    break
                for nxt in self.neighbors(current):
                    new_distance = current_distance + 1
                    if new_distance < distance.get(nxt, math.inf):
                        distance[nxt] = new_distance
                        parent[nxt] = current
                        counter += 1
                        f_score = new_distance + self.heuristic(nxt, goal)
                        heapq.heappush(frontier, (f_score, new_distance, counter, nxt))
                        open_trace.append(nxt)

        if goal not in parent:
            return None

        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()
        return {
            "path": path,
            "cost": len(path) - 1,
            "open": open_trace,
            "closed": closed_trace,
        }

    def suitable_slots(self):
        vehicle = self.vehicle_var.get()
        accessible_required = self.accessible_var.get()
        candidates = []
        for slot in self.slots.values():
            if slot.status != "free" or slot.reserved:
                continue
            if accessible_required and not slot.accessible:
                continue
            if vehicle == "bike" and slot.vehicle_type not in {"bike", "car"}:
                continue
            if vehicle == "van" and slot.vehicle_type == "bike":
                continue
            candidates.append(slot)
        return candidates

    def run_search(self, silent=False):
        algorithm = self.algorithm_var.get()
        candidates = self.suitable_slots()
        if not candidates:
            self.selected_slot = None
            self.route = []
            self.selected_var.set("Selected space: none")
            self.cost_var.set("Path cost: -")
            self.status_var.set("No suitable free parking space is available right now.")
            self.refresh_grid()
            return

        best = None
        for slot in candidates:
            result = self.search_path(self.start, slot.position, algorithm)
            if result is None:
                continue
            # Distance is the main objective. Fee and accessibility are tie-breakers.
            score = result["cost"] + (slot.fee * 0.15)
            if self.accessible_var.get() and slot.accessible:
                score -= 3
            if best is None or score < best["score"]:
                best = {"slot": slot, "result": result, "score": score}

        if best is None:
            self.status_var.set("No reachable parking space exists with the current lane blocks.")
            self.route = []
            self.selected_slot = None
            self.refresh_grid()
            return

        slot = best["slot"]
        result = best["result"]
        self.selected_slot = slot.slot_id
        self.route = result["path"]
        self.last_open = result["open"]
        self.last_closed = result["closed"]

        self.selected_var.set(
            f"Selected space: {slot.slot_id} | fee ₹{slot.fee} | {slot.vehicle_type}"
        )
        self.cost_var.set(
            f"Path cost: {result['cost']} steps | score: {best['score']:.2f}"
        )
        self.status_var.set(
            f"{algorithm} selected {slot.slot_id}. Recalculates when live data changes."
        )

        self.set_text(self.open_text, self.format_nodes(self.last_open))
        self.set_text(self.closed_text, self.format_nodes(self.last_closed))
        self.set_text(self.route_text, self.format_route(self.route))
        self.refresh_grid()

        if not silent:
            self.root.bell()

    def format_nodes(self, nodes):
        if not nodes:
            return "(empty)"
        return " -> ".join(self.node_name(node) for node in nodes[-80:])

    def format_route(self, route):
        if not route:
            return "(no route)"
        return " -> ".join(self.node_name(node) for node in route)

    def node_name(self, node):
        slot = self.slot_by_position.get(node)
        return slot.slot_id if slot else f"({node[0]},{node[1]})"

    def refresh_grid(self):
        route_set = set(self.route)
        closed_set = set(self.last_closed)
        for position, button in self.cell_buttons.items():
            row, col = position
            slot = self.slot_by_position.get(position)
            text = slot.slot_id if slot else ""
            bg = "#f2f2f2"
            fg = "#111111"

            if position in self.blocked_cells:
                bg = "#333333"
                fg = "white"
                text = "X"
            elif position in route_set:
                bg = "#22c7d6"
            elif position == self.start:
                bg = "#ffd43b"
                text = "CAR"
            elif slot:
                if slot.reserved:
                    bg = "#9b59b6"
                    fg = "white"
                elif slot.status == "occupied":
                    bg = "#e74c3c"
                    fg = "white"
                elif slot.accessible:
                    bg = "#3498db"
                    fg = "white"
                else:
                    bg = "#45c46b"
            elif position in self.one_way_rules:
                bg = "#f39c12"
            elif position in closed_set and not self.route:
                bg = "#d9e6f2"

            if slot and slot.slot_id == self.selected_slot:
                bg = "#00a884"
                fg = "white"

            button.configure(text=text, bg=bg, fg=fg, activebackground=bg)

    def toggle_live_data(self):
        self.live_running = not self.live_running
        if self.live_running:
            self.live_button.configure(text="Stop Live Data")
            self.update_var.set("Live data: running (updates every 4 seconds)")
            self.update_live_data()
        else:
            self.live_button.configure(text="Start Live Data")
            if self.live_job is not None:
                self.root.after_cancel(self.live_job)
                self.live_job = None
            self.update_var.set("Live data: stopped")

    def update_live_data(self):
        if not self.live_running:
            return

        change_count = random.choice([1, 1, 2])
        changeable = [slot for slot in self.slots.values() if not slot.reserved]
        for slot in random.sample(changeable, min(change_count, len(changeable))):
            slot.status = "occupied" if slot.status == "free" else "free"

        self.last_update = datetime.now().strftime("%H:%M:%S")
        self.update_var.set(f"Live data: last update {self.last_update}")
        self.refresh_grid()
        self.run_search(silent=True)
        self.live_job = self.root.after(4000, self.update_live_data)

    def toggle_lane(self):
        edge = random.choice(self.lane_edges)
        if edge in self.blocked_lane_edges:
            self.blocked_lane_edges.remove(edge)
            action = "unblocked"
        else:
            self.blocked_lane_edges.add(edge)
            action = "blocked"
        self.status_var.set(f"Lane {edge} {action}. Route will be recalculated.")
        self.run_search(silent=True)

    def reset(self):
        if self.live_running:
            self.toggle_live_data()
        self.start = (0, 0)
        self.start_var.set("Start: (0, 0)")
        self.blocked_lane_edges = {self.edge_key((5, 7), (5, 8))}
        for slot in self.slots.values():
            slot.status = "occupied" if slot.slot_id in {"P3", "P8", "P11"} else "free"
        self.route = []
        self.selected_slot = None
        self.last_open = []
        self.last_closed = []
        self.selected_var.set("Selected space: -")
        self.cost_var.set("Path cost: -")
        self.status_var.set("Reset complete. Choose an algorithm and press Find Parking.")
        self.update_var.set("Live data: stopped")
        self.set_text(self.open_text, "(empty)")
        self.set_text(self.closed_text, "(empty)")
        self.set_text(self.route_text, "(no route)")
        self.refresh_grid()


def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    ParkingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
