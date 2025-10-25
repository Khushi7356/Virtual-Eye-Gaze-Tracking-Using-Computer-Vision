import cv2
import mediapipe as mp
import pyautogui
import wmi
import time

# Function to set brightness
def set_brightness(level):
    brightness = wmi.WMI(namespace='wmi')
    methods = brightness.WmiMonitorBrightnessMethods()[0]
    methods.WmiSetBrightness(level, 0)

def control_mouse_with_eyes():
    cam = cv2.VideoCapture(0)
    face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
    screen_w, screen_h = pyautogui.size()
    left_blink_count = 0
    right_blink_count = 0
    last_blink_time = 0
    last_eye_y = None
    eyes_closed_start_time = None

    while True:
        _, frame = cam.read()
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        output = face_mesh.process(rgb_frame)
        landmark_points = output.multi_face_landmarks
        frame_h, frame_w, _ = frame.shape

        if landmark_points:
            landmarks = landmark_points[0].landmark
            for id, landmark in enumerate(landmarks[474:478]):
                x = int(landmark.x * frame_w)
                y = int(landmark.y * frame_h)
                cv2.circle(frame, (x, y), 3, (0, 255, 0))
                if id == 1:
                    screen_x = screen_w * landmark.x
                    screen_y = screen_h * landmark.y
                    pyautogui.moveTo(screen_x, screen_y)

            left = [landmarks[145], landmarks[159]]
            right = [landmarks[374], landmarks[386]]

            for landmark in left + right:
                x = int(landmark.x * frame_w)
                y = int(landmark.y * frame_h)
                cv2.circle(frame, (x, y), 3, (0, 255, 255))

            # Check if eyes are closed
            if (left[0].y - left[1].y) < 0.004 and (right[0].y - right[1].y) < 0.004:
                if eyes_closed_start_time is None:
                    eyes_closed_start_time = time.time()
                elif time.time() - eyes_closed_start_time > 5:
                    print("Eyes closed for 5 seconds. Exiting...")
                    break
            else:
                eyes_closed_start_time = None

            # Left eye blink detection
            if (left[0].y - left[1].y) < 0.004:
                current_time = time.time()
                if current_time - last_blink_time < 0.8:
                    left_blink_count += 1
                else:
                    left_blink_count = 1
                last_blink_time = current_time

                if left_blink_count == 1:
                    pyautogui.click()  # Single left blink triggers a left-click
                    pyautogui.sleep(1)
                elif left_blink_count == 2:
                    pyautogui.doubleClick()  # Double left blink triggers a double-click
                    left_blink_count = 0

            # Right eye blink detection
            if (right[0].y - right[1].y) < 0.004:
                current_time = time.time()
                if current_time - last_blink_time < 0.8:
                    right_blink_count += 1
                else:
                    right_blink_count = 1
                last_blink_time = current_time

                if right_blink_count == 1:
                    pyautogui.rightClick()  # Single right blink triggers a right-click
                    pyautogui.sleep(1)
                    right_blink_count = 0

            # Scroll based on vertical eye movement
            if last_eye_y is not None:
                eye_y = int(landmarks[1].y * frame_h)
                delta_y = eye_y - last_eye_y
                if abs(delta_y) > 10:
                    if delta_y > 0:
                        pyautogui.scroll(-10)  # Scroll down
                    else:
                        pyautogui.scroll(10)  # Scroll up
                last_eye_y = eye_y
            else:
                last_eye_y = int(landmarks[1].y * frame_h)

        cv2.imshow('Eye Controlled Mouse', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()

def main():
    set_brightness(70)  # Set brightness to 70
    control_mouse_with_eyes()

if __name__ == "__main__":
    main()