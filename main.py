import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import numpy as np
from vision_module import VisionNerve
from control_module import MotorCortex

def main():
    print("Initiating Sparky Zeus Base Station...")
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Sparky Zeus: Mission Control")
    font = pygame.font.SysFont("monospace", 16, bold=True)
    large_font = pygame.font.SysFont("monospace", 32, bold=True)
    clock = pygame.time.Clock()

    # Initialize Biological Modules
    eyes = VisionNerve()
    muscles = MotorCortex()
    
    # APP STATE
    # stage 0: Ignition (Connect/Play)
    # stage 0.5: Initializing (Handshake Buffer)
    # stage 1: Mission (Active Control)
    app_stage = 0
    ignition_time = 0
    running = True
    speed = 100

    while running:
        current_ticks = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # STAGE 0: IGNITION LOGIC
            if app_stage == 0:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # Check if 'PLAY' button clicked (centered box)
                    if 220 <= mouse_pos[0] <= 420 and 300 <= mouse_pos[1] <= 360:
                        print("IGNITION: Handshake Initiated.")
                        eyes.start()
                        muscles.start()
                        app_stage = 0.5
                        ignition_time = current_ticks

            # STAGE 0.5: AUTO-TRANSITION AFTER 1 SEC
            elif app_stage == 0.5:
                if current_ticks - ignition_time > 1000:
                    app_stage = 1
            
            # STAGE 1: MISSION LOGIC
            elif app_stage == 1:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        print("MISSION: Aborted by User. Returning to Menu.")
                        eyes.stop()
                        muscles.stop()
                        app_stage = 0
                    # Core Locomotion (WASD)
                    elif event.key == pygame.K_w or event.key == pygame.K_UP:
                        muscles.send_action("forward")
                    elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                        muscles.send_action("backward")
                    elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                        muscles.send_action("move left")
                    elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                        muscles.send_action("move right")
                    # Core Rotation (Q/E)
                    elif event.key == pygame.K_q:
                        muscles.send_action("turn left")
                    elif event.key == pygame.K_e:
                        muscles.send_action("turn right")
                        
                elif event.type == pygame.KEYUP:
                    if event.key in (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d, 
                                     pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                                     pygame.K_q, pygame.K_e):
                        muscles.trigger_stop()

        # --- RENDER PIPELINE ---
        
        if app_stage == 0:
            # IGNITION SCREEN
            screen.fill((10, 10, 10))
            
            # Draw Title
            title_text = large_font.render("SPARKY ZEUS", True, (255, 69, 0))
            screen.blit(title_text, (210, 150))
            
            # Draw Play Button
            btn_color = (255, 69, 0) if 220 <= mouse_pos[0] <= 420 and 300 <= mouse_pos[1] <= 360 else (100, 30, 0)
            pygame.draw.rect(screen, btn_color, (220, 300, 200, 60), border_radius=10)
            play_text = font.render("▶ START MISSION", True, (255, 255, 255))
            screen.blit(play_text, (245, 320))
            
            hint_text = font.render("Ensure connected to Zeus_Car Wi-Fi", True, (60, 60, 60))
            screen.blit(hint_text, (160, 400))

        elif app_stage == 0.5:
            # INITIALIZING SCREEN
            screen.fill((10, 10, 10))
            
            # Simple Spinner Logic
            angle = (current_ticks // 5) % 360
            pygame.draw.arc(screen, (255, 69, 0), (290, 210, 60, 60), 0, 3.14, 5)
            
            load_text = font.render("PRIMING HARDWARE BUFFERS...", True, (255, 69, 0))
            screen.blit(load_text, (200, 300))

        elif app_stage == 1:
            # MISSION CONTROL SCREEN
            frame = eyes.get_frame()
            if frame is not None and eyes.is_connected:
                surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
                screen.blit(surface, (0, 0))
            else:
                screen.fill((20, 20, 20))
                text = font.render("ACQUIRING FPV FEED...", True, (255, 69, 0))
                screen.blit(text, (220, 230))

            # HUD Overlay
            motor_color = (0, 255, 0) if muscles.is_connected else (255, 0, 0)
            action = muscles.state["I"] or "IDLE"
            pulse = (pygame.time.get_ticks() // 500) % 2
            pulse_char = "⚡" if pulse else "  "
            
            # Background bars for HUD
            pygame.draw.rect(screen, (0, 0, 0, 150), (0, 0, 640, 85))
            
            screen.blit(font.render(f"CTRL LINK: {'ACTIVE ' + pulse_char if muscles.is_connected else 'DOWN'}", True, motor_color), (10, 10))
            screen.blit(font.render(f"FPV  FPS : {eyes.fps}", True, (0, 255, 255) if eyes.fps > 10 else (255, 0, 0)), (10, 35))
            screen.blit(font.render(f"MISSION CMD: {action.upper()}", True, (255, 215, 0)), (10, 60))
            
            # Small exit hint
            exit_hint = font.render("ESC to QUIT", True, (100, 100, 100))
            screen.blit(exit_hint, (520, 10))

        pygame.display.flip()
        clock.tick(30)

    print("Shutting down...")
    eyes.stop()
    muscles.stop()
    pygame.quit()

if __name__ == "__main__":
    main()
