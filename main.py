import cv2 as cv

import hand_pose.model as hand_pose
    
def main_loop():
    deviceId = 0
    cap = cv.VideoCapture(deviceId)
    tm = cv.TickMeter()
    
    while cv.waitKey(1) < 0:
        hasFrame, frame = cap.read()
        if not hasFrame:
            print('No frames grabbed!')
            break

        tm.start()
        pose_data = hand_pose.evaluate(frame)
        frame = cv.flip(frame, 1)
        cv.putText(frame, f'Left hand position: {pose_data[0]["pos_x"]:.2f}, {pose_data[0]["pos_y"]:.2f}', (10, 30),
                   cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv.imshow('Hand Pose Debug', frame)
        print(f"Left hand position: {pose_data[0]['pos_x']}, {pose_data[0]['pos_y']}")
        tm.stop()

        tm.reset()


if __name__ == '__main__':
    main_loop()