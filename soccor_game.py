import os
import time
import math
import random

#define the stadium
W, H = 40, 16          # width and height
WALL= 1               # wall thickness
GOAL_w=4             # football net gap width
FPS = 15               # terminal frames per second
DT=1.0/FPS
BALL_SPEED = 18.0      # cells per second

# opponents
OPPONENT_COUNT = 5
OPPONENT_PLAYER_DIST =6.0     # the minimum distance away from the starting position of the player
OPPONENT_DIST = 4.0     # the minimum distance between opponents

goal_top = H // 2 -GOAL_w //2 # get the top side of the football net
goal_bot = goal_top + GOAL_w  # get the bottom side of the football net


def clear():
    if os.name =="nt":
        os.system("cls") # windows
    else:
        os.system("clear") #IOS


#this function is to draw the grid of each frame
def draw_grid(ball_xy, refs_xy, player_xy):
    #convert the coordinate of ball
    bx,by = int(round(ball_xy[0])), int(round(ball_xy[1]))  # convert to an integer
    # convert the coordinate of the player
    px, py = int(round(player_xy[0])), int(round(player_xy[1]))

    refs_rounded = set() # It's a set type, it stores unique item.
    for rx,ry in refs_xy:
        x =int(round(rx))
        y=int(round(ry))
        refs_rounded.add((x,y))

    rows = []
    for y in range(H):
        row =[]
        for x in range(W):
            ch = " "
            if y<WALL or y>=H-WALL:  # I draw wall in the top side and bottom side
                ch = "#"
            elif x <WALL: # It's left wall
                ch = "#"
            elif x >=W - WALL: # It's right wall
                if y<goal_top  or y >= goal_bot:  #consider goal net
                    ch = "#"

            #draw goal
            if x == W -WALL - 1 and (goal_top <= y < goal_bot):
                ch = "G"
            #draw player, referee, ball
            if (x, y)==(px, py):
                ch ="P"
            for (i,j) in refs_rounded:
                if (x,y)==(i,j):
                    ch="R"
            if (x, y) ==(bx, by):
                ch = "o"

            row.append(ch)
        line = ""
        for ch in row:
            line =line + ch
        rows.append(line)

    field = ""
    for line in rows:
        field =field+line+"\n"
    return field

# this function is too product some random coordinates, and stores the coordinates into a list.
def random_ref_positions(player_xy):
    pad = WALL+1
    refs =[]

    #The purpose is to find a good random position for references
    while len(refs)<OPPONENT_COUNT:
        x =random.randint(pad +1, W - pad -2)
        y=random.randint(pad+ 1, H - pad -2)
        #make sure the coordinate is not close to the goal
        if x >=W - WALL - 3 and (goal_top - 1) <= y <= (goal_bot):
            continue
         # make sure reference is far from player
        player_x=player_xy[0]
        player_y= player_xy[1]
        dx = x -player_x
        dy=y - player_y
        distance = (dx **2 + dy** 2)**0.5
        if distance < OPPONENT_PLAYER_DIST:
            continue
        #make sure the distance among the referee is not too close
        close=False
        for r in refs:
            ref_x=r[0]
            ref_y=r[1]
            dx = x -ref_x
            dy =y -ref_y
            distance = (dx**2+dy**2)**0.5
            if distance <OPPONENT_DIST:
                close=True
                break
        if close:
            continue

        refs.append([float(x), float(y)])
    return refs

#this function is to reflect the ball
def reflect(ball_pos, vel):
    x=ball_pos[0]
    y=ball_pos[1]
    vx=vel[0]
    vy =vel[1]

    if x < WALL and vx<0:
        ball_pos[0] =WALL
        vx = -vx
    if y < WALL and vy < 0:
        ball_pos[1] =WALL
        vy =-vy
    if y > H - WALL - 1 and vy > 0:
        ball_pos[1] = H - WALL - 1
        vy = -vy
    inside_goal = (goal_top <= y < goal_bot)
    if x > W - WALL - 1 and vx > 0 and not inside_goal:
        ball_pos[0] = W - WALL - 1
        vx = -vx
    return [vx, vy]

#this function is to check if the ball is in the football net
def scored(ball_pos):
    x=ball_pos[0]
    y=ball_pos[1]
    if x >=W - WALL - 1:
        if goal_top <=y < goal_bot:
            return True
        else:
            return False
    else:
        return False

#this function is to check if the ball hit the referee, the distance is within 0.5
def hit_any_ref(ball_pos, refs_xy):
    ball_x=ball_pos[0]
    ball_y=ball_pos[1]

    for r in refs_xy:
        ref_x =r[0]
        ref_y=r[1]

        dx=ball_x - ref_x
        dy =ball_y - ref_y
        distance = (dx**2+dy**2)**0.5

        if distance <= 0.5:
            return True
    return False

# this function is to control the main follow and calculate ball's position in each frame
def round_once():
    clear()
    print("soccer game")
    print("Angle in degrees: 0=right, 90=up, 180=left, 270=down")
    print("Win: go through goal; Lose: hit any referee.")
    print()

    player=[float(WALL + 2.0), float(H / 2.0)]
    ball = player.copy()
    refs = random_ref_positions(player)

    print("Preview of the stadium layout")
    print("R = referee, P = player, o = ball, G = goal gap")
    print()
    print(draw_grid(ball, refs, player))
    input("\nyou should think of an appropriate angle and press Enter to continue to the the game...")

    while True:
        s = input("Enter a kick angle (degrees): ").strip()
        try:
            angle=float(s)
            break
        except ValueError:
            print("Please enter a number, such as 30, 45, 120, 315")

    ang_radian = math.radians(angle)
    dx = math.cos(ang_radian)
    dy = -math.sin(ang_radian)
    length = (dx**2+dy**2)**0.5
    vel_x=dx*BALL_SPEED
    vel_y =dy*BALL_SPEED

    max_time=15.0
    elapsed=0.0
    status = None

    while True:
        #move the ball
        ball[0]=ball[0] + vel_x * DT
        ball[1]=ball[1] + vel_y * DT

        #bounce off walls
        new_vel = reflect(ball, [vel_x, vel_y])
        vel_x =new_vel[0]
        vel_y = new_vel[1]

        #check whether lose
        if hit_any_ref(ball, refs):
            status ="LOSE"
            break
        #check whether win
        if scored(ball):
            status="WIN"
            break
        #draw to the terminal
        clear()
        print(draw_grid(ball, refs, player))
        print()
        # wait for next frame
        time.sleep(DT)
        elapsed = elapsed + DT
        if elapsed >= max_time:
            status = "TIMEOUT (no result in 15s)"
            break
    #when there is a result, print the result
    clear()
    print(draw_grid(ball, refs, player))
    print()
    print(f"Result: {status}")
    return status == "WIN"


def main():
    while True:
        win = round_once()
        print()
        again = input("Play again? [y/n]: ").strip().lower()
        if again != "y":
            break

if __name__ == "__main__":
    main()
