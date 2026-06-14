import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import numpy as np
from vision_module import VisionNerve
from control_module import MotorCortex

def main():
    print("Initiating Spark of Zeus Base Station...")
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Spark of Zeus: Mission Control")
    font = pygame.font.SysFont("monospace", 16, bold=True)
    large_font = pygame.font.SysFont("monospace", 32, bold=True)
    clock = pygame.time.Clock()

    # Initialize Biological Modules
    eyes = VisionNerve()
    muscles = MotorCortex()
    
    print("IGNITION: Handshake Initiated.")
    eyes.start()
    muscles.start()
    
    running = True
    speed = 100

    while running:
        current_ticks = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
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
        
        # MISSION CONTROL SCREEN
        frame = eyes.get_frame()
        if frame is not None:
            surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
            screen.blit(surface, (0, 0))
        else:
            screen.fill((20, 20, 20))
            text = font.render("ACQUIRING FPV FEED...", True, (255, 69, 0))
            screen.blit(text, (220, 230))

        # HUD Overlay
        action = muscles.state["I"] or "IDLE"
        pulse = (pygame.time.get_ticks() // 500) % 2
        pulse_char = "⚡" if pulse else "  "
        
        # Background bars for HUD
        pygame.draw.rect(screen, (0, 0, 0, 150), (0, 0, 640, 70))
        
        screen.blit(font.render(f"FPV STATUS: ACTIVE {pulse_char}", True, (0, 255, 0)), (10, 10))
        screen.blit(font.render(f"FPV  FPS : {eyes.fps}", True, (0, 255, 255) if eyes.fps > 10 else (255, 0, 0)), (10, 35))
        screen.blit(font.render(f"MISSION CMD: {action.upper()}", True, (255, 215, 0)), (400, 10))
        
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
