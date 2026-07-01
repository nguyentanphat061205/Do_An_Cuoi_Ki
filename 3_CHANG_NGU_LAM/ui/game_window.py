import math

import pygame
import sys
import os

STATE_HOME = "HOME"
STATE_LEVEL_PLAY = "LEVEL_PLAY"
STATE_VICTORY = "VICTORY"
STATE_EDITOR = "EDITOR" 

COLOR_BG = (245, 246, 250)       
COLOR_PANEL = (220, 221, 230)    
COLOR_CARD = (255, 255, 255)     
COLOR_TEXT = (47, 53, 66)        
COLOR_WALL = (45, 52, 54)        

COLOR_PHAT = (52, 152, 219)      
COLOR_VU = (155, 89, 182)        
COLOR_HUY = (230, 126, 34)       

class GameUI:
    def __init__(self, setup_level_callback):
        pygame.init()
        self.setup_level_callback = setup_level_callback
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.screen_width = 1050
        self.screen_height = 700
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("3 Chàng Ngự Lâm Quân")
        
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.SysFont("segoeui", 32, bold=True)
        self.font_main = pygame.font.SysFont("segoeui", 18, bold=True)
        self.font_btn = pygame.font.SysFont("segoeui", 16, bold=True)

        self.current_state = STATE_HOME
        self.current_level = 1
        
        self.game_state = None
        self.paths = {"Phat": [], "Vu": [], "Huy": []}
        self.names = {"Phat": "", "Vu": "", "Huy": ""}
        self.max_steps = 0
        self.current_step_idx = 0
        
        self.tile_size = 45 
        self.assets = self.self_load_assets()

        self.move_progress = 0.0 
        self.move_speed = 0.15   
        self.is_paused = False
        
        # --- CẤU HÌNH TRÌNH KIẾN TẠO MAP ---
        self.editor_width = 14
        self.editor_height = 12
        self.editor_start = (0, 0)
        self.editor_goal = (13, 11)
        self.editor_obstacles = []
        self.editor_terrain_costs = {}
        self.editor_slippery_tiles = set()
        self.current_brush = "WALL"
        
        self.editor_algo_phat = 0  
        self.editor_algo_vu = 1    
        self.editor_algo_huy = 0   

    def self_load_assets(self):
        assets = {}
        size = (self.tile_size, self.tile_size)
        
        def load_img(path, fallback_color, is_circle=False):
            absolute_path = os.path.join(self.base_dir, path)
            try:
                if os.path.exists(absolute_path):
                    img = pygame.image.load(absolute_path).convert_alpha()
                    return pygame.transform.scale(img, size)
            except Exception as e:
                pass
                
            surf = pygame.Surface(size, pygame.SRCALPHA)
            if is_circle:
                pygame.draw.circle(surf, fallback_color, (self.tile_size//2, self.tile_size//2), self.tile_size//2 - 4)
            else:
                pygame.draw.rect(surf, fallback_color, (0, 0, self.tile_size, self.tile_size), border_radius=4)
            return surf

        assets["ground"] = load_img("assets/ground.png", (255, 255, 255))
        assets["wall"] = load_img("assets/wall.png", COLOR_WALL)
        assets["mud"] = load_img("assets/mud.png", (210, 180, 140))
        assets["ice"] = load_img("assets/ice.png", (173, 216, 230))
        assets["phat"] = load_img("assets/phat.png", COLOR_PHAT, is_circle=True)
        assets["vu"] = load_img("assets/vu.png", COLOR_VU, is_circle=True)
        assets["huy"] = load_img("assets/huy.png", COLOR_HUY, is_circle=True)
        assets["princess"] = load_img("assets/princess.png", (231, 76, 60))
        assets["monster"] = load_img("assets/monster.png", (149, 165, 166), is_circle=True)
        return assets

    def draw_button(self, text, x, y, w, h, base_color, hover_color):
        mouse = pygame.mouse.get_pos() 
        is_hover = (x + w > mouse[0] > x) and (y + h > mouse[1] > y) 
        
        # Tăng độ nảy lên một chút để rõ hiệu ứng hơn
        btn_y = y - 5 if is_hover else y  
        color = hover_color if is_hover else base_color 
        
        # 1. Vẽ đổ bóng mềm (Soft Shadow) bằng nhiều lớp Alpha
        for i in range(4, 0, -1):
            shadow_surf = pygame.Surface((w, h + i * 2), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surf, (0, 0, 0, 15), (0, 0, w, h), border_radius=12)
            self.screen.blit(shadow_surf, (x, y + i * 2)) 
        
        # 2. Vẽ nút chính 
        btn_rect = pygame.Rect(x, btn_y, w, h)
        pygame.draw.rect(self.screen, color, btn_rect, border_radius=12) 
        
        # 3. Hiệu ứng viền sáng (Glossy) chìm bên trong nút
        inner_rect = btn_rect.inflate(-4, -4)
        pygame.draw.rect(self.screen, (255, 255, 255, 60), inner_rect, width=2, border_radius=10) 
        
        # 4. Vẽ Text có thêm bóng chữ nhỏ để dễ đọc
        shadow_txt = self.font_btn.render(text, True, (0, 0, 0))
        text_surf = self.font_btn.render(text, True, (255, 255, 255)) 
        text_rect = text_surf.get_rect(center=btn_rect.center) 
        
        self.screen.blit(shadow_txt, (text_rect.x + 1, text_rect.y + 2)) # Bóng chữ
        self.screen.blit(text_surf, text_rect) 
        
        return is_hover 

    def start_level(self, level_idx):
        self.current_level = level_idx
        self.is_paused = False
        
        if level_idx == 99:
            choices = {"Phat": self.editor_algo_phat, "Vu": self.editor_algo_vu, "Huy": self.editor_algo_huy}
            self.game_state, self.paths, self.names = self.setup_level_callback(level_idx, choices)
        else:
            self.game_state, self.paths, self.names = self.setup_level_callback(level_idx)
            
        max_grid_side = max(self.game_state.width, self.game_state.height)
        self.tile_size = min(700 // max_grid_side, 50)
        self.assets = self.self_load_assets()
        
        def get_path_len(ai_data):
            if isinstance(ai_data, dict): return len(ai_data.get("path", []))
            return len(ai_data) 

        self.max_steps = max(get_path_len(self.paths["Phat"]), 
                             get_path_len(self.paths["Vu"]), 
                             get_path_len(self.paths["Huy"]))

        if self.current_level == 6:
            self.max_steps += 15

        self.current_step_idx = 0
        self.move_progress = 0.0 
        self.current_state = STATE_LEVEL_PLAY

    def update_and_render(self):
        self.screen.fill(COLOR_BG)
        
        if self.current_state == STATE_HOME:
            self.render_home_screen()
        elif self.current_state == STATE_LEVEL_PLAY:
            self.render_level_screen()
        elif self.current_state == STATE_VICTORY:
            self.render_victory_screen()
        elif self.current_state == STATE_EDITOR:
            self.render_editor_screen()
            
        pygame.display.flip()

    def render_home_screen(self):
        # Tính toán giá trị "thở" dựa trên thời gian
        time_val = pygame.time.get_ticks() / 1000.0
        breathe = (math.sin(time_val) + 1) / 2  # Dao động từ 0 đến 1
        
        # Phối màu động
        color_top = (15 + int(10 * breathe), 32 + int(15 * breathe), 39 + int(20 * breathe))
        color_bottom = (44, 83, 100) #[cite: 1]
        
        for y in range(self.screen_height): #[cite: 1]
            r = color_top[0] + (color_bottom[0] - color_top[0]) * y // self.screen_height #[cite: 1]
            g = color_top[1] + (color_bottom[1] - color_top[1]) * y // self.screen_height #[cite: 1]
            b = color_top[2] + (color_bottom[2] - color_top[2]) * y // self.screen_height #[cite: 1]
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.screen_width, y))
            
        title_text = " 3 CHÀNG NGỰ LÂM QUÂN GIẢI CỨU CÔNG CHÚA "
        title_surf = self.font_title.render(title_text, True, (241, 196, 15)) 
        shadow_surf = self.font_title.render(title_text, True, (0, 0, 0))
        tx = self.screen_width // 2 - title_surf.get_width() // 2
        ty = 80
        self.screen.blit(shadow_surf, (tx + 3, ty + 3)) 
        self.screen.blit(title_surf, (tx, ty))          
        subtitle = self.font_main.render("Chọn Level Để Khởi Động", True, (189, 195, 199))
        self.screen.blit(subtitle, (self.screen_width // 2 - subtitle.get_width() // 2, 140))
        btn_w, btn_h = 240, 70
        start_x = (self.screen_width - (btn_w * 3 + 40 * 2)) // 2
        start_y = 260

        level_colors = [
            ((46, 204, 113), (39, 174, 96)),   # L1: Xanh lá
            ((52, 152, 219), (41, 128, 185)),  # L2: Xanh dương
            ((155, 89, 182), (142, 68, 173)),  # L3: Tím
            ((241, 196, 15), (243, 156, 18)),  # L4: Vàng
            ((230, 126, 34), (211, 84, 0)),    # L5: Cam
            ((231, 76, 60), (192, 57, 43))     # L6: Đỏ
        ]

        level_titles = [
            "1: CƠ BẢN", "2: MÊ CUNG", "3: LEO ĐỒI", 
            "4: MÔI TRƯỜNG PHỨC TẠP", "5: NÉ TRÁNH QUÁI VẬT", "6: GIẢI ĐỐ "
        ]

        for i in range(6):
            col = i % 3
            row = i // 3
            bx = start_x + col * (btn_w + 40)
            by = start_y + row * (btn_h + 40)
            base_c, hover_c = level_colors[i]
            
            self.draw_button(f" LEVEL {level_titles[i]}", bx, by, btn_w, btn_h, base_c, hover_c)

        editor_btn_x = self.screen_width // 2 - 150
        editor_btn_y = 520
        self.draw_button(" TRÌNH KIẾN TẠO BẢN ĐỒ", editor_btn_x, editor_btn_y, 300, 60, (44, 62, 80), (52, 73, 94))

    def render_editor_screen(self):
        pygame.draw.rect(self.screen, COLOR_PANEL, (700, 0, 350, self.screen_height))
        
        map_offset_x = (700 - self.editor_width * self.tile_size) // 2
        map_offset_y = (700 - self.editor_height * self.tile_size) // 2

        mouse_pressed = pygame.mouse.get_pressed()
        mx, my = pygame.mouse.get_pos()
        grid_cx = (mx - map_offset_x) // self.tile_size
        grid_cy = (my - map_offset_y) // self.tile_size
        
        if 0 <= grid_cx < self.editor_width and 0 <= grid_cy < self.editor_height:
            current_pos = (grid_cx, grid_cy)
            if mouse_pressed[0]:
                if self.current_brush == "WALL" and current_pos != self.editor_start and current_pos != self.editor_goal:
                    if current_pos not in self.editor_obstacles: self.editor_obstacles.append(current_pos)
                    self.editor_terrain_costs.pop(current_pos, None)
                    self.editor_slippery_tiles.discard(current_pos)
                elif self.current_brush == "MUD" and current_pos != self.editor_start and current_pos != self.editor_goal:
                    self.editor_terrain_costs[current_pos] = 5
                    if current_pos in self.editor_obstacles: self.editor_obstacles.remove(current_pos)
                    self.editor_slippery_tiles.discard(current_pos)
                elif self.current_brush == "ICE" and current_pos != self.editor_start and current_pos != self.editor_goal:
                    self.editor_slippery_tiles.add(current_pos)
                    if current_pos in self.editor_obstacles: self.editor_obstacles.remove(current_pos)
                    self.editor_terrain_costs.pop(current_pos, None)
            elif mouse_pressed[2]:
                if current_pos in self.editor_obstacles: self.editor_obstacles.remove(current_pos)
                self.editor_terrain_costs.pop(current_pos, None)
                self.editor_slippery_tiles.discard(current_pos)

        for x in range(self.editor_width):
            for y in range(self.editor_height):
                pos = (x, y)
                px = map_offset_x + x * self.tile_size
                py = map_offset_y + y * self.tile_size
                
                self.screen.blit(self.assets["ground"], (px, py))
                if pos == self.editor_start: self.screen.blit(self.assets["phat"], (px, py))
                elif pos == self.editor_goal: self.screen.blit(self.assets["princess"], (px, py))
                elif pos in self.editor_obstacles: self.screen.blit(self.assets["wall"], (px, py))
                elif self.editor_terrain_costs.get(pos, 1) > 1: self.screen.blit(self.assets["mud"], (px, py))
                elif pos in self.editor_slippery_tiles: self.screen.blit(self.assets["ice"], (px, py))
                pygame.draw.rect(self.screen, (220, 221, 230), (px, py, self.tile_size, self.tile_size), 1)

        self.screen.blit(self.font_title.render("KIẾN TẠO MAP", True, COLOR_TEXT), (730, 10))
        
        brushes = [
            ("WALL", " Tường Chắn", COLOR_WALL),
            ("MUD", " Đầm Lầy", (210, 180, 140)),
            ("ICE", " Băng Trơn", (173, 216, 230)),
            ("START", " Xuất Phát", COLOR_PHAT),
            ("GOAL", " Công Chúa", (231, 76, 60))
        ]
        dy = 50
        for b_type, b_name, b_color in brushes:
            is_selected = (self.current_brush == b_type)
            bg_card = (255, 255, 255) if is_selected else (240, 241, 245)
            pygame.draw.rect(self.screen, bg_card, (720, dy, 300, 40), border_radius=6)
            if is_selected: pygame.draw.rect(self.screen, (241, 196, 15), (720, dy, 300, 40), 2, border_radius=6)
            pygame.draw.rect(self.screen, b_color, (730, dy + 10, 20, 20), border_radius=4)
            self.screen.blit(self.font_main.render(b_name, True, COLOR_TEXT), (760, dy + 10))
            dy += 45

        self.screen.blit(self.font_main.render("CHỌN THUẬT TOÁN (Click để đổi):", True, COLOR_TEXT), (730, 280))
        
        phat_names = ["BFS", "Greedy BFS", "Hill Climbing", "LRTA*", "Minimax"]
        vu_names = ["DFS", "A*", "Simulated Annealing", "MDP Value Iteration", "Alpha-Beta"]
        huy_names = ["UCS", "IDA*", "Beam Search", "Contingency", "Expectimax"]
        
        self.draw_button(f"Phát: {phat_names[self.editor_algo_phat]}", 720, 310, 300, 35, COLOR_PHAT, (41, 128, 185))
        self.draw_button(f"Vũ: {vu_names[self.editor_algo_vu]}", 720, 355, 300, 35, COLOR_VU, (142, 68, 173))
        self.draw_button(f"Huy: {huy_names[self.editor_algo_huy]}", 720, 400, 300, 35, COLOR_HUY, (211, 84, 0))

        self.draw_button(" XÓA MAP", 720, 455, 145, 45, (230, 126, 34), (211, 84, 0))
        self.draw_button(" MENU", 875, 455, 145, 45, (149, 165, 166), (127, 140, 141))
        self.draw_button(" CHẠY THỬ NGHIỆM MAP", 720, 510, 300, 50, (46, 204, 113), (39, 174, 96))


    def render_level_screen(self):
        self.actual_step = max(0, self.current_step_idx - 15) if self.current_level == 6 else self.current_step_idx
        
        pygame.draw.rect(self.screen, COLOR_PANEL, (700, 0, 350, self.screen_height))
        
        map_offset_x = (700 - self.game_state.width * self.tile_size) // 2
        map_offset_y = (700 - self.game_state.height * self.tile_size) // 2

        def parse_data(ai_data):
            if isinstance(ai_data, dict):
                return ai_data.get("path", []), ai_data.get("visited", []), ai_data.get("cost", 0), ai_data.get("time_ms", 0), ai_data.get("events", {})
            return ai_data, [], 0, 0, {}

        path_p, vis_p, cost_p, time_p, evt_p = parse_data(self.paths["Phat"])
        path_v, vis_v, cost_v, time_v, evt_v = parse_data(self.paths["Vu"])
        path_h, vis_h, cost_h, time_h, evt_h = parse_data(self.paths["Huy"])
        
        surf_vis_p = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
        surf_vis_p.fill((*COLOR_PHAT, 40)) 
        surf_vis_v = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
        surf_vis_v.fill((*COLOR_VU, 40))
        surf_vis_h = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
        surf_vis_h.fill((*COLOR_HUY, 40))

        vis_drawn_p = set(path_p[:self.actual_step + 1])
        vis_drawn_v = set(path_v[:self.actual_step + 1])
        vis_drawn_h = set(path_h[:self.actual_step + 1])


        for x in range(self.game_state.width):
            for y in range(self.game_state.height):
                pos = (x, y)
                px = map_offset_x + x * self.tile_size
                py = map_offset_y + y * self.tile_size  
                self.screen.blit(self.assets["ground"], (px, py))
                if pos in vis_drawn_p: self.screen.blit(surf_vis_p, (px, py))
                if pos in vis_drawn_v: self.screen.blit(surf_vis_v, (px+4, py+4)) 
                if pos in vis_drawn_h: self.screen.blit(surf_vis_h, (px-4, py-4))

                if pos in self.game_state.obstacles:
                    if self.current_level == 6:
                        trap_index = self.game_state.obstacles.index(pos)
                        if self.current_step_idx > trap_index:
                            self.screen.blit(self.assets["wall"], (px, py))
                            if pos in getattr(self.game_state, 'traps_phat', []): pygame.draw.rect(self.screen, COLOR_PHAT, (px, py, self.tile_size, self.tile_size), 3)
                            elif pos in getattr(self.game_state, 'traps_vu', []): pygame.draw.rect(self.screen, COLOR_VU, (px, py, self.tile_size, self.tile_size), 3)
                            elif pos in getattr(self.game_state, 'traps_huy', []): pygame.draw.rect(self.screen, COLOR_HUY, (px, py, self.tile_size, self.tile_size), 3)
                    else:
                        self.screen.blit(self.assets["wall"], (px, py))
                        
                elif hasattr(self.game_state, 'terrain_costs') and self.game_state.terrain_costs.get(pos, 1) > 1:
                    self.screen.blit(self.assets["mud"], (px, py))
                elif hasattr(self.game_state, 'slippery_tiles') and pos in self.game_state.slippery_tiles:
                    self.screen.blit(self.assets["ice"], (px, py))
                    
                pygame.draw.rect(self.screen, (220, 221, 230), (px, py, self.tile_size, self.tile_size), 1)

        gx = map_offset_x + self.game_state.goal[0] * self.tile_size
        gy = map_offset_y + self.game_state.goal[1] * self.tile_size
        self.screen.blit(self.assets["princess"], (gx, gy))

        def get_lerp_pos(path_list):
            if not path_list: return self.game_state.start[0], self.game_state.start[1] #
            idx = min(self.actual_step, len(path_list)-1) #
            if idx == len(path_list) - 1 or (self.current_level == 6 and self.current_step_idx < 15): #
                return path_list[idx][0], path_list[idx][1] #
            
            next_idx = min(self.actual_step + 1, len(path_list)-1) #
            curr_pos, next_pos = path_list[idx], path_list[next_idx] #
            
            # ĐÂY LÀ PHẦN NÂNG CẤP: Dùng Smoothstep
            progress = self.move_progress #[cite: 1]
            eased_p = progress * progress * (3 - 2 * progress) # Công thức làm mượt chuyển động
            
            lx = curr_pos[0] + (next_pos[0] - curr_pos[0]) * eased_p
            ly = curr_pos[1] + (next_pos[1] - curr_pos[1]) * eased_p
            return lx, ly
        
        def draw_path_line(path_list, color, offset):
            if path_list and len(path_list) > 1:
                limit = min(self.actual_step + 1, len(path_list))
                drawn_path = path_list[:limit]
                if len(drawn_path) > 1:
                    pixel_points = [(map_offset_x + px * self.tile_size + self.tile_size//2 + offset[0], 
                                     map_offset_y + py * self.tile_size + self.tile_size//2 + offset[1]) for (px, py) in drawn_path]
                    pygame.draw.lines(self.screen, color, False, pixel_points, 3)

        draw_path_line(path_p, COLOR_PHAT, (0, 0))
        draw_path_line(path_v, COLOR_VU, (4, 4))
        draw_path_line(path_h, COLOR_HUY, (-4, -4))

        lx_p, ly_p = get_lerp_pos(path_p)
        lx_v, ly_v = get_lerp_pos(path_v)
        lx_h, ly_h = get_lerp_pos(path_h)

        self.screen.blit(self.assets["phat"], (map_offset_x + lx_p * self.tile_size, map_offset_y + ly_p * self.tile_size))
        self.screen.blit(self.assets["vu"], (map_offset_x + lx_v * self.tile_size + 4, map_offset_y + ly_v * self.tile_size + 4))
        self.screen.blit(self.assets["huy"], (map_offset_x + lx_h * self.tile_size - 4, map_offset_y + ly_h * self.tile_size - 4))
        def draw_event_text(events_dict, current_step, lx, ly, color):
            if current_step in events_dict:
                text = events_dict[current_step]
                surf = pygame.font.SysFont("tahoma", 13, bold=True).render(text, True, color)
                bg_rect = surf.get_rect(center=(map_offset_x + lx * self.tile_size + 20, map_offset_y + ly * self.tile_size - 15))
                pygame.draw.rect(self.screen, (255,255,255), bg_rect.inflate(8, 6), border_radius=4)
                self.screen.blit(surf, bg_rect)

        draw_event_text(evt_p, self.actual_step, lx_p, ly_p, COLOR_PHAT)
        draw_event_text(evt_v, self.actual_step, lx_v, ly_v, COLOR_VU)
        draw_event_text(evt_h, self.actual_step, lx_h, ly_h, COLOR_HUY)

        if self.current_level == 5 and hasattr(self.game_state, 'monster_start'):
            m_path = self.paths.get("Monster", [])
            lx_m, ly_m = get_lerp_pos(m_path)
            self.screen.blit(self.assets["monster"], (map_offset_x + lx_m * self.tile_size, map_offset_y + ly_m * self.tile_size))

        dy = 20
        lbl_lv = self.font_title.render("CUSTOM MAP" if self.current_level == 99 else f"LEVEL {self.current_level}", True, COLOR_TEXT)
        self.screen.blit(lbl_lv, (730, dy))

        font_metric = pygame.font.SysFont("tahoma", 13)
        ava_size = (40, 40)
        
        def draw_player_card(name, title, color, path, cost, vis, time_ms, y_pos, avatar):
            pygame.draw.rect(self.screen, COLOR_CARD, (720, y_pos, 300, 120), border_radius=6)
            pygame.draw.rect(self.screen, color, (720, y_pos, 5, 120), border_radius=6) 
            
            self.screen.blit(pygame.transform.scale(avatar, ava_size), (735, y_pos + 15))
            self.screen.blit(self.font_main.render(f"{name}: {title}", True, COLOR_TEXT), (785, y_pos + 12))
            
            curr_step = min(self.actual_step, len(path)-1) if path else 0
            
            self.screen.blit(font_metric.render(f"► Bước đi: {curr_step} | Chi phí (Cost): {cost}", True, (45, 52, 54)), (785, y_pos + 45))
            self.screen.blit(font_metric.render(f"► Không gian duyệt: {len(vis)} nodes", True, (45, 52, 54)), (785, y_pos + 65))
            
            time_txt = f"{time_ms:.2f} ms" if time_ms > 0 else "N/A"
            self.screen.blit(font_metric.render(f"► Thời gian xử lý: {time_txt}", True, (231, 76, 60)), (785, y_pos + 85))

        dy += 50
        draw_player_card("Phát", self.names['Phat'], COLOR_PHAT, path_p, cost_p, vis_p, time_p, dy, self.assets["phat"])
        dy += 135
        draw_player_card("Vũ", self.names['Vu'], COLOR_VU, path_v, cost_v, vis_v, time_v, dy, self.assets["vu"])
        dy += 135
        draw_player_card("Huy", self.names['Huy'], COLOR_HUY, path_h, cost_h, vis_h, time_h, dy, self.assets["huy"])

        # --- NÚT BẤM PAUSE / RESUME ---
        btn_pause_color = (230, 126, 34) if getattr(self, 'is_paused', False) else (155, 89, 182)
        btn_pause_hover = (211, 84, 0) if getattr(self, 'is_paused', False) else (142, 68, 173)
        pause_text = "▶ TIẾP TỤC" if getattr(self, 'is_paused', False) else "⏸ TẠM DỪNG"
        
        self.draw_button(pause_text, 750, 535, 240, 50, btn_pause_color, btn_pause_hover)

        # Nút Quay Về Menu 
        self.draw_button("QUAY VỀ MENU", 750, 595, 240, 50, (231, 76, 60), (192, 57, 43))

        # --- LOGIC ĐÓNG BĂNG TIẾN TRÌNH LERP KHI BỊ PAUSE ---
        if not getattr(self, 'is_paused', False):
            if self.move_progress >= 1.0:
                self.move_progress = 0.0
                if self.current_step_idx < self.max_steps - 1:
                    self.current_step_idx += 1
                else:
                    self.current_state = STATE_VICTORY
            else:
                self.move_progress += self.move_speed


    def render_victory_screen(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((15, 20, 25, 220)) 
        self.screen.blit(overlay, (0, 0))
        
        box_w, box_h = 600, 320
        bx = (self.screen_width - box_w) // 2
        by = (self.screen_height - box_h) // 2
        
        shadow_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 80), (0, 0, box_w, box_h), border_radius=15)
        self.screen.blit(shadow_surf, (bx + 6, by + 10))
        
        pygame.draw.rect(self.screen, (255, 215, 0), (bx - 3, by - 3, box_w + 6, box_h + 6), border_radius=16)
        pygame.draw.rect(self.screen, COLOR_CARD, (bx, by, box_w, box_h), border_radius=15)
        
        v_surf = self.font_title.render("NHIỆM VỤ HOÀN THÀNH", True, (230, 126, 34)) 
        self.screen.blit(v_surf, (self.screen_width//2 - v_surf.get_width()//2, by + 45))
        
        level_text = "Custom Map" if self.current_level == 99 else f"Level {self.current_level}"
        sub_surf = self.font_main.render(f"Tuyệt vời! Công chúa  đã được giải cứu an toàn.", True, COLOR_TEXT)
        self.screen.blit(sub_surf, (self.screen_width//2 - sub_surf.get_width()//2, by + 110))
        
        line_surf = self.font_btn.render("Hãy chọn hành động tiếp theo của bạn:", True, (116, 125, 140))
        self.screen.blit(line_surf, (self.screen_width//2 - line_surf.get_width()//2, by + 150))
        
        btn_w, btn_h = 170, 55
        btn_y = by + 220
        btn1_x = bx + 30
        btn2_x = bx + 215
        btn3_x = bx + 400
        
        self.draw_button("TRANG CHỦ", btn1_x, btn_y, btn_w, btn_h, (52, 152, 219), (41, 128, 185))
        self.draw_button("CHƠI LẠI", btn2_x, btn_y, btn_w, btn_h, (241, 196, 15), (243, 156, 18))
        
        if self.current_level < 6:
            self.draw_button("TIẾP THEO >>", btn3_x, btn_y, btn_w, btn_h, (46, 204, 113), (39, 174, 96))
        else:
            self.draw_button("HOÀN THÀNH", btn3_x, btn_y, btn_w, btn_h, (155, 89, 182), (142, 68, 173))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                
                if self.current_state == STATE_HOME:
                    btn_w, btn_h = 240, 70
                    start_x = (self.screen_width - (btn_w * 3 + 40 * 2)) // 2
                    start_y = 260
                    for i in range(6):
                        col = i % 3
                        row = i // 3
                        bx = start_x + col * (btn_w + 40)
                        by = start_y + row * (btn_h + 40)
                        if bx + btn_w > mx > bx and by + btn_h > my > by:
                            self.start_level(i + 1)
                            return
                    if (self.screen_width // 2 - 150) + 300 > mx > (self.screen_width // 2 - 150) and 520 + 60 > my > 520:
                        self.current_state = STATE_EDITOR
                        return
                            
                elif self.current_state == STATE_LEVEL_PLAY:
                    
                    # 1. Bấm nút Tạm dừng / Tiếp tục 
                    if 750 + 240 > mx > 750 and 535 + 50 > my > 535:
                        self.is_paused = not getattr(self, 'is_paused', False)
                        return
                    
                    # 2. Bấm nút Quay về Menu 
                    if 750 + 240 > mx > 750 and 595 + 50 > my > 595:
                        self.current_state = STATE_HOME
                        return
                        
                elif self.current_state == STATE_VICTORY:
                    box_w, box_h = 600, 320
                    bx = (self.screen_width - box_w) // 2
                    by = (self.screen_height - box_h) // 2
                    btn_y = by + 220
                    btn1_x = bx + 30
                    btn2_x = bx + 215
                    btn3_x = bx + 400
                    btn_w, btn_h = 170, 55
                    
                    if btn1_x + btn_w > mx > btn1_x and btn_y + btn_h > my > btn_y: self.current_state = STATE_HOME
                    elif btn2_x + btn_w > mx > btn2_x and btn_y + btn_h > my > btn_y: self.start_level(self.current_level)
                    elif btn3_x + btn_w > mx > btn3_x and btn_y + btn_h > my > btn_y:
                        if self.current_level < 6: self.start_level(self.current_level + 1)
                        else: self.current_state = STATE_HOME

                elif self.current_state == STATE_EDITOR:
                    if 720 + 300 > mx > 720:
                        if 50 + 40 > my > 50: self.current_brush = "WALL"
                        elif 95 + 40 > my > 95: self.current_brush = "MUD"
                        elif 140 + 40 > my > 140: self.current_brush = "ICE"
                        elif 185 + 40 > my > 185: self.current_brush = "START"
                        elif 230 + 40 > my > 230: self.current_brush = "GOAL"
                        
                        elif 310 + 35 > my > 310: self.editor_algo_phat = (self.editor_algo_phat + 1) % 5
                        elif 355 + 35 > my > 355: self.editor_algo_vu = (self.editor_algo_vu + 1) % 5
                        elif 400 + 35 > my > 400: self.editor_algo_huy = (self.editor_algo_huy + 1) % 5
                        
                        elif 510 + 50 > my > 510: self.start_level(99)
                        
                    if 455 + 45 > my > 455:
                        if 720 + 145 > mx > 720: 
                            self.editor_obstacles.clear()
                            self.editor_terrain_costs.clear()
                            self.editor_slippery_tiles.clear()
                        elif 875 + 145 > mx > 875:
                            self.current_state = STATE_HOME
                    
                    map_offset_x = (700 - self.editor_width * self.tile_size) // 2
                    map_offset_y = (700 - self.editor_height * self.tile_size) // 2
                    grid_cx = (mx - map_offset_x) // self.tile_size
                    grid_cy = (my - map_offset_y) // self.tile_size
                    if 0 <= grid_cx < self.editor_width and 0 <= grid_cy < self.editor_height:
                        click_pos = (grid_cx, grid_cy)
                        if self.current_brush == "START" and click_pos != self.editor_goal:
                            self.editor_start = click_pos
                            if click_pos in self.editor_obstacles: self.editor_obstacles.remove(click_pos)
                        elif self.current_brush == "GOAL" and click_pos != self.editor_start:
                            self.editor_goal = click_pos
                            if click_pos in self.editor_obstacles: self.editor_obstacles.remove(click_pos)
    def run(self):
        while True:
            self.handle_events()
            self.update_and_render()
            self.clock.tick(60)