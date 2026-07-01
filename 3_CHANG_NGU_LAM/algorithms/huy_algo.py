import time
import heapq
import random
from collections import deque
from .base_ai import BaseSearchAlgorithm

class UCS_Level1(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="UCS - Huy")

    def solve(self, game_state):
        start_time = time.time()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        pq = [(0, [start])]
        visited = set()

        while pq:
            cost, path = heapq.heappop(pq)
            current = path[-1]

            if current == goal:
                return {"path": path, "visited": list(visited), "cost": cost, "time_ms": (time.time() - start_time) * 1000}

            if current not in visited:
                visited.add(current)
                for neighbor in game_state.get_neighbors(current):
                    if neighbor not in visited:
                        step_cost = game_state.get_cost(current, neighbor)
                        heapq.heappush(pq, (cost + step_cost, path + [neighbor]))
                        
        return {"path": [], "visited": list(visited), "cost": 0, "time_ms": (time.time() - start_time) * 1000}

class IDAStar_Level2(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="IDA* - Huy")

    def solve(self, game_state):
        start_time = time.time()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        visited_set = set()

        def h(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        threshold = h(start)

        def search(path, g, bound):
            current = path[-1]
            visited_set.add(current)
            f = g + h(current)
            
            if f > bound: return None, f
            if current == goal: return path, -1 

            min_out_of_bound = float('inf')
            for neighbor in game_state.get_neighbors(current):
                if neighbor not in path: 
                    # Cộng chi phí thực thay vì g + 1
                    step_cost = game_state.get_cost(current, neighbor)
                    result_path, t = search(path + [neighbor], g + step_cost, bound)
                    if result_path is not None: return result_path, -1
                    if t < min_out_of_bound: min_out_of_bound = t
                        
            return None, min_out_of_bound

        while True:
            path, t = search([start], 0, threshold)
            if path is not None:
                real_cost = sum(game_state.get_cost(path[i], path[i+1]) for i in range(len(path)-1))
                return {"path": path, "visited": list(visited_set), "cost": real_cost, "time_ms": (time.time() - start_time) * 1000}
            if t == float('inf'): 
                return {"path": [], "visited": list(visited_set), "cost": 0, "time_ms": (time.time() - start_time) * 1000}
            threshold = t 

class BeamSearch_Level3(BaseSearchAlgorithm):
    def __init__(self, k=3):
        super().__init__(name=f"Beam Search (k={k}) - Huy")
        self.k = k

    def solve(self, game_state):
        start_time = time.time()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        visited = set([start])

        def h(pos): return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        beam = [[start]]
        max_steps = 150

        for _ in range(max_steps):
            next_beam = []
            for path in beam:
                current = path[-1]
                if current == goal:
                    real_cost = sum(game_state.get_cost(path[i], path[i+1]) for i in range(len(path)-1))
                    return {"path": path, "visited": list(visited), "cost": real_cost, "time_ms": (time.time() - start_time) * 1000}

                for neighbor in game_state.get_neighbors(current):
                    if neighbor not in path: 
                        visited.add(neighbor)
                        next_beam.append(path + [neighbor])

            if not next_beam: break
            next_beam.sort(key=lambda p: h(p[-1]))
            beam = next_beam[:self.k]

        final_path = beam[0] if beam else []
        real_cost = sum(game_state.get_cost(final_path[i], final_path[i+1]) for i in range(len(final_path)-1))
        return {"path": final_path, "visited": list(visited), "cost": real_cost, "time_ms": (time.time() - start_time) * 1000}

    
class Contingency_Level4(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="Contingency - Huy")

    def solve(self, game_state):
        start_time = time.perf_counter()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        ice = getattr(game_state, 'slippery_tiles', set())

        def get_astar_path(curr_pos):
            pq = [(0, curr_pos, [curr_pos])]
            vis = set()
            while pq:
                c, node, p = heapq.heappop(pq)
                if node == goal: return p
                if node not in vis:
                    vis.add(node)
                    for n in game_state.get_neighbors(node):
                        if n not in vis: heapq.heappush(pq, (c+1 + abs(n[0]-goal[0])+abs(n[1]-goal[1]), n, p+[n]))
            return []

        curr = start
        trajectory = [curr]
        events = {}
        step = 0
        ideal_path = get_astar_path(curr)

        while curr != goal and step < 200:
            if len(ideal_path) > 1: intended = ideal_path[1]
            else: break

            actual = intended
            if curr in ice and random.random() < 0.7: # 70% trượt
                valid = game_state.get_neighbors(curr)
                if valid:
                    actual = random.choice(valid)
                    events[step] = "VẤP NGÃ!"
                    ideal_path = get_astar_path(actual)
                    events[step+1] = "TÍNH LẠI KẾ HOẠCH"

            if actual == intended: ideal_path = ideal_path[1:]

            curr = actual
            trajectory.append(curr)
            step += 1

        return {"path": trajectory, "visited": list(set(trajectory)), "cost": len(trajectory)-1, "time_ms": (time.perf_counter() - start_time)*1000, "events": events}

class Expectimax_Level5(BaseSearchAlgorithm):
    def __init__(self, depth=4):
        super().__init__(name="Expectimax - Huy")
        self.depth = depth

    def evaluation_function(self, player_pos, monster_pos, goal_pos):
        if player_pos == monster_pos: return -10000
        if player_pos == goal_pos: return 10000
        
        dist_to_goal = abs(player_pos[0] - goal_pos[0]) + abs(player_pos[1] - goal_pos[1])
        dist_to_monster = abs(player_pos[0] - monster_pos[0]) + abs(player_pos[1] - monster_pos[1])
        
        if dist_to_monster <= 2:
            return -dist_to_goal * 2 - 100 + (dist_to_monster * 20)
            
        return -dist_to_goal + dist_to_monster

    def get_action(self, game_state, player_pos, monster_pos, visited_set):
        def expectimax(p_pos, m_pos, depth, is_maximizing):
            visited_set.add(p_pos)
            if depth == 0 or p_pos == m_pos or p_pos == game_state.goal:
                return self.evaluation_function(p_pos, m_pos, game_state.goal)

            if is_maximizing:
                max_eval = -float('inf')
                for next_p in game_state.get_neighbors(p_pos):
                    max_eval = max(max_eval, expectimax(next_p, m_pos, depth - 1, False))
                return max_eval
            else:
                neighbors = game_state.get_neighbors(m_pos)
                if not neighbors: return self.evaluation_function(p_pos, m_pos, game_state.goal)
                
                expected_eval = 0
                prob = 1.0 / len(neighbors) 
                for next_m in neighbors:
                    expected_eval += expectimax(p_pos, next_m, depth - 1, True) * prob
                return expected_eval

        best_score = -float('inf')
        best_action = player_pos
        for next_p in game_state.get_neighbors(player_pos):
            score = expectimax(next_p, monster_pos, self.depth - 1, False)
            if score > best_score:
                best_score = score
                best_action = next_p
        return best_action

    def solve(self, game_state):
        start_time = time.time()
        player_pos = game_state.get_start_pos()
        monster_pos = game_state.monster_start
        goal_pos = game_state.get_goal_pos()
        trajectory = [player_pos]
        visited_set = set()

        for _ in range(150):
            if player_pos == goal_pos or player_pos == monster_pos: break
            player_pos = self.get_action(game_state, player_pos, monster_pos, visited_set)
            trajectory.append(player_pos)
            if player_pos == goal_pos or player_pos == monster_pos: break

            neighbors = game_state.get_neighbors(monster_pos)
            if random.random() < 0.7:
                best_dist = float('inf')
                next_m = monster_pos
                for m_neighbor in neighbors:
                    dist = abs(m_neighbor[0] - player_pos[0]) + abs(m_neighbor[1] - player_pos[1])
                    if dist < best_dist:
                        best_dist = dist
                        next_m = m_neighbor
                monster_pos = next_m
            else:
                monster_pos = random.choice(neighbors)

        return {"path": trajectory, "visited": list(visited_set), "cost": len(trajectory)-1, "time_ms": (time.time() - start_time) * 1000}

class MinConflicts_Level6(BaseSearchAlgorithm):
    def __init__(self, num_traps=15, max_steps=1000):
        super().__init__(name="Min-conflicts - Huy")
        self.num_traps = num_traps
        self.max_steps = max_steps

    def solve(self, game_state):
        width, height = game_state.width, game_state.height
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        all_slots = [(x, y) for x in range(width) for y in range(height) if (x, y) != start and (x, y) != goal]
        current_traps = random.sample(all_slots, self.num_traps)
        
        def get_cell_conflicts(x, y, trap_set):
            count = 0
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                if (x + dx, y + dy) in trap_set: count += 1
            return count

        for step in range(self.max_steps):
            trap_set = set(current_traps)
            conflicted_traps = [pos for pos in current_traps if get_cell_conflicts(pos[0], pos[1], trap_set) > 0]
            
            if not conflicted_traps: return current_traps
            
            var_trap = random.choice(conflicted_traps)
            empty_slots = [slot for slot in all_slots if slot not in trap_set]
            temp_trap_set = trap_set - {var_trap}
            
            best_slots = []
            min_c = float('inf')
            
            for sx, sy in empty_slots:
                c_conflicts = get_cell_conflicts(sx, sy, temp_trap_set)
                if c_conflicts < min_c:
                    min_c = c_conflicts
                    best_slots = [(sx, sy)]
                elif c_conflicts == min_c:
                    best_slots.append((sx, sy))
            
            new_slot = random.choice(best_slots)
            current_traps.remove(var_trap)
            current_traps.append(new_slot)

        return current_traps