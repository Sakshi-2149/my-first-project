import pygame
import sys
import time
from collections import deque
import heapq

# Initialize pygame
pygame.init()

# Screen settings
CELL_SIZE = 40
COLS, ROWS = 10, 10
ANALYSIS_HEIGHT = 150
WIDTH, HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE + ANALYSIS_HEIGHT
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pacman AI Search Algorithms")

# Fonts
font = pygame.font.SysFont("Arial", 20)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (50, 50, 255)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)

# Maze layout (1 = wall, 0 = path)
maze = [
    [0,0,1,0,0,0,1,0,0,0],
    [1,0,1,0,1,0,1,0,1,0],
    [0,0,0,0,1,0,0,0,1,0],
    [0,1,1,0,1,1,1,0,1,0],
    [0,1,0,0,0,0,0,0,1,0],
    [0,1,0,1,1,1,0,1,1,0],
    [0,0,0,1,0,0,0,0,0,0],
    [1,1,0,1,0,1,1,1,1,0],
    [0,0,0,0,0,0,0,0,1,0],
    [0,1,1,1,1,1,1,0,0,0],
]

start = (0, 0)
goal = (9, 9)

# Scrollable analysis lines
scroll_lines = []

# Draw maze
def draw_maze(path=[]):
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if maze[y][x] == 1:
                pygame.draw.rect(screen, BLUE, rect)
            else:
                pygame.draw.rect(screen, WHITE, rect)
                pygame.draw.rect(screen, BLACK, rect, 1)

    # Start and goal
    pygame.draw.rect(screen, GREEN, (start[0]*CELL_SIZE, start[1]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(screen, RED, (goal[0]*CELL_SIZE, goal[1]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Path visualization
    for (x, y) in path:
        pygame.draw.circle(screen, YELLOW, (x*CELL_SIZE+CELL_SIZE//2, y*CELL_SIZE+CELL_SIZE//2), CELL_SIZE//4)

# Draw analysis box (scrollable)
def draw_analysis():
    pygame.draw.rect(screen, GRAY, (0, HEIGHT-ANALYSIS_HEIGHT, WIDTH, ANALYSIS_HEIGHT))
    y_text = HEIGHT - ANALYSIS_HEIGHT + 5
    max_lines = ANALYSIS_HEIGHT // 25
    lines_to_show = scroll_lines[-max_lines:]
    for line in lines_to_show:
        text_surface = font.render(line, True, BLACK)
        screen.blit(text_surface, (10, y_text))
        y_text += 25

# Get neighbors
def get_neighbors(node):
    x, y = node
    moves = [(0,1),(1,0),(-1,0),(0,-1)]
    neighbors = []
    for dx, dy in moves:
        nx, ny = x+dx, y+dy
        if 0 <= nx < COLS and 0 <= ny < ROWS and maze[ny][nx] == 0:
            neighbors.append((nx, ny))
    return neighbors

# Algorithms
def bfs(start, goal):
    queue = deque([[start]])
    visited = set()
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node == goal:
            return path
        if node not in visited:
            visited.add(node)
            for neighbor in get_neighbors(node):
                queue.append(path + [neighbor])
    return []

def dfs(start, goal):
    stack = [[start]]
    visited = set()
    while stack:
        path = stack.pop()
        node = path[-1]
        if node == goal:
            return path
        if node not in visited:
            visited.add(node)
            for neighbor in get_neighbors(node):
                stack.append(path + [neighbor])
    return []

def ucs(start, goal):
    pq = [(0, [start])]
    visited = set()
    while pq:
        cost, path = heapq.heappop(pq)
        node = path[-1]
        if node == goal:
            return path
        if node not in visited:
            visited.add(node)
            for neighbor in get_neighbors(node):
                heapq.heappush(pq, (cost+1, path + [neighbor]))
    return []

def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def astar(start, goal):
    pq = [(0, [start])]
    visited = set()
    while pq:
        _, path = heapq.heappop(pq)
        node = path[-1]
        if node == goal:
            return path
        if node not in visited:
            visited.add(node)
            for neighbor in get_neighbors(node):
                heapq.heappush(pq, (len(path)+heuristic(neighbor, goal), path + [neighbor]))
    return []

# Run all algorithms and measure time
def run_all_algorithms():
    results = {}
    algorithms = {"DFS": dfs, "BFS": bfs, "UCS": ucs, "A*": astar}
    for name, algo in algorithms.items():
        start_time = time.time()
        path = algo(start, goal)
        elapsed = round((time.time() - start_time)*1000, 3)
        results[name] = {"path": path, "time": elapsed}
        scroll_lines.append(f"{name}: {elapsed} ms, Steps: {len(path)}")
    return results

# Animate Pacman
def animate_path(path):
    for step in path:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        screen.fill(BLACK)
        draw_maze(path[:path.index(step)+1])
        pygame.draw.circle(screen, YELLOW, (step[0]*CELL_SIZE+CELL_SIZE//2, step[1]*CELL_SIZE+CELL_SIZE//2), CELL_SIZE//3)
        draw_analysis()
        pygame.display.update()
        time.sleep(0.2)

# Main
def run_game():
    results = run_all_algorithms()
    animate_path(results["BFS"]["path"])  # Animate BFS for demo
    # Keep window open
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

if __name__ == "__main__":
    run_game()
