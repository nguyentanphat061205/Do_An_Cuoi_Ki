import inspect
from game_engine.map_state import GameState
from ui.game_window import GameUI
from algorithms.phat_algo import BFS_Level1, GreedyBFS_Level2, HillClimbing_Level3, LRTAStar_Level4, Minimax_Level5, Backtracking_Level6
from algorithms.vu_algo import DFS_Level1, AStar_Level2, SimulatedAnnealing_Level3, MDPValueIteration_Level4, AlphaBeta_Level5, ForwardChecking_Level6
from algorithms.huy_algo import UCS_Level1, IDAStar_Level2, BeamSearch_Level3, Contingency_Level4, Expectimax_Level5, MinConflicts_Level6

def get_level_data(level_idx, algo_choices=None):
    print(f"\n Đang nạp dữ liệu cấu hình và tính toán cho LEVEL {level_idx}...")
    
    paths = {"Phat": [], "Vu": [], "Huy": []}
    names = {"Phat": "", "Vu": "", "Huy": ""}
    game_state = None

    #Level 1: BFS, DFS, UCS
    if level_idx == 1:
        obstacles = [
            (2,1), (2,2), (2,3), (2,4), (2,5), (2,6), (2,7), (2,8),
            (3,1), (4,1), (5,1), (6,1), (7,1),
            (3,5), (4,5), (5,5), (6,5),
            (5,6), (5,7), (5,8)
        ]
        game_state = GameState(12, 10, (0, 0), (11, 9), obstacles)
        game_state.terrain_costs = {(0,1): 5, (0,2): 5, (1,3): 5, (3,8): 5, (4,8): 5}
        
        paths["Phat"] = BFS_Level1().solve(game_state)
        paths["Vu"] = DFS_Level1().solve(game_state)
        paths["Huy"] = UCS_Level1().solve(game_state)
        names = {"Phat": "BFS", "Vu": "DFS", "Huy": "UCS"}

    #Level 2: Greedy BFS, A*, IDA*
    elif level_idx == 2:
        obstacles = []
        for x in range(5, 18): obstacles.append((x, 2))
        for x in range(5, 18): obstacles.append((x, 8))
        for y in range(2, 9): obstacles.append((18, y))
        obstacles.remove((18, 8))
        for y in range(3, 8): obstacles.append((12, y))
        for x in range(2, 11): obstacles.append((x, 5))
        obstacles.remove((6, 5))
        obstacles.remove((12, 7))
        obstacles.remove((18, 5))

        game_state = GameState(20, 11, (0, 4), (19, 4), obstacles)
        game_state.terrain_costs = {(11,4): 5, (10,4): 5, (9,4): 5, (8,4): 5, (7,4): 5, (6,4): 5, (5,4): 5, (4,4): 5, (14,4): 5, (15,4): 5, (16,4): 5,(14,5): 5, (15,5): 5, (16,5): 5, (14,5): 6, (15,5): 6, (16,7): 5, (15,7): 5, (14,7): 5}
        paths["Phat"] = GreedyBFS_Level2().solve(game_state)
        paths["Vu"] = AStar_Level2().solve(game_state)
        paths["Huy"] = IDAStar_Level2().solve(game_state)
        names = {"Phat": "Greedy BFS", "Vu": "A*", "Huy": "IDA*"}

    #Level 3: Hill Climbing, Simulated Annealing, Beam Search
    elif level_idx == 3:
        obstacles = [(6, 3), (6, 4), (6, 5), (6, 6), (7, 6), (8, 6), (8, 5), (8, 4), (8, 3)]
        game_state = GameState(12, 10, (2, 5), (10, 5), obstacles)
        
        paths["Phat"] = HillClimbing_Level3().solve(game_state)
        paths["Vu"] = SimulatedAnnealing_Level3().solve(game_state)
        paths["Huy"] = BeamSearch_Level3().solve(game_state)
        names = {"Phat": "Hill Climbing", "Vu": "Simulated Annealing", "Huy": "Beam Search"}
    
    #Level 4: LRTA*, MDP Value Iteration, Contingency
    elif level_idx == 4:
        obstacles = [(2, 0), (2, 1), (2, 2), (8, 3), (8, 4), (8, 5), (8, 6)]
        game_state = GameState(12, 8, (0, 0), (11, 7), obstacles)
        game_state.slippery_tiles = {
            (4, 2), (4, 3), (4, 4), (4, 5), (4, 6),
            (5, 2), (5, 3), (5, 4), (5, 5), (5, 6),(6,6),(7,6),
            (7,7),(7,5),(7,4),(7,3),(7,2)
        }
        
        paths["Phat"] = LRTAStar_Level4().solve(game_state)
        paths["Vu"] = MDPValueIteration_Level4().solve(game_state)
        paths["Huy"] = Contingency_Level4().solve(game_state)
        names = {"Phat": "LRTA*", "Vu": "MDP Value Iteration", "Huy": "Contingency"}

    #Level 5: Minimax, Alpha-Beta, Expectimax
    elif level_idx == 5:
        monster_pos = (5, 5)
        obstacles = [(1, 1), (1, 2), (5, 0), (5, 1), (7, 4)]
        game_state = GameState(10, 10, (0, 0), (9, 9), obstacles, monster_start=monster_pos)
        
        path_p = Minimax_Level5(depth=3).solve(game_state)
        path_v = AlphaBeta_Level5(depth=5).solve(game_state)
        path_h = Expectimax_Level5(depth=3).solve(game_state)
        
        actual_path_p = path_p["path"] if isinstance(path_p, dict) else path_p
        monster_path = [monster_pos]
        curr_m = monster_pos
        for step in range(len(actual_path_p)):
            curr_player = actual_path_p[step]
            best_dist = float('inf')
            next_m = curr_m
            for n in game_state.get_neighbors(curr_m):
                d = abs(n[0]-curr_player[0]) + abs(n[1]-curr_player[1])
                if d < best_dist:
                    best_dist = d
                    next_m = n
            curr_m = next_m
            monster_path.append(curr_m)
            
        paths = {"Phat": path_p, "Vu": path_v, "Huy": path_h, "Monster": monster_path}
        names = {"Phat": "Minimax", "Vu": "Alpha-Beta", "Huy": "Expectimax"}

    #Level 6: Backtracking, Forward Checking, Min-Conflicts
    elif level_idx == 6:
        game_state = GameState(10, 10, (0, 0), (9, 9), [])
        generated_traps = MinConflicts_Level6(num_traps=15).solve(game_state)
        game_state.obstacles = generated_traps
        game_state.traps_phat = generated_traps[0:5]   
        game_state.traps_vu = generated_traps[5:10]    
        game_state.traps_huy = generated_traps[10:15]  
        
        paths["Phat"] = GreedyBFS_Level2().solve(game_state)
        paths["Vu"] = AStar_Level2().solve(game_state)
        paths["Huy"] = UCS_Level1().solve(game_state)
        
        names = {
            "Phat": "Backtrack + GreedyBFS", 
            "Vu": "F.Check + A*", 
            "Huy": "Min-Conflict + UCS"
        }

    #Tự cấu hình map
    elif level_idx == 99:
        try:
            locals_dict = inspect.currentframe().f_back.f_locals
            ui_instance = locals_dict.get('self')
        finally:
            pass

        game_state = GameState(
            ui_instance.editor_width,
            ui_instance.editor_height,
            ui_instance.editor_start,
            ui_instance.editor_goal,
            ui_instance.editor_obstacles[:]
        )
        game_state.terrain_costs = ui_instance.editor_terrain_costs.copy()
        game_state.slippery_tiles = ui_instance.editor_slippery_tiles.copy()

        if algo_choices is None:
            algo_choices = {"Phat": 0, "Vu": 1, "Huy": 0}

        p_idx = algo_choices["Phat"]
        v_idx = algo_choices["Vu"]
        h_idx = algo_choices["Huy"]

        phat_list = [BFS_Level1, GreedyBFS_Level2, HillClimbing_Level3, LRTAStar_Level4, Minimax_Level5]
        phat_names = ["BFS", "Greedy BFS", "Hill Climbing", "LRTA*", "Minimax"]

        vu_list = [DFS_Level1, AStar_Level2, SimulatedAnnealing_Level3, MDPValueIteration_Level4, AlphaBeta_Level5]
        vu_names = ["DFS", "A*", "Simulated Annealing", "MDP Value Iteration", "Alpha-Beta"]

        huy_list = [UCS_Level1, IDAStar_Level2, BeamSearch_Level3, Contingency_Level4, Expectimax_Level5]
        huy_names = ["UCS", "IDA*", "Beam Search", "Contingency", "Expectimax"]

        if p_idx == 4 or v_idx == 4 or h_idx == 4:
            game_state.monster_start = (game_state.width - 1, game_state.height - 1)

        paths["Phat"] = phat_list[p_idx](depth=3).solve(game_state) if p_idx == 4 else phat_list[p_idx]().solve(game_state)
        paths["Vu"] = vu_list[v_idx](depth=5).solve(game_state) if v_idx == 4 else vu_list[v_idx]().solve(game_state)
        paths["Huy"] = huy_list[h_idx](depth=3).solve(game_state) if h_idx == 4 else huy_list[h_idx]().solve(game_state)

        names = {
            "Phat": phat_names[p_idx],
            "Vu": vu_names[v_idx],
            "Huy": huy_names[h_idx]
        }

       
        if getattr(game_state, 'monster_start', None):
            actual_path_p = paths["Phat"]["path"] if isinstance(paths["Phat"], dict) else paths["Phat"]
            monster_path = [game_state.monster_start]
            curr_m = game_state.monster_start
            for step in range(len(actual_path_p)):
                curr_player = actual_path_p[step]
                best_dist = float('inf')
                next_m = curr_m
                for n in game_state.get_neighbors(curr_m):
                    d = abs(n[0]-curr_player[0]) + abs(n[1]-curr_player[1])
                    if d < best_dist:
                        best_dist = d
                        next_m = n
                curr_m = next_m
                monster_path.append(curr_m)
            paths["Monster"] = monster_path

    return game_state, paths, names

def main():
    ui_system = GameUI(setup_level_callback=get_level_data)
    ui_system.run()

if __name__ == "__main__":
    main()