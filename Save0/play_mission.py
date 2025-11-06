from __builtins__ import *
from play_utils import sleep

def task(color_arr):
    change_hat(Hats.Straw_Hat)
    for value in color_arr:
        if value == 0:
            black_action()
        else:
            white_action()
        move(South)
    change_hat(Hats.Wizard_Hat)
    for _ in range(8):
        move(South)

def black_action():
    if get_ground_type() == Grounds.Grassland:
        till()
    else:
        sleep(200)

def white_action():
    if get_ground_type() == Grounds.Soil:
        till()
    else:
        sleep(200)