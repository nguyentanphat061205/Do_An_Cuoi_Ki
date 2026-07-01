class GameState:
    def __init__(self, grid_width, grid_height, start, goal, obstacles, terrain_costs=None, monster_start=None):
        self.width = grid_width
        self.height = grid_height
        self.start = start
        self.goal = goal
        self.obstacles = obstacles 
        self.terrain_costs = terrain_costs or {} 
        self.monster_start = monster_start  

    def get_start_pos(self): return self.start
    def get_goal_pos(self): return self.goal
    def get_monster_start_pos(self): return self.monster_start

    def get_neighbors(self, pos):
        x, y = pos
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)] # Phải, Dưới, Trái, Trên
        neighbors = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                if (nx, ny) not in self.obstacles:
                    neighbors.append((nx, ny))
        return neighbors

    def get_cost(self, current, neighbor):
        return self.terrain_costs.get(neighbor, 1)