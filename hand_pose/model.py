import numpy as np
import cv2 as cv

from .mp_handpose import MPHandPose
from .mp_palmdet import MPPalmDet

# Check OpenCV version
opencv_python_version = lambda str_version: tuple(map(int, (str_version.split("."))))
assert opencv_python_version(cv.__version__) >= opencv_python_version(
    "4.10.0"
), "Please install latest opencv-python for benchmark: python3 -m pip install --upgrade opencv-python"


PALM_MODEL_PATH = "hand_pose/palm_detection_mediapipe_2023feb.onnx"
HAND_MODEL_PATH = "hand_pose/handpose_estimation_mediapipe_2023feb.onnx"

# Valid combinations of backends and targets
BACKEND_TARGET_PAIRS = [
    [cv.dnn.DNN_BACKEND_OPENCV, cv.dnn.DNN_TARGET_CPU],
    [cv.dnn.DNN_BACKEND_CUDA, cv.dnn.DNN_TARGET_CUDA],
    [cv.dnn.DNN_BACKEND_CUDA, cv.dnn.DNN_TARGET_CUDA_FP16],
    [cv.dnn.DNN_BACKEND_TIMVX, cv.dnn.DNN_TARGET_NPU],
    [cv.dnn.DNN_BACKEND_CANN, cv.dnn.DNN_TARGET_NPU],
]


backend_target = 0  # Default to OpenCV CPU

conf_threshold = 0.9  # Filter out hands of confidence < conf_threshold

backend_id = BACKEND_TARGET_PAIRS[backend_target][0]
target_id = BACKEND_TARGET_PAIRS[backend_target][1]

palm_detector = MPPalmDet(
    modelPath=PALM_MODEL_PATH,
    nmsThreshold=0.3,
    scoreThreshold=0.6,
    backendId=backend_id,
    targetId=target_id,
)
handpose_detector = MPHandPose(
    modelPath=HAND_MODEL_PATH,
    confThreshold=conf_threshold,
    backendId=backend_id,
    targetId=target_id,
)

class GestureClassification:
    def _vector_2_angle(self, v1, v2):
        uv1 = v1 / np.linalg.norm(v1)
        uv2 = v2 / np.linalg.norm(v2)
        angle = np.degrees(np.arccos(np.dot(uv1, uv2)))
        return angle

    def _hand_angle(self, hand):
        angle_list = []
        # thumb
        angle_ = self._vector_2_angle(
            np.array([hand[0][0] - hand[2][0], hand[0][1] - hand[2][1]]),
            np.array([hand[3][0] - hand[4][0], hand[3][1] - hand[4][1]])
        )
        angle_list.append(angle_)
        # index
        angle_ = self._vector_2_angle(
            np.array([hand[0][0] - hand[6][0], hand[0][1] - hand[6][1]]),
            np.array([hand[7][0] - hand[8][0], hand[7][1] - hand[8][1]])
        )
        angle_list.append(angle_)
        # middle
        angle_ = self._vector_2_angle(
            np.array([hand[0][0] - hand[10][0], hand[0][1] - hand[10][1]]),
            np.array([hand[11][0] - hand[12][0], hand[11][1] - hand[12][1]])
        )
        angle_list.append(angle_)
        # ring
        angle_ = self._vector_2_angle(
            np.array([hand[0][0] - hand[14][0], hand[0][1] - hand[14][1]]),
            np.array([hand[15][0] - hand[16][0], hand[15][1] - hand[16][1]])
        )
        angle_list.append(angle_)
        # pink
        angle_ = self._vector_2_angle(
            np.array([hand[0][0] - hand[18][0], hand[0][1] - hand[18][1]]),
            np.array([hand[19][0] - hand[20][0], hand[19][1] - hand[20][1]])
        )
        angle_list.append(angle_)
        return angle_list

    def _finger_status(self, lmList):
        fingerList = []
        originx, originy = lmList[0]
        keypoint_list = [[5, 4], [6, 8], [10, 12], [14, 16], [18, 20]]
        for point in keypoint_list:
            x1, y1 = lmList[point[0]]
            x2, y2 = lmList[point[1]]
            if np.hypot(x2 - originx, y2 - originy) > np.hypot(x1 - originx, y1 - originy):
                fingerList.append(True)
            else:
                fingerList.append(False)

        return fingerList

    def _classify(self, hand):
        thr_angle = 65.
        thr_angle_thumb = 30.
        thr_angle_s = 49.
        gesture_int = -1

        angle_list = self._hand_angle(hand)

        thumbOpen, firstOpen, secondOpen, thirdOpen, fourthOpen = self._finger_status(hand)
        # Number
        if (angle_list[0] > thr_angle_thumb) and (angle_list[1] > thr_angle) and (angle_list[2] > thr_angle) and (
                angle_list[3] > thr_angle) and (angle_list[4] > thr_angle) and \
                not firstOpen and not secondOpen and not thirdOpen and not fourthOpen:
            gesture_int = 0
        elif (angle_list[0] > thr_angle_thumb) and (angle_list[1] < thr_angle_s) and (angle_list[2] > thr_angle) and (
                angle_list[3] > thr_angle) and (angle_list[4] > thr_angle) and \
                firstOpen and not secondOpen and not thirdOpen and not fourthOpen:
            gesture_int = 1
        elif (angle_list[0] > thr_angle_thumb) and (angle_list[1] < thr_angle_s) and (angle_list[2] < thr_angle_s) and (
                angle_list[3] > thr_angle) and (angle_list[4] > thr_angle) and \
                not thumbOpen and firstOpen and secondOpen and not thirdOpen and not fourthOpen:
            gesture_int = 2
        elif (angle_list[0] > thr_angle_thumb) and (angle_list[1] < thr_angle_s) and (angle_list[2] < thr_angle_s) and (
                angle_list[3] < thr_angle_s) and (angle_list[4] > thr_angle) and \
                not thumbOpen and firstOpen and secondOpen and thirdOpen and not fourthOpen:
            gesture_int = 3
        elif (angle_list[0] > thr_angle_thumb) and (angle_list[1] < thr_angle_s) and (angle_list[2] < thr_angle_s) and (
                angle_list[3] < thr_angle_s) and (angle_list[4] < thr_angle) and \
                firstOpen and secondOpen and thirdOpen and fourthOpen:
            gesture_int = 4
        elif (angle_list[0] < thr_angle_s) and (angle_list[1] < thr_angle_s) and (angle_list[2] < thr_angle_s) and (
                angle_list[3] < thr_angle_s) and (angle_list[4] < thr_angle_s) and \
                thumbOpen and firstOpen and secondOpen and thirdOpen and fourthOpen:
            gesture_int = 5
        elif (angle_list[0] < thr_angle_s) and (angle_list[1] > thr_angle) and (angle_list[2] > thr_angle) and (
                angle_list[3] > thr_angle) and (angle_list[4] < thr_angle_s) and \
                thumbOpen and not firstOpen and not secondOpen and not thirdOpen and fourthOpen:
            gesture_int = 6
        elif (angle_list[0] < thr_angle_s) and (angle_list[1] < thr_angle) and (angle_list[2] > thr_angle) and (
                angle_list[3] > thr_angle) and (angle_list[4] > thr_angle_s) and \
                thumbOpen and firstOpen and not secondOpen and not thirdOpen and not fourthOpen:
            gesture_int = 7
        elif (angle_list[0] < thr_angle_s) and (angle_list[1] < thr_angle) and (angle_list[2] < thr_angle) and (
                angle_list[3] > thr_angle) and (angle_list[4] > thr_angle_s) and \
                thumbOpen and firstOpen and secondOpen and not thirdOpen and not fourthOpen:
            gesture_int = 8
        elif (angle_list[0] < thr_angle_s) and (angle_list[1] < thr_angle) and (angle_list[2] < thr_angle) and (
                angle_list[3] < thr_angle) and (angle_list[4] > thr_angle_s) and \
                thumbOpen and firstOpen and secondOpen and thirdOpen and not fourthOpen:
            gesture_int = 9
        return gesture_int

    def classify(self, landmarks):
        hand = landmarks[:21, :2]
        gesture = self._classify(hand)
        return gesture

gc = GestureClassification()

SINGLE_HAND_DATA_TEMPLATE = {"visible": False, "pos_u": 0.0, "pos_v": 0.0, "gesture": -1}


def evaluate(frame: cv.typing.MatLike):
    # Run Model
    palms = palm_detector.infer(frame)
    hands = np.empty(shape=(0, 132))
    for palm in palms:
        handpose = handpose_detector.infer(frame, palm)
        if handpose is not None:
            hands = np.vstack((hands, handpose))
    
    # Prepare Output
    debug_frame = frame.copy()
    debug_text = []
    hand_data = [SINGLE_HAND_DATA_TEMPLATE.copy(), SINGLE_HAND_DATA_TEMPLATE.copy()]
    for handpose in hands:
        conf = handpose[-1]
        bbox = handpose[0:4].astype(np.int32)
        bbox_center_uv = ( 
                          (bbox[0] + bbox[2]) / (2 * frame.shape[1]) , 
                          (bbox[1] + bbox[3]) / (2 * frame.shape[0]) 
                          )
        handedness = handpose[-2]
        if handedness <= 0.5:
            handedness_text = 'Left'
        else:
            handedness_text = 'Right'
        landmarks_screen = handpose[4:67].reshape(21, 3).astype(np.int32)
        landmarks_word = handpose[67:130].reshape(21, 3)

        gesture = gc.classify(landmarks_screen)
        
        hand_idx = 0 if handedness_text == 'Left' else 1
        hand_data[hand_idx]["visible"] = True
        hand_data[hand_idx]["pos_u"] = 1 - bbox_center_uv[0] # Flip U for screen mirroring
        hand_data[hand_idx]["pos_v"] = bbox_center_uv[1]
        hand_data[hand_idx]["gesture"] = gesture
        
        # Debug Frame
        # bounding box
        cv.rectangle(debug_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 2)
        if handedness_text == 'Left':
            debug_text.append(f"Left")
            debug_text.append(f'Pos: {1 - bbox_center_uv[0]:.2f}, {bbox_center_uv[1]:.2f}')
            debug_text.append(f'Gesture: {gesture}')
            
    cv.flip(debug_frame, 1, debug_frame)
    debug_text = '\n'.join(debug_text)
    debug_frame = put_text(debug_frame, debug_text, start_position=(10, 30))

    
    return (hand_data, debug_frame)

def put_text(frame, text, start_position=(10, 30), vertical_gap=30, color=(0, 255, 0), font_scale=1):
    vertical_gap *= font_scale
    text_lines = text.split('\n')
    for i, line in enumerate(text_lines):
        position = (start_position[0], start_position[1] + i * vertical_gap)
        cv.putText(
            frame,
            line,
            position,
            cv.FONT_HERSHEY_SIMPLEX,
            font_scale,
            color,
            2,
        )
    return frame