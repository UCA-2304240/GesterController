import cv2 as cv
import pyautogui as gui
import json
import os
import argparse

import hand_pose.model as hand_pose
from data_types import *

gui.PAUSE = 0  # don't add delay between actions


class HandData:
    def __init__(self):
        self.visible = BindableVar(False)
        self.mouse_uv = BindableVar(Vector2(0.0, 0.0))
        self.gesture = [BindableVar(False) for _ in range(6)]  # One hot


def remap(value, in_min, in_max, out_min, out_max):
    return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = gui.size()
SCREEN_SIZE = Vector2(SCREEN_WIDTH, SCREEN_HEIGHT)

MOUSE_KEYS = ["mouseleft", "mousemiddle", "mouseright"]
VALID_KEYS = gui.KEYBOARD_KEYS + MOUSE_KEYS

MOUSE_SENSITIVITY = 500
MOUSE_CONTROL_RIGHT = True # Control mouse with right hand

mouse_control = False  # For saving location on first frame of mouse control
mouse_offsest = None

hand_data = [HandData(), HandData()]  # [left_hand, right_hand]

# Default input configuration
input_config = {
    "right_1": {
        "action_param": "mouseleft",
        "action_type": "key",
        "input_type": "hold",
    },
    "right_2": {
        "action_param": "mouseleft",
        "action_type": "key",
        "input_type": "double_click",
    },
    "right_3": {
        "action_param": "mouseright",
        "action_type": "key",
        "input_type": "toggle",
    },
    "right_4": {
        "action_param": "mouse_control",
        "action_type": "variable",
        "input_type": "toggle",
    },
    "right_5": {
        "action_param": "space+mouseleft",
        "action_type": "key",
        "input_type": "hold",
    },
    "left_3": {
        "action_param": "end",
        "action_type": "key",
        "input_type": "toggle"
    },
    "left_2": {
        "action_param": "r",
        "action_type": "key",
        "input_type": "toggle"
    }
}


def load_config(config_path="input_config.json"):
    try:
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                temp_input_config = json.load(f)
        else:
            return

        # validate config
        for action_name in temp_input_config:
            hand, number = action_name.split("_")
            if hand not in ["left", "right"] or int(number) not in range(6):
                print(f"Invalid action name: {action_name}")
                continue
            action_data = temp_input_config[action_name]
            if action_data["action_type"] not in ["variable", "key"]:
                print(
                    f"Invalid action type: {action_data['action_type']} in {action_name}"
                )
                continue
            if action_data["input_type"] not in ["toggle", "hold", "double_click"]:
                print(
                    f"Invalid input type: {action_data['input_type']} in {action_name}"
                )
                continue
            if action_data["input_type"] == "double_click":
                for key in action_data["action_param"].split("+"):
                    if key not in MOUSE_KEYS:
                        print(
                            f"Double click input type only supports single mouse keys in {action_name}"
                        )
                        continue
            if action_data["action_type"] == "variable":
                if action_data["action_param"] not in globals():
                    print(
                        f"Unknown action param: {action_data['action_param']} in {action_name}"
                    )
                    continue
            if action_data["action_type"] == "key":
                for key in action_data["action_param"].split("+"):
                    if key not in VALID_KEYS:
                        print(f"Unknown key: {key} in {action_name}")
                        continue
                pass
    except Exception as e:
        print(f"Failed to load/parse config: {e}")
        return

    globals()["input_config"] = temp_input_config


def add_event_handlers():
    for hand_index in range(2):
        for gesture_index in range(6):
            hand_data[hand_index].gesture[gesture_index].on_change.add(
                lambda v, hi=hand_index, gi=gesture_index: on_gesture_change(
                    hi, gi, v)
            )


def on_gesture_change(hand_index: int, gesture_index: int, gesture_state: bool):
    action_name = f"{'left' if hand_index == 0 else 'right'}_{gesture_index}"
    if action_name in input_config:
        action_param = input_config[action_name]["action_param"]
        action_type = input_config[action_name]["action_type"]
        input_type = input_config[action_name]["input_type"]

        match action_type:
            case "variable":
                if action_param not in globals():
                    print(f"Unknown action param: {action_param}")
                    return
                match input_type:
                    case "toggle":
                        if gesture_state:
                            globals()[action_param] = not globals()[action_param]
                    case "hold":
                        globals()[action_param] = gesture_state
            case "key":
                if action_param == "end" and gesture_state:
                    os._exit(0)
                
                def keyFunc(key: str, down: bool, double=False):
                    if key in MOUSE_KEYS:
                        key = key.removeprefix("mouse")
                        if down:
                            gui.mouseDown(button=key)
                        else:
                            gui.mouseUp(button=key)
                    else:
                        if down:
                            gui.keyDown(key)
                        else:
                            gui.keyUp(key)
                    
                keys = action_param.split("+")
                match input_type:
                    case "toggle":
                        for key in keys:
                            keyFunc(key, True)
                        for key in keys:
                            keyFunc(key, False)
                    case "double_click":
                        gui.doubleClick(button=action_param.removeprefix("mouse"))

                    case "hold":
                        for key in keys:
                            keyFunc(key, gesture_state)


def main_loop(show_debug=True):
    deviceId = 0
    cap = cv.VideoCapture(deviceId)

    while cv.waitKey(1) < 0:
        hasFrame, frame = cap.read()
        if not hasFrame:
            print("No frames grabbed!")
            break

        pose_data, debug_frame = hand_pose.evaluate(frame)
        if show_debug:
            cv.imshow("Hand Pose Debug", debug_frame)

        # Update hand data
        for i in range(2):
            hand_data[i].visible.value = pose_data[i]["visible"]
            hand_data[i].mouse_uv.value = Vector2(
                pose_data[i]["pos_u"], pose_data[i]["pos_v"]
            )
            gesture_int = pose_data[i]["gesture"]
            for j in range(6):
                hand_data[i].gesture[j].value = gesture_int == j

        if mouse_control:
            m_idx = int(MOUSE_CONTROL_RIGHT)
            mouse_pos = Vector2(pose_data[m_idx]["pos_u"], pose_data[m_idx]["pos_v"])
            mouse_pos *= MOUSE_SENSITIVITY

            if mouse_offsest is None:
                globals()["mouse_offsest"] = (
                    Vector2(gui.position().x, gui.position().y) - mouse_pos
                )
            mouse_pos += mouse_offsest
            gui.moveTo(mouse_pos.x, mouse_pos.y)
        else:
            if mouse_offsest is not None:
                globals()["mouse_offsest"] = None


def parse_arguments():
    parser = argparse.ArgumentParser(description="Gesture Controller - Control your computer with hand gestures")
    parser.add_argument(
        "-c", "--config",
        type=str,
        default="input_config.json",
        help="Path to the input configuration file (default: input_config.json)"
    )
    parser.add_argument(
        "-d", "--debug",
        action="store_true",
        help="Show debug frame with hand pose visualization"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    load_config(args.config)
    add_event_handlers()
    main_loop(args.debug)
