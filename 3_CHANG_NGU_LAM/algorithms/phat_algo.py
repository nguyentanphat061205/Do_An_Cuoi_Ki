import time
import heapq
import itertools
from collections import deque 
from .base_ai import BaseSearchAlgorithm 

class BFS_Level1(BaseSearchAlgorithm): 
    def __init__(self): 
        super().__init__(name="BFS - Phát") 

    def solve(self, game_state): 
        start_time = time.perf_counter() 
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        queue = deque([[start]]) 
        visited = set([start]) 

        while queue: 
            path = queue.popleft() 
            current = path[-1] 

            if current == goal: 
                # TÍNH CHI PHÍ THỰC TẾ (Bao gồm hình phạt khi lội bùn)
                real_cost = 0
                for i in range(len(path) - 1):
                    real_cost += game_state.get_cost(path[i], path[i+1])
                    
                return {
                    "path": path, 
                    "visited": list(visited), 
                    "cost": real_cost, 
                    "time_ms": (time.perf_counter() - start_time) * 1000
                }

            for neighbor in game_state.get_neighbors(current):
                if neighbor not in visited: 
                    visited.add(neighbor) 
                    queue.append(path + [neighbor]) 

        return {"path": [], "visited": list(visited), "cost": 0, "time_ms": (time.perf_counter() - start_time) * 1000}

class GreedyBFS_Level2(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="Greedy BFS - Phát")

    def solve(self, game_state):
        start_time = time.perf_counter()

        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()

        # Manhattan heuristic
        def h(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        frontier = []
        counter = itertools.count()

        # (heuristic, counter, path)
        heapq.heappush(frontier, (h(start), next(counter), [start]))

        visited = set()

        while frontier:

            _, _, path = heapq.heappop(frontier)

            current = path[-1]

            if current in visited:
                continue

            visited.add(current)

            if current == goal:
                # Thêm đoạn tính chi phí thực tế
                real_cost = 0
                for i in range(len(path) - 1):
                    real_cost += game_state.get_cost(path[i], path[i+1])
                return {
                    "path": path,
                    "visited": list(visited),
                    "cost": real_cost,
                    "time_ms": (time.perf_counter() - start_time) * 1000
                }

            for neighbor in game_state.get_neighbors(current):

                if neighbor not in visited:

                    new_path = path + [neighbor]

                    heapq.heappush(
                        frontier,
                        (
                            h(neighbor),
                            next(counter),
                            new_path
                        )
                    )

        return {
            "path": [],
            "visited": list(visited),
            "cost": 0,
            "time_ms": (time.perf_counter() - start_time) * 1000
        }

class HillClimbing_Level3(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="Hill Climbing - Phát")

    def solve(self, game_state):
        start_time = time.time()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        def h(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        path = [start]
        visited = set([start])
        max_steps = 100 
        
        for _ in range(max_steps):
            current = path[-1]
            if current == goal:
                break

            neighbors = game_state.get_neighbors(current)
            best_neighbor = None
            best_h = h(current)

            for neighbor in neighbors:
                if neighbor not in visited:
                    neighbor_h = h(neighbor)
                    if neighbor_h < best_h:
                        best_h = neighbor_h
                        best_neighbor = neighbor

            if best_neighbor is None:
                print(" Hill Climbing Đã bị kẹt tại tối ưu cục bộ!")
                break
                
            visited.add(best_neighbor)
            path.append(best_neighbor)

        return {"path": path, "visited": list(visited), "cost": len(path)-1, "time_ms": (time.time() - start_time) * 1000}

class LRTAStar_Level4(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="LRTA* Dynamic - Phát")

    def solve(self, game_state):
        start_time = time.perf_counter()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        ice_tiles = getattr(game_state, 'slippery_tiles', set())

        H = {} # Trí nhớ lưu trữ Heuristic thực tế
        def get_h(pos):
            if pos not in H: H[pos] = abs(pos[0]-goal[0]) + abs(pos[1]-goal[1])
            return H[pos]

        curr = start
        trajectory = [curr]
        events = {}
        step = 0

        while curr != goal and step < 200:
            neighbors = game_state.get_neighbors(curr)
            best_n = None
            min_f = float('inf')
            second_min_f = float('inf')

            for n in neighbors:
                c = 8 if n in ice_tiles else 1  
                f = c + get_h(n)
                if f < min_f:
                    second_min_f = min_f
                    min_f = f
                    best_n = n
                elif f < second_min_f:
                    second_min_f = f

            if best_n is None: break
            
            if second_min_f == float('inf'): second_min_f = min_f
            if min_f > get_h(curr):
                H[curr] = min_f
                events[step] = "HỌC LẠI!" # Báo cho UI hiện text

            curr = best_n
            trajectory.append(curr)
            step += 1

        return {"path": trajectory, "visited": list(set(trajectory)), "cost": len(trajectory)-1, "time_ms": (time.perf_counter() - start_time)*1000, "events": events}
    
class Minimax_Level5(BaseSearchAlgorithm):
    def __init__(self, depth=2):
        super().__init__(name="Minimax - Phát")
        self.depth = depth

    def evaluation_function(self, player_pos, monster_pos, goal_pos):
        if player_pos == monster_pos: return -9999
        if player_pos == goal_pos: return 9999
        
        dist_to_goal = abs(player_pos[0] - goal_pos[0]) + abs(player_pos[1] - goal_pos[1])
        dist_to_monster = abs(player_pos[0] - monster_pos[0]) + abs(player_pos[1] - monster_pos[1])
        
        if dist_to_monster <= 2:
            return -dist_to_goal * 2 - 100 + (dist_to_monster * 20)
            
        return -dist_to_goal + dist_to_monster

    def get_action(self, game_state, player_pos, monster_pos, visited_set, path_history):
        def minimax(p_pos, m_pos, depth, is_maximizing):
            visited_set.add(p_pos)
            if depth == 0 or p_pos == m_pos or p_pos == game_state.goal:
                return self.evaluation_function(p_pos, m_pos, game_state.goal)

            if is_maximizing:
                max_eval = -float('inf')
                for next_p in game_state.get_neighbors(p_pos):
                    max_eval = max(max_eval, minimax(next_p, m_pos, depth - 1, False))
                return max_eval
            else:
                min_eval = float('inf')
                for next_m in game_state.get_neighbors(m_pos):
                    min_eval = min(min_eval, minimax(p_pos, next_m, depth - 1, True))
                return min_eval

        best_score = -float('inf')
        best_action = player_pos
        for next_p in game_state.get_neighbors(player_pos):
            score = minimax(next_p, monster_pos, self.depth - 1, False)
            if len(path_history) >= 2 and next_p == path_history[-2]:
                score -= 1000
                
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
            
            player_pos = self.get_action(game_state, player_pos, monster_pos, visited_set, trajectory)
            trajectory.append(player_pos)

            if player_pos == goal_pos or player_pos == monster_pos: break

            best_dist = float('inf')
            next_m = monster_pos
            for m_neighbor in game_state.get_neighbors(monster_pos):
                dist = abs(m_neighbor[0] - player_pos[0]) + abs(m_neighbor[1] - player_pos[1])
                if dist < best_dist:
                    best_dist = dist
                    next_m = m_neighbor
            monster_pos = next_m

        return {"path": trajectory, "visited": list(visited_set), "cost": len(trajectory)-1, "time_ms": (time.time() - start_time) * 1000}
    
class Backtracking_Level6(BaseSearchAlgorithm):
    def __init__(self, num_traps=15):
        super().__init__(name="Backtracking - Phát")
        self.num_traps = num_traps

    def solve(self, game_state):
        width, height = game_state.width, game_state.height
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        self.solution = None
        
        def is_valid(x, y, current_traps):
            if (x, y) == start or (x, y) == goal: return False
            for tx, ty in current_traps:
                if abs(tx - x) + abs(ty - y) == 1: return False
            return True

        def backtrack(current_traps, start_idx):
            if len(current_traps) == self.num_traps:
                self.solution = list(current_traps)
                return True
            for idx in range(start_idx, width * height):
                x, y = idx % width, idx // width
                if is_valid(x, y, current_traps):
                    current_traps.append((x, y))
                    if backtrack(current_traps, idx + 1): return True
                    current_traps.pop() 
            return False

        backtrack([], 0)
        return self.solution if self.solution else []