import json
import os

class BallDatabase:
    def __init__(self, filename="balls.json"):
        self.filename = filename
        self.data = self.load_data()
    
    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Создаем начальные данные
            data = {
                "balls": {},
                "game_started": False,
                "winner_found": False,
                "winner_ball": None,
                "winner_user": None
            }
            # Инициализируем шары
            from config import TOTAL_BALLS
            for i in range(1, TOTAL_BALLS + 1):
                data["balls"][str(i)] = {
                    "user_id": None,
                    "user_name": None,
                    "opened": False
                }
            self.save_data(data)
            return data
    
    def save_data(self, data=None):
        if data is None:
            data = self.data
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def is_ball_available(self, ball_number):
        ball = self.data["balls"].get(str(ball_number))
        if not ball:
            return False
        return not ball["opened"]
    
    def assign_ball(self, ball_number, user_id, user_name):
        if not self.is_ball_available(ball_number):
            return False
        
        self.data["balls"][str(ball_number)] = {
            "user_id": user_id,
            "user_name": user_name,
            "opened": True
        }
        
        from config import WINNING_BALL
        if ball_number == WINNING_BALL:
            self.data["winner_found"] = True
            self.data["winner_ball"] = ball_number
            self.data["winner_user"] = {
                "id": user_id,
                "name": user_name
            }
        
        self.save_data()
        return True
    
    def get_ball_info(self, ball_number):
        return self.data["balls"].get(str(ball_number))
    
    def get_available_balls(self):
        available = []
        for num, ball in self.data["balls"].items():
            if not ball["opened"]:
                available.append(int(num))
        return available
    
    def get_statistics(self):
        opened = 0
        for ball in self.data["balls"].values():
            if ball["opened"]:
                opened += 1
        
        from config import TOTAL_BALLS
        return {
            "total": TOTAL_BALLS,
            "opened": opened,
            "available": TOTAL_BALLS - opened,
            "winner_found": self.data["winner_found"]
        }