# AI Algorithms & Agent Architecture — Viva & Presentation Guide

## 1. Environment Representation
The arena is modeled as a discrete 2D grid of size $R \times C$ where `0` denotes a walkable floor tile and `1` denotes a containment wall. Both the human player and the AI agent occupy continuous coordinates $(x, y)$ mapped to grid cells $(\lfloor y \rfloor, \lfloor x \rfloor)$ for search and collision checks.

---

## 2. Breadth-First Search (BFS) — Stage 1 (Easy)
- **Category:** Uninformed Search
- **Data Structure:** First-In, First-Out (FIFO) Queue (`collections.deque`) and a `visited` hash set.
- **How It Works:** Starting from the AI's current grid cell, BFS expands all neighbors at distance $d$ before exploring any cell at distance $d+1$.
- **Properties:**
  - **Completeness:** Guaranteed to find a path if one exists.
  - **Optimality:** Guaranteed to find the shortest path in an unweighted grid (uniform step cost $= 1$).
  - **Time & Space Complexity:** $O(V + E)$, where $V = R \cdot C$ cells. Because BFS has no directional heuristic, it expands many cells in dead-end corridors away from the target.

---

## 3. A* (A-Star) Search — Stage 2 (Medium) & Stage 3 (Hard)
- **Category:** Informed Heuristic Search
- **Data Structure:** Binary Min-Heap Priority Queue (`heapq`).
- **Evaluation Function:**
  $$f(n) = g(n) + h(n)$$
  - $g(n)$: Exact accumulated path cost from the start cell to node $n$ (including dynamic plasma hazard penalties in Stage 3).
  - $h(n)$: Manhattan distance heuristic to the target $(r_g, c_g)$:
    $$h(n) = |r_n - r_g| + |c_n - c_g|$$
- **Admissibility:** On a 4-connected grid without diagonal movement, Manhattan distance never overestimates the true remaining distance, guaranteeing optimal paths while expanding significantly fewer nodes than BFS.

---

## 4. Goal-Based Intelligent Agent
Rather than hardcoding a fixed sequence of waypoints, the AI maintains an internal model of the arena state:
1. **Perceive:** Reads its current position, remaining energy cores, exit location, plasma hazard states, and human player coordinates.
2. **Formulate Goal:**
   - If `cores_collected >= cores_required`, the goal switches to the **Exit Portal**.
   - Otherwise, the agent evaluates candidate cores by path length, proximity to the exit (for the final core), and whether the human player is about to claim a contested core.
3. **Plan & Replan:** Invokes BFS or A* to compute a path to the selected goal and replans whenever a core is collected, a hazard activates along the planned route, or the replanning timer elapses.

---

## 5. Simple Reflex-Based Control Layer — Stage 3 (Hard)
In Stage 3, a fast **Condition-Action (If-Then)** reflex controller runs *before* deliberative path planning to handle immediate tactical events:
- **Rule 1 (Hazard Evasion):** *If* the AI is on an active plasma hazard cell, *then* immediately step to a safe adjacent floor tile.
- **Rule 2 (Exit Dash):** *If* the core quota is satisfied and the Exit Portal is adjacent, *then* step onto the exit immediately.
- **Rule 3 (Opportunistic Core Pickup):** *If* an energy core is directly adjacent or within unobstructed line-of-sight ($\le 2$ tiles), *then* divert immediately to collect it.
- **Rule 4 (Stall Recovery):** *If* position remains unchanged across consecutive checks, *then* select an unobstructed neighbor to break local deadlocks.
