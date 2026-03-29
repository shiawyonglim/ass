from ursina import *

class LunarHauntBoss(Entity):
    def __init__(self, target_player, spawn_coordinate, **kwargs):
        super().__init__(model='cube', color=color.dark_gray, scale=(1.5, 3, 1.5), position=spawn_coordinate, collider='box', **kwargs)
        self.target = target_player
        self.base_speed = 3.0
        self.attack_radius = 2.5
        self.state = "PATROL"
        self.has_howled = False

    def update(self):
        if distance(self.position, self.target.position) < self.attack_radius:
            self.execute_sanguine_drain()
            return 

        if self.state == "HUNTING":
            forward_cast = raycast(self.position, self.forward, distance=3, ignore=(self,))
            
            if forward_cast.hit and forward_cast.entity != self.target:
                right_cast = raycast(self.position, self.right, distance=3, ignore=(self,))
                left_cast = raycast(self.position, self.left, distance=3, ignore=(self,))

                if not right_cast.hit:
                    self.rotation_y += 120 * time.dt
                elif not left_cast.hit:
                    self.rotation_y -= 120 * time.dt
                else:
                    self.rotation_y += 180 * time.dt
            else:
                self.look_at(self.target, axis=Vec3.up)
                self.position += self.forward * self.base_speed * time.dt

            self.rotation_x = 0
            self.rotation_z = 0

    def process_acoustic_data(self, origin_vector, decibel_level):
        if self.state == "HUNTING": return
        self.state = "HUNTING"
        self.base_speed = 8.5 
        self.look_at(Vec3(origin_vector[0], origin_vector[1], origin_vector[2]), axis=Vec3.up)

    def execute_sanguine_drain(self):
        self.target.speed -= 0.1 * time.dt