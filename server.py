import asyncio
import websockets
import json
import base64
import cv2
import numpy as np
import mediapipe as mp
import time
import os
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


MODEL_PATH = os.getenv('MODEL_PATH', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_landmarker.task'))
HOST = "localhost"
PORT = 8765


base_options = python.BaseOptions(model_asset_path=MODEL_PATH)


options = vision.HandLandmarkerOptions(
    base_options=base_options, 
    num_hands=2,
    running_mode=vision.RunningMode.VIDEO
)
detector = vision.HandLandmarker.create_from_options(options)


def detect_ok(hand):
    
    thumb_tip = hand[4]
    index_tip = hand[8]
    dx = thumb_tip["x"] - index_tip["x"]
    dy = thumb_tip["y"] - index_tip["y"]
    dz = thumb_tip["z"] - index_tip["z"]
    distance = (dx * dx + dy * dy + dz * dz) ** 0.5
    return distance < 0.06

def detect_half_heart(hand):

    thumb_down = hand[4]["y"] > hand[2]["y"]


    def finger_straight(tip, mcp):
        return hand[tip]["y"] < hand[mcp]["y"]

    index_straight  = finger_straight(8, 5)    # 食指
    middle_straight = finger_straight(12, 9)   # 中指
    ring_straight   = finger_straight(16, 13)  # 无名指
    pinky_straight  = finger_straight(20, 17)  # 小指
    all_straight = index_straight and middle_straight and ring_straight and pinky_straight


    fingertip_xs = [hand[8]["x"], hand[12]["x"], hand[16]["x"], hand[20]["x"]]
    x_spread = max(fingertip_xs) - min(fingertip_xs)
    fingers_together = x_spread < 0.12

    return thumb_down and all_straight and fingers_together


def detect_gesture(hands, handedness_list=None):

    if len(hands) == 1 and detect_half_heart(hands[0]):
        label = "Unknown"
        if handedness_list:
            cats = handedness_list[0]
            if cats: label = cats[0].get("category_name", "Unknown")
        return "heart_half", label
    if any(detect_ok(h) for h in hands):
        return "ok", None
    return "none", None

async def process_frame(websocket):
    print(f"前端已连接 WebSocket: {websocket.remote_address}")
    try:
        async for message in websocket:
            try:
                
                timestamp_ms = int(time.time() * 1000)
                mp_image = None

                if isinstance(message, bytes):
                    
                    if len(message) < 8:
                        continue 
                    
                    width = int.from_bytes(message[0:4], 'little')
                    height = int.from_bytes(message[4:8], 'little')
                    expected_length = 8 + width * height * 4
                    
                    if len(message) != expected_length:
                        print("警告：接收到的二进制数据长度与宽高不匹配")
                        continue

                    rgba = np.frombuffer(message[8:], dtype=np.uint8).reshape((height, width, 4))
                    rgb_image = np.ascontiguousarray(rgba[::-1, :, :3])
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
                    
                else:
                    
                    if "," not in message:
                        continue
                        
                    img_data = message.split(',')[1]
                    img_bytes = base64.b64decode(img_data)
                    np_arr = np.frombuffer(img_bytes, np.uint8)
                    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

                    if img is None:
                        continue

                    rgb_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

                if mp_image is None:
                    continue

                
                detection_result = await asyncio.to_thread(
                    detector.detect_for_video, mp_image, timestamp_ms
                )

                
                landmarks_data = []
                handedness_data = []

                if detection_result.hand_landmarks:
                    for hand_landmarks in detection_result.hand_landmarks:
                        hand = [{"x": lm.x, "y": lm.y, "z": lm.z} for lm in hand_landmarks]
                        landmarks_data.append(hand)

                if detection_result.handedness:
                    for cats in detection_result.handedness:
                        hand_h = []
                        for c in cats:
                            hand_h.append({"category_name": c.category_name, "score": c.score})
                        handedness_data.append(hand_h)

                
                gesture, gesture_hand = detect_gesture(landmarks_data, handedness_data)
                await websocket.send(json.dumps({
                    "hands": landmarks_data,
                    "handedness": handedness_data,
                    "gesture": gesture,
                    "gesture_hand": gesture_hand
                }))

            except Exception as e:
                
                print(f"处理单帧数据时发生错误: {e}")

    except websockets.exceptions.ConnectionClosed:
        print(f"前端已断开连接: {websocket.remote_address}")

async def main():
    async with websockets.serve(process_frame, HOST, PORT):
        print(f"Python 手势识别服务已启动，正在监听 ws://{HOST}:{PORT} ...")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())