from ursina import *
import math
import random

app = Ursina()
window.color = color.black


# -------------------------------------------------
# PLAYER (you are the origin)
# -------------------------------------------------

player = Entity(position=(0,0,0))


# -------------------------------------------------
# TARGET (Rocky — hidden in real gameplay)
# -------------------------------------------------

target = Entity(
    model='sphere',
    color=color.red,
    visible=False,       
    scale=0.7,
    position=(random.uniform(-12,12),
              random.uniform(-12,12),
              random.uniform(-12,12))
)

hit_ring = Entity(
    parent=target,
    model='circle',
    color=color.rgba(255, 255, 0, 220),
    scale=4,
    billboard=True,
    enabled=False
)

hit_marker = Entity(
    model='sphere',
    color=color.rgba(255, 0, 0, 220),
    scale=1.8,
    visible=False,
    position=target.position
)

hit_ui = Entity(
    parent=camera.ui,
    model='circle',
    color=color.rgba(255, 0, 0, 140),
    scale=0.15,
    visible=False,
    position=(0, 0)
)

# -------------------------------------------------
# UI
# -------------------------------------------------

radar_bg = Entity(
    parent=camera.ui,
    model='circle',
    color=color.dark_gray,
    scale=0.15,
    position=(0.75, 0.35)
)

aim_dot = Entity(
    parent=radar_bg,
    model='circle',
    color=color.white,
    scale=0.05,
    position=(0, 0)
)

crosshair = Text(
    parent=camera.ui,
    text='+',
    color=color.white,
    scale=2,
    origin=(0,0),
    position=(0,0)
)

status_text = Text(
    parent=camera.ui,
    text='Press SPACE to scan',
    color=color.azure,
    scale=1.5,
    origin=(0,0),
    position=(0,0.42)
)

cheat_note = Text(
    parent=camera.ui,
    text='Press C to toggle cheat sheet',
    color=color.azure,
    scale=0.8,
    origin=(0,0),
    position=(-0.72,0.45)
)

end_screen_bg = Entity(
    parent=camera.ui,
    model='quad',
    color=color.rgba(0, 0, 0, 180),
    scale=(2, 2),
    visible=False
)

end_screen_text = Text(
    parent=camera.ui,
    text="You've found Rocky!",
    color=color.white,
    scale=2,
    origin=(0,0),
    position=(0,0.1),
    visible=False
)

play_again_button = Button(
    text='Play Again',
    parent=camera.ui,
    color=color.azure,
    scale=(0.24, 0.1),
    position=(0,-0.15),
    visible=False
)

# -------------------------------------------------
# STARS (environment)
# -------------------------------------------------

stars = []
for i in range(400):
    stars.append(Entity(
        model='sphere',
        color=color.white,
        scale=0.1,
        position=(
            random.uniform(-50, 50),
            random.uniform(-50, 50),
            random.uniform(-50, 50)
        )
    ))


# -------------------------------------------------
# AIM STATE
# -------------------------------------------------

yaw = 0
pitch = 0
cheat_sheet_enabled = True
game_over = False


# -------------------------------------------------
# GAME LOGIC
# -------------------------------------------------

def direction_from_angles(yaw, pitch):
    yaw = math.radians(yaw)
    pitch = math.radians(pitch)

    return Vec3(
        math.cos(pitch) * math.cos(yaw),
        math.cos(pitch) * math.sin(yaw),
        math.sin(pitch)
    )


def dot(a, b):
    return a.x*b.x + a.y*b.y + a.z*b.z


def closest_point(origin, direction, point):
    v = point - origin
    t = dot(v, direction)
    return origin + direction * t, t


# -------------------------------------------------
# CONTINUOUS FEEDBACK (crosshair = "sensor hint")
# -------------------------------------------------

def update_sensor():
    origin = player.position
    direction = direction_from_angles(yaw, pitch)

    closest, t = closest_point(origin, direction, target.position)
    dist = (target.position - closest).length()

    # subtle guidance (not exact)
    if t < 0:
        crosshair.color = color.gray   # wrong hemisphere
    elif dist < 2:
        crosshair.color = color.lime
    elif dist < 5:
        crosshair.color = color.yellow
    else:
        crosshair.color = color.white


# -------------------------------------------------
# SCAN ACTION (SPACEBAR)
# -------------------------------------------------

def scan():
    origin = player.position
    direction = direction_from_angles(yaw, pitch)
    target_vec = target.position - origin
    target_dir = target_vec.normalized()

    closest, t = closest_point(origin, direction, target.position)
    dist = (target.position - closest).length()
    angle = math.degrees(math.acos(clamp(dot(direction, target_dir), -1, 1)))
    radius = target.scale / 2
    hit = t > 0 and (dist <= radius or angle < 5)

    if t < 0:
        status_text.text = "NO RETURN (wrong direction)"
        status_text.color = color.gray
        return

    if hit:
        status_text.text = f"DIRECT HIT ({angle:.1f}°)"
        status_text.color = color.lime
        trigger_hit_flash()
    elif angle < 6:
        status_text.text = f"STRONG RETURN ({angle:.1f}° off)"
        status_text.color = color.green
    elif angle < 9:
        status_text.text = f"WEAK RETURN ({angle:.1f}° off)"
        status_text.color = color.yellow
    elif angle < 12:
        status_text.text = f"NEAR RETURN ({angle:.1f}° off)"
        status_text.color = color.azure
    else:
        status_text.text = f"NO RETURN ({angle:.1f}° off)"
        status_text.color = color.white


# -------------------------------------------------
# INPUT
# -------------------------------------------------

def input(key):
    global yaw, pitch

    if key == 'left arrow': yaw -= 5
    if key == 'right arrow': yaw += 5
    if key == 'up arrow': pitch += 5
    if key == 'down arrow': pitch -= 5

    global cheat_sheet_enabled

    if key == 'c':
        cheat_sheet_enabled = not cheat_sheet_enabled
        status_text.visible = cheat_sheet_enabled
        cheat_note.text = 'Cheat sheet ON - press C to hide' if cheat_sheet_enabled else 'Cheat sheet OFF - press C to show'
        return

    if key == 'r' and end_screen_bg.visible:
        restart_game()
        return

    if end_screen_bg.visible:
        return

    if key == 'space':
        scan()

    pitch = clamp(pitch, -89, 89)

    update_sensor()


def trigger_hit_flash():
    hit_ring.enabled = False

    hit_marker.position = target.position
    hit_marker.visible = True
    hit_marker.scale = 2.5

    hit_ui.visible = True
    hit_ui.scale = 0.08

    invoke(clear_hit_flash, delay=1.5)


def clear_hit_flash():
    target.visible = False
    target.color = color.red
    target.scale = 0.7
    hit_ring.enabled = False
    hit_marker.visible = False
    hit_ui.visible = False
    show_end_popup()


def show_end_popup():
    end_screen_bg.visible = True
    end_screen_text.visible = True
    play_again_button.visible = True
    status_text.visible = cheat_sheet_enabled
    cheat_note.text = 'Rocky found! Click Play Again or press R.'


def restart_game():
    global game_over
    target.position = (
        random.uniform(-12, 12),
        random.uniform(-12, 12),
        random.uniform(-12, 12)
    )
    target.visible = False
    target.color = color.red
    target.scale = 0.7
    hit_ring.enabled = False
    hit_marker.visible = False
    hit_ui.visible = False
    end_screen_bg.visible = False
    end_screen_text.visible = False
    play_again_button.visible = False
    status_text.text = 'Press SPACE to scan'
    status_text.color = color.azure
    status_text.visible = cheat_sheet_enabled
    cheat_note.text = 'Press C to toggle cheat sheet'
    game_over = False
    update_sensor()

play_again_button.on_click = restart_game

# -------------------------------------------------
# CAMERA
# -------------------------------------------------

def update():
    direction = direction_from_angles(yaw, pitch)

    # set camera rotation
    camera.position = player.position
    camera.rotation = (pitch, yaw, 0)

    # move aim dot as the camera rotates around the radar sphere
    radius = 0.4
    aim_x = math.sin(math.radians(yaw)) * radius
    aim_z = math.sin(math.radians(pitch)) * radius
    aim_dot.position = (aim_x, aim_z)

# -------------------------------------------------
# START
# -------------------------------------------------

update_sensor()
app.run()