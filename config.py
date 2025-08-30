# Game Configuration Settings
class Config:
    # Window settings
    WINDOW_WIDTH = 1280
    WINDOW_HEIGHT = 720
    WINDOW_TITLE = "Mario's Adventure"
    FPS = 60

    # Player settings
    PLAYER_SPEED = 200
    PLAYER_JUMP_FORCE = 400
    PLAYER_GRAVITY = 800
    PLAYER_SIZE = (32, 32)

    # Physics settings
    GRAVITY = 800
    TERMINAL_VELOCITY = 600

    # Level settings
    TILE_SIZE = 32
    LEVEL_WIDTH = 40
    LEVEL_HEIGHT = 20

    # Colors
    SKY_BLUE = (107, 140, 255)
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)

    # Game mechanics
    COIN_VALUE = 100
    INITIAL_LIVES = 3
    TIME_LIMIT = 300  # seconds

    # Camera settings
    CAMERA_SMOOTHING = 0.1
    CAMERA_DEADZONE = 100
