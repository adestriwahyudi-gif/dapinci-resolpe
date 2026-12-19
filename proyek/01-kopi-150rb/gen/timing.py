# timing.py - shot table of the final cut, timed to adez's ElevenLabs Indonesian narration (narasi_id.wav starts at
# frame 0 of shot A). Frames at 30 fps; each shot file's N must equal its length here (build_all checks it).
FPS = 30
SHOTS = [  # name, global start frame, length
    ('A', 0, 342), ('B', 342, 356), ('C', 698, 151), ('D', 849, 274), ('E', 1123, 115), ('E2', 1238, 196),
    ('F', 1434, 438), ('G', 1872, 165), ('H', 2037, 81), ('I', 2118, 132)]
TOTAL = SHOTS[-1][1] + SHOTS[-1][2]  # 2250 frames = 75.0 s
assert all(a[1] + a[2] == b[1] for a, b in zip(SHOTS, SHOTS[1:]))
