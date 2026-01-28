import cv2 as cv

import hand_pose.model as hand_pose
from data_types import *

class HandData():
    def __init__(self):
        self.visible = BindableVar(False)
        self.pos_x = BindableVar(0.0)
        self.pos_y = BindableVar(0.0)
        self.gesture = [BindableVar(False) for _ in range(5)]  # One hot

def global_variables():
    global hand_data
    hand_data = [HandData(), HandData()]  # [left_hand, right_hand]

def add_event_handlers():
    hand_data[0].visible.on_change.add(lambda v: print(f"Hand left visibility changed to {v}"))
    hand_data[1].visible.on_change.add(lambda v: print(f"Hand right visibility changed to {v}"))

def main_loop():
    deviceId = 0
    cap = cv.VideoCapture(deviceId)
    tm = cv.TickMeter()

    while cv.waitKey(1) < 0:
        hasFrame, frame = cap.read()
        if not hasFrame:
            print("No frames grabbed!")
            break

        tm.start()
        pose_data = hand_pose.evaluate(frame)
        frame = cv.flip(frame, 1)
        cv.putText(
            frame,
            f'Left hand position: {pose_data[0]["pos_x"]:.2f}, {pose_data[0]["pos_y"]:.2f}',
            (10, 30),
            cv.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )
        cv.imshow("Hand Pose Debug", frame)
        tm.stop()
        
        for i in range(2):
            hand_data[i].visible.value = pose_data[i]["visible"]
            hand_data[i].pos_x.value = pose_data[i]["pos_x"]
            hand_data[i].pos_y.value = pose_data[i]["pos_y"]
            gesture_int = pose_data[i]["gesture"]
            for j in range(5):
                hand_data[i].gesture[j].value = (gesture_int == j + 1)

        tm.reset()


if __name__ == "__main__":
    global_variables()
    add_event_handlers()
    main_loop()
