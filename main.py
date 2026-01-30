import cv2 as cv
import pyautogui as gui

import hand_pose.model as hand_pose
from data_types import *

gui.PAUSE = 0 # don't add delay between actions


class HandData():
    def __init__(self):
        self.visible = BindableVar(False)
        self.mouse_uv = BindableVar(Vector2(0.0, 0.0))
        self.gesture = [BindableVar(False) for _ in range(6)]  # One hot
        
def remap(value, in_min, in_max, out_min, out_max):
    return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = gui.size()
SCREEN_SIZE = Vector2(SCREEN_WIDTH, SCREEN_HEIGHT)

MOUSE_SENSITIVITY = 500

mouse_controling = False # For saving location on first frame of mouse control
mouse_offsest = None

hand_data = [HandData(), HandData()]  # [left_hand, right_hand]
prev_hand_pos = [(0.0, 0.0), (0.0, 0.0)]  # [left_hand_pos, right_hand_pos]

def add_event_handlers():
    # mouse controlling
    # hand_data[0].visible.on_change.add(lambda v: print(f"Hand left visibility changed to {v}"))
    hand_data[0].gesture[1].on_change.add(lambda v: on_gesture_change(0, 1, v))

def on_gesture_change(hand_index: int, gesture_int: int, gesture_state: bool):
    global mouse_controling
    
    if gesture_int == 1:
        mouse_controling = gesture_state
        


def main_loop():
    global mouse_controling
    global mouse_offsest
    global hand_data
    global prev_hand_pos
    
    deviceId = 0
    cap = cv.VideoCapture(deviceId)

    while cv.waitKey(1) < 0:
        hasFrame, frame = cap.read()
        if not hasFrame:
            print("No frames grabbed!")
            break

        pose_data = hand_pose.evaluate(frame)
        frame = cv.flip(frame, 1)
        cv.putText(
            frame,
            f'Left hand position: {pose_data[0]["pos_u"]:.2f}, {pose_data[0]["pos_v"]:.2f}',
            (10, 30),
            cv.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )
        cv.putText(
            frame,
            f'Left hand gesture: {pose_data[0]["gesture"]}',
            (10, 60),
            cv.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )
        cv.imshow("Hand Pose Debug", frame)
        
        # Update hand data
        for i in range(2):
            hand_data[i].visible.value = pose_data[i]["visible"]
            hand_data[i].mouse_uv.value = Vector2(pose_data[i]["pos_u"], pose_data[i]["pos_v"])
            gesture_int = pose_data[i]["gesture"]
            for j in range(6):
                hand_data[i].gesture[j].value = (gesture_int == j)
        
        if mouse_controling:
            mouse_pos = Vector2(pose_data[0]["pos_u"], pose_data[0]["pos_v"])
            mouse_pos *= MOUSE_SENSITIVITY
            
            if mouse_offsest is None:
                mouse_offsest = Vector2(gui.position().x, gui.position().y) - mouse_pos
            mouse_pos += mouse_offsest
            gui.moveTo(mouse_pos.x, mouse_pos.y)
        else:
            if mouse_offsest is not None:
                mouse_offsest = None


if __name__ == "__main__":
    add_event_handlers()
    main_loop()
