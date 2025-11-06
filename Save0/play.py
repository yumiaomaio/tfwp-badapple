from __builtins__ import *
from play_utils import *
from play_scheduler import *
from play_mission import *

schedules = {
    0: col_0_schedule,1: col_1_schedule,2: col_2_schedule,
    3: col_3_schedule,4: col_4_schedule,5: col_5_schedule,
    6: col_6_schedule,7: col_7_schedule,8: col_8_schedule,
    9: col_9_schedule,10: col_10_schedule,11: col_11_schedule,
    12: col_12_schedule,13: col_13_schedule,14: col_14_schedule,
    15: col_15_schedule,16: col_16_schedule,17: col_17_schedule,
    18: col_18_schedule,19: col_19_schedule,20: col_20_schedule,
    21: col_21_schedule,22: col_22_schedule,23: col_23_schedule,
    24: col_24_schedule,25: col_25_schedule,26: col_26_schedule,
    27: col_27_schedule,28: col_28_schedule,29: col_29_schedule,
    30: col_30_schedule,31: col_31_schedule,
}

def prepare():
    d_map = {1: East, 2: South, 3: West, 4: North}
    path = [1, 1, 1, 2, 3, 3, 2, 1, 1, 2, 3, 3, 3, 4, 4, 4]
    def prepare_task():
        move_to(x,y)
        for _ in range(2):
            while True:
                count = 16
                for d in path:
                    if get_ground_type() == Grounds.Grassland:
                        till()
                    if plant(Entities.Pumpkin) or not can_harvest():
                        count -= 1
                    move(d_map[d])
                if count == 16:
                    break
            for _ in range(4):
                move(East)
    clear()
    drones = []
    for x,y in [(0,31),(8,31),(16,31),(24,31),(8,3),(16,3),(24,3)]:
        drone = spawn_drone(prepare_task)
        drones.append(drone)
    x,y = 0,3
    prepare_task()
    for one in drones:
        wait_for(one)

def main():
    prepare()
    move_to(0,27)
    for i in range(1,32):
        spawn_drone(schedules[i])
    schedules[0]()

main()
