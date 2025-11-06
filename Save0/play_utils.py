from __builtins__ import *

def sleep(ticks):
    for _ in range(ticks-3):
        pass

def move_to(x,y):
    size = get_world_size()
    half_size = size // 2
    across = {North: South, East: West, South: North, West: East}
    current_pos = get_pos_x(), get_pos_y()
    len_x = x - current_pos[0]
    len_y = y - current_pos[1]
    # 处理x轴移动
    if len_x != 0:
        if len_x > 0:
            dir_x = East
            if len_x > half_size:
                len_x = size - len_x
                dir_x = across[dir_x]
        else:
            dir_x = West
            len_x = abs(len_x)
            if len_x > half_size:
                len_x = size - len_x
                dir_x = across[dir_x]

        for _ in range(len_x):
            move(dir_x)
    # 处理y轴移动
    if len_y != 0:
        if len_y > 0:
            dir_y = North
            if len_y > half_size:
                len_y = size - len_y
                dir_y = across[dir_y]
        else:
            dir_y = South
            len_y = abs(len_y)
            if len_y > half_size:
                len_y = size - len_y
                dir_y = across[dir_y]

        for _ in range(len_y):
            move(dir_y)

def dec_to_24bit_bin(dec_num):
    bits = []
    for _ in range(24):
        bits.append(dec_num % 2)
        dec_num = dec_num // 2
    return bits

def sync_move(serial_num):
    # spawn dealy
    sleep((31 - serial_num)*201)
    # move dealy
    sleep((31 - serial_num)*200)
    for _ in range(serial_num):
        move(East)