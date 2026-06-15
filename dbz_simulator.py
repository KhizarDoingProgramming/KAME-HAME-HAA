import os
import sys
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import pygame
import random
import time
import math

# --- FORCE WORKING DIRECTORY ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(SCRIPT_DIR)

def load_clean_asset(filename):
    img = cv2.imread(filename, cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"❌ Missing required file: {filename}")
        sys.exit(1)
    if img.shape[2] < 4:
        b, g, r = cv2.split(img)
        img = cv2.merge([b, g, r, np.ones_like(b) * 255])
    return img

# Load only hair now
img_hair = load_clean_asset("hairs.png")         

# --- AUDIO ---
pygame.mixer.init()
pygame.mixer.set_num_channels(4)
ch_charge = pygame.mixer.Channel(0)
ch_fire = pygame.mixer.Channel(1)

try:
    s_charge = pygame.mixer.Sound("kamehameha_charge.mp3")
    s_fire = pygame.mixer.Sound("kamehameha_release.mp3")
except:
    s_charge = s_fire = None

# --- FAST IMAGE COMPOSITING ---
def overlay_transparent(bg, overlay, x, y, tw, th, angle=0):
    if overlay is None or tw <= 0 or th <= 0: return bg
    over = cv2.resize(overlay, (int(tw), int(th)), interpolation=cv2.INTER_LINEAR)
    if angle != 0:
        M = cv2.getRotationMatrix2D((tw // 2, th // 2), angle, 1.0)
        over = cv2.warpAffine(over, M, (int(tw), int(th)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0,0))
    
    h_o, w_o, _ = over.shape
    h_b, w_b, _ = bg.shape
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(w_b, x + w_o), min(h_b, y + h_o)
    ox1, oy1 = max(0, -x), max(0, -y)
    ox2, oy2 = ox1 + (x2 - x1), oy1 + (y2 - y1)
    if x1 >= x2 or y1 >= y2: return bg
    
    crop = over[oy1:oy2, ox1:ox2]
    alpha = cv2.merge([crop[:,:,3]/255.0]*3)
    bg[y1:y2, x1:x2] = (1.0 - alpha) * bg[y1:y2, x1:x2] + alpha * crop[:,:,:3]
    return bg

# --- MEDIAPIPE INITIALIZATION ---
base_hands = python.BaseOptions(model_asset_path='hand_landmarker.task')
detector_hands = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=base_hands, num_hands=2))
base_face = python.BaseOptions(model_asset_path='face_landmarker.task')
detector_face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=base_face))

# --- SYSTEM STATES ---
# 0 = Normal SSJ, 1 = Charging Energy Sphere, 2 = Screentime Blast Waves
STATE_SSJ = 0
STATE_CHARGING = 1
STATE_FIRING = 2

state = STATE_SSJ
charge_radius = 15
beam_frames = 0

cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    res_hands = detector_hands.detect(mp_img)
    res_face = detector_face.detect(mp_img)
    
    w_dist, h_cx, h_cy = 0, w//2, h//2
    f_track = False
    f_cx, f_cy, f_w, f_ang, forehead_y = w//2, h//2, 160, 0, h//3

    # --- 1. TRACKING ENGINE ---
    if res_face.face_landmarks:
        f_track = True
        lm = res_face.face_landmarks[0]
        tx, ty = int(lm[10].x*w), int(lm[10].y*h)   
        bx, by = int(lm[152].x*w), int(lm[152].y*h) 
        lx, ly = int(lm[234].x*w), int(lm[234].y*h) 
        rx, ry = int(lm[454].x*w), int(lm[454].y*h) 
        f_cx, f_cy = (lx + rx) // 2, (ty + by) // 2
        forehead_y = ty
        f_w = int(np.sqrt((lx - rx)**2 + (ly - ry)**2) * 1.55) 
        f_ang = np.degrees(np.arctan2(ry - ly, rx - lx))

    if res_hands.hand_landmarks and len(res_hands.hand_landmarks) == 2:
        h1, h2 = res_hands.hand_landmarks[0][0], res_hands.hand_landmarks[1][0]
        hx1, hy1 = int(h1.x*w), int(h1.y*h)
        hx2, hy2 = int(h2.x*w), int(h2.y*h)
        h_cx, h_cy = (hx1 + hx2) // 2, (hy1 + hy2) // 2
        w_dist = np.sqrt((hx1 - hx2)**2 + (hy1 - hy2)**2)

    # --- 2. PIPELINE EFFECTS ---

    # Render Hair Tracks Flawlessly
    if f_track:
        hw = int(f_w * 1.35)
        hh = int(hw * 0.95)
        overlay_transparent(frame, img_hair, f_cx - (hw // 2), forehead_y - int(hh * 0.74), hw, hh, -f_ang)

    # Stance Checking (Trigger Core Charge)
    if state == STATE_SSJ and 0 < w_dist < 100:
        state = STATE_CHARGING
        charge_radius = 15
        if s_charge: ch_charge.play(s_charge)

    # CHARGING ANIMATION ENGINE
    if state == STATE_CHARGING:
        if 0 < w_dist < 180:
            # Drop down ambient background brightness
            dim_overlay = np.zeros_like(frame)
            cv2.circle(dim_overlay, (h_cx, h_cy), int(charge_radius * 3.5), (35, 15, 5), -1)
            dim_overlay = cv2.GaussianBlur(dim_overlay, (51, 51), 0)
            frame = cv2.addWeighted(frame, 0.45, dim_overlay, 0.55, 0)

            # Frame Rumble
            rumble = int(charge_radius // 15)
            if rumble > 0:
                frame = cv2.warpAffine(frame, np.float32([[1,0,random.randint(-rumble, rumble)], [0,1,random.randint(-rumble, rumble)]]), (w,h))

            # Pulse and Grow Core Sphere
            charge_radius = min(120, charge_radius + 2.5)
            flicker_r = int(charge_radius + random.randint(-5, 5))
            
            # Draw procedural composite blast layer
            cv2.circle(frame, (h_cx, h_cy), flicker_r, (255, 255, 255), -1)
            cv2.circle(frame, (h_cx, h_cy), int(flicker_r * 1.25), (255, 210, 80), 4)
            cv2.circle(frame, (h_cx, h_cy), int(flicker_r * 1.45), (255, 140, 30), 2)
        else:
            # Hands thrust outward -> EXECUTE KAMEHAMEHA
            if charge_radius >= 60: 
                state = STATE_FIRING
                beam_frames = 45
                ch_charge.stop()
                if s_fire: ch_fire.play(s_fire)
            else:
                state = STATE_SSJ
                ch_charge.stop()

    # DYNAMIC 3D PROCEDURAL BEAM GRAPHICS ENGINE ("HAAA!!!")
    if state == STATE_FIRING and beam_frames > 0:
        beam_frames -= 1
        
        # Heavy screen shake
        frame = cv2.warpAffine(frame, np.float32([[1,0,random.randint(-24,24)], [0,1,random.randint(-24,24)]]), (w,h))
        
        # White hot explosion frame exposure flash
        flash_intensity = max(0.0, (beam_frames / 45.0))
        cv2.addWeighted(frame, 0.5, np.full_like(frame, 255), 0.5 * flash_intensity, 0, dst=frame)
        
        # Draw Camera-Forward Concentric Energy Layers (Simulates 3D Perspective out of your hands)
        max_rings = 14
        for i in range(max_rings):
            # Scale rings exponentially out to screen boundaries based on current blast lifespan
            progress = (i / max_rings)
            ring_radius = int((w * 1.2) * progress * (1.2 - (beam_frames / 90.0)))
            
            if ring_radius > 10:
                # Core colors: Cyan blue fading outward into deep plasma blues
                thickness = int(6 + (progress * 15))
                color = (255, 255, 255) if progress < 0.25 else ((255, 240, 150) if progress < 0.6 else (255, 120, 30))
                
                # Blend circles down towards perspective focus point
                cv2.circle(frame, (h_cx, h_cy), ring_radius, color, thickness)
        
        # Draw Random Electric Arcs striking from center across screen space
        for _ in range(4):
            pts = [(h_cx, h_cy)]
            num_segments = 6
            for s in range(1, num_segments + 1):
                seg_prog = s / num_segments
                target_x = h_cx + int((random.choice([-1, 1]) * w * 0.8) * seg_prog)
                target_y = h_cy + int((random.choice([-1, 1]) * h * 0.8) * seg_prog)
                # Introduce jagged variance displacement
                pts.append((target_x + random.randint(-40, 40), target_y + random.randint(-40, 40)))
                
            for p in range(len(pts) - 1):
                cv2.line(frame, pts[p], pts[p+1], (255, 255, 255), 4)
                cv2.line(frame, pts[p], pts[p+1], (255, 200, 100), 2)

        if beam_frames == 0: 
            state = STATE_SSJ

    status_str = "SUPER SAIYAN" if state == STATE_SSJ else ("KA...ME...HA..." if state == STATE_CHARGING else "!!! HAAA !!!")
    cv2.putText(frame, f"STATUS: {status_str}", (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 245, 255), 2)
    
    cv2.imshow("DBZ Procedural 3D Vector Engine", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()