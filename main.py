import pygame
import numpy as np
from math import sqrt

WIDTH, HEIGHT = 800, 800
CENTER = np.array([WIDTH // 2, HEIGHT // 2])
FPS = 60
dt = 86400  # 초

# 상수 / 초기 조건
G = 6.6743015e-11  # 중력 상수
mass = 1.5
M = mass*1.98855e30  # 태양 질량
AU = 1.495978707e11  # 천문단위
SCALE = 100 / AU  # 1 AU = 1.5e11 m -> 100 px
initial_pos = np.array([AU, 0.0])  # x축 위에서 시작
initial_vel = np.array([0.0, 29780.0*sqrt(mass)])  # y축 방향 속도

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("케플러 법칙 시뮬레이션")
font_name = 'Gulim' # "Pretendard Semibold"
font = pygame.font.SysFont(font_name, 16)


pos = initial_pos.copy()
vel = initial_vel.copy()
trajectory = []  # 궤도
area_list = []
area_interval = 10  # 면적 계산 기간
prev_area_pos = pos.copy()
time_elapsed = 0
last_periapsis_time = 0
orbital_period = None
periapsis_detected = False
ecc = 0

BLACK, WHITE, RED, BLUE, GREEN, GRAY = \
    (0, 0, 0), (255, 255, 255), (255, 0, 0),  \
    (0, 0, 255), (0, 255, 0), (128, 128, 128)


def draw_text(text, x, y, color=WHITE):
    screen.blit(font.render(text, True, color), (x, y))


def compute_area(p1, p2):
    return abs(np.cross(p1 - CENTER, p2 - CENTER)) / 2  * 10**-8


def compute_e(r, v):
    r_norm = np.linalg.norm(r)
    h = np.cross(np.append(r, 0), np.append(v, 0))[2]
    e_vec = (
            np.cross(np.append(v, 0), [0, 0, h])[:2] / (G * M)
        ) - (r / r_norm)
    return np.linalg.norm(e_vec)


def km_per_s(v_m_s):
    return np.linalg.norm(v_m_s) / 1000

running = True
clock = pygame.time.Clock()

while running:
    # 성능 개선
    if len(trajectory) > 2500:
        del trajectory[0]
    if len(area_list) > 1500:
        del area_list[0]
        time_elapsed = 0

    clock.tick(FPS)
    time_elapsed += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 중력 계산
    r = pos
    distance = np.linalg.norm(r)
    acc = -G * M * r / distance**3
    vel += acc * dt
    pos += vel * dt
    trajectory.append(pos.copy())

    if not periapsis_detected and np.dot(r, vel) >= 0:
        last_periapsis_time = time_elapsed
        periapsis_detected = True
    elif periapsis_detected and np.dot(r, vel) <= 0:
        orbital_period = (time_elapsed - last_periapsis_time) / dt
        periapsis_detected = False

    # 면적 속도 계산
    if int(time_elapsed // (area_interval * dt)) > len(area_list):
        area = compute_area(prev_area_pos * SCALE + CENTER, pos * SCALE + CENTER)
        area_list.append(area)
        prev_area_pos = pos.copy()

    ecc = max(ecc, compute_e(pos, vel))
    screen.fill(BLACK)

    # 궤도 표시
    if len(trajectory) > 2:
        for i in range(1, len(trajectory)):
            pygame.draw.line(
                screen,
                GRAY,
                trajectory[i - 1] * SCALE + CENTER,
                trajectory[i] * SCALE + CENTER,
                1,
            )

    # 태양
    pygame.draw.circle(screen, RED, CENTER, 8)

    # 지구
    planet = pos * SCALE + CENTER
    pygame.draw.circle(screen, BLUE, planet.astype(int), 6)

    # 면적 표시
    if len(area_list) >= 1:
        pygame.draw.polygon(
            screen,
            GREEN,
            [prev_area_pos * SCALE + CENTER, planet, CENTER],
            width=1,
        )

    # 정보 표시
    draw_text(f"속도: {km_per_s(vel):.2f} km/s", 10, 10)
    draw_text(f"이심률: {ecc:.4f}", 10, 30)
    draw_text(
            f"긴반지름: {(np.max(trajectory, 0)[0]-np.min(trajectory, 0)[0])/2/AU:.3f} AU",
            10, 110
        )
    if orbital_period:
        draw_text(f"주기: {orbital_period:.2f} 일", 10, 50)
    if len(area_list) >= 1:
        area_km2 = area_list[-1] / (SCALE**2) / 1e6
        draw_text(f"면적 속도: {area_km2 / (area_interval * 86400):.3f} km²/s", 10, 70)
        draw_text(
            f"평균 면적 속도: {np.average(area_list)/ (SCALE**2 * 1e6 * area_interval * 86400):.3f} km²/s",
            10, 90
        )

    pygame.display.flip()

pygame.quit()
