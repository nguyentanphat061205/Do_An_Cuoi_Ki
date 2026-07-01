import time
import math
import random
import heapq
import itertools
from collections import deque
from .base_ai import BaseSearchAlgorithm

class DFS_Level1(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="DFS - Vũ")

    def solve(self, game_state):
        # ĐỔI SANG PERF_COUNTER
        start_time = time.perf_counter()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        stack = [[start]]
        visited = set()

        while stack:
            path = stack.pop()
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
            
            if current not in visited:
                visited.add(current)
                for neighbor in game_state.get_neighbors(current):
                    if neighbor not in visited:
                        stack.append(path + [neighbor])
                        
        return {"path": [], "visited": list(visited), "cost": 0, "time_ms": (time.perf_counter() - start_time) * 1000}
    
class AStar_Level2(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="A* - Vũ")

    def solve(self, game_state):
        start_time = time.perf_counter()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        def h(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        pq = []
        counter = itertools.count()
        heapq.heappush(pq, (h(start), next(counter), 0, [start]))
        
        g_scores = {start: 0}
        visited = set()

        while pq:
            _, _, current_g, path = heapq.heappop(pq)
            current = path[-1]
            visited.add(current)

            if current == goal:
                return {"path": path, "visited": list(visited), "cost": current_g, "time_ms": (time.perf_counter() - start_time) * 1000}

            for neighbor in game_state.get_neighbors(current):
                # Thêm dòng mới: Lấy cost thực tế từ map
                step_cost = game_state.get_cost(current, neighbor)
                tentative_g = current_g + step_cost
                if neighbor not in g_scores or tentative_g < g_scores[neighbor]:
                    g_scores[neighbor] = tentative_g
                    f_score = tentative_g + h(neighbor)
                    heapq.heappush(pq, (f_score, next(counter), tentative_g, path + [neighbor]))

        return {"path": [], "visited": list(visited), "cost": 0, "time_ms": (time.time() - start_time) * 1000}

class SimulatedAnnealing_Level3(BaseSearchAlgorithm):
    def __init__(self):
        super().__init__(name="Simulated Annealing - Vũ")

    def solve(self, game_state):
        start_time = time.time()
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()

        def h(pos): return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        path = [start]
        current = start
        visited = set([start])
        
        T = 100.0          
        cooling_rate = 0.95 
        min_T = 0.01
        max_iterations = 400 

        for _ in range(max_iterations):
            if current == goal:
                break
            # CƠ CHẾ HỒI NHIỆT: Nếu kẹt quá lâu (ví dụ 50 bước không thay đổi), tăng T lên
            if _ % 50 == 0 and _ > 0: T = 50.0
            if T < min_T:
                break

            neighbors = game_state.get_neighbors(current)
            if not neighbors: break

            next_pos = random.choice(neighbors)
            visited.add(next_pos)
            delta_e = h(current) - h(next_pos)

            if delta_e > 0 or random.random() < math.exp(delta_e / T):
                current = next_pos
                path.append(current)

            T *= cooling_rate

        return {"path": path, "visited": list(visited), "cost": len(path)-1, "time_ms": (time.time() - start_time) * 1000}

class MDPValueIteration_Level4(BaseSearchAlgorithm):
    def __init__(self, depth=5):
        super().__init__(name="MDP Value Iteration - Vũ")

    def solve(self, game_state):
        start_time = time.perf_counter()
        width, height = game_state.width, game_state.height
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        obstacles = game_state.obstacles
        ice_tiles = getattr(game_state, 'slippery_tiles', set())

        # 1. Khởi tạo Bảng Giá trị (Value Table)
        V = { (x,y): 0.0 for x in range(width) for y in range(height) }
        V[goal] = 100.0  # Điểm thưởng cực lớn khi tới đích

        actions = [(0,1), (1,0), (0,-1), (-1,0)]
        gamma = 0.95

        # 2. Chạy Value Iteration (Lặp giá trị) để học bản đồ
        for _ in range(100):
            new_V = V.copy()
            delta = 0
            for x in range(width):
                for y in range(height):
                    if (x,y) == goal or (x,y) in obstacles: continue

                    max_v = -float('inf')
                    for ax, ay in actions:
                        nx, ny = x+ax, y+ay
                        if 0<=nx<width and 0<=ny<height and (nx,ny) not in obstacles:
                            if (x,y) in ice_tiles:
                                # Tính toán kỳ vọng xác suất trên mặt băng
                                valid_neighbors = [(x+bx, y+by) for bx, by in actions if 0<=x+bx<width and 0<=y+by<height and (x+bx,y+by) not in obstacles]
                                expected = 0.7 * V[(nx,ny)] # 70% đi đúng hướng
                                rem_prob = 0.3 / len(valid_neighbors) if valid_neighbors else 0
                                for vn in valid_neighbors: expected += rem_prob * V[vn] # 30% văng ngẫu nhiên
                                val = -2 + gamma * expected # Chi phí bước đi lên băng cao hơn
                            else:
                                val = -1 + gamma * V[(nx,ny)]
                            if val > max_v: max_v = val
                    
                    if max_v != -float('inf'):
                        new_V[(x,y)] = max_v
                        delta = max(delta, abs(new_V[(x,y)] - V[(x,y)]))
            V = new_V
            if delta < 0.01: break

        # 3. Mô phỏng thực tế quá trình Vũ di chuyển theo Policy đã học
        curr = start
        trajectory = [curr]
        events = {}
        step = 0

        while curr != goal and step < 200:
            x, y = curr
            best_action = None
            max_v = -float('inf')
            # Look-ahead 1 bước dựa trên bảng V
            for ax, ay in actions:
                nx, ny = x+ax, y+ay
                if 0<=nx<width and 0<=ny<height and (nx,ny) not in obstacles:
                    if V[(nx,ny)] > max_v:
                        max_v = V[(nx,ny)]
                        best_action = (nx, ny)
            
            intended_next = best_action if best_action else curr
            
            # Thực thi bước đi (có xác suất trượt ném vào events cho UI vẽ)
            if curr in ice_tiles and random.random() < 0.3:
                valid = [(x+ax, y+ay) for ax, ay in actions if 0<=x+ax<width and 0<=y+ay<height and (x+ax,y+ay) not in obstacles]
                if valid: 
                    intended_next = random.choice(valid)
                    events[step] = "TRƯỢT!"

            curr = intended_next
            trajectory.append(curr)
            step += 1

        return {"path": trajectory, "visited": list(set(trajectory)), "cost": len(trajectory)-1, "time_ms": (time.perf_counter() - start_time)*1000, "events": events}
    
class AlphaBeta_Level5(BaseSearchAlgorithm):
    def __init__(self, depth=4):
        super().__init__(name="Alpha-Beta - Vũ")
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
        def alphabeta(p_pos, m_pos, depth, alpha, beta, is_maximizing):
            visited_set.add(p_pos)
            if depth == 0 or p_pos == m_pos or p_pos == game_state.goal:
                return self.evaluation_function(p_pos, m_pos, game_state.goal)

            if is_maximizing:
                max_eval = -float('inf')
                for next_p in game_state.get_neighbors(p_pos):
                    eval_score = alphabeta(next_p, m_pos, depth - 1, alpha, beta, False)
                    max_eval = max(max_eval, eval_score)
                    alpha = max(alpha, eval_score)
                    if beta <= alpha: break 
                return max_eval
            else:
                min_eval = float('inf')
                for next_m in game_state.get_neighbors(m_pos):
                    eval_score = alphabeta(p_pos, next_m, depth - 1, alpha, beta, True)
                    min_eval = min(min_eval, eval_score)
                    beta = min(beta, eval_score)
                    if beta <= alpha: break 
                return min_eval

        best_score = -float('inf')
        best_action = player_pos
        alpha = -float('inf')
        beta = float('inf')

        for next_p in game_state.get_neighbors(player_pos):
            score = alphabeta(next_p, monster_pos, self.depth - 1, alpha, beta, False)
            
            
            if len(path_history) >= 2 and next_p == path_history[-2]:
                score -= 1000
                
            if score > best_score:
                best_score = score
                best_action = next_p
            alpha = max(alpha, score)
            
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
    

class ForwardChecking_Level6(BaseSearchAlgorithm):
    def __init__(self, num_traps=15):
        super().__init__(name="Forward Checking - Vũ")
        self.num_traps = num_traps

    def solve(self, game_state):
        width, height = game_state.width, game_state.height
        start = game_state.get_start_pos()
        goal = game_state.get_goal_pos()
        
        valid_grid = [[True for _ in range(height)] for _ in range(width)]
        valid_grid[start[0]][start[1]] = False
        valid_grid[goal[0]][goal[1]] = False
        self.solution = None

        def has_enough_slots(current_grid, remaining_traps):
            count = sum(1 for r in range(width) for c in range(height) if current_grid[r][c])
            return count >= remaining_traps

        def backtrack(current_traps, start_idx, current_grid):
            if len(current_traps) == self.num_traps:
                self.solution = list(current_traps)
                return True
            
            remaining_to_place = self.num_traps - len(current_traps)
            for idx in range(start_idx, width * height):
                x, y = idx % width, idx // width
                if current_grid[x][y]:
                    next_grid = [row[:] for row in current_grid]
                    next_grid[x][y] = False
                    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < width and 0 <= ny < height:
                            next_grid[nx][ny] = False
                    
                    if has_enough_slots(next_grid, remaining_to_place - 1):
                        current_traps.append((x, y))
                        if backtrack(current_traps, idx + 1, next_grid): return True
                        current_traps.pop() 
            return False

        backtrack([], 0, valid_grid)
        return self.solution if self.solution else []