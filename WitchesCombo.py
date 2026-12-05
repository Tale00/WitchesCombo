
# [직접 제작 #1] 시작 — 모듈 가져오기
import tkinter
import random
import os
import sys
import time
# [직접 제작 #1] 끝
# [AI 제작] 시작
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
    try:
        sys.stdout = open(os.path.join(APP_DIR, "log.txt"), "w", encoding="utf-8", buffering=1)
        sys.stderr = sys.stdout
    except Exception:
        pass
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
import json
import math
try:
    import pygame
    pygame.mixer.init()
    pygame.mixer.set_num_channels(16)
    pygame.mixer.set_reserved(1)
    HAS_MIXER = True
except Exception:
    HAS_MIXER = False
try:
    import winsound
    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False
HAS_MCI = False
if not HAS_MIXER:
    try:
        import ctypes
        _mci_send = ctypes.windll.winmm.mciSendStringW
        HAS_MCI = True
    except Exception:
        HAS_MCI = False
mci_alias = {}
voice_alias = ""
def mci(command):
    buf = ctypes.create_unicode_buffer(128)
    code = _mci_send(command, buf, 128, 0)
    return code, buf.value
def mci_open(path):
    if path not in mci_alias:
        alias = "snd%d" % len(mci_alias)
        code, _ = mci('open "%s" type mpegvideo alias %s' % (path, alias))
        if code != 0:
            print("[소리 열기 실패]", path, "MCI 오류", code)
            alias = None
        mci_alias[path] = alias
    return mci_alias[path]
def mci_play(alias, volume):
    mci("setaudio %s volume to %d" % (alias, volume * 10))
    mci("play %s from 0" % alias)
COLS = 8
ROWS = 14
CELL_SIZE = 0
HIDPI = False
if HAS_PIL and sys.platform == "win32":
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
        HIDPI = True
    except Exception:
        HIDPI = False
root = tkinter.Tk()
UI_ZOOM = 1.0
if HIDPI:
    try:
        UI_ZOOM = max(1.0, root.winfo_fpixels("1i") / 96)
        root.tk.call("tk", "scaling", 96 / 72)
    except Exception:
        UI_ZOOM = 1.0
CELL_MAX = 96 if HIDPI else 72
BUBBLE_FONT = "나눔손글씨 다행체"
BUBBLE_FONT_EN = "Nanum DaHaengCe"
BUBBLE_COLOR = "#000000"
def load_font_files():
    try:
        import ctypes
        add_font = ctypes.windll.gdi32.AddFontResourceExW
    except (ImportError, AttributeError):
        return
    here = APP_DIR
    for folder in (here, os.path.join(here, "fonts")):
        if not os.path.isdir(folder):
            continue
        for file in os.listdir(folder):
            if file.lower().endswith((".ttf", ".otf")):
                add_font(os.path.join(folder, file), 0x10, 0)
def pick_bubble_font():
    import tkinter.font
    names = tkinter.font.families(root)
    for name in (BUBBLE_FONT, BUBBLE_FONT_EN):
        if name in names:
            print("[글꼴 사용]", name)
            return name
    print("[글꼴 없음] 게임 폴더에 나눔손글씨 다행체 파일(.ttf)을 넣어 주세요. 맑은 고딕으로 대신합니다.")
    return "맑은 고딕"
load_font_files()
FONT_BUBBLE = pick_bubble_font()
# [AI 제작] 끝
# [직접 제작 #2] 시작 — 글꼴 목록 확인
def pick_font(candidates, default):
    import tkinter.font
    names = tkinter.font.families(root)
    for f in candidates:
        if f in names:
            return f
    return default
FONT_NUM = pick_font(("Segoe UI", "Arial", "맑은 고딕"), "Arial")
FONT_TITLE = pick_font(("맑은 고딕", "Malgun Gothic", "Arial"), "Arial")
# [직접 제작 #2] 끝
# [AI 제작] 시작
if CELL_SIZE > 0:
    CELL = CELL_SIZE
else:
    CELL = int((root.winfo_screenheight() - 110 * UI_ZOOM) / (ROWS + 1.5))
    CELL = min(CELL, int((root.winfo_screenwidth() - 40 * UI_ZOOM) * 48 / 1280))
    CELL = max(32, min(CELL, CELL_MAX))
ART_DIR = os.path.join(APP_DIR, "art_cache")
BAKE = os.environ.get("MALFOY_BAKE") == "1"
def baked_cells():
    out = []
    try:
        for n in os.listdir(ART_DIR):
            if n.startswith("cell_") and os.path.isfile(os.path.join(ART_DIR, n, "done.txt")):
                out.append(int(n[5:]))
    except Exception:
        pass
    return sorted(out)
if not HAS_PIL and CELL_SIZE == 0:
    _cells = baked_cells()
    if _cells:
        _fit = [c for c in _cells if c <= CELL]
        CELL = _fit[-1] if _fit else _cells[0]
ART_CELL_DIR = os.path.join(ART_DIR, "cell_%d" % CELL)
USE_ART = not HAS_PIL and os.path.isfile(os.path.join(ART_CELL_DIR, "done.txt"))
if not HAS_PIL:
    print("[Pillow 없음]", "구워 둔 그림 사용 (칸 %d)" % CELL if USE_ART else "구워 둔 그림도 없어 단순한 배경으로 그림")
def bake(key, pil_img):
    if BAKE:
        os.makedirs(ART_CELL_DIR, exist_ok=True)
        pil_img.save(os.path.join(ART_CELL_DIR, key + ".png"))
    return ImageTk.PhotoImage(pil_img)
def baked(key):
    path = os.path.join(ART_CELL_DIR, key + ".png")
    if not os.path.isfile(path):
        return None
    try:
        return tkinter.PhotoImage(file=path)
    except Exception as err:
        print("[구운 그림 읽기 실패]", path, err)
        return None
SCALE = CELL / 48
def S(v):
    return int(v * SCALE)
BOARD_X = S(24)
BOARD_Y = S(24)
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL
BOARD_CX = BOARD_X + BOARD_W // 2
BOARD_CY = BOARD_Y + BOARD_H // 2
PANEL_X = BOARD_X + BOARD_W + S(24)
WIN_H = BOARD_Y * 2 + BOARD_H
WIN_W = WIN_H * 16 // 9
PANEL_W = WIN_W - PANEL_X - S(24)
PANEL_CX = PANEL_X + PANEL_W // 2
PANEL_TOP = BOARD_Y - S(4)
PANEL_BOTTOM = WIN_H - BOARD_Y + S(4)
FRAME_MS = 50
BORED_FRAMES = 8000 // FRAME_MS
FLASH_FRAMES = 8
DANGER_ROWS = 4
POPS_PER_LEVEL = 20
QUICK_POP_FRAMES = 2000 // FRAME_MS
FONT_KR = "맑은 고딕"
FONT_EN = FONT_NUM
# [AI 제작] 끝
# [직접 제작 #3] 시작 — 리스트로 데이터 담기 — 퀴즈(QUESTION 리스트), 바닥 칠하기(maze 2차원 리스트)
SHAPE_LINE = [
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2)],
]
SHAPE_BEND = [
    [(0, 0), (1, 0), (1, 1)],
    [(0, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (0, 1)],
    [(1, 0), (0, 1), (1, 1)],
]
SHAPE_TEE = [
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(0, 0), (0, 1), (1, 1), (0, 2)],
    [(1, 0), (0, 1), (1, 1), (1, 2)],
]
SHAPE_BOX = [
    [(0, 0), (1, 0), (0, 1), (1, 1)],
]
BLOCK_KINDS = "RGPY"
BLOCK_SHAPES = {"R": SHAPE_LINE, "G": SHAPE_BEND, "P": SHAPE_TEE, "Y": SHAPE_BOX}
BLOCK_SCORES = {"R": 50, "G": 30, "P": 100, "Y": 100}
# [직접 제작 #3] 끝
# [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
BLOCK_COLORS = {
    "R": ("#ffc0c0", "#f05a5a", "#a32424"),
    "G": ("#c9f5b0", "#6fd14a", "#2f8a1a"),
    "P": ("#e6c4ff", "#b06ee8", "#6a2fa3"),
    "Y": ("#fff3a8", "#f7d62e", "#a8890f"),
}
# [AI 제작] 끝
# [직접 제작 #4] 시작 — (이어서) 리스트로 데이터 담기 — 퀴즈(QUESTION 리스트), 바닥 칠하기(maze 2차원 리스트)
FROZEN = {"R": "r", "G": "g", "P": "p", "Y": "y"}
THAWED = {"r": "R", "g": "G", "p": "P", "y": "Y"}
ALL_CODES = "RGPYrgpyWBSsXM"
# [직접 제작 #4] 끝
# [AI 제작] 시작
COLOR_NAMES = {"R": "빨강", "G": "초록", "P": "보라", "Y": "노랑"}
SPECIAL_INFO = {
    "W": ("무지개 블록", "어느 색 모양에도 끼어 들어가 빈자리를 채워 준다"),
    "B": ("폭탄 블록", "바닥에 닿는 순간 주변 3×3칸을 한꺼번에 날린다"),
    "S": ("돌덩이", "모양에 못 들어간다. 바로 옆에서 두 번 터지면 부서진다"),
    "ice": ("얼어붙은 블록", "모양을 만들어도 안 터진다. 바로 옆에서 터지면 녹는다"),
    "X": ("선물 상자", "바로 옆에서 터지면 열린다. 아이템 · 점수 · 피버 중 하나"),
    "M": ("생쥐", "블록을 놓을 때마다 옆으로 도망간다. 바로 옆에서 터지면 잡힌다"),
}
STONE_BREAK_SCORE = 30
BOMB_SCORE = 20
BOX_SCORE = 150
MOUSE_SCORE = 300
MODES = [
    {"id": "basic", "name": "기본", "fall": 8, "levels": False, "time": None,
     "specials": {}, "unlocks": [], "events": False, "icons": "RGPY",
     "desc": ["정해진 모양을 맞춰 터뜨린다", "속도가 끝까지 일정하다", "특수 블록 · 이벤트 없음"]},
    {"id": "level", "name": "레벨 업", "fall": 8, "levels": True, "time": None,
     "specials": {}, "unlocks": [(2, "W", 0.07), (3, "B", 0.04), (4, "S", 0.08), (5, "ice", 0.08)],
     "events": True, "icons": "WBSr",
     "desc": ["%d개마다 레벨이 오른다" % POPS_PER_LEVEL, "레벨마다 새 블록 등장",
              "블록 12개마다 돌발 이벤트"]},
    {"id": "time", "name": "타임어택", "fall": 6, "levels": False, "time": 90,
     "specials": {"W": 0.06, "B": 0.04}, "unlocks": [], "events": True, "icons": "WB",
     "desc": ["90초 점수 경쟁", "연쇄하면 시간이 늘어난다", "무지개 · 폭탄 블록이 돕는다"]},
    {"id": "stage", "name": "스테이지", "fall": 8, "levels": False, "time": None,
     "specials": {}, "unlocks": [], "events": False, "icons": "SXMr",
     "desc": ["정해진 블록 수 안에 목표 달성", "블록이 많이 남을수록 별 3개", "스테이지 12개 · 별 36개"]},
]
MODE_BY_ID = {m["id"]: m for m in MODES}
TIME_BONUS = 2
RECORDS_FILE = "records.json"
RECORD_KEEP = 5
ITEMS = [
    {"id": "hammer", "name": "망치", "key": "1", "target": "cell",
     "desc": "블록 하나를 골라 부순다 (돌덩이 · 상자 · 생쥐도)"},
    {"id": "broom", "name": "빗자루", "key": "2", "target": "row",
     "desc": "가로 한 줄을 통째로 쓸어 낸다"},
    {"id": "shuffle", "name": "뒤섞기", "key": "3", "target": None,
     "desc": "판 위 보통 블록들의 색을 서로 뒤바꾼다"},
    {"id": "potion", "name": "무지개 물약", "short": "무지개", "key": "4", "target": None,
     "desc": "지금 떨어지는 블록을 무지개 블록으로 바꾼다"},
    {"id": "rewind", "name": "되감기", "key": "5", "target": None,
     "desc": "바로 앞 블록을 놓기 전으로 되돌린다"},
]
ITEM_BY_ID = {item["id"]: item for item in ITEMS}
START_ITEMS = {"hammer": 1, "broom": 1, "shuffle": 1, "potion": 1, "rewind": 2}
ITEM_EVERY_POPS = 15
EVENTS = {
    "rain": ("블록 소나기", "블록 3개가 한꺼번에 쏟아진다"),
    "cold": ("한파", "블록 3개가 얼어붙는다"),
    "quake": ("지진", "아래 세 줄이 옆으로 한 칸씩 밀린다"),
    "golden": ("황금 시간", "블록 8개를 놓는 동안 점수 2배"),
    "gift": ("선물 배달", "선물 상자 2개가 떨어진다"),
    "mice": ("쥐 출몰", "생쥐 한 마리가 나타난다"),
    "fog": ("안개", "블록 5개를 놓는 동안 NEXT가 안 보인다"),
}
EVENT_INTERVAL = 12
GOLDEN_TURNS = 8
FOG_TURNS = 5
FEVER_MAX = 100
FEVER_PER_POP = 9
FEVER_PER_CHAIN = 6
FEVER_TURNS = 8
HINT_IDLE_FRAMES = 6000 // FRAME_MS
HINT_SHOW_FRAMES = 3000 // FRAME_MS
SPEED_NAMES = ("느림", "보통", "빠름")
SPEED_DELTA = (3, 0, -2)
STATS_FILE = "stats.json"
DEFAULT_STATS = {
    "games": 0, "total_pops": 0, "total_score": 0, "best_score": 0, "max_chain": 0,
    "best_level": 1, "specials": 0, "stones": 0, "ice": 0, "mice": 0, "boxes": 0,
    "fevers": 0, "items_used": 0, "events": 0, "stages_cleared": 0, "stars": 0,
}
STAT_LABELS = [
    ("games", "플레이한 판 수"), ("total_pops", "터뜨린 모양 (누적)"), ("total_score", "얻은 점수 (누적)"),
    ("best_score", "한 판 최고 점수"), ("max_chain", "최대 연쇄"), ("best_level", "레벨 업 최고 레벨"),
    ("specials", "터뜨린 특수 블록"), ("stones", "부순 돌덩이"), ("ice", "녹인 얼음"),
    ("mice", "잡은 생쥐"), ("boxes", "연 선물 상자"), ("fevers", "피버 횟수"),
    ("items_used", "쓴 아이템"), ("events", "겪은 돌발 이벤트"), ("stages_cleared", "클리어한 스테이지"),
    ("stars", "모은 별"),
]
ACHIEVEMENTS = [
    ("first_game", "첫 수업", "게임을 한 판 끝낸다", lambda s: s["games"] >= 1),
    ("chain3", "연쇄의 맛", "3연쇄를 한다", lambda s: s["max_chain"] >= 3),
    ("chain5", "연쇄 장인", "5연쇄를 한다", lambda s: s["max_chain"] >= 5),
    ("pops100", "백 번의 손맛", "모양을 누적 100개 터뜨린다", lambda s: s["total_pops"] >= 100),
    ("pops1000", "천 번의 손맛", "모양을 누적 1,000개 터뜨린다", lambda s: s["total_pops"] >= 1000),
    ("score3000", "삼천 점", "한 판에 3,000점을 넘긴다", lambda s: s["best_score"] >= 3000),
    ("score10000", "만 점 클럽", "한 판에 10,000점을 넘긴다", lambda s: s["best_score"] >= 10000),
    ("level8", "베테랑", "레벨 업 모드에서 레벨 8에 오른다", lambda s: s["best_level"] >= 8),
    ("stone20", "석공", "돌덩이를 20개 부순다", lambda s: s["stones"] >= 20),
    ("ice30", "얼음 깨기", "얼음을 30개 녹인다", lambda s: s["ice"] >= 30),
    ("mouse10", "쥐잡이", "생쥐를 10마리 잡는다", lambda s: s["mice"] >= 10),
    ("box10", "선물 개봉", "선물 상자를 10개 연다", lambda s: s["boxes"] >= 10),
    ("fever5", "피버 피버", "피버에 5번 들어간다", lambda s: s["fevers"] >= 5),
    ("items20", "도구 달인", "아이템을 20번 쓴다", lambda s: s["items_used"] >= 20),
    ("stage_all", "졸업", "스테이지를 모두 클리어한다", lambda s: s["stages_cleared"] >= len(STAGES)),
    ("star_all", "별 수집가", "모든 스테이지에서 별 3개", lambda s: s["stars"] >= 3 * len(STAGES)),
]
STAGES = [
    {"name": "첫 수업", "blocks": 25, "goals": [("pops", 3)], "setup": [], "specials": {}},
    {"name": "빨간 줄", "blocks": 30, "goals": [("pop", "R", 3)], "setup": [], "specials": {}},
    {"name": "꺾고 채우기", "blocks": 32, "goals": [("pop", "G", 2), ("pop", "Y", 2)], "setup": [],
     "specials": {}},
    {"name": "돌무더기", "blocks": 35, "goals": [("stone", 3)],
     "setup": ["S..S..S."], "specials": {}},
    {"name": "얼음 창고", "blocks": 35, "goals": [("ice", 4)],
     "setup": ["r.g..p.y", "?r?..?y?"], "specials": {}},
    {"name": "무지개 연습", "blocks": 30, "goals": [("pops", 6)], "setup": [],
     "specials": {"W": 0.15}},
    {"name": "폭탄 처리반", "blocks": 35, "goals": [("score", 1500)],
     "setup": ["S?S??S?S"], "specials": {"B": 0.08}},
    {"name": "연쇄 수업", "blocks": 45, "goals": [("chain", 2)],
     "setup": ["??......", "??.....?"], "specials": {"W": 0.12}},
    {"name": "선물 상자", "blocks": 35, "goals": [("box", 3)],
     "setup": ["X..X..X."], "specials": {}},
    {"name": "쥐잡이", "blocks": 40, "goals": [("mouse", 2)],
     "setup": [".M....M."], "specials": {"W": 0.06}},
    {"name": "보라의 시련", "blocks": 40, "goals": [("pop", "P", 4), ("stone", 2)],
     "setup": [".S....S.", "??....??"], "specials": {}},
    {"name": "졸업 시험", "blocks": 50, "goals": [("pops", 12), ("ice", 3), ("stone", 2)],
     "setup": ["...X....", "r.S?.S.y", "??g??p??"], "specials": {"W": 0.06, "B": 0.04}},
]
# [AI 제작] 끝
# [직접 제작 #5] 시작 — 리스트로 데이터 담기 — 고양이 지수(ITEM 리스트)
FACE_LIST = ["normal", "happy", "combo", "bored", "danger", "over"]
# [직접 제작 #5] 끝
# [AI 제작] 시작
PHOTO_FOLDER = "faces"
PHOTO_SRC_W = 520
PHOTO_SRC_H = 380
INFO_H = S(190)
PHOTO_H = (PANEL_BOTTOM - S(6)) - (PANEL_TOP + INFO_H + S(80))
PHOTO_W = PHOTO_H * PHOTO_SRC_W // PHOTO_SRC_H
if PHOTO_W > PANEL_W - S(20):
    PHOTO_W = PANEL_W - S(20)
    PHOTO_H = PHOTO_W * PHOTO_SRC_H // PHOTO_SRC_W
FACE_POP_FRAMES = 4
OVER_SHAKE_FRAMES = 12
# [AI 제작] 끝
# [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
FACE_RULES = {
    "normal": (3000 // FRAME_MS, 3000 // FRAME_MS),
    "happy": (1500 // FRAME_MS, 1500 // FRAME_MS),
    "combo": (2500 // FRAME_MS, 2500 // FRAME_MS),
    "bored": (None, 1000 // FRAME_MS),
    "danger": (None, 0),
    "over": (None, None),
    "rest": (None, 0),
}
# [AI 제작] 끝
# [직접 제작 #6] 시작 — 결과 문장 리스트 — 고양이 지수(RESULT), 제비뽑기(대길·중길·소길·흉)
FACE_IMAGE = {"rest": "normal"}
SPEECH = {
    "normal": ["시작해보자고."],
    "happy": ["괜찮네.", "제법인데?", "나쁘지 않네."],
    "combo": ["잘하는걸?", "오.. 대단한데?"],
    "bored": ["하.. 뭐하고 있는거야?", "좀 제대로 해보라고.", "이런거에 애먹을거야?"],
    "danger": ["뭐하는거야!", "무슨 짓이야?"],
    "over": ["이런..멍청이가", "나가 죽어.."],
}
# [직접 제작 #6] 끝
# [AI 제작] 시작
SOUND_FOLDER = "sounds"
BGM_TRACKS = {"title": ["bgm_title", "bgm"],
              "game": ["bgm_game", "bgm"]}
SETTINGS_FILE = "settings.json"
FACE_INFO = {
    "normal": ("평소", "게임을 시작할 때"),
    "happy": ("기쁨", "모양을 터뜨렸을 때"),
    "combo": ("감탄", "연쇄하거나 연달아 터뜨렸을 때"),
    "bored": ("심심", "한동안 못 터뜨리고 있을 때"),
    "danger": ("위기", "블록이 꼭대기까지 차오를 때"),
    "over": ("게임오버", "게임이 끝났을 때"),
}
EGGS = [
    ("poke", "콕콕", "게임 중에 캐릭터를 자꾸 건드리면…?", "게임 중 캐릭터를 빠르게 5번 클릭",
     "danger", "어딜 자꾸 찔러?!"),
    ("rapid", "번개손", "블록을 정신없이 던지면…?", "6초 안에 Space로 12번 내리기",
     "danger", "그렇게 막 던지면 어떡해!"),
    ("away", "자리 비움", "일시정지를 걸어 두고 한참 지나면…?", "일시정지 1분 뒤에 이어 하기",
     "bored", "어디 갔다 왔어? 기다린 건 아니고."),
    ("zero", "빈손", "아무것도 못 하고 끝나 버리면…?", "0점으로 게임 끝내기",
     "over", "..진심이야? 0점이라고?"),
    ("lucky", "행운의 숫자", "어떤 점수를 넘는 순간…?", "한 판에 7,777점 넘기기",
     "combo", "럭키 세븐? 운도 실력이라고 해 둘게."),
    ("owl", "올빼미", "아주 늦은 밤에 게임을 시작하면…?", "새벽 0시 ~ 5시에 게임 시작",
     "normal", "이 시간까지 안 자고 뭐해?"),
    ("xmas", "크리스마스", "어느 겨울, 특별한 날에는…?", "12월 24일 · 25일에 게임 시작",
     "happy", "메리 크리스마스.. 너한테 한 말 아니야."),
    ("name", "이름 부르기", "타이틀에서 그녀의 이름을 영어로 치면…?", "타이틀에서 MALFOY 입력",
     None, "..불렀어?"),
    ("konami", "비밀 명령", "타이틀에서 오래된 비밀 명령어를…?", "타이틀에서 ↑↑↓↓←→←→BA",
     "normal", "..그런 건 어디서 배웠어?"),
]
EGG_BY_ID = {e[0]: e for e in EGGS}
POKE_LINES = ["어딜 자꾸 찔러?!", "..한 번만 더 찔러 봐.", "게임에나 집중하라고!"]
POKE_COUNT = 5
POKE_FRAMES = 3000 // FRAME_MS
RAPID_COUNT = 12
RAPID_FRAMES = 6000 // FRAME_MS
AWAY_FRAMES = 60000 // FRAME_MS
LUCKY_SCORE = 7777
KONAMI = ["up", "up", "down", "down", "left", "right", "left", "right", "b", "a"]
SECRET_NAME = "malfoy"
EGG_SAY_MS = 3000
# [AI 제작] 끝
# [직접 제작 #7] 시작 — 게임 상태 전역 변수 + 2차원 판 만들기 — 야옹야옹(index·timer·score, neko.append)
index = 0
timer = 0
frame = 0
score = 0
hiscore = 0
pops = 0
level = 1
board = []
for i in range(ROWS):
    board.append([""] * COLS)
block = ""
bx = 0
by = 0
next_blocks = []
next_slide_start = -99
bag = []
fall_count = 0
pop_cells = []
pop_timer = 0
chain = 0
chain_timer = 0
chain_label = 0
floats = []
no_pop = 0
last_pop = -9999
face = "rest"
face_timer = None
lock_timer = 0
face_changed = -9999
bubble_text = ""
last_line = {}
bgm_volume = 70
sfx_volume = 100
bgm_playing = False
fullscreen = False
voice_cache = {}
keys = []
mouse_down = False
mouse_x = 0
mouse_y = 0
mouse_c = 0
# [직접 제작 #7] 끝
# [AI 제작] 시작
mode_id = "basic"
mode_pick = 0
time_left = 0
max_chain = 0
banner_text = ""
banner_sub = ""
banner_timer = 0
records = {}
new_record = False
over_reason = ""
items = {}
item_aim = ""
aim_x = 0
aim_y = 0
item_resume = False
turn_pending = False
turns = 0
next_event = 0
fever = 0
fever_turns = 0
golden_turns = 0
fog_turns = 0
pop_milestone = 0
hold = ""
hold_used = False
snap_now = None
snap_prev = None
hint_spot = None
hint_timer = 0
idle_frames = 0
shake_on = True
auto_hint = True
fall_speed = 1
stats = dict(DEFAULT_STATS)
achievements = {}
stage_data = {}
toasts = []
stage_no = 1
stage_pick = 0
blocks_left = 0
goal_count = {}
help_page = 0
game_counted = False
seen_lines = {}
eggs_found = {}
gal_page = 0
gal_pick = 0
egg_pick = 0
gal_say = ("", "", -1, -99)
gal_small = {}
gal_big = {}
gal_ready = False
photo_src = {}
poke_frames = []
drop_frames = []
poke_line = 0
pause_frame = 0
lucky_done = False
rapid_done = False
title_typed = []
bonus_items = False
konami_greet = False
DATA_DIR = APP_DIR
# [AI 제작] 끝
# [직접 제작 #8] 시작 — 마우스·키 입력 받기 — 야옹야옹(mouse_move·mouse_press), 실시간 키입력(key_down)
def mouse_move(e):
    global mouse_x, mouse_y
    mouse_x = e.x
    mouse_y = e.y
def mouse_press(e):
    global mouse_c, mouse_down
    mouse_c = 1
    mouse_down = True
def mouse_release(e):
    global mouse_down
    mouse_down = False
def key_down(e):
    keys.append(e.keysym)
# [직접 제작 #8] 끝
# [AI 제작] 시작
BOARD_BG = "#0d1814"
def mix(col, fade, toward=None):
    a = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
    toward = toward or BOARD_BG
    b = [int(toward[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * fade) for i in range(3))
STONE_COLORS = ("#d9d6de", "#9c98a3", "#5d5965")
def make_block(kind, size, fade=0, stone=False, toward=None, colors=None):
    colors = colors or (STONE_COLORS if stone else BLOCK_COLORS[kind])
    light, main, dark = [mix(c, fade, toward) for c in colors]
    mark = "#c2bec8" if stone else "#ffffff"
    img = tkinter.PhotoImage(width=size, height=size)
    edge = max(2, size // 10)
    img.put(dark, to=(0, 0, size, size))
    img.put(light, to=(0, 0, size - edge, size - edge))
    img.put(main, to=(edge, edge, size - edge, size - edge))
    shape = BLOCK_SHAPES[kind][0]
    if kind == "P":
        shape = SHAPE_TEE[0]
    w = max(c[0] for c in shape) + 1
    h = max(c[1] for c in shape) + 1
    unit = size // 5
    gap = max(1, unit // 5)
    x0 = (size - w * unit) // 2
    y0 = (size - h * unit) // 2
    for cx, cy in shape:
        img.put(mix(mark, fade, toward), to=(x0 + cx * unit + gap, y0 + cy * unit + gap,
                               x0 + (cx + 1) * unit - gap, y0 + (cy + 1) * unit - gap))
    return img
SPECIAL_COLORS = {"W": ("#ffffff", "#f2eefa", "#9a8fb0"),
                  "B": ("#6b6385", "#3b3350", "#1f1a2c"),
                  "S": ("#d4d2dc", "#a9a7b6", "#6c6978"),
                  "s": ("#d4d2dc", "#a9a7b6", "#6c6978"),
                  "X": ("#ffe39a", "#e9b146", "#8a5d12"),
                  "M": ("#e9e6ef", "#c3bdd0", "#726b84")}
ICE_COLOR = "#cfefff"
def put_disc(img, cx, cy, r, color):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        img.put(color, to=(cx - half, cy + dy, cx + half + 1, cy + dy + 1))
def put_stroke(img, points, size, color, w):
    for (ax, ay), (bx2, by2) in zip(points, points[1:]):
        for t in range(21):
            x = int((ax + (bx2 - ax) * t / 20) * size)
            y = int((ay + (by2 - ay) * t / 20) * size)
            img.put(color, to=(x, y, x + w, y + w))
def make_special(code, size, fade=0, stone=False, toward=None):
    colors = STONE_COLORS if stone else SPECIAL_COLORS[code]
    light, main, dark = [mix(c, fade, toward) for c in colors]
    img = tkinter.PhotoImage(width=size, height=size)
    edge = max(2, size // 10)
    img.put(dark, to=(0, 0, size, size))
    img.put(light, to=(0, 0, size - edge, size - edge))
    img.put(main, to=(edge, edge, size - edge, size - edge))
    if stone:
        return img
    c = size // 2
    if code == "W":
        inner = size - 2 * edge
        for i, kind in enumerate(BLOCK_KINDS):
            y0 = edge + inner * i // 4
            y1 = edge + inner * (i + 1) // 4
            img.put(mix(BLOCK_COLORS[kind][1], fade, toward), to=(edge, y0, size - edge, y1))
        put_disc(img, c, c, max(2, size // 7), mix("#ffffff", fade, toward))
    elif code == "B":
        r = max(3, size // 4)
        cy = c + size // 12
        put_disc(img, c, cy, r, mix("#14101e", fade, toward))
        put_disc(img, c - r // 3, cy - r // 3, max(1, r // 4), mix("#8a80a8", fade, toward))
        put_disc(img, c + r // 2, cy - r - size // 16, max(2, size // 12), mix("#ffb02e", fade, toward))
    elif code == "X":
        band = max(2, size // 7)
        red = mix("#d8304a", fade, toward)
        img.put(red, to=(c - band // 2, edge, c + band // 2 + 1, size - edge))
        img.put(red, to=(edge, c - band // 2, size - edge, c + band // 2 + 1))
        put_disc(img, c - size // 7, edge + size // 9, max(2, size // 10), red)
        put_disc(img, c + size // 7, edge + size // 9, max(2, size // 10), red)
        put_disc(img, c, edge + size // 8, max(1, size // 16), mix("#ff8a9c", fade, toward))
    elif code == "M":
        gray = mix("#8d879c", fade, toward)
        put_disc(img, c - size // 5, c - size // 6, max(2, size // 8), gray)
        put_disc(img, c + size // 5, c - size // 6, max(2, size // 8), gray)
        put_disc(img, c - size // 5, c - size // 6, max(1, size // 14), mix("#f3a6bd", fade, toward))
        put_disc(img, c + size // 5, c - size // 6, max(1, size // 14), mix("#f3a6bd", fade, toward))
        put_disc(img, c, c + size // 12, max(3, size // 4), gray)
        put_disc(img, c - size // 10, c + size // 24, max(1, size // 22), mix("#1a1622", fade, toward))
        put_disc(img, c + size // 10, c + size // 24, max(1, size // 22), mix("#1a1622", fade, toward))
        put_disc(img, c, c + size // 6, max(1, size // 20), mix("#f3a6bd", fade, toward))
    else:
        for fx, fy in ((0.3, 0.3), (0.66, 0.38), (0.42, 0.7), (0.72, 0.72)):
            put_disc(img, int(fx * size), int(fy * size), max(1, size // 16),
                     mix("#8c8a98", fade, toward))
        if code == "s":
            put_stroke(img, [(0.22, 0.2), (0.45, 0.46), (0.36, 0.6), (0.62, 0.84)], size,
                       mix("#34323d", fade, toward), max(1, size // 22))
            put_stroke(img, [(0.45, 0.46), (0.78, 0.4)], size,
                       mix("#34323d", fade, toward), max(1, size // 28))
    return img
def block_image(code, size, fade=0, stone=False, toward=None):
    if code in BLOCK_KINDS:
        return make_block(code, size, fade, stone, toward)
    if code in THAWED:
        kind = THAWED[code]
        if stone:
            return make_block(kind, size, stone=True)
        ice = [mix(c, 0.5, ICE_COLOR) for c in BLOCK_COLORS[kind]]
        img = make_block(kind, size, fade, toward=toward, colors=ice)
        shine = mix("#ffffff", fade, toward)
        w = max(1, size // 14)
        for i in range(size // 4):
            for off in (0, size // 7):
                x = size // 6 + off + i
                y = size // 2 - i
                img.put(shine, to=(x, y, x + w, y + w))
        return img
    return make_special(code, size, fade, stone, toward)
ITEM_ICONS = {
    "hammer": ["............", ".HHHHHHHH...", ".HhhhhhhH...", ".HHHHHHHH...", "....ww......",
               "....ww......", "....ww......", "....ww......", "....ww......", "....ww......",
               "....ww......", "............"],
    "broom": ["........w...", ".......w....", "......w.....", ".....w......", "....rrr.....",
              "...yyyyy....", "..yyYyyYy...", "..yYyyYyy...", ".yyyYyyYyy..", ".yYyyyYyyy..",
              "yyyyYyyyYyy.", "............"],
    "shuffle": ["............", ".RRRR..GGGG.", ".RRRR..GGGG.", ".RRRR..GGGG.", ".RRRR..GGGG.",
                "............", "............", ".YYYY..PPPP.", ".YYYY..PPPP.", ".YYYY..PPPP.",
                ".YYYY..PPPP.", "............"],
    "potion": ["....kk......", "....kk......", "...gggg.....", "....gg......", "...g..g.....",
               "..g....g....", ".gRRRRRRg...", ".gYYYYYYg...", ".gGGGGGGg...", ".gPPPPPPg...",
               "..gggggg....", "............"],
    "rewind": ["............", "............", ".....c....c.", "....cc...cc.", "...ccc..ccc.",
               "..cccc.cccc.", "..cccc.cccc.", "...ccc..ccc.", "....cc...cc.", ".....c....c.",
               "............", "............"],
}
ICON_COLORS = {"H": "#e8e6f0", "h": "#9b98aa", "w": "#a8743c", "r": "#d8304a", "y": "#f2d27a",
               "Y": "#c9a24a", "k": "#a8743c", "g": "#cfe9ff", "c": "#f3e7c4",
               "R": BLOCK_COLORS["R"][1], "G": BLOCK_COLORS["G"][1], "P": BLOCK_COLORS["P"][1],
               "Y2": BLOCK_COLORS["Y"][1]}
def item_icon(item_id, size):
    rows = ITEM_ICONS[item_id]
    u = max(1, size // 12)
    img = tkinter.PhotoImage(width=12 * u, height=12 * u)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            col = ICON_COLORS["Y2"] if (ch == "Y" and item_id != "broom") else ICON_COLORS[ch]
            img.put(col, to=(x * u, y * u, x * u + u, y * u + u))
    return img
def photo_folders():
    here = APP_DIR
    work = os.getcwd()
    folders = []
    for f in (os.path.join(here, PHOTO_FOLDER), here,
              os.path.join(work, PHOTO_FOLDER), work):
        if f not in folders:
            folders.append(f)
    return folders
def find_photo(name):
    for folder in photo_folders():
        if not os.path.isdir(folder):
            continue
        for file in os.listdir(folder):
            if file.lower() == name + ".png":
                return os.path.join(folder, file)
    return None
def load_scaled_photo(path):
    if HAS_PIL:
        img = Image.open(path).convert("RGBA").resize((PHOTO_W, PHOTO_H), Image.LANCZOS)
        img = dungeon_photo(img)
        photo_src[os.path.basename(path)[:-4].lower()] = img
        return bake("face_" + os.path.basename(path)[:-4].lower(), img)
    if USE_ART:
        im = baked("face_" + os.path.basename(path)[:-4].lower())
        if im is not None:
            return im
    want = PHOTO_W / PHOTO_SRC_W
    best = (1, 1)
    for up in range(1, 7):
        for down in range(1, 13):
            if abs(up / down - want) < abs(best[0] / best[1] - want):
                best = (up, down)
    img = tkinter.PhotoImage(file=path)
    if best[0] > 1:
        img = img.zoom(best[0])
    if best[1] > 1:
        img = img.subsample(best[1])
    return img
def find_sound(name):
    here = APP_DIR
    for folder in (here, os.path.join(here, SOUND_FOLDER), os.getcwd(),
                   os.path.join(os.getcwd(), SOUND_FOLDER)):
        if not os.path.isdir(folder):
            continue
        for file in os.listdir(folder):
            if file.lower() == name + ".wav":
                return os.path.join(folder, file)
    return None
def play_voice(name, line_no):
    path = find_sound("%s_%d" % (name, line_no + 1))
    if path is None:
        path = find_sound(name)
    if path is None or sfx_volume == 0:
        return
    if HAS_MIXER:
        try:
            if path not in voice_cache:
                voice_cache[path] = pygame.mixer.Sound(path)
            sound = voice_cache[path]
            sound.set_volume(sfx_volume / 100)
            pygame.mixer.Channel(0).play(sound)
        except Exception as err:
            print("[보이스 재생 실패]", path, err)
    elif HAS_MCI:
        global voice_alias
        alias = mci_open(path)
        if alias is not None:
            if voice_alias and voice_alias != alias:
                mci("stop %s" % voice_alias)
            mci_play(alias, sfx_volume)
            voice_alias = alias
    elif HAS_SOUND:
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
SFX_FILES = {
    "click": "sfx_click",
    "pop": "sfx_pop",
    "combo": "sfx_combo",
    "over": "sfx_over",
    "menu": "sfx_menu",
    "land": "sfx_land",
    "start": "sfx_start",
}
sfx_cache = {}
def find_sfx(name):
    here = APP_DIR
    for folder in (here, os.path.join(here, SOUND_FOLDER), os.getcwd(),
                   os.path.join(os.getcwd(), SOUND_FOLDER)):
        if not os.path.isdir(folder):
            continue
        for file in os.listdir(folder):
            low = file.lower()
            if low in (name + ".wav", name + ".ogg", name + ".mp3"):
                return os.path.join(folder, file)
    return None
def play_sfx(kind):
    if sfx_volume == 0:
        return
    if HAS_MCI:
        if kind not in sfx_cache:
            path = find_sfx(SFX_FILES[kind])
            sfx_cache[kind] = mci_open(path) if path else None
        if sfx_cache[kind] is not None:
            mci_play(sfx_cache[kind], sfx_volume)
        return
    if not HAS_MIXER:
        return
    if kind not in sfx_cache:
        path = find_sfx(SFX_FILES[kind])
        sound = None
        if path is not None:
            try:
                sound = pygame.mixer.Sound(path)
            except Exception as err:
                print("[효과음 읽기 실패]", path, err)
        sfx_cache[kind] = sound
    sound = sfx_cache[kind]
    if sound is not None:
        sound.set_volume(sfx_volume / 100)
        sound.play()
def find_bgm(track):
    here = APP_DIR
    for name in BGM_TRACKS[track]:
        for folder in (here, os.path.join(here, SOUND_FOLDER), os.getcwd()):
            for ext in (".wav", ".ogg", ".mp3"):
                path = os.path.join(folder, name + ext)
                if os.path.isfile(path):
                    return path
    return None
BGM_PATHS = {}
bgm_track = None
bgm_alias = None
def stop_bgm():
    global bgm_playing
    if not bgm_playing:
        return
    if HAS_MIXER:
        pygame.mixer.music.stop()
    elif HAS_MCI:
        mci("stop %s" % bgm_alias)
    bgm_playing = False
mci_bgm = {}
def open_bgm_mci(track, path):
    alias = "bgm_" + track
    mci("close %s" % alias)
    kinds = ["mpegvideo", "waveaudio"] if path.lower().endswith(".wav") else ["mpegvideo"]
    for kind in kinds:
        code, _ = mci('open "%s" type %s alias %s' % (path, kind, alias))
        if code == 0:
            mci_bgm[track] = alias
            return alias
    print("[배경음악 열기 실패]", path, "MCI 오류", code)
    return None
def preopen_bgm():
    if HAS_MIXER or not HAS_MCI:
        return
    for track in ("title", "game"):
        path = BGM_PATHS.get(track)
        if path is not None and track not in mci_bgm:
            if track == "game" and path == BGM_PATHS.get("title") and "title" in mci_bgm:
                mci_bgm["game"] = mci_bgm["title"]
                continue
            open_bgm_mci(track, path)
def set_bgm(track):
    global bgm_track, bgm_playing, bgm_alias
    if track == bgm_track:
        return
    bgm_track = track
    path = BGM_PATHS.get(track)
    if track and path is None:
        path = find_bgm(track)
        BGM_PATHS[track] = path
        if path is None:
            print("[배경음악 없음]", track, "- sounds 폴더에 bgm_%s.mp3 를 넣어 주세요." % track)
    if bgm_playing and path is not None and path == current_bgm_path():
        return
    stop_bgm()
    if track == "" or path is None or not (HAS_MIXER or HAS_MCI):
        return
    try:
        if HAS_MIXER:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(bgm_volume / 100)
            pygame.mixer.music.play(-1)
        else:
            alias = mci_bgm.get(track)
            if alias is None:
                alias = open_bgm_mci(track, path)
            if alias is None:
                return
            bgm_alias = alias
            mci_play(bgm_alias, bgm_volume)
        bgm_playing = True
        playing_path[0] = path
        print("[배경음악 재생]", track, path)
    except Exception as err:
        print("[배경음악 재생 실패]", path, err)
playing_path = [None]
def current_bgm_path():
    return playing_path[0]
BGM_GAP = 0.2
bgm_wait_until = 0
def sound_seconds(path):
    if path is None:
        return 0
    try:
        import wave
        with wave.open(path) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        if HAS_MIXER:
            try:
                return pygame.mixer.Sound(path).get_length()
            except Exception:
                pass
    return 1.5 if path.lower().endswith((".mp3", ".ogg")) else 0
def bgm_for_screen():
    if index in (0, 1, 7, 8, 9, 10, 11, 12):
        return "title"
    if index == 4:
        return ""
    if frame < bgm_wait_until:
        return ""
    return "game"
def apply_volume():
    if HAS_MIXER and bgm_playing:
        pygame.mixer.music.set_volume(bgm_volume / 100)
    elif HAS_MCI and bgm_playing:
        mci("setaudio %s volume to %d" % (bgm_alias, bgm_volume * 10))
def keep_bgm_looping():
    if HAS_MCI and bgm_playing and frame % 20 == 0:
        code, mode = mci("status %s mode" % bgm_alias)
        if code == 0 and mode == "stopped":
            mci("play %s from 0" % bgm_alias)
def user_data_dir():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "WitchesCombo")
def pick_data_dir():
    try:
        probe = os.path.join(APP_DIR, ".write_test")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
        return APP_DIR
    except Exception:
        return user_data_dir()
def read_json(name):
    for folder in dict.fromkeys((DATA_DIR, APP_DIR)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception as err:
            print("[기록 파일 읽기 실패]", path, err)
            try:
                os.replace(path, path + ".broken")
            except Exception:
                pass
    return None
def write_json(name, data):
    global DATA_DIR
    for folder in dict.fromkeys((DATA_DIR, user_data_dir())):
        path = os.path.join(folder, name)
        tmp = path + ".tmp"
        try:
            os.makedirs(folder, exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
            if folder != DATA_DIR:
                print("[저장 폴더 바꿈]", folder)
                DATA_DIR = folder
            return True
        except Exception as err:
            print("[저장 실패]", path, err)
    return False
def settings_path():
    return os.path.join(APP_DIR, SETTINGS_FILE)
def load_settings():
    global bgm_volume, sfx_volume, fullscreen
    global mode_id, stage_no, shake_on, auto_hint, fall_speed
    try:
        data = read_json(SETTINGS_FILE) or {}
        fullscreen = bool(data.get("fullscreen", False))
        bgm_volume = max(0, min(100, int(data.get("bgm", bgm_volume))))
        sfx_volume = max(0, min(100, int(data.get("sfx", sfx_volume))))
        if data.get("mode") in MODE_BY_ID:
            mode_id = data["mode"]
        stage_no = max(1, min(len(STAGES), int(data.get("stage", stage_no))))
        shake_on = bool(data.get("shake", shake_on))
        auto_hint = bool(data.get("hint", auto_hint))
        fall_speed = int(data.get("speed", fall_speed)) % len(SPEED_NAMES)
    except Exception:
        pass
def save_settings():
    write_json(SETTINGS_FILE, {"bgm": bgm_volume, "sfx": sfx_volume, "fullscreen": fullscreen,
                               "mode": mode_id, "stage": stage_no, "shake": shake_on, "hint": auto_hint,
                               "speed": fall_speed})
# [AI 제작] 끝
# [직접 제작 #9] 시작 — 그림 여러 장 불러오기 — 야옹야옹(img_neko 리스트), 첫 번째 캔버스(PhotoImage)
def load_images():
    global img_block, img_photo, img_menu_block, img_ghost, img_stone, img_next_fade
    global img_icon, img_item
    img_block = {}
    img_stone = {}
    img_next_fade = {}
    img_ghost = {}
    img_icon = {}
    for kind in ALL_CODES:
        img_block[kind] = block_image(kind, CELL)
        img_ghost[kind] = block_image(kind, CELL, GHOST_FADE)
        img_stone[kind] = block_image(kind, CELL, stone=True)
        img_next_fade[kind] = []
        for f in [0.3, 0.55, 0.8]:
            img_next_fade[kind].append(block_image(kind, CELL, f, toward=NEXT_BOX_COLOR))
        img_icon[kind] = block_image(kind, S(36))
    img_item = {}
    for item in ITEMS:
        img_item[item["id"]] = item_icon(item["id"], S(24))
    img_menu_block = {}
    for kind in BLOCK_KINDS:
        img_menu_block[kind] = make_block(kind, S(26))
    load_title()
    img_photo = {}
    for name in FACE_LIST:
        path = find_photo(name)
        if path is None:
            print("[사진 없음]", name + ".png  찾아본 폴더:", photo_folders())
            continue
        try:
            img_photo[name] = load_scaled_photo(path)
            print("[사진 불러옴]", path)
        except Exception as err:
            print("[사진 읽기 실패]", path, err)
    if BAKE:
        gallery_images()
# [직접 제작 #9] 끝
# [직접 제작 #10] 시작 — 벽이면 못 가고 빈칸이면 이동 — 바닥 칠하기(maze==0일 때 이동), 캐릭터 이동, while 반복, random
def is_empty(x, y):
    if x < 0 or x >= COLS:
        return False
    if y < 0 or y >= ROWS:
        return False
    if board[y][x] == "":
        return True
    return False
def try_move(dx, dy):
    global bx, by
    if is_empty(bx + dx, by + dy):
        bx = bx + dx
        by = by + dy
        return True
    return False
def landing_y():
    y = by
    while is_empty(bx, y + 1):
        y = y + 1
    return y
def take_from_bag():
    if len(bag) == 0:
        bag.extend(BLOCK_KINDS * 2)
        random.shuffle(bag)
    return special_roll(bag.pop())
def spawn_block():
    global block, bx, by, fall_count, chain, next_slide_start
    block = next_blocks.pop(0)
    next_blocks.append(take_from_bag())
    next_slide_start = frame
    bx = COLS // 2 - 1
    by = 0
    fall_count = 0
    chain = 0
    return is_empty(bx, by)
def fall_frames():
    return max(1, MODE_BY_ID[mode_id]["fall"] + 1 - level + SPEED_DELTA[fall_speed])
# [직접 제작 #10] 끝
# [AI 제작] 시작
def special_table():
    if mode_id == "stage":
        return dict(STAGES[stage_no - 1]["specials"])
    mode = MODE_BY_ID[mode_id]
    table = dict(mode["specials"])
    for lv, code, chance in mode["unlocks"]:
        if level >= lv:
            table[code] = chance
    return table
def special_roll(kind):
    pick = random.random()
    for code, chance in special_table().items():
        pick = pick - chance
        if pick < 0:
            return FROZEN[kind] if code == "ice" else code
    return kind
# [AI 제작] 끝
# [직접 제작 #11] 시작 — 같은 것이 모였는지 찾고 지우기 + 점수 — 야옹야옹(check_neko·sweep_neko, score=score+...)
def find_pops():
    cells = []
    found = []
    for kind in BLOCK_KINDS:
        for shape in BLOCK_SHAPES[kind]:
            for oy in range(ROWS):
                for ox in range(COLS):
                    spots = []
                    inside = True
                    for sx, sy in shape:
                        cx = ox + sx
                        cy = oy + sy
                        spots.append((cx, cy))
                        if cx < 0 or cx >= COLS or cy < 0 or cy >= ROWS:
                            inside = False
                    if inside == False:
                        continue
                    marks = []
                    for cx, cy in spots:
                        marks.append(board[cy][cx])
                    if kind not in marks:
                        continue
                    other = False
                    for m in marks:
                        if m != kind and m != "W":
                            other = True
                    if other == True:
                        continue
                    if (kind, sorted(spots)) not in found:
                        found.append((kind, sorted(spots)))
                        for spot in spots:
                            if spot not in cells:
                                cells.append(spot)
    return cells, found
def start_pop(cells, found):
    global index, pop_cells, pop_timer, score, pops, level, chain, chain_timer, chain_label
    global no_pop, last_pop
    chain = chain + 1
    note_chain()
    quick = frame - last_pop <= QUICK_POP_FRAMES
    last_pop = frame
    gained = 0
    for kind, spots in found:
        gained = gained + BLOCK_SCORES[kind]
    gained = gained * chain * level
    gained = gained * score_multiplier()
    score = score + gained
    pops = pops + len(found)
    update_level()
    count_pops(cells, found)
    no_pop = 0
    total_x = 0
    total_y = 0
    for c in cells:
        total_x = total_x + c[0]
        total_y = total_y + c[1]
    mx = total_x / len(cells)
    my = total_y / len(cells)
    size, color, life = float_style(gained)
    floats.append([BOARD_X + (mx + 0.5) * CELL, BOARD_Y + (my + 0.5) * CELL, "+" + str(gained), life,
                   size, color, life])
    if chain >= 2:
        chain_timer = 40
        chain_label = chain
        request_face("combo")
        play_sfx("combo")
    elif len(found) >= 2 or quick:
        request_face("combo")
        play_sfx("combo")
    else:
        request_face("happy")
    pop_cells = cells
    pop_timer = FLASH_FRAMES
    index = 3
def remove_pops():
    play_sfx("pop")
    for x, y in pop_cells:
        kind = board[y][x]
        board[y][x] = ""
        burst_dust(x, y, kind)
    shock_neighbors(pop_cells)
    start_shake(chain)
# [직접 제작 #11] 끝
# [AI 제작] 시작
DUST_PER_CELL = 9
DUST_LIFE = 14
dust = []
SHAKE_FRAMES = 6
shake_timer = 0
shake_power = 0
shake_off = (0, 0)
def burst_dust(x, y, kind=""):
    cx, cy = cell_center(x, y)
    colors = BLOCK_COLORS.get(kind)
    for i in range(DUST_PER_CELL):
        ang = random.uniform(0, 2 * math.pi)
        speed = random.uniform(S(3), S(8))
        col = "white"
        if colors:
            col = (colors[1],) * 4 + (colors[0],) * 3 + ("white",) * 2
            col = col[i % len(col)]
        dust.append([cx, cy, math.cos(ang) * speed, math.sin(ang) * speed - S(2),
                     DUST_LIFE + random.randint(-3, 3), random.uniform(S(3), S(6)), col])
def update_dust():
    for d in dust[:]:
        d[0] = d[0] + d[2]
        d[1] = d[1] + d[3]
        d[2] = d[2] * 0.88
        d[3] = d[3] * 0.88 + 0.4 * SCALE
        d[4] = d[4] - 1
        if d[4] <= 0:
            dust.remove(d)
def draw_dust():
    for d in dust:
        x, y, vx, vy, life, size = d[:6]
        col = d[6] if len(d) > 6 else "white"
        r = size * min(1.0, life / DUST_LIFE * 1.5)
        if col == "white":
            r = r * 0.7
        cvs.create_oval(x - r, y - r, x + r, y + r, fill=col, outline="", tag="DYN")
def start_shake(n):
    global shake_timer, shake_power
    if not shake_on:
        return
    shake_timer = SHAKE_FRAMES
    shake_power = max(shake_power, min(S(2) + S(2) * (n - 1), S(10)))
def apply_shake():
    global shake_timer, shake_power, shake_off
    cvs.move("BG", -shake_off[0], -shake_off[1])
    shake_off = (0, 0)
    if shake_timer <= 0:
        shake_power = 0
        return
    p = shake_power * shake_timer / SHAKE_FRAMES
    shake_off = (round(random.uniform(-p, p)), round(random.uniform(-p, p)))
    shake_timer = shake_timer - 1
    cvs.move("all", shake_off[0], shake_off[1])
# [AI 제작] 끝
# [직접 제작 #12] 시작 — 빈칸으로 떨어뜨리기 + 다음 블록 — 야옹야옹(drop_neko·set_neko·over_neko)
def drop_one_step():
    moved = False
    for y in range(ROWS - 2, -1, -1):
        for x in range(COLS):
            if board[y][x] != "" and board[y + 1][x] == "":
                board[y + 1][x] = board[y][x]
                board[y][x] = ""
                moved = True
    return moved
def after_settle():
    global index, item_resume, turn_pending, chain
    cells, found = find_pops()
    if len(cells) > 0:
        start_pop(cells, found)
        return
    if item_resume:
        item_resume = False
        chain = 0
        index = 2
        return
    if turn_pending:
        turn_pending = False
        if end_turn():
            index = 6
            return
        if index == 4:
            return
    if spawn_block():
        index = 2
        take_snapshot()
    else:
        game_over()
def lock_block():
    global turn_pending, hold_used, hint_timer, idle_frames, blocks_left
    turn_pending = True
    hold_used = False
    hint_timer = 0
    idle_frames = 0
    if mode_id == "stage":
        blocks_left = blocks_left - 1
    if block == "B":
        explode_bomb(bx, by)
        return
    board[by][bx] = block
    play_sfx("land")
    after_settle()
# [직접 제작 #12] 끝
# [AI 제작] 시작
def add_float(x, y, text, amount=0):
    size, color, life = float_style(max(30, amount))
    floats.append([x, y, text, life, size, color, life])
def score_multiplier():
    return (2 if fever_turns > 0 else 1) * (2 if golden_turns > 0 else 1)
def shock_neighbors(popped):
    global score
    hit = []
    for x, y in popped:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and (nx, ny) not in hit:
                hit.append((nx, ny))
    for x, y in hit:
        cell = board[y][x]
        if cell in THAWED:
            board[y][x] = THAWED[cell]
            burst_dust(x, y, THAWED[cell])
            add_stat("ice")
            count_goal("ice")
        elif cell == "S":
            board[y][x] = "s"
        elif cell == "s":
            board[y][x] = ""
            burst_dust(x, y)
            gained = STONE_BREAK_SCORE * level * score_multiplier()
            score = score + gained
            cx, cy = cell_center(x, y)
            add_float(cx, cy, "+%d" % gained, gained)
            add_stat("stones")
            count_goal("stone")
        elif cell == "X":
            open_box(x, y)
        elif cell == "M":
            catch_mouse(x, y)
def open_box(x, y):
    global score
    board[y][x] = ""
    burst_dust(x, y, "Y")
    add_stat("boxes")
    count_goal("box")
    cx, cy = cell_center(x, y)
    pick = random.random()
    if pick < 0.6:
        give_random_item()
        add_float(cx, cy, "GIFT!", 100)
    elif pick < 0.8:
        gained = BOX_SCORE * level * score_multiplier()
        score = score + gained
        add_float(cx, cy, "+%d" % gained, gained)
    else:
        add_fever(40)
        add_float(cx, cy, "FEVER +40", 100)
def catch_mouse(x, y):
    global score
    board[y][x] = ""
    burst_dust(x, y, "P")
    gained = MOUSE_SCORE * level * score_multiplier()
    score = score + gained
    cx, cy = cell_center(x, y)
    add_float(cx, cy, "+%d" % gained, gained)
    add_stat("mice")
    count_goal("mouse")
    toast("생쥐를 잡았다!  +%d" % gained)
def explode_bomb(x, y):
    global index, score, no_pop
    count = 0
    for cy in range(y - 1, y + 2):
        for cx in range(x - 1, x + 2):
            if not (0 <= cx < COLS and 0 <= cy < ROWS):
                continue
            code = board[cy][cx]
            if code == "X":
                open_box(cx, cy)
            elif code == "M":
                catch_mouse(cx, cy)
            elif code != "":
                count = count + 1
                board[cy][cx] = ""
                burst_dust(cx, cy, code if code in BLOCK_COLORS else "")
                if code in "Ss":
                    add_stat("stones")
                    count_goal("stone")
                elif code in THAWED:
                    add_stat("ice")
                    count_goal("ice")
            else:
                burst_dust(cx, cy)
    gained = count * BOMB_SCORE * level * score_multiplier()
    score = score + gained
    no_pop = 0
    px, py = cell_center(x, y)
    add_float(px, py, "BOOM +%d" % gained if gained else "BOOM", max(100, gained))
    add_stat("specials")
    play_sfx("pop")
    start_shake(3)
    request_face("happy")
    index = 6
def update_level():
    global level
    mode = MODE_BY_ID[mode_id]
    if not mode["levels"]:
        return
    new = pops // POPS_PER_LEVEL + 1
    while level < new:
        level = level + 1
        sub = "블록이 조금 더 빨리 떨어진다"
        for lv, code, chance in mode["unlocks"]:
            if lv == level:
                sub = "새 블록 등장: " + SPECIAL_INFO[code][0]
        show_banner("LEVEL %d" % level, sub)
def note_chain():
    global max_chain, time_left
    max_chain = max(max_chain, chain)
    set_stat_max("max_chain", chain)
    if mode_id == "stage":
        goal_count["chain"] = max(goal_count.get("chain", 0), chain)
    if chain >= 2 and MODE_BY_ID[mode_id]["time"] is not None:
        time_left = time_left + TIME_BONUS * 1000 // FRAME_MS
        add_float(BOARD_CX, BOARD_Y + S(60), "TIME +%d" % TIME_BONUS, 100)
def count_pops(cells, found):
    global pop_milestone
    add_stat("total_pops", len(found))
    rainbow = sum(1 for x, y in cells if board[y][x] == "W")
    if rainbow:
        add_stat("specials", rainbow)
    for kind, spots in found:
        count_goal("pops")
        count_goal("pop_" + kind)
    add_fever(FEVER_PER_POP * len(found) + FEVER_PER_CHAIN * (chain - 1))
    pop_milestone = pop_milestone + len(found)
    while pop_milestone >= ITEM_EVERY_POPS:
        pop_milestone = pop_milestone - ITEM_EVERY_POPS
        give_random_item()
def add_fever(amount):
    global fever, fever_turns
    if fever_turns > 0:
        return
    fever = min(FEVER_MAX, fever + amount)
    if fever >= FEVER_MAX:
        fever = 0
        fever_turns = FEVER_TURNS
        add_stat("fevers")
        show_banner("FEVER!", "블록 %d개를 놓는 동안 점수 2배" % FEVER_TURNS)
        play_sfx("combo")
def time_step():
    global time_left, over_reason
    if MODE_BY_ID[mode_id]["time"] is None or index not in (2, 3, 6) or wipe_phase != "":
        return
    time_left = time_left - 1
    if time_left <= 0:
        time_left = 0
        over_reason = "time"
        game_over()
def reset_mode_state():
    global time_left, max_chain, banner_timer, new_record, over_reason, item_aim, item_resume
    global turn_pending, turns, next_event, fever, fever_turns, golden_turns, fog_turns
    global pop_milestone, hold, hold_used, snap_now, snap_prev, hint_spot, hint_timer
    global idle_frames, blocks_left, goal_count, game_counted
    time_left = (MODE_BY_ID[mode_id]["time"] or 0) * 1000 // FRAME_MS
    max_chain = 0
    banner_timer = 0
    new_record = False
    over_reason = ""
    item_aim = ""
    item_resume = False
    turn_pending = False
    turns = 0
    next_event = EVENT_INTERVAL
    fever = fever_turns = golden_turns = fog_turns = 0
    pop_milestone = 0
    hold = ""
    hold_used = False
    snap_now = snap_prev = None
    hint_spot = None
    hint_timer = 0
    idle_frames = 0
    blocks_left = 0
    goal_count = {}
    game_counted = False
    items.clear()
    items.update(START_ITEMS)
    embers.clear()
    if mode_id == "stage":
        setup_stage()
def setup_stage():
    global blocks_left
    st = STAGES[stage_no - 1]
    blocks_left = st["blocks"]
    rows = st["setup"]
    top = ROWS - len(rows)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row[:COLS]):
            if ch == "?":
                ch = random.choice(BLOCK_KINDS)
            board[top + y][x] = "" if ch == "." else ch
    compress_board()
def start_banner():
    mode = MODE_BY_ID[mode_id]
    if mode_id == "stage":
        st = STAGES[stage_no - 1]
        show_banner("STAGE %d" % stage_no, "%s · 블록 %d개 안에" % (st["name"], st["blocks"]))
    elif mode["levels"]:
        show_banner("LEVEL 1", "%d개 터뜨릴 때마다 레벨이 오른다" % POPS_PER_LEVEL)
    elif mode["time"] is not None:
        show_banner("TIME ATTACK", "%d초! 연쇄하면 시간이 늘어난다" % mode["time"])
def show_banner(text, sub=""):
    global banner_text, banner_sub, banner_timer
    banner_text = text
    banner_sub = sub
    banner_timer = 45
def draw_banner():
    global banner_timer
    if banner_timer <= 0 or index not in (2, 3, 6):
        return
    banner_timer = banner_timer - 1
    y = BOARD_Y + BOARD_H * 30 // 100
    draw_band(y - S(42), y + S(42))
    draw_txt(banner_text, BOARD_CX, y - S(12), S(28), "#ffe066", "DYN", FONT_EN)
    if banner_sub:
        draw_txt(banner_sub, BOARD_CX, y + S(22), S(12), "white", "DYN", FONT_KR, False)
def records_path():
    return os.path.join(APP_DIR, RECORDS_FILE)
def load_records():
    global records
    records = {}
    data = read_json(RECORDS_FILE)
    if not isinstance(data, dict):
        return
    for mid, rows in data.items():
        if mid in MODE_BY_ID and isinstance(rows, list):
            records[mid] = [r for r in rows
                            if isinstance(r, dict) and isinstance(r.get("score"), int)][:RECORD_KEEP]
def best_score(mid):
    if mid == "stage":
        return stage_data.get(str(stage_no), {}).get("score", 0)
    rows = records.get(mid, [])
    return rows[0]["score"] if rows else 0
def record_score():
    global new_record
    if score <= 0 or mode_id == "stage":
        return
    old_best = best_score(mode_id)
    rows = records.get(mode_id, []) + [{"score": score, "date": time.strftime("%Y-%m-%d")}]
    rows.sort(key=lambda r: r["score"], reverse=True)
    records[mode_id] = rows[:RECORD_KEEP]
    new_record = score > old_best
    write_json(RECORDS_FILE, records)
def stats_path():
    return os.path.join(APP_DIR, STATS_FILE)
def load_stats():
    global stats, achievements, stage_data, seen_lines, eggs_found
    stats = dict(DEFAULT_STATS)
    achievements = {}
    stage_data = {}
    seen_lines = {}
    eggs_found = {}
    data = read_json(STATS_FILE)
    if not isinstance(data, dict):
        return
    ids = [a[0] for a in ACHIEVEMENTS]
    section = {name: data.get(name) if isinstance(data.get(name), dict) else {}
               for name in ("stats", "achievements", "stages")}
    for k, v in section["stats"].items():
        if k in stats and isinstance(v, int):
            stats[k] = v
    for k, v in section["achievements"].items():
        if k in ids and isinstance(v, str):
            achievements[k] = v
    for k, v in section["stages"].items():
        if (isinstance(k, str) and k.isdigit() and 1 <= int(k) <= len(STAGES) and isinstance(v, dict)
                and isinstance(v.get("stars"), int) and isinstance(v.get("score"), int)):
            stage_data[k] = {"stars": max(0, min(3, v["stars"])), "score": max(0, v["score"])}
    gallery = data.get("gallery") if isinstance(data.get("gallery"), dict) else {}
    for name, nums in gallery.items():
        if name in SPEECH and isinstance(nums, list):
            ok = sorted({n for n in nums if isinstance(n, int) and 0 <= n < len(SPEECH[name])})
            if ok:
                seen_lines[name] = ok
    eggs = data.get("eggs") if isinstance(data.get("eggs"), dict) else {}
    for k, v in eggs.items():
        if k in EGG_BY_ID and isinstance(v, str):
            eggs_found[k] = v
def save_stats():
    write_json(STATS_FILE, {"stats": stats, "achievements": achievements, "stages": stage_data,
                            "gallery": seen_lines, "eggs": eggs_found})
def add_stat(name, amount=1):
    stats[name] = stats.get(name, 0) + amount
def set_stat_max(name, value):
    stats[name] = max(stats.get(name, 0), value)
def toast(text):
    toasts.append([text, 60])
def check_achievements():
    for aid, name, desc, test in ACHIEVEMENTS:
        if aid not in achievements and test(stats):
            achievements[aid] = time.strftime("%Y-%m-%d")
            toast("도전 과제 달성!  " + name)
def finish_game_stats():
    global game_counted
    if game_counted:
        return
    game_counted = True
    add_stat("games")
    add_stat("total_score", score)
    set_stat_max("best_score", score)
    if MODE_BY_ID[mode_id]["levels"]:
        set_stat_max("best_level", level)
    stats["stages_cleared"] = sum(1 for v in stage_data.values() if v["stars"] > 0)
    stats["stars"] = sum(v["stars"] for v in stage_data.values())
    check_achievements()
    save_stats()
def goal_key(goal):
    return "pop_" + goal[1] if goal[0] == "pop" else goal[0]
def goal_target(goal):
    return goal[-1]
def goal_value(goal):
    if goal[0] == "score":
        return score
    return goal_count.get(goal_key(goal), 0)
def goal_name(goal):
    if goal[0] == "pop":
        return COLOR_NAMES[goal[1]] + " 모양"
    return {"pops": "모양", "stone": "돌덩이", "ice": "얼음", "box": "선물 상자", "mouse": "생쥐",
            "chain": "연쇄", "score": "점수"}[goal[0]]
def count_goal(key, amount=1):
    if mode_id == "stage":
        goal_count[key] = goal_count.get(key, 0) + amount
def goals_done():
    return all(goal_value(g) >= goal_target(g) for g in STAGES[stage_no - 1]["goals"])
def stage_stars():
    ratio = blocks_left / STAGES[stage_no - 1]["blocks"]
    return 3 if ratio >= 0.4 else 2 if ratio >= 0.2 else 1
def save_stage_result():
    global new_record
    key = str(stage_no)
    old = stage_data.get(key, {"stars": 0, "score": 0})
    new_record = score > old["score"]
    stage_data[key] = {"stars": max(old["stars"], stage_stars()), "score": max(old["score"], score)}
def stage_unlocked(n):
    return n == 1 or stage_data.get(str(n - 1), {}).get("stars", 0) > 0
def stage_check():
    global over_reason
    if mode_id != "stage":
        return False
    if goals_done():
        over_reason = "clear"
        save_stage_result()
        game_over()
        return True
    if blocks_left <= 0:
        over_reason = "fail"
        game_over()
        return True
    return False
# [AI 제작] 끝
# [직접 제작 #13] 시작 — 한 줄씩 아래로 채우기 — 야옹야옹(drop_neko), 제비뽑기(random.choice)
def col_land(x):
    y = -1
    for yy in range(ROWS):
        if board[yy][x] != "":
            break
        y = yy
    return y
def compress_board():
    for x in range(COLS):
        blocks = []
        for y in range(ROWS):
            if board[y][x] != "":
                blocks.append(board[y][x])
        col = []
        for i in range(ROWS - len(blocks)):
            col.append("")
        for b in blocks:
            col.append(b)
        for y in range(ROWS):
            board[y][x] = col[y]
def drop_from_top(code):
    cols = []
    for x in range(COLS):
        if col_land(x) >= 2:
            cols.append(x)
    if len(cols) == 0:
        return False
    board[0][random.choice(cols)] = code
    return True
# [직접 제작 #13] 끝
# [AI 제작] 시작
def trigger_event(name):
    global golden_turns, fog_turns
    title, desc = EVENTS[name]
    show_banner(title, desc)
    add_stat("events")
    play_sfx("combo")
    changed = False
    if name in ("rain", "gift", "mice"):
        code, n = {"rain": ("?", 3), "gift": ("X", 2), "mice": ("M", 1)}[name]
        for i in range(n):
            if drop_from_top(random.choice(BLOCK_KINDS) if code == "?" else code):
                changed = True
    elif name == "cold":
        cells = [(x, y) for y in range(ROWS) for x in range(COLS) if board[y][x] in FROZEN]
        for x, y in random.sample(cells, min(3, len(cells))):
            board[y][x] = FROZEN[board[y][x]]
            burst_dust(x, y)
    elif name == "quake":
        d = random.choice((-1, 1))
        for y in range(ROWS - 3, ROWS):
            row = board[y]
            board[y] = row[-d:] + row[:-d]
        start_shake(4)
        changed = True
    elif name == "golden":
        golden_turns = GOLDEN_TURNS
    elif name == "fog":
        fog_turns = FOG_TURNS
    return changed
def move_mice():
    moved = False
    for x, y in [(x, y) for y in range(ROWS) for x in range(COLS) if board[y][x] == "M"]:
        dirs = [d for d in (-1, 1) if 0 <= x + d < COLS]
        random.shuffle(dirs)
        for d in dirs:
            ny = col_land(x + d)
            if ny < 1 or ny < y - 1:
                continue
            board[y][x] = ""
            board[ny][x + d] = "M"
            moved = True
            break
    return moved
def end_turn():
    global turns, fever_turns, golden_turns, fog_turns, next_event
    turns = turns + 1
    fever_turns = max(0, fever_turns - 1)
    golden_turns = max(0, golden_turns - 1)
    fog_turns = max(0, fog_turns - 1)
    if stage_check():
        return False
    changed = move_mice()
    if MODE_BY_ID[mode_id]["events"] and turns >= next_event:
        next_event = turns + EVENT_INTERVAL
        if trigger_event(random.choice(list(EVENTS))):
            changed = True
    return changed
ITEM_WEIGHTS = {"hammer": 3, "broom": 2, "shuffle": 2, "potion": 2, "rewind": 1}
aim_mouse = (-1, -1)
def give_random_item():
    ids = list(ITEM_WEIGHTS)
    pick = random.choices(ids, weights=[ITEM_WEIGHTS[i] for i in ids])[0]
    items[pick] = items.get(pick, 0) + 1
    toast("아이템 획득: " + ITEM_BY_ID[pick]["name"])
    return pick
def spend(item_id):
    items[item_id] = items.get(item_id, 0) - 1
    add_stat("items_used")
    play_sfx("pop")
def top_block_row(x):
    for y in range(ROWS):
        if board[y][x] != "":
            return y
    return ROWS - 1
def start_item_cascade():
    global item_resume, index, chain
    item_resume = True
    chain = 0
    index = 6
def use_item(item_id):
    global item_aim, aim_x, aim_y, block
    item = ITEM_BY_ID[item_id]
    if items.get(item_id, 0) <= 0:
        toast(item["name"] + " 아이템이 없어요")
        return False
    if item["target"]:
        item_aim = item_id
        aim_x = bx
        aim_y = top_block_row(bx)
        play_sfx("click")
        return True
    if item_id == "shuffle":
        spots = [(x, y) for y in range(ROWS) for x in range(COLS) if board[y][x] in BLOCK_COLORS]
        if len(spots) < 2:
            toast("섞을 블록이 없어요")
            return False
        colors = [board[y][x] for x, y in spots]
        random.shuffle(colors)
        for (x, y), c in zip(spots, colors):
            board[y][x] = c
        spend(item_id)
        start_item_cascade()
    elif item_id == "potion":
        if block == "W":
            toast("이미 무지개 블록이에요")
            return False
        block = "W"
        spend(item_id)
        cx, cy = cell_center(bx, by)
        add_float(cx, cy, "RAINBOW", 100)
    elif item_id == "rewind":
        if snap_prev is None:
            toast("블록을 하나 놓은 뒤에 되감을 수 있어요")
            return False
        spend(item_id)
        restore_snapshot(snap_prev)
    return True
def break_cell(x, y):
    code = board[y][x]
    if code == "":
        return False
    if code == "X":
        open_box(x, y)
    elif code == "M":
        catch_mouse(x, y)
    else:
        board[y][x] = ""
        burst_dust(x, y, code if code in BLOCK_COLORS else "")
        if code in "Ss":
            add_stat("stones")
            count_goal("stone")
        elif code in THAWED:
            add_stat("ice")
            count_goal("ice")
    return True
def apply_aim():
    global item_aim
    if item_aim == "hammer":
        if not break_cell(aim_x, aim_y):
            toast("빈칸이에요. 블록이 있는 칸을 고르세요")
            return
    else:
        if not any(board[aim_y][x] != "" for x in range(COLS)):
            toast("빈 줄이에요. 블록이 있는 줄을 고르세요")
            return
        for x in range(COLS):
            break_cell(x, aim_y)
    spend(item_aim)
    item_aim = ""
    start_shake(1)
    start_item_cascade()
def cell_at(px, py):
    x = int((px - BOARD_X) // CELL)
    y = int((py - BOARD_Y) // CELL)
    if 0 <= x < COLS and 0 <= y < ROWS:
        return x, y
    return None
def item_slot_box(i):
    pw, gap = S(132), S(30)
    x0 = PANEL_X - S(12) + S(18) + i * (pw + gap)
    return x0, SILL_Y + S(13) + max(2, S(3)) + S(3), x0 + pw, WIN_H - S(3)
def item_slot_at(px, py):
    for i in range(len(ITEMS)):
        x0, y0, x1, y1 = item_slot_box(i)
        if x0 <= px <= x1 and y0 <= py <= y1:
            return i
    return -1
def aim_step():
    global item_aim, aim_x, aim_y, aim_mouse
    for k in keys:
        if k in ("Escape", "BackSpace") or k == ITEM_BY_ID[item_aim]["key"]:
            item_aim = ""
            play_sfx("click")
            return
        if k == "Left":
            aim_x = max(0, aim_x - 1)
        elif k == "Right":
            aim_x = min(COLS - 1, aim_x + 1)
        elif k == "Up":
            aim_y = max(0, aim_y - 1)
        elif k == "Down":
            aim_y = min(ROWS - 1, aim_y + 1)
        elif k in ("Return", "space"):
            apply_aim()
            return
    cell = cell_at(mouse_x, mouse_y)
    if cell and (mouse_x, mouse_y) != aim_mouse:
        aim_x, aim_y = cell
    aim_mouse = (mouse_x, mouse_y)
    if mouse_c == 1:
        if cell:
            aim_x, aim_y = cell
            apply_aim()
        else:
            item_aim = ""
            play_sfx("click")
def swap_hold():
    global block, hold, hold_used, bx, by, fall_count, hint_timer
    if hold_used:
        return
    if hold == "":
        hold = block
        spawn_block()
    else:
        if not is_empty(COLS // 2 - 1, 0):
            return
        block, hold = hold, block
        bx = COLS // 2 - 1
        by = 0
        fall_count = 0
    hold_used = True
    hint_timer = 0
    play_sfx("menu")
def take_snapshot():
    global snap_now, snap_prev
    snap_prev = snap_now
    snap_now = {"board": [row[:] for row in board], "block": block, "next": next_blocks[:],
                "bag": bag[:], "score": score, "pops": pops, "level": level,
                "max_chain": max_chain, "fever": fever, "fever_turns": fever_turns,
                "golden": golden_turns, "fog": fog_turns, "hold": hold, "goals": dict(goal_count),
                "left": blocks_left, "turns": turns, "next_event": next_event,
                "milestone": pop_milestone}
def restore_snapshot(snap):
    global block, score, pops, level, max_chain, fever, fever_turns, golden_turns, fog_turns
    global hold, goal_count, blocks_left, turns, next_event, pop_milestone, snap_now, snap_prev
    global bx, by, fall_count, hold_used, chain
    for y in range(ROWS):
        board[y] = snap["board"][y][:]
    next_blocks[:] = snap["next"]
    bag[:] = snap["bag"]
    block = snap["block"]
    score, pops, level = snap["score"], snap["pops"], snap["level"]
    max_chain, fever, fever_turns = snap["max_chain"], snap["fever"], snap["fever_turns"]
    golden_turns, fog_turns, hold = snap["golden"], snap["fog"], snap["hold"]
    goal_count = dict(snap["goals"])
    blocks_left, turns, next_event = snap["left"], snap["turns"], snap["next_event"]
    pop_milestone = snap["milestone"]
    bx = COLS // 2 - 1
    by = 0
    fall_count = 0
    hold_used = False
    chain = 0
    snap_now = snap
    snap_prev = None
    floats.clear()
    dust.clear()
    show_banner("REWIND", "바로 앞 블록을 놓기 전으로 돌아왔다")
def path_clear(x):
    for xx in range(min(bx, x), max(bx, x) + 1):
        if board[by][xx] != "":
            return False
    return True
def sim_place(x, y):
    gained = 0
    if block == "B":
        for cy in range(y - 1, y + 2):
            for cx in range(x - 1, x + 2):
                if 0 <= cx < COLS and 0 <= cy < ROWS and board[cy][cx] != "":
                    gained = gained + (6 if board[cy][cx] in "SsXM" else 2)
                    board[cy][cx] = ""
    else:
        board[y][x] = block
    step = 0
    while True:
        compress_board()
        cells, found = find_pops()
        if not cells:
            break
        step = step + 1
        gained = gained + sum(BLOCK_SCORES[k] for k, spots in found) * step
        for cx, cy in cells:
            board[cy][cx] = ""
    height = sum(1 for row in board if any(c != "" for c in row))
    bonus = 0
    if gained == 0 and block in BLOCK_COLORS:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and board[ny][nx] in (block, "W"):
                bonus = bonus + 3
    return gained * 10 - height * 4 + bonus + y
def compute_hint():
    global board, hint_spot, hint_timer
    real = board
    best, best_value = None, None
    for x in range(COLS):
        if not path_clear(x):
            continue
        y = by
        while is_empty(x, y + 1):
            y = y + 1
        board = [row[:] for row in real]
        try:
            value = sim_place(x, y)
        finally:
            board = real
        if best_value is None or value > best_value:
            best, best_value = (x, y), value
    hint_spot = best
    hint_timer = HINT_SHOW_FRAMES if best else 0
def dx_play_step():
    global idle_frames, hint_timer
    if hint_timer > 0:
        hint_timer = hint_timer - 1
    if item_aim != "":
        aim_step()
        return True
    idle_frames = 0 if keys else idle_frames + 1
    if auto_hint and idle_frames == HINT_IDLE_FRAMES:
        compute_hint()
    for k in keys:
        for item in ITEMS:
            if k == item["key"] and use_item(item["id"]) and (item_aim != "" or index != 2):
                return True
        if k in ("c", "C", "Shift_L", "Shift_R"):
            swap_hold()
        elif k in ("h", "H"):
            compute_hint()
    if mouse_c == 1:
        if over_box(HOLD_CX, HOLD_CY, HOLD_HALF, HOLD_HALF):
            swap_hold()
        i = item_slot_at(mouse_x, mouse_y)
        if i >= 0:
            use_item(ITEMS[i]["id"])
            return True
    return index != 2
# [AI 제작] 끝
# [직접 제작 #14] 시작 — 표정·대사 무작위로 고르기 + 상황 판정 — 제비뽑기(random.choice), 고양이 지수(RESULT[pts]), 야옹야옹(over_neko)
def show_face(name):
    global face, face_timer, lock_timer, face_changed, bubble_text
    face = name
    face_timer = FACE_RULES[name][0]
    lock_timer = FACE_RULES[name][1]
    face_changed = frame
    bubble_text = ""
    if name in SPEECH:
        lines = SPEECH[name]
        choices = []
        for i in range(len(lines)):
            choices.append(i)
        if len(choices) > 1 and name in last_line and last_line[name] in choices:
            choices.remove(last_line[name])
        n = random.choice(choices)
        last_line[name] = n
        bubble_text = lines[n]
        note_line(name, n)
        play_voice(name, n)
def is_locked():
    if lock_timer == None:
        return True
    if lock_timer > 0:
        return True
    return False
def request_face(name):
    if face == "over":
        return
    if name == "combo" and face == "happy":
        show_face(name)
        return
    if is_locked():
        return
    show_face(name)
def in_danger():
    for y in range(DANGER_ROWS):
        if board[y] != [""] * COLS:
            return True
    return False
def wanted_face():
    if index == 4:
        return "over"
    if in_danger():
        return "danger"
    if no_pop >= BORED_FRAMES:
        return "bored"
    return "rest"
# [직접 제작 #14] 끝
# [AI 제작] 시작
def update_face():
    global face_timer, lock_timer
    if index not in (2, 3, 4, 6):
        return
    if lock_timer is not None and lock_timer > 0:
        lock_timer = lock_timer - 1
    if face_timer is not None:
        face_timer = face_timer - 1
        if face_timer > 0:
            return
        face_timer = None
        lock_timer = 0
    if is_locked():
        return
    want = wanted_face()
    if want != face or FACE_RULES[face][0] is not None:
        show_face(want)
def reset_face():
    global face, face_timer, lock_timer, bubble_text
    face = "rest"
    face_timer = None
    lock_timer = 0
    bubble_text = ""
# [AI 제작] 끝
# [직접 제작 #15] 시작 — 대사 문자열 바꾸기 — 직업 바꾸기(job 문자열 변수)
def note_line(name, n):
    if name not in seen_lines:
        seen_lines[name] = []
    got = seen_lines[name]
    if n in got:
        return
    got.append(n)
    got.sort()
    if len(got) == 1:
        toast("갤러리에 새 표정!  " + FACE_INFO[name][0])
def say(name, text):
    global face, face_timer, lock_timer, face_changed, bubble_text
    face = name
    if name == "over":
        face_timer = None
        lock_timer = None
    else:
        face_timer = EGG_SAY_MS // FRAME_MS
        lock_timer = EGG_SAY_MS // FRAME_MS
    face_changed = frame
    bubble_text = text
# [직접 제작 #15] 끝
# [AI 제작] 시작
def find_egg(eid):
    if eid in eggs_found:
        return False
    eggs_found[eid] = time.strftime("%Y-%m-%d")
    toast("숨겨진 반응 발견!  " + EGG_BY_ID[eid][1])
    save_stats()
    return True
def egg(eid, line=None, sound=True):
    find_egg(eid)
    e = EGG_BY_ID[eid]
    if e[4] and index in (2, 3, 4, 6):
        say(e[4], line or e[5])
        if sound:
            play_sfx("combo")
def reset_egg_state():
    global lucky_done, rapid_done, bonus_items, konami_greet
    lucky_done = False
    rapid_done = False
    poke_frames.clear()
    drop_frames.clear()
    if bonus_items:
        bonus_items = False
        konami_greet = True
        for k in items:
            items[k] = items[k] + 1
def start_eggs():
    global konami_greet
    now = time.localtime()
    if konami_greet:
        konami_greet = False
        egg("konami", sound=False)
    elif now.tm_mon == 12 and now.tm_mday in (24, 25):
        egg("xmas", sound=False)
    elif now.tm_hour < 5:
        egg("owl", sound=False)
    else:
        return False
    return True
def note_drop():
    global rapid_done
    drop_frames.append(frame)
    while drop_frames and frame - drop_frames[0] > RAPID_FRAMES:
        drop_frames.pop(0)
    if len(drop_frames) >= RAPID_COUNT and not rapid_done:
        rapid_done = True
        egg("rapid")
def egg_play_step():
    global lucky_done, poke_line
    if not lucky_done and score >= LUCKY_SCORE:
        lucky_done = True
        egg("lucky")
    if mouse_c != 1 or item_aim != "" or on_pause_button() or item_slot_at(mouse_x, mouse_y) >= 0:
        return
    if not over_box(PANEL_CX, PHOTO_CY, PHOTO_W // 2 - S(60), PHOTO_H // 2 - S(10)):
        return
    poke_frames.append(frame)
    while poke_frames and frame - poke_frames[0] > POKE_FRAMES:
        poke_frames.pop(0)
    if len(poke_frames) >= POKE_COUNT:
        poke_frames.clear()
        egg("poke", POKE_LINES[poke_line % len(POKE_LINES)])
        poke_line = poke_line + 1
# [AI 제작] 끝
# [직접 제작 #16] 시작 — 입력한 글자 확인하기 — 텍스트 입력 필드(entry.get), 빠진 알파벳(정답 비교)
def title_secret(k):
    global bonus_items
    title_typed.append(k.lower())
    while len(title_typed) > len(KONAMI):
        title_typed.pop(0)
    typed = ""
    start = len(title_typed) - len(SECRET_NAME)
    if start < 0:
        start = 0
    for i in range(start, len(title_typed)):
        typed = typed + title_typed[i]
    if title_typed == KONAMI:
        title_typed.clear()
        find_egg("konami")
        bonus_items = True
        toast("비밀 명령 입력!  다음 판은 아이템이 하나씩 더")
        play_sfx("combo")
    elif typed == SECRET_NAME:
        title_typed.clear()
        find_egg("name")
        toast("\"" + EGG_BY_ID["name"][5] + "\"")
        play_sfx("combo")
# [직접 제작 #16] 끝
# [직접 제작 #17] 시작 — 게임 시작·게임 오버·방향키 이동 — 야옹야옹(index 1 초기화·index 6 GAME OVER), 캐릭터 이동(Left/Right/Down)
def start_game():
    global score, pops, level, no_pop, frame, chain_timer, index, last_pop
    for y in range(ROWS):
        board[y] = [""] * COLS
    bag.clear()
    next_blocks.clear()
    floats.clear()
    score = 0
    pops = 0
    level = 1
    reset_mode_state()
    reset_egg_state()
    no_pop = 0
    frame = 0
    last_pop = -9999
    chain_timer = 0
    reset_face()
    next_blocks.append(take_from_bag())
    next_blocks.append(take_from_bag())
    spawn_block()
    index = 2
    take_snapshot()
    play_sfx("start")
    if not start_eggs():
        show_face("normal")
    global bgm_wait_until
    start_len = sound_seconds(find_sfx(SFX_FILES["start"]))
    voice = find_sound("normal_1")
    if not voice:
        voice = find_sound("normal")
    voice_len = sound_seconds(voice)
    longest = start_len
    if voice_len > longest:
        longest = voice_len
    bgm_wait_until = frame + int((longest + BGM_GAP) * 1000 / FRAME_MS)
    start_banner()
def game_over():
    global index, timer, hiscore
    index = 4
    timer = 0
    if score > hiscore:
        hiscore = score
    record_score()
    if over_reason == "clear":
        show_face("combo")
        play_sfx("combo")
    elif score == 0:
        egg("zero", sound=False)
        play_sfx("over")
    else:
        show_face("over")
        play_sfx("over")
    finish_game_stats()
def hard_drop():
    global score, by
    y = landing_y()
    score = score + (y - by) * 2
    by = y
    note_drop()
    lock_block()
def play_step():
    global index, score, fall_count, no_pop
    if dx_play_step():
        return
    for k in keys:
        if k == "Left":
            try_move(-1, 0)
        elif k == "Right":
            try_move(1, 0)
        elif k == "Down":
            if try_move(0, 1):
                score = score + 1
                fall_count = 0
        elif k == "space":
            hard_drop()
            return
    no_pop = no_pop + 1
    fall_count = fall_count + 1
    if fall_count >= fall_frames():
        fall_count = 0
        if try_move(0, 1) == False:
            lock_block()
# [직접 제작 #17] 끝
# [AI 제작] 시작
try:
    from PIL import ImageDraw, ImageFilter, ImageChops
    PIL_DRAW = True
except ImportError:
    PIL_DRAW = False
WALL_COLOR = (27, 42, 36)
MORTAR_COLOR = (7, 13, 11)
PLAQUE_COLOR = "#0d1814"
GOLD_LIGHT = "#e2bf6e"
GOLD_DARK = "#7a5a22"
CREAM = "#f3e7c4"
LABEL_GOLD = "#d4b062"
HELP_COLOR = "#8fae9c"
PARCHMENT = "#f2e4bf"
GOLD_RAMP = ((0.00, (40, 26, 8)), (0.10, (150, 110, 44)), (0.22, (246, 222, 150)),
             (0.36, (196, 156, 72)), (0.46, (104, 74, 26)), (0.54, (88, 60, 20)),
             (0.62, (214, 180, 98)), (0.74, (255, 238, 172)), (0.88, (168, 126, 50)),
             (1.00, (34, 22, 6)))
FRAME_T = S(11)
PLAQUE_T = S(10)
RING_T = S(22)
NICHE_X0 = PANEL_CX - PHOTO_W // 2 - S(30)
NICHE_X1 = PANEL_CX + PHOTO_W // 2 + S(30)
NICHE_TOP = PANEL_TOP + INFO_H + S(18)
NICHE_RISE = S(70)
NICHE_SPRING = NICHE_TOP + NICHE_RISE
SILL_Y = PANEL_BOTTOM - S(24)
TORCH_Y = NICHE_TOP + S(130)
_side = (NICHE_X0 - RING_T - PANEL_X) // 2
TORCH_X = (PANEL_X + _side, PANEL_X + PANEL_W - _side)
PILLAR_W = min(S(50), _side * 6 // 5)
FLAME_SIZE = S(240)
FLAME_FRAMES = 12
FLARE_FRAMES = 10
EMBER_LIFE = 26
EMBER_COLORS = ("#e6fff0", "#b4ffd6", "#7af2b2", "#4fd393", "#36a874")
SMOKE_LIFE = 42
MOTE_COUNT = 20
embers = []
smoke = []
motes = []
GLINT_SPOTS = []
glint = [0, -99, 40]
img_scene = None
img_flame = []
img_smoke = []
img_glint = []
img_sill = None
img_mist = []
img_cover = None
sill_x = 0
def rgb(col):
    return tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
def shade(c, k):
    return tuple(max(0, min(255, int(v + k))) for v in c)
def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
def ramp(stops, f):
    for (f0, c0), (f1, c1) in zip(stops, stops[1:]):
        if f <= f1:
            return lerp(c0, c1, (f - f0) / max(1e-6, f1 - f0))
    return stops[-1][1]
def rrect(d, box, r, **kw):
    try:
        d.rounded_rectangle(box, r, **kw)
    except AttributeError:
        d.rectangle(box, **kw)
def soft_mask(size, shapes, blur, down=4):
    w, h = size
    m = Image.new("L", (max(1, w // down), max(1, h // down)), 0)
    md = ImageDraw.Draw(m)
    for kind, box, v in shapes:
        b = [c / down for c in box]
        if kind == "poly":
            md.polygon(list(zip(b[0::2], b[1::2])), fill=v)
        else:
            (md.ellipse if kind == "ellipse" else md.rectangle)(b, fill=v)
    m = m.filter(ImageFilter.GaussianBlur(max(1, blur / down)))
    return m.resize((w, h), Image.BILINEAR)
def tint(img, col, mask):
    layer = Image.new(img.mode, img.size, col if img.mode == "RGB" else col + (255,))
    return Image.composite(layer, img, mask)
def grain(img, sigma):
    n = Image.effect_noise(img.size, sigma).convert("RGB")
    return ImageChops.add(img, n, 1.0, -128)
def gold_frame(d, x0, y0, x1, y1, t, beads=True):
    for i in range(t):
        c = ramp(GOLD_RAMP, i / max(1, t - 1))
        a, b, top, bot = x0 + i, x1 - i, y0 + i, y1 - i
        d.line([a, top, b, top], fill=shade(c, 22))
        d.line([a, bot, b, bot], fill=shade(c, -26))
        d.line([a, top, a, bot], fill=shade(c, 10))
        d.line([b, top, b, bot], fill=shade(c, -14))
    if beads and t >= S(8):
        o = t * 0.5
        r = max(1, t // 8)
        step = max(5, t)
        for x in range(int(x0 + t * 2), int(x1 - t * 2), step):
            for y in (y0 + o, y1 - o):
                d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 212, 140), outline=(70, 48, 14))
        for y in range(int(y0 + t * 2), int(y1 - t * 2), step):
            for x in (x0 + o, x1 - o):
                d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 212, 140), outline=(70, 48, 14))
def gem(d, cx, cy, r, glints=True):
    d.ellipse([cx - r * 1.22, cy - r * 1.22, cx + r * 1.22, cy + r * 1.22], fill=(196, 156, 72),
              outline=(52, 36, 12))
    outer = [(cx + math.cos(math.pi / 8 + k * math.pi / 4) * r,
              cy + math.sin(math.pi / 8 + k * math.pi / 4) * r) for k in range(8)]
    inner = [(cx + (x - cx) * 0.52, cy + (y - cy) * 0.52) for x, y in outer]
    d.polygon(outer, fill=(10, 104, 58), outline=(4, 40, 22))
    for k in range(8):
        a, b = outer[k], outer[(k + 1) % 8]
        c = (14, 140, 78) if (a[1] + b[1]) / 2 < cy else (8, 84, 46)
        d.polygon([a, b, inner[(k + 1) % 8], inner[k]], fill=c)
    d.polygon(inner, fill=(46, 196, 118))
    d.polygon([inner[4], inner[5], inner[6], (cx, cy)], fill=(120, 236, 172))
    hr = max(1, r * 0.22)
    d.ellipse([cx - r * 0.5 - hr, cy - r * 0.5 - hr, cx - r * 0.5 + hr, cy - r * 0.5 + hr],
              fill=(228, 255, 240))
    if glints:
        GLINT_SPOTS.append((cx, cy, r))
def leaf(d, cx, cy, ang, length, width, fill, vein=None):
    pts = [(t / 8 * length, math.sin(t / 8 * math.pi) * width) for t in range(9)]
    pts += [(t / 8 * length, -math.sin(t / 8 * math.pi) * width) for t in range(7, 0, -1)]
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=fill)
    if vein:
        d.line([cx, cy, cx + length * 0.8 * ca, cy + length * 0.8 * sa], fill=vein, width=1)
def ornament(d, cx, cy, r):
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        leaf(d, cx, cy, a, r * 1.75, r * 0.42, (150, 110, 40), (246, 222, 150))
    for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        bx, by = cx + ax * r * 1.3, cy + ay * r * 1.3
        d.ellipse([bx - r * 0.28, by - r * 0.28, bx + r * 0.28, by + r * 0.28],
                  fill=(240, 212, 140), outline=(52, 36, 12))
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
              fill=rgb(GOLD_LIGHT), outline=(52, 36, 12))
    k = r * 0.66
    d.polygon([(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)], fill=rgb(GOLD_DARK))
    gem(d, cx, cy, r * 0.42)
def frame_ornaments(d, x0, y0, x1, y1, t, r, small_left=False):
    h = t / 2
    for cx, cy in ((x0 + h, y0 + h), (x1 - h, y0 + h), (x0 + h, y1 - h), (x1 - h, y1 - h)):
        ornament(d, cx, cy, r * 0.6 if small_left and cx < (x0 + x1) / 2 else r)
    if y1 - y0 > x1 - x0:
        ornament(d, x0 + h, (y0 + y1) / 2, r * 0.75)
        ornament(d, x1 - h, (y0 + y1) / 2, r * 0.75)
    else:
        ornament(d, (x0 + x1) / 2, y1 - h, r * 0.75)
def build_wall(rnd):
    img = Image.new("RGB", (WIN_W, WIN_H), MORTAR_COLOR)
    d = ImageDraw.Draw(img)
    bh, gap = S(34), max(1, S(3))
    for row in range(WIN_H // bh + 1):
        y0 = row * bh
        x0 = -rnd.randint(0, S(60))
        while x0 < WIN_W:
            bw = rnd.randint(S(54), S(104))
            c = shade(WALL_COLOR, rnd.randint(-8, 8))
            c = (c[0], c[1] + rnd.randint(-3, 3), c[2] + rnd.randint(-2, 2))
            if rnd.random() < 0.07:
                c = shade(c, -10) if rnd.random() < 0.5 else (c[0] - 4, c[1] + 6, c[2] + 2)
            bx0, by0, bx1, by1 = x0 + gap, y0 + gap, x0 + bw - 1, y0 + bh - 1
            d.rectangle([bx0, by0, bx1, by1], fill=c)
            w2 = max(1, S(2))
            d.line([bx0, by1, bx0, by0, bx1, by0], fill=shade(c, 14), width=w2)
            d.line([bx0 + 1, by1, bx1, by1, bx1, by0 + 1], fill=shade(c, -11), width=w2)
            for cx, cy, sx, sy in ((bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1),
                                   (bx1, by1, -1, -1)):
                if rnd.random() < 0.18:
                    k = rnd.randint(S(3), S(8))
                    d.polygon([(cx, cy), (cx + sx * k, cy), (cx, cy + sy * k)], fill=MORTAR_COLOR)
            if rnd.random() < 0.08:
                px, py = rnd.randint(bx0, max(bx0, bx1)), by0
                pts = [(px, py)]
                for i in range(3):
                    px, py = px + rnd.randint(-S(8), S(8)), min(py + bh // 3, by1)
                    pts.append((px, py))
                d.line(pts, fill=MORTAR_COLOR, width=1)
            x0 = x0 + bw
    img = grain(img, 9)
    blot = Image.effect_noise((max(2, WIN_W // 48), max(2, WIN_H // 48)), 40)
    blot = blot.resize((WIN_W, WIN_H), Image.BICUBIC).point(lambda v: 128 + (v - 128) // 3)
    img = ImageChops.add(img, blot.convert("RGB"), 1.0, -128)
    streaks = []
    for i in range(14):
        x = rnd.randint(0, WIN_W)
        w = rnd.randint(S(10), S(26))
        streaks.append(("ellipse", (x - w, -S(40), x + w, rnd.randint(WIN_H // 4, WIN_H * 2 // 3)),
                        rnd.randint(40, 90)))
    img = tint(img, (4, 9, 7), soft_mask(img.size, streaks, S(10)))
    moss = []
    for i in range(30):
        x = rnd.randint(0, WIN_W)
        y = WIN_H - rnd.randint(0, WIN_H // 5)
        r = rnd.randint(S(20), S(60))
        moss.append(("ellipse", (x - r * 2, y - r, x + r * 2, y + r), rnd.randint(60, 120)))
    return tint(img, (34, 74, 44), soft_mask(img.size, moss, S(18)))
def draw_pillar(d, tx, rnd):
    x0, x1 = tx - PILLAR_W // 2, tx + PILLAR_W // 2
    top, bot = NICHE_TOP + S(22), SILL_Y
    base = shade(WALL_COLOR, 18)
    for i in range(x1 - x0 + 1):
        f = i / max(1, x1 - x0)
        k = 28 * (1 - min(1, abs(f - 0.38) * 2.2)) - 16
        d.line([x0 + i, top, x0 + i, bot], fill=shade(base, k))
    step = max(4, PILLAR_W // 6)
    for x in range(x0 + step, x1 - 2, step):
        d.line([x, top + S(4), x, bot], fill=shade(base, -26), width=max(1, S(2)))
        d.line([x + max(1, S(2)), top + S(4), x + max(1, S(2)), bot], fill=shade(base, 10))
    for y in range(top + S(60), bot, S(60)):
        d.line([x0, y, x1, y], fill=shade(base, -30), width=1)
    cap = shade(WALL_COLOR, 30)
    d.rectangle([x0 - S(10), NICHE_TOP - S(6), x1 + S(10), NICHE_TOP + S(6)], fill=cap,
                outline=MORTAR_COLOR)
    d.line([x0 - S(10), NICHE_TOP - S(6), x1 + S(10), NICHE_TOP - S(6)], fill=shade(cap, 20))
    d.rectangle([x0 - S(5), NICHE_TOP + S(6), x1 + S(5), NICHE_TOP + S(16)], fill=shade(cap, -8),
                outline=MORTAR_COLOR)
    for i in range(max(2, S(4))):
        c = ramp(GOLD_RAMP, i / max(1, S(4) - 1))
        d.line([x0, NICHE_TOP + S(17) + i, x1, NICHE_TOP + S(17) + i], fill=c)
def draw_sconce(d, tx):
    iron, dark, hi = (40, 44, 46), (12, 14, 15), (110, 116, 118)
    py0, py1 = TORCH_Y + S(30), TORCH_Y + S(76)
    rrect(d, [tx - S(13), py0, tx + S(13), py1], S(4), fill=iron, outline=dark)
    for ry in (py0 + S(7), py1 - S(7)):
        for rx in (tx - S(7), tx + S(7)):
            r = max(1, S(2))
            d.ellipse([rx - r, ry - r, rx + r, ry + r], fill=hi, outline=dark)
    d.polygon([(tx - S(4), py0 + S(4)), (tx + S(4), py0 + S(4)), (tx + S(6), TORCH_Y + S(14)),
               (tx - S(6), TORCH_Y + S(14))], fill=iron, outline=dark)
    d.line([tx - S(3), py0 + S(4), tx - S(5), TORCH_Y + S(14)], fill=hi)
    d.polygon([(tx - S(18), TORCH_Y - S(4)), (tx + S(18), TORCH_Y - S(4)),
               (tx + S(10), TORCH_Y + S(16)), (tx - S(10), TORCH_Y + S(16))],
              fill=(58, 62, 64), outline=dark)
    for i in range(max(2, S(4))):
        c = ramp(GOLD_RAMP, i / max(1, S(4) - 1))
        d.line([tx - S(18) + i // 2, TORCH_Y - S(4) + i, tx + S(18) - i // 2, TORCH_Y - S(4) + i], fill=c)
    d.ellipse([tx - S(14), TORCH_Y - S(8), tx + S(14), TORCH_Y], fill=(16, 30, 22))
def draw_board_well(img, rnd):
    d = ImageDraw.Draw(img)
    for y in range(ROWS):
        for x in range(COLS):
            c = shade((12, 22, 18) if (x + y) % 2 == 0 else (14, 25, 21), rnd.randint(-2, 2))
            x0, y0 = BOARD_X + x * CELL, BOARD_Y + y * CELL
            d.rectangle([x0, y0, x0 + CELL - 1, y0 + CELL - 1], fill=c)
            d.line([x0, y0 + CELL - 1, x0, y0, x0 + CELL - 1, y0], fill=shade(c, -8))
            d.line([x0 + 1, y0 + CELL - 1, x0 + CELL - 1, y0 + CELL - 1, x0 + CELL - 1, y0 + 1],
                   fill=shade(c, 9))
    box = (BOARD_X, BOARD_Y, BOARD_X + BOARD_W, BOARD_Y + BOARD_H)
    img.paste(grain(img.crop(box), 5), box[:2])
    inner = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(inner)
    md.rectangle(box, fill=190)
    md.rectangle([box[0] + S(14), box[1] + S(18), box[2] - S(14), box[3] - S(10)], fill=0)
    inner = inner.filter(ImageFilter.GaussianBlur(S(9)))
    clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(clip).rectangle(box, fill=255)
    img.paste(tint(img, (0, 0, 0), ImageChops.darker(inner, clip)), (0, 0))
    y = BOARD_Y + DANGER_ROWS * CELL
    glow = soft_mask(img.size, [("rect", (BOARD_X, y - S(5), BOARD_X + BOARD_W, y + S(5)), 70)],
                     S(6), 2)
    img.paste(tint(img, (150, 30, 44), ImageChops.darker(glow, clip)), (0, 0))
    d = ImageDraw.Draw(img)
    for x in range(BOARD_X + S(12), BOARD_X + BOARD_W - S(6), S(24)):
        k = S(4)
        d.polygon([(x, y - k), (x + k, y), (x, y + k), (x - k, y)], fill=(176, 44, 60))
        d.line([x + S(8), y, x + S(16), y], fill=(130, 34, 48), width=max(1, S(2)))
    return img
def build_marble(w, h):
    n = Image.effect_noise((max(2, w // 22), max(2, h // 22)), 64).resize((w, h), Image.BICUBIC)
    n2 = Image.effect_noise((max(2, w // 7), max(2, h // 7)), 28).resize((w, h), Image.BICUBIC)
    n = ImageChops.add(n, n2, 1.0, -128)
    base = Image.new("RGB", (w, h), (13, 25, 21))
    base = ImageChops.add(base, n.point(lambda v: 128 + (v - 128) // 6).convert("RGB"), 1.0, -128)
    veins = n.point(lambda v: max(0, 255 - abs(v - 128) * 36)).filter(ImageFilter.GaussianBlur(1))
    base = Image.composite(Image.new("RGB", (w, h), (78, 108, 90)), base,
                           veins.point(lambda v: v * 40 // 100))
    gold = n.point(lambda v: max(0, 255 - abs(v - 92) * 70))
    base = Image.composite(Image.new("RGB", (w, h), (170, 136, 66)), base,
                           gold.point(lambda v: v * 30 // 100))
    return grain(base, 4)
def next_box():
    return (INFO_LEFT_CX - S(85), PANEL_TOP + S(46), INFO_LEFT_CX + S(85), PANEL_TOP + S(146))
def score_slot(i):
    x = INFO_RIGHT_X + (i % 2) * S(220)
    y = PANEL_TOP + S(50) + (i // 2) * S(50)
    return x + S(45), x + S(150), y
def draw_plaque(img):
    px0, py0, px1, py1 = PANEL_X, PANEL_TOP, PANEL_X + PANEL_W, PANEL_TOP + INFO_H
    img.paste(build_marble(px1 - px0, py1 - py0), (px0, py0))
    d = ImageDraw.Draw(img)
    o = PLAQUE_T + S(6)
    d.rectangle([px0 + o, py0 + o, px1 - o, py1 - o], outline=(120, 94, 44), width=1)
    d.rectangle([px0 + o + 2, py0 + o + 2, px1 - o - 2, py1 - o - 2], outline=(40, 32, 14), width=1)
    bx0, by0, bx1, by1 = next_box()
    d.rectangle([bx0, by0, bx1, by1], fill=rgb(NEXT_BOX_COLOR))
    for i in range(S(8)):
        c = shade(rgb(NEXT_BOX_COLOR), -int(8 * (1 - i / S(8))))
        d.line([bx0, by0 + i, bx1, by0 + i], fill=c)
        d.line([bx0 + i, by0, bx0 + i, by1], fill=c)
    gold_frame(d, bx0 - S(5), by0 - S(5), bx1 + S(5), by1 + S(5), S(5), beads=False)
    for i in range(4):
        lx, vx, y = score_slot(i)
        rrect(d, [vx - S(64), y - S(17), vx + S(64), y + S(17)], S(6), fill=(6, 12, 10),
              outline=(104, 80, 34))
        d.line([vx - S(58), y - S(15), vx + S(58), y - S(15)], fill=(0, 0, 0), width=max(1, S(2)))
        d.line([vx - S(58), y + S(16), vx + S(58), y + S(16)], fill=(38, 58, 48))
        k = S(4)
        d.polygon([(lx - S(46), y - k), (lx - S(46) + k, y), (lx - S(46), y + k),
                   (lx - S(46) - k, y)], fill=rgb(GOLD_LIGHT))
    cy = PANEL_TOP + S(128)
    cx = INFO_RIGHT_X + S(220)
    for side in (-1, 1):
        for i in range(S(190)):
            a = 1 - i / S(190)
            c = lerp((40, 34, 18), rgb(GOLD_LIGHT), a)
            d.point((cx + side * (S(10) + i), cy), fill=c)
    k = S(5)
    d.polygon([(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)], fill=rgb(GOLD_LIGHT),
              outline=(52, 36, 12))
    gold_frame(d, px0, py0, px1, py1, PLAQUE_T)
    frame_ornaments(d, px0, py0, px1, py1, PLAQUE_T, S(12), small_left=True)
def arch_point(a, rw, rh):
    return (NICHE_X0 + NICHE_X1) / 2 - math.cos(a) * rw, NICHE_SPRING - math.sin(a) * rh
def draw_niche(img, rnd):
    d = ImageDraw.Draw(img)
    x0, x1, top, spring = NICHE_X0, NICHE_X1, NICHE_TOP, NICHE_SPRING
    rw_i, rh_i = (x1 - x0) / 2, NICHE_RISE
    rw_o, rh_o = rw_i + RING_T, rh_i + RING_T
    stone = shade(WALL_COLOR, 20)
    n = 13
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        outer = [arch_point(a0 + (a1 - a0) * t / 4, rw_o, rh_o) for t in range(5)]
        inner = [arch_point(a1 - (a1 - a0) * t / 4, rw_i, rh_i) for t in range(5)]
        c = shade(stone, rnd.randint(-5, 6))
        d.polygon(outer + inner, fill=c, outline=MORTAR_COLOR)
        d.line(outer, fill=shade(c, 16), width=1)
    for side, xs in ((-1, x0 - RING_T), (1, x1)):
        for j, y in enumerate(range(spring, WIN_H, S(44))):
            ext = S(12) if j % 2 == 0 else 0
            bx0 = xs - ext if side < 0 else xs
            bx1 = xs + RING_T if side < 0 else xs + RING_T + ext
            c = shade(stone, rnd.randint(-5, 6))
            d.rectangle([bx0, y, bx1, y + S(44) - 1], fill=c, outline=MORTAR_COLOR)
            d.line([bx0 + 1, y + 1, bx1 - 1, y + 1], fill=shade(c, 16))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([x0, top, x1, spring + NICHE_RISE], fill=255)
    md.rectangle([x0, spring, x1, WIN_H], fill=255)
    back = Image.new("RGB", img.size, (8, 15, 12))
    bd = ImageDraw.Draw(back)
    for row, y in enumerate(range(top, WIN_H, S(24))):
        for x in range(x0 - (row % 2) * S(26), x1, S(52)):
            bd.rectangle([x + 1, y + 1, x + S(52) - 2, y + S(24) - 2], fill=shade((13, 23, 19),
                                                                               rnd.randint(-3, 3)))
    back = grain(back, 6)
    light = soft_mask(img.size, [("ellipse", (PANEL_CX - PHOTO_W * 0.46, PHOTO_CY - PHOTO_H * 0.62,
                                               PANEL_CX + PHOTO_W * 0.46, PHOTO_CY + PHOTO_H * 0.62),
                                   215)], S(80))
    back = Image.composite(ImageChops.add(back, Image.new("RGB", img.size, (24, 70, 50))), back, light)
    rays = []
    for i, (ox, w) in enumerate(((-0.30, 0.07), (-0.12, 0.05), (0.06, 0.08))):
        sx = PANEL_CX + PHOTO_W * ox
        rays.append(("poly", (sx, top, sx + PHOTO_W * w, top, sx + PHOTO_W * (w + 0.32), WIN_H,
                              sx + PHOTO_W * 0.32, WIN_H), 46 - i * 8))
    back = tint(back, (120, 200, 160), soft_mask(img.size, rays, S(16)))
    edge = mask.filter(ImageFilter.GaussianBlur(S(20)))
    back = tint(back, (0, 0, 0), ImageChops.subtract(mask, edge).point(lambda v: min(255, v * 2)))
    img.paste(back, (0, 0), mask)
    d = ImageDraw.Draw(img)
    for w, col in ((max(3, S(4)), (90, 64, 22)), (max(2, S(2)), rgb(GOLD_LIGHT))):
        d.arc([x0, top, x1, spring + NICHE_RISE], 180, 360, fill=col, width=w)
        d.line([x0, spring, x0, WIN_H], fill=col, width=w)
        d.line([x1 - w + 1, spring, x1 - w + 1, WIN_H], fill=col, width=w)
    kx, ky = PANEL_CX, top - RING_T // 2
    d.polygon([(kx - S(20), ky - S(20)), (kx + S(20), ky - S(20)), (kx + S(13), ky + S(18)),
               (kx - S(13), ky + S(18))], fill=shade(WALL_COLOR, 36), outline=MORTAR_COLOR)
    d.polygon([(kx - S(14), ky - S(15)), (kx + S(14), ky - S(15)), (kx + S(9), ky + S(13)),
               (kx - S(9), ky + S(13))], outline=shade(WALL_COLOR, 12))
    gem(d, kx, ky - S(2), S(8))
    draw_ivy(d, rnd, rw_o, rh_o)
    return draw_webs(img)
def draw_ivy(d, rnd, rw, rh):
    for start, end, steps in ((0.56, 0.02, 34), (0.44, 0.30, 12)):
        prev = None
        for s in range(steps):
            a = math.pi * (start + (end - start) * s / steps)
            wob = math.sin(s * 0.9) * S(6)
            x, y = arch_point(a, rw + wob, rh + wob)
            if prev:
                d.line([prev, (x, y)], fill=(22, 54, 28), width=max(1, S(2)))
            prev = (x, y)
            if s % 2 == 0:
                ang = -a + math.pi / 2 + rnd.uniform(-0.9, 0.9) + (math.pi if s % 4 == 0 else 0)
                col = rnd.choice(((38, 104, 54), (52, 132, 70), (30, 86, 44), (64, 150, 80)))
                leaf(d, x, y, ang, rnd.randint(S(11), S(17)), rnd.randint(S(4), S(7)), col,
                     shade(col, 45))
        if end < 0.1:
            x, y = prev
            for s in range(10):
                ny = y + S(14)
                nx = x + math.sin(s) * S(5)
                d.line([(x, y), (nx, ny)], fill=(22, 54, 28), width=max(1, S(2)))
                x, y = nx, ny
                if s % 2 == 1:
                    col = rnd.choice(((30, 88, 44), (42, 112, 58), (24, 72, 36)))
                    leaf(d, x, y, rnd.uniform(0, 2 * math.pi), rnd.randint(S(9), S(14)), S(5), col,
                         shade(col, 40))
def draw_webs(img):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for side in (-1, 1):
        cx = NICHE_X0 + S(4) if side < 0 else NICHE_X1 - S(4)
        cy = NICHE_SPRING - S(6)
        angs = [math.radians(a) for a in (-70, -40, -12, 18, 50)]
        L = S(70)
        ends = []
        for a in angs:
            ex, ey = cx + side * math.cos(a) * L, cy + math.sin(a) * L
            d.line([cx, cy, ex, ey], fill=(220, 240, 230, 70), width=1)
            ends.append(a)
        for r in (S(16), S(30), S(45), S(60)):
            pts = [(cx + side * math.cos(a) * r, cy + math.sin(a) * r) for a in angs]
            for p, q in zip(pts, pts[1:]):
                mx, my = (p[0] + q[0]) / 2 - side * S(3), (p[1] + q[1]) / 2 + S(3)
                d.line([p, (mx, my), q], fill=(220, 240, 230, 55), width=1)
    out = img.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")
def build_scene():
    del GLINT_SPOTS[:]
    rnd = random.Random(7)
    img = build_wall(rnd)
    glow = [("ellipse", (tx - S(160), TORCH_Y - S(200), tx + S(160), TORCH_Y + S(150)), 120)
            for tx in TORCH_X]
    img = tint(img, (40, 120, 78), soft_mask(img.size, glow, S(70)))
    vig = soft_mask(img.size, [("ellipse", (-WIN_W * 0.15, -WIN_H * 0.2, WIN_W * 1.15,
                                             WIN_H * 1.2), 255)], WIN_H * 0.28, 8)
    img = Image.composite(img, img.point(lambda v: int(v * 0.35)), vig)
    bx0, by0 = BOARD_X - FRAME_T - S(2), BOARD_Y - FRAME_T - S(2)
    bx1, by1 = BOARD_X + BOARD_W + FRAME_T + S(2), BOARD_Y + BOARD_H + FRAME_T + S(2)
    px0, py0, px1, py1 = PANEL_X, PANEL_TOP, PANEL_X + PANEL_W, PANEL_TOP + INFO_H
    sh = S(9)
    shadows = [("rect", (bx0 + sh, by0 + sh, bx1 + sh, by1 + sh), 215),
               ("rect", (px0 + sh, py0 + sh, px1 + sh, py1 + sh), 205),
               ("rect", (NICHE_X0 - RING_T, NICHE_TOP + sh, NICHE_X1 + RING_T + sh * 2, WIN_H), 150)]
    for tx in TORCH_X:
        shadows.append(("rect", (tx - PILLAR_W // 2 + sh, NICHE_TOP, tx + PILLAR_W // 2 + sh, WIN_H), 150))
    img = tint(img, (0, 0, 0), soft_mask(img.size, shadows, S(16), 2))
    d = ImageDraw.Draw(img)
    for tx in TORCH_X:
        draw_pillar(d, tx, rnd)
    img = draw_niche(img, rnd)
    pil_glow = [("ellipse", (tx - S(70), TORCH_Y - S(120), tx + S(70), TORCH_Y + S(110)), 70)
                for tx in TORCH_X]
    img = tint(img, (60, 170, 110), soft_mask(img.size, pil_glow, S(40)))
    d = ImageDraw.Draw(img)
    for tx in TORCH_X:
        draw_sconce(d, tx)
    img = draw_board_well(img, rnd)
    d = ImageDraw.Draw(img)
    gold_frame(d, bx0, by0, bx1, by1, FRAME_T)
    frame_ornaments(d, bx0, by0, bx1, by1, FRAME_T, S(9))
    draw_plaque(img)
    return img
def build_sill():
    x0 = PANEL_X - S(12)
    w, h = WIN_W - x0, WIN_H - SILL_Y
    img = Image.new("RGB", (w, h), (30, 46, 40))
    d = ImageDraw.Draw(img)
    for i in range(S(10)):
        d.line([0, i, w, i], fill=lerp((66, 90, 78), (44, 62, 54), i / S(10)))
    d.line([0, 0, w, 0], fill=(206, 216, 196))
    d.rectangle([0, S(10), w, S(13)], fill=(18, 28, 24))
    for i in range(max(2, S(3))):
        d.line([0, S(13) + i, w, S(13) + i], fill=ramp(GOLD_RAMP, 0.15 + 0.6 * i / max(1, S(3) - 1)))
    top = S(13) + max(2, S(3)) + S(3)
    pw, gap = S(132), S(30)
    for x in range(S(18), w, pw + gap):
        bx1 = min(x + pw, w - S(6))
        d.rectangle([x, top, bx1, h - S(3)], fill=(22, 34, 30))
        d.line([x, h - S(3), x, top, bx1, top], fill=(12, 20, 17))
        d.line([x + 1, h - S(3), bx1, h - S(3), bx1, top + 1], fill=(48, 68, 60))
        gx = bx1 + gap / 2
        if gx < w - S(8):
            gem(d, gx, (top + h) / 2 - S(1), S(4), glints=False)
            GLINT_SPOTS.append((x0 + gx, SILL_Y + (top + h) / 2 - S(1), S(4)))
    img = grain(img, 6)
    return img, x0
def build_flame(bright, rnd):
    size = FLAME_SIZE
    cx, base = size / 2, size * 0.62
    power = rnd.uniform(0.8, 1.15) * (1.55 if bright else 1.0)
    halo = soft_mask((size, size), [("ellipse", (cx - size * 0.36, base - size * 0.46,
                                                 cx + size * 0.36, base + size * 0.2),
                                     int(min(255, 105 * power)))], size * 0.12, 2)
    img = Image.new("RGBA", (size, size), (70, 255, 150, 255))
    img.putalpha(halo)
    sw = rnd.uniform(0.85, 1.1) * (1.15 if bright else 1.0)
    sh = rnd.uniform(0.85, 1.15) * (1.25 if bright else 1.0)
    sway = rnd.uniform(-S(9), S(9))
    jitter = [rnd.uniform(-S(2), S(2)) for i in range(10)]
    tongue = (rnd.uniform(-S(8), S(8)), rnd.uniform(S(84), S(104)) * sh) if rnd.random() < 0.5 else None
    layers = ((1.0, (22, 170, 88, 210), S(5)), (0.68, (96, 255, 166, 240), S(3)),
              (0.38, (232, 255, 240, 255), S(4)), (0.2, (170, 236, 255, 255), S(3)))
    for k, col, blur in layers:
        part = Image.new("RGBA", (size, size), col[:3] + (0,))
        m = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(m)
        count = 10 if k > 0.5 else 5 if k > 0.3 else 2
        for j in range(count):
            t = j / 9
            r = S(24) * sw * k * (1 - t * 0.8)
            y = base - t * S(80) * sh * (0.6 + 0.4 * k)
            x = cx + sway * t * t + jitter[j] * t
            d.ellipse([x - r, y - r * 1.3, x + r, y + r], fill=col[3])
        if tongue and k > 0.5:
            r = S(5) * k
            d.ellipse([cx + tongue[0] - r, base - tongue[1] - r * 1.6, cx + tongue[0] + r,
                       base - tongue[1] + r], fill=col[3])
        part.putalpha(m.filter(ImageFilter.GaussianBlur(max(1, blur))))
        img.alpha_composite(part)
    return img
def build_puff(size, alpha, col):
    m = soft_mask((size, size), [("ellipse", (size * 0.18, size * 0.18, size * 0.82, size * 0.82),
                                  alpha)], size * 0.16, 2)
    img = Image.new("RGBA", (size, size), col + (255,))
    img.putalpha(m)
    return img
def build_glints():
    out = []
    for k in (0.35, 0.6, 0.85, 1.0):
        size = max(8, int(S(34) * k)) | 1
        c = size // 2
        img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        for (dx, dy) in ((1, 0), (0, 1)):
            for i in range(c):
                a = int(235 * (1 - i / c) ** 1.6)
                w = max(0, int((1 - i / c) * size * 0.06))
                for s in (-1, 1):
                    x, y = c + dx * i * s, c + dy * i * s
                    d.ellipse([x - w, y - w, x + w, y + w], fill=(240, 255, 245, a))
        r = max(1, size // 9)
        d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 255, 255, 255))
        out.append(img.filter(ImageFilter.GaussianBlur(0.6)))
    return out
def build_mist(w, h, alpha):
    m = soft_mask((w, h), [("ellipse", (w * 0.08, h * 0.25, w * 0.92, h * 0.85), alpha)], S(22), 2)
    img = Image.new("RGBA", (w, h), (170, 215, 192, 255))
    img.putalpha(m)
    return img
def dungeon_photo(img):
    if not PIL_DRAW:
        return img
    w, h = img.size
    a = img.getchannel("A")
    fade = Image.new("L", (w, h), 255)
    fd = ImageDraw.Draw(fade)
    top = max(1, h * 6 // 100)
    for y in range(top):
        fd.line([0, y, w, y], fill=int(255 * y / top))
    a = ImageChops.multiply(a, fade)
    box = a.getbbox()
    if box:
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        rx, ry = (box[2] - box[0]) / 2 * 1.16, (box[3] - box[1]) / 2 * 1.2
        vig = soft_mask((w, h), [("ellipse", (cx - rx, cy - ry, cx + rx, cy + ry), 255)], S(34), 2)
        a = ImageChops.multiply(a, vig)
    img.putalpha(a)
    rim = Image.new("RGBA", (w, h), (80, 240, 160, 255))
    rim.putalpha(a.filter(ImageFilter.GaussianBlur(S(10))).point(lambda v: v * 45 // 100))
    rim.alpha_composite(img)
    return rim
def cover_boxes():
    bx0, by0, bx1, by1 = next_box()
    return ((bx0 - S(10), by0, bx0 + S(2), by1), (bx1 - S(2), by0, bx1 + S(NEXT_SLIDE_GAP), by1))
def make_motes():
    for i in range(MOTE_COUNT):
        motes.append([random.uniform(NICHE_X0 + S(20), NICHE_X1 - S(20)),
                      random.uniform(NICHE_TOP + S(40), SILL_Y), random.uniform(0, 6.3),
                      random.uniform(0.15, 0.45) * SCALE])
def load_baked_scene():
    global img_scene, img_flame, img_sill, img_mist, img_smoke, img_glint, img_cover, sill_x
    scene = baked("scene")
    if scene is None:
        return False
    img_scene = scene
    cvs.create_image(0, 0, image=img_scene, anchor="nw", tag="BG")
    sill_x = PANEL_X - S(12)
    img_sill = baked("sill")
    covers = [baked("cover%d" % i) for i in range(2)]
    img_cover = None
    if None not in covers:
        img_cover = [(im, box[0], box[1]) for im, box in zip(covers, cover_boxes())]
    flames = [[], []]
    for k, tag in enumerate(("n", "b")):
        for i in range(FLAME_FRAMES):
            im = baked("flame_%s%d" % (tag, i))
            if im is not None:
                flames[k].append(im)
    img_flame = flames if flames[0] and flames[1] else []
    img_smoke = [im for im in (baked("smoke%d" % i) for i in range(3)) if im is not None]
    if len(img_smoke) < 3:
        img_smoke = []
    img_glint = [im for im in (baked("glint%d" % i) for i in range(4)) if im is not None]
    if len(img_glint) < 4:
        img_glint = []
    img_mist = [im for im in (baked("mist%d" % i) for i in range(2)) if im is not None]
    make_motes()
    return True
def draw_background():
    global img_scene, img_flame, img_sill, img_mist, img_smoke, img_glint, img_cover, sill_x
    if HAS_PIL and PIL_DRAW:
        scene = build_scene()
        sill, sill_x = build_sill()
        img_scene = bake("scene", scene)
        cvs.create_image(0, 0, image=img_scene, anchor="nw", tag="BG")
        img_cover = []
        for i, box in enumerate(cover_boxes()):
            img_cover.append((bake("cover%d" % i, scene.crop(box)), box[0], box[1]))
        rnd = random.Random(11)
        img_flame = [[bake("flame_n%d" % i, build_flame(False, rnd)) for i in range(FLAME_FRAMES)],
                     [bake("flame_b%d" % i, build_flame(True, rnd)) for i in range(FLAME_FRAMES)]]
        img_smoke = [bake("smoke0", build_puff(S(34), 80, (96, 128, 112))),
                     bake("smoke1", build_puff(S(50), 52, (90, 118, 104))),
                     bake("smoke2", build_puff(S(70), 26, (84, 108, 96)))]
        img_glint = [bake("glint%d" % i, g) for i, g in enumerate(build_glints())]
        img_sill = bake("sill", sill)
        img_mist = [bake("mist0", build_mist(S(420), S(110), 46)),
                    bake("mist1", build_mist(S(300), S(80), 60))]
        make_motes()
        if BAKE:
            open(os.path.join(ART_CELL_DIR, "done.txt"), "w").write("CELL %d\n" % CELL)
        return
    if USE_ART and load_baked_scene():
        return
    sill_x = PANEL_X - S(12)
    cvs.create_rectangle(0, 0, WIN_W, WIN_H, fill="#14211c", outline="", tag="BG")
    for t, col in ((FRAME_T, GOLD_DARK), (FRAME_T * 3 // 4, GOLD_LIGHT), (FRAME_T // 3, GOLD_DARK)):
        cvs.create_rectangle(BOARD_X - t, BOARD_Y - t, BOARD_X + BOARD_W + t, BOARD_Y + BOARD_H + t,
                             fill=col, outline="", tag="BG")
    for y in range(ROWS):
        for x in range(COLS):
            x0, y0 = BOARD_X + x * CELL, BOARD_Y + y * CELL
            cvs.create_rectangle(x0, y0, x0 + CELL, y0 + CELL, outline="#162a22",
                                 fill="#0c1612" if (x + y) % 2 == 0 else "#0e1a15", tag="BG")
    cvs.create_line(BOARD_X, BOARD_Y + DANGER_ROWS * CELL, BOARD_X + BOARD_W,
                    BOARD_Y + DANGER_ROWS * CELL, fill="#82343f", width=S(2), dash=(6, 4), tag="BG")
    cvs.create_rectangle(PANEL_X, PANEL_TOP, PANEL_X + PANEL_W, PANEL_TOP + INFO_H, fill=PLAQUE_COLOR,
                         outline=GOLD_LIGHT, width=PLAQUE_T // 2, tag="BG")
    cvs.create_rectangle(NICHE_X0, NICHE_SPRING, NICHE_X1, WIN_H, fill="#081210", outline="", tag="BG")
    cvs.create_arc(NICHE_X0, NICHE_TOP, NICHE_X1, NICHE_TOP + NICHE_RISE * 2, start=0, extent=180,
                   fill="#081210", outline=GOLD_LIGHT, width=S(3), tag="BG")
    for tx in TORCH_X:
        cvs.create_rectangle(tx - PILLAR_W // 2, NICHE_TOP, tx + PILLAR_W // 2, WIN_H,
                             fill="#22352d", outline="", tag="BG")
def draw_scene_back():
    if index in (0, 1, 7):
        return
    moving = index != 5 and confirm == ""
    for m in motes:
        if moving:
            m[1] = m[1] - m[3]
            if m[1] < NICHE_TOP + S(30):
                m[1] = SILL_Y
        x = m[0] + math.sin(frame * 0.03 + m[2]) * S(12)
        b = 0.5 + 0.5 * math.sin(frame * 0.15 + m[2] * 3)
        col = "#%02x%02x%02x" % lerp((36, 84, 62), (176, 236, 204), b * b)
        r = max(1, S(1.6))
        cvs.create_oval(x - r, m[1] - r, x + r, m[1] + r, fill=col, outline="", tag="DYN")
    flare = 0 <= frame - last_pop < FLARE_FRAMES or fever_turns > 0
    for tx in TORCH_X:
        if moving and frame % 4 == 0:
            smoke.append([tx + random.uniform(-S(4), S(4)), TORCH_Y - S(86), random.uniform(0, 6.3), 0])
        if moving and random.random() < (0.9 if flare else 0.3):
            embers.append([tx + random.uniform(-S(8), S(8)), TORCH_Y - S(70),
                           random.uniform(0, 6.3), EMBER_LIFE + random.randint(-6, 6)])
    for s in smoke[:]:
        if moving:
            s[1] = s[1] - S(1.3)
            s[3] = s[3] + 1
            if s[3] >= SMOKE_LIFE:
                smoke.remove(s)
                continue
        if img_smoke:
            x = s[0] + math.sin(s[2] + s[3] * 0.12) * S(8)
            cvs.create_image(x, s[1], image=img_smoke[min(2, s[3] * 3 // SMOKE_LIFE)], tag="DYN")
    for tx in TORCH_X:
        if img_flame:
            k = random.randrange(len(img_flame[0]))
            cvs.create_image(tx, TORCH_Y - S(10) - FLAME_SIZE * 0.12,
                             image=img_flame[1 if flare else 0][k], tag="DYN")
        else:
            h = S(30) + random.randint(0, S(10)) + (S(14) if flare else 0)
            cvs.create_oval(tx - S(12), TORCH_Y - h, tx + S(12), TORCH_Y + S(4), fill="#5dff9f",
                            outline="#1fa865", width=S(3), tag="DYN")
    for e in embers[:]:
        if moving:
            e[1] = e[1] - S(2)
            e[3] = e[3] - 1
            if e[3] <= 0:
                embers.remove(e)
                continue
        x = e[0] + math.sin(e[2] + frame * 0.3) * S(4)
        col = EMBER_COLORS[min(len(EMBER_COLORS) - 1, (EMBER_LIFE - e[3]) * len(EMBER_COLORS) // EMBER_LIFE)]
        r = max(1, S(2))
        cvs.create_oval(x - r, e[1] - r, x + r, e[1] + r, fill=col, outline="", tag="DYN")
def draw_scene_front():
    if index in (0, 1, 7):
        return
    if img_sill is not None:
        cvs.create_image(sill_x, SILL_Y, image=img_sill, anchor="nw", tag="DYN")
    else:
        cvs.create_rectangle(sill_x, SILL_Y, WIN_W, WIN_H, fill="#2b3f37", outline=GOLD_LIGHT,
                             width=S(2), tag="DYN")
    for i, im in enumerate(img_mist * 2):
        x = PANEL_X + PANEL_W * (i + 0.6) / 4.2 + math.sin(frame * 0.018 + i * 2.1) * S(90)
        cvs.create_image(x, SILL_Y - S(4) + (i % 2) * S(10), image=im, tag="DYN")
    if img_glint and GLINT_SPOTS:
        if frame >= glint[2]:
            glint[0] = random.randrange(len(GLINT_SPOTS))
            glint[1] = frame
            glint[2] = frame + random.randint(18, 50)
        p = frame - glint[1]
        if 0 <= p < 8:
            x, y, r = GLINT_SPOTS[glint[0]]
            cvs.create_image(x - r * 0.4, y - r * 0.4, image=img_glint[(0, 1, 2, 3, 3, 2, 1, 0)[p]],
                             tag="DYN")
def cell_center(x, y):
    return BOARD_X + x * CELL + CELL // 2, BOARD_Y + y * CELL + CELL // 2
STONE_STEP = 2
# [AI 제작] 끝
# [직접 제작 #18] 시작 — 판 전체를 이중 for로 그리기 — 야옹야옹(draw_neko), 바닥 칠하기(create_rectangle)
def draw_board():
    stone_rows = -1
    if index == 4 and over_reason != "clear":
        top = 0
        for y in range(ROWS):
            if board[y] != [""] * COLS:
                top = y
                break
        stone_rows = top + timer // STONE_STEP
    for y in range(ROWS):
        for x in range(COLS):
            if board[y][x] == "":
                continue
            cx, cy = cell_center(x, y)
            if index == 3 and (x, y) in pop_cells and pop_timer % 2 == 0:
                half = CELL // 2
                if board[y][x] in BLOCK_COLORS:
                    flash = BLOCK_COLORS[board[y][x]][0]
                else:
                    flash = "white"
                cvs.create_rectangle(cx - half, cy - half, cx + half, cy + half,
                                     fill=flash, outline="white",
                                     width=max(1, S(2)), tag="DYN")
            elif y <= stone_rows - 1:
                cvs.create_image(cx, cy, image=img_stone[board[y][x]], tag="DYN")
            else:
                cvs.create_image(cx, cy, image=img_block[board[y][x]], tag="DYN")
def draw_danger_border():
    if index != 2 and index != 3 and index != 6:
        return
    if in_danger() == False:
        return
    if (frame // 4) % 2 == 1:
        return
    # [직접 제작 #18] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    cvs.create_rectangle(BOARD_X - S(4), BOARD_Y - S(4), BOARD_X + BOARD_W + S(4),
                         BOARD_Y + BOARD_H + S(4), outline="#ff3b4f", width=S(6), tag="DYN")
GHOST_FADE = 0.62
# [AI 제작] 끝
# [직접 제작 #19] 시작 — (이어서) 판 전체를 이중 for로 그리기 — 야옹야옹(draw_neko), 바닥 칠하기(create_rectangle)
def draw_block():
    if index != 2:
        return
    ly = landing_y()
    if ly > by:
        gx, gy = cell_center(bx, ly)
        cvs.create_image(gx, gy, image=img_ghost[block], tag="DYN")
    cx, cy = cell_center(bx, by)
    cvs.create_image(cx, cy, image=img_block[block], tag="DYN")
# [직접 제작 #19] 끝
# [AI 제작] 시작
FLOAT_COLORS = ((50, "#fff1c2"), (100, "#ffe066"), (200, "#ffc83d"), (400, "#ffa43a"),
                (10 ** 9, "#ff6f5e"))
FLOAT_POP = (1.5, 1.28, 1.12, 1.0)
def float_style(gained):
    size = S(17) + S(6) * math.log2(max(1, gained) / 30)
    size = int(max(S(17), min(S(46), size)))
    color = next(c for limit, c in FLOAT_COLORS if gained < limit)
    life = 20 + min(14, gained // 60)
    return size, color, life
def draw_floats():
    for f in floats[:]:
        if len(f) < 7:
            f.extend([S(18), "#ffe066", f[3]])
        x, y, txt, left, size, col, total = f[:7]
        p = total - left
        k = FLOAT_POP[p] if p < len(FLOAT_POP) else 1.0
        siz = max(1, round(size * k))
        rise = p * S(2) * (0.65 if size >= S(32) else 1.0)
        half = len(txt) * siz * 0.32
        x = min(max(x, BOARD_X + half), BOARD_X + BOARD_W - half)
        draw_txt(txt, x, y - rise, siz, col, "DYN", FONT_NUM)
        f[3] = left - 1
        if f[3] <= 0:
            floats.remove(f)
INFO_LEFT_CX = PANEL_X + S(105)
INFO_RIGHT_X = PANEL_X + S(220)
INFO_CHAIN_CX = PANEL_X + PANEL_W - S(130)
RIGHT_COL_CX = PANEL_X + (S(658) + PANEL_W - S(18)) // 2
NEXT_SLIDE_FRAMES = 5
NEXT_SLIDE_GAP = 80
NEXT_BOX_COLOR = "#08110d"
def draw_next():
    draw_txt("NEXT", INFO_LEFT_CX, PANEL_TOP + S(30), S(16), LABEL_GOLD, "DYN", FONT_NUM)
    box_y0 = PANEL_TOP + S(46)
    box_y1 = PANEL_TOP + S(146)
    if img_cover is None:
        cvs.create_rectangle(INFO_LEFT_CX - S(85), box_y0, INFO_LEFT_CX + S(85), box_y1,
                             fill=NEXT_BOX_COLOR, outline=GOLD_DARK, width=S(2), tag="DYN")
    box_cy = (box_y0 + box_y1) // 2
    box_x0 = INFO_LEFT_CX - S(85)
    box_x1 = INFO_LEFT_CX + S(85)
    p = frame - next_slide_start
    e = 1.0
    if 0 <= p < NEXT_SLIDE_FRAMES and index in (2, 3, 6):
        e = 1 - (1 - p / NEXT_SLIDE_FRAMES) ** 2
        fades = img_next_fade[block]
        lv = min(len(fades) - 1, p * len(fades) // NEXT_SLIDE_FRAMES)
        cvs.create_image(INFO_LEFT_CX - S(40) - S(20) * e, box_cy, image=fades[lv], tag="DYN")
    for i in range(len(next_blocks)):
        cx = INFO_LEFT_CX + (i * 2 - 1) * S(40) + S(NEXT_SLIDE_GAP) * (1 - e)
        cvs.create_image(cx, box_cy, image=img_block[next_blocks[i]], tag="DYN")
    if img_cover is not None:
        for im, cx0, cy0 in img_cover:
            cvs.create_image(cx0, cy0, image=im, anchor="nw", tag="DYN")
        return
    cvs.create_rectangle(PANEL_X + S(16), box_y0 - S(1), box_x0 - S(1), box_y1 + S(1),
                         fill=PLAQUE_COLOR, outline="", tag="DYN")
    cvs.create_rectangle(box_x1 + S(1), box_y0 - S(1), box_x1 + S(NEXT_SLIDE_GAP), box_y1 + S(1),
                         fill=PLAQUE_COLOR, outline="", tag="DYN")
    cvs.create_rectangle(box_x0, box_y0, box_x1, box_y1, outline=GOLD_LIGHT, width=S(2),
                         tag="DYN")
# [AI 제작] 끝
# [직접 제작 #20] 시작 — 점수 글자 그리기 — 야옹야옹(draw_txt("SCORE " + str(score)))
def draw_score():
    names, values = score_items()
    num_font = FONT_NUM
    for i in range(4):
        x = INFO_RIGHT_X + (i % 2) * S(220)
        y = PANEL_TOP + S(50) + (i // 2) * S(50)
        if len(names[i]) <= 5:
            name_size = S(14)
        else:
            name_size = S(10)
        draw_txt(names[i], x + S(45), y, name_size, LABEL_GOLD, "DYN", num_font, False)
        val_str = str(values[i])
        # [직접 제작 #20] 끝
        # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
        vx = x + S(150)
        fnt = (num_font, S(17), "bold")
        step1 = max(1, S(1))
        step2 = max(2, S(2))
        cvs.create_text(vx + step2, y + step2, text=val_str, fill="#040806", font=fnt, tag="DYN")
        cvs.create_text(vx + step1, y + step1, text=val_str, fill="#785312", font=fnt, tag="DYN")
        cvs.create_text(vx, y + step1, text=val_str, fill="#52380a", font=fnt, tag="DYN")
        cvs.create_text(vx + step1, y, text=val_str, fill="#8f6417", font=fnt, tag="DYN")
        cvs.create_text(vx - step1, y - step1, text=val_str, fill="#fff3c4", font=fnt, tag="DYN")
        front = value_color(names[i])
        if front == CREAM:
            front = "#f2d785"
        cvs.create_text(vx, y, text=val_str, fill=front, font=fnt, tag="DYN")
    # [AI 제작] 끝
    # [직접 제작 #21] 시작 — (이어서) 점수 글자 그리기 — 야옹야옹(draw_txt("SCORE " + str(score)))
    draw_status_strip()
def draw_chain():
    global chain_timer
    if chain_timer <= 0:
        return
    if index != 2 and index != 3 and index != 6:
        return
    chain_timer = chain_timer - 1
    draw_txt("CHAIN x" + str(chain_label), BOARD_CX, BOARD_Y + S(122), S(30), "#6dffa8",
             "DYN", FONT_NUM)
# [직접 제작 #21] 끝
# [AI 제작] 시작
def score_items():
    mode = MODE_BY_ID[mode_id]
    third = ("MAX CHAIN", str(max_chain))
    if mode_id == "stage":
        third = ("LEFT", str(blocks_left))
    elif mode["levels"]:
        third = ("LEVEL", str(level))
    elif mode["time"] is not None:
        sec = (time_left * FRAME_MS + 999) // 1000
        third = ("TIME", "%d:%02d" % (sec // 60, sec % 60))
    best = max(best_score(mode_id), score)
    return (["SCORE", "POPS", third[0], "BEST"], [str(score), str(pops), third[1], str(best)])
def value_color(name):
    low = ((name == "TIME" and time_left * FRAME_MS < 10000) or
           (name == "LEFT" and blocks_left <= 5))
    if low and (frame // 5) % 2 == 0:
        return "#ff5a4f"
    return CREAM
def draw_mode_label():
    name = MODE_BY_ID[mode_id]["name"]
    if mode_id == "stage":
        name = "스테이지 %d" % stage_no
    cvs.create_text(RIGHT_COL_CX, PANEL_TOP + S(160), text="모드 · " + name, fill=LABEL_GOLD,
                    font=(FONT_KR, S(12), "bold"), tag="DYN")
HOLD_HALF = S(33)
HOLD_CX = RIGHT_COL_CX + S(35)
HOLD_CY = PANEL_TOP + S(108)
def draw_hold():
    cvs.create_text(HOLD_CX - HOLD_HALF - S(8), HOLD_CY, text="HOLD", anchor="e", fill=LABEL_GOLD,
                    font=(FONT_NUM, S(14), "bold"), tag="DYN")
    cvs.create_rectangle(HOLD_CX - HOLD_HALF, HOLD_CY - HOLD_HALF, HOLD_CX + HOLD_HALF,
                         HOLD_CY + HOLD_HALF, fill=NEXT_BOX_COLOR,
                         outline=GOLD_DARK if hold_used else GOLD_LIGHT, width=S(2), tag="DYN")
    if hold:
        img = img_ghost[hold] if hold_used else img_block[hold]
        cvs.create_image(HOLD_CX, HOLD_CY, image=img, tag="DYN")
    else:
        cvs.create_text(HOLD_CX, HOLD_CY, text="C", fill=HELP_COLOR, font=(FONT_NUM, S(16), "bold"),
                        tag="DYN")
def draw_status_strip():
    x0 = INFO_RIGHT_X + S(20)
    y = PANEL_TOP + S(146)
    cvs.create_text(x0, y, text="FEVER", anchor="w", fill=LABEL_GOLD, font=(FONT_NUM, S(12), "bold"),
                    tag="DYN")
    bx0, bx1 = x0 + S(66), x0 + S(236)
    cvs.create_rectangle(bx0, y - S(6), bx1, y + S(6), fill="#06100c", outline=GOLD_DARK, tag="DYN")
    if fever_turns > 0:
        f = fever_turns / FEVER_TURNS
        col = "#ffd24a" if (frame // 3) % 2 == 0 else "#ff9a3a"
    else:
        f = fever / FEVER_MAX
        col = "#3fe08f"
    if f > 0:
        cvs.create_rectangle(bx0 + 1, y - S(5), bx0 + 1 + (bx1 - bx0 - 2) * f, y + S(5), fill=col,
                             outline="", tag="DYN")
    status = ""
    if fever_turns > 0:
        status = "피버 x2 · %d" % fever_turns
    elif golden_turns > 0:
        status = "황금 시간 x2 · %d" % golden_turns
    elif fog_turns > 0:
        status = "안개 · %d" % fog_turns
    elif MODE_BY_ID[mode_id]["events"]:
        status = "이벤트까지 %d" % max(0, next_event - turns)
    cvs.create_text(bx1 + S(12), y, text=status, anchor="w",
                    fill="#ffd24a" if fever_turns or golden_turns else CREAM,
                    font=(FONT_KR, S(10), "bold"), tag="DYN")
    y2 = PANEL_TOP + S(167)
    if mode_id == "stage":
        parts = []
        for g in STAGES[stage_no - 1]["goals"]:
            v, t = goal_value(g), goal_target(g)
            parts.append(("✓ " if v >= t else "") + "%s %d/%d" % (goal_name(g), min(v, t), t))
        text = "목표   " + "   ".join(parts)
        col = "#6dffa8" if goals_done() else CREAM
    else:
        text = "1~5 아이템 · C 홀드 · H 힌트 · P 일시정지 · Esc 타이틀"
        col = HELP_COLOR
    cvs.create_text(INFO_RIGHT_X + S(195), y2, text=text, fill=col, font=(FONT_KR, S(10)), tag="DYN")
def draw_fog():
    if fog_turns <= 0 or index not in (2, 3, 5, 6):
        return
    x0, y0, x1, y1 = next_box()
    cvs.create_rectangle(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill="#1a2822", outline="", tag="DYN")
    cvs.create_text((x0 + x1) / 2, (y0 + y1) / 2 - S(6), text="?  ?", fill=CREAM,
                    font=(FONT_EN, S(30), "bold"), tag="DYN")
    cvs.create_text((x0 + x1) / 2, y1 - S(14), text="안개 %d" % fog_turns, fill=HELP_COLOR,
                    font=(FONT_KR, S(10), "bold"), tag="DYN")
def draw_items():
    for i, item in enumerate(ITEMS):
        x0, y0, x1, y1 = item_slot_box(i)
        if x1 > WIN_W - S(4):
            continue
        cnt = items.get(item["id"], 0)
        cy = (y0 + y1) / 2
        if item_aim == item["id"]:
            cvs.create_rectangle(x0 - S(2), y0 - S(2), x1 + S(2), y1 + S(2), width=S(3),
                                 outline="#6dffa8" if (frame // 3) % 2 == 0 else GOLD_LIGHT, tag="DYN")
        elif over_box((x0 + x1) / 2, cy, (x1 - x0) / 2, (y1 - y0) / 2) and index == 2:
            cvs.create_rectangle(x0 - 1, y0 - 1, x1 + 1, y1 + 1, outline=GOLD_LIGHT, width=S(2), tag="DYN")
        cvs.create_rectangle(x0 + S(4), cy - S(8), x0 + S(20), cy + S(8), fill=GOLD_DARK,
                             outline=GOLD_LIGHT, tag="DYN")
        cvs.create_text(x0 + S(12), cy, text=item["key"], fill=CREAM, font=(FONT_NUM, S(10), "bold"),
                        tag="DYN")
        cvs.create_image(x0 + S(36), cy, image=img_item[item["id"]], tag="DYN")
        dim = "#5f7a6d"
        cvs.create_text(x0 + S(52), cy, text=item.get("short", item["name"]), anchor="w",
                        fill=CREAM if cnt else dim,
                        font=(FONT_KR, S(10), "bold"), tag="DYN")
        cvs.create_text(x1 - S(6), cy, text="×%d" % cnt, anchor="e", fill=LABEL_GOLD if cnt else dim,
                        font=(FONT_NUM, S(12), "bold"), tag="DYN")
def draw_aim():
    if item_aim == "" or index != 2:
        return
    col = "#6dffa8" if (frame // 3) % 2 == 0 else "#ffffff"
    if item_aim == "hammer":
        x0, y0 = BOARD_X + aim_x * CELL, BOARD_Y + aim_y * CELL
        cvs.create_rectangle(x0, y0, x0 + CELL, y0 + CELL, outline=col, width=S(4), tag="DYN")
    else:
        y0 = BOARD_Y + aim_y * CELL
        cvs.create_rectangle(BOARD_X, y0, BOARD_X + BOARD_W, y0 + CELL, outline=col, width=S(4),
                             tag="DYN")
    y = BOARD_Y + S(34)
    draw_band(y - S(24), y + S(24))
    what = "부술 칸" if item_aim == "hammer" else "쓸어 낼 줄"
    draw_txt("%s: %s을 고르세요" % (ITEM_BY_ID[item_aim]["name"], what), BOARD_CX, y - S(8), S(13),
             "#ffe066", "DYN", FONT_KR)
    draw_txt("화살표 · 마우스로 고르고 Enter · 클릭   Esc 취소", BOARD_CX, y + S(12), S(10), "white",
             "DYN", FONT_KR, False)
def draw_hint():
    if hint_timer <= 0 or hint_spot is None or index != 2:
        return
    x, y = hint_spot
    k = S(3) + int(S(3) * (0.5 + 0.5 * math.sin(frame * 0.5)))
    x0, y0 = BOARD_X + x * CELL, BOARD_Y + y * CELL
    cvs.create_rectangle(x0 + S(2), y0 + S(2), x0 + CELL - S(2), y0 + CELL - S(2), outline="#ffd24a",
                         width=k, tag="DYN")
    draw_txt("HINT", x0 + CELL // 2, y0 - S(12), S(12), "#ffd24a", "DYN", FONT_EN)
def draw_toasts():
    if not toasts:
        return
    text, left = toasts[0]
    toasts[0][1] = left - (3 if len(toasts) > 2 else 1)
    if toasts[0][1] <= 0:
        toasts.pop(0)
    if index in (2, 3, 4, 5, 6):
        cx, cy = BOARD_CX, BOARD_Y + S(84)
    else:
        cx, cy = WIN_W // 2, S(46)
    p = 60 - left
    cy = cy - max(0, 6 - p) * S(6)
    w = max(S(150), int(len(text) * S(13) * 0.55) + S(24))
    cvs.create_rectangle(cx - w, cy - S(20), cx + w, cy + S(20), fill="#0d1814", outline=GOLD_LIGHT,
                         width=S(2), tag="DYN")
    cvs.create_text(cx, cy, text=text, fill=CREAM, font=(FONT_KR, S(13), "bold"), tag="DYN")
PHOTO_CY = PANEL_BOTTOM - S(6) - PHOTO_H // 2
BUBBLE_X0 = PANEL_CX - S(280)
BUBBLE_X1 = PANEL_CX + S(280)
BUBBLE_Y1 = PHOTO_CY - PHOTO_H // 2 - S(20)
BUBBLE_Y0 = BUBBLE_Y1 - S(50)
def round_rect(x0, y0, x1, y1, r, **kw):
    points = [x0 + r, y0, x0 + r, y0, x1 - r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y0 + r,
              x1, y1 - r, x1, y1 - r, x1, y1, x1 - r, y1, x1 - r, y1, x0 + r, y1, x0 + r, y1,
              x0, y1, x0, y1 - r, x0, y1 - r, x0, y0 + r, x0, y0 + r, x0, y0]
    return cvs.create_polygon(points, smooth=True, **kw)
BUBBLE_SCALES = [0.25, 0.7, 1.08, 1.0]
TYPE_SPEED = 1
BUBBLE_FLOAT = 4
text_width = {}
def measure_text(txt, size):
    key = (txt, size)
    if key not in text_width:
        w = len(txt) * size
        try:
            item = cvs.create_text(0, 0, text=txt, font=(FONT_BUBBLE, size), anchor="w")
            box = cvs.bbox(item)
            cvs.delete(item)
            if box:
                w = box[2] - box[0]
        except Exception:
            pass
        text_width[key] = w
    return text_width[key]
def draw_bubble():
    if bubble_text == "" or index not in (2, 3, 4, 5, 6):
        return
    p = frame - face_changed
    k = BUBBLE_SCALES[p] if 0 <= p < len(BUBBLE_SCALES) else 1.0
    fy = math.sin(frame * 2 * math.pi / 40) * S(BUBBLE_FLOAT)
    tail_x = PANEL_CX + S(20)
    tip_x, tip_y = tail_x + S(2), BUBBLE_Y1 + S(18)
    def T(x, y):
        return tip_x + (x - tip_x) * k, tip_y + (y - tip_y) * k + fy
    w = max(1, round(S(3) * k))
    sx0, sy0 = T(BUBBLE_X0, BUBBLE_Y0)
    sx1, sy1 = T(BUBBLE_X1, BUBBLE_Y1)
    round_rect(sx0 + S(5), sy0 + S(6), sx1 + S(5), sy1 + S(6), S(18) * k, fill="#000000",
               outline="", stipple="gray50", tag="DYN")
    pts = [T(tail_x - S(12), BUBBLE_Y1 - S(2)), T(tail_x + S(12), BUBBLE_Y1 - S(2)),
           T(tip_x, tip_y)]
    cvs.create_polygon(*[c for pt in pts for c in pt], fill=PARCHMENT, outline=GOLD_DARK,
                       width=w, tag="DYN")
    x0, y0 = T(BUBBLE_X0, BUBBLE_Y0)
    x1, y1 = T(BUBBLE_X1, BUBBLE_Y1)
    round_rect(x0, y0, x1, y1, S(18) * k, fill=PARCHMENT, outline=GOLD_DARK, width=w, tag="DYN")
    round_rect(x0 + S(5) * k, y0 + S(5) * k, x1 - S(5) * k, y1 - S(5) * k, S(13) * k, fill="",
               outline=GOLD_LIGHT, width=1, tag="DYN")
    a, b = T(tail_x - S(10), BUBBLE_Y1), T(tail_x + S(10), BUBBLE_Y1)
    cvs.create_line(a[0], a[1], b[0], b[1], fill=PARCHMENT, width=max(1, round(S(5) * k)),
                    tag="DYN")
    if p < len(BUBBLE_SCALES) - 1:
        return
    n = (p - len(BUBBLE_SCALES) + 2) * TYPE_SPEED
    shown = bubble_text[:n]
    size = S(22)
    left = (x0 + x1) / 2 - measure_text(bubble_text, size) / 2
    cvs.create_text(left, (y0 + y1) / 2, text=shown, fill=BUBBLE_COLOR,
                    font=(FONT_BUBBLE, size), anchor="w", tag="DYN")
# [AI 제작] 끝
# [직접 제작 #22] 시작 — 캐릭터 그림 + 그림자 글자 + 메뉴 리스트 — 첫 번째 캔버스(create_image), 야옹야옹(draw_txt), 퀴즈(리스트)
def draw_character():
    dx = 0
    dy = 0
    if face == "happy" or face == "combo":
        dy = -abs((frame % 10) - 5) * S(1)
    elif face == "danger":
        dx = random.randint(-S(2), S(2))
    p = frame - face_changed
    # [직접 제작 #22] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    if face == "over" and p >= 0 and p < OVER_SHAKE_FRAMES:
        amp = S(16) * (OVER_SHAKE_FRAMES - p) / OVER_SHAKE_FRAMES
        dx = round(random.uniform(-amp, amp))
        dy = round(random.uniform(-amp, amp) / 2)
    elif p >= 0 and p < FACE_POP_FRAMES:
        dy = dy - int(S(8) * (FACE_POP_FRAMES - p) / FACE_POP_FRAMES)
    # [AI 제작] 끝
    # [직접 제작 #23] 시작 — (이어서) 캐릭터 그림 + 그림자 글자 + 메뉴 리스트 — 첫 번째 캔버스(create_image), 야옹야옹(draw_txt), 퀴즈(리스트)
    if face in FACE_IMAGE:
        name = FACE_IMAGE[face]
    else:
        name = face
    if name in img_photo:
        cvs.create_image(PANEL_CX + dx, PHOTO_CY + dy, image=img_photo[name], tag="DYN")
    else:
        draw_txt("faces 폴더에 " + name + ".png 를 넣어 주세요", PANEL_CX, PHOTO_CY, S(12),
                 "#8a76a0", "DYN", FONT_KR, False)
    draw_bubble()
def draw_txt(txt, x, y, siz, col, tg, family=FONT_EN, shadow=True, bold=True):
    if bold:
        fnt = (family, siz, "bold")
    else:
        fnt = (family, siz)
    if shadow:
        cvs.create_text(x + S(2), y + S(2), text=txt, fill="black", font=fnt, tag=tg)
    cvs.create_text(x, y, text=txt, fill=col, font=fnt, tag=tg)
TITLE_FILES = ["title.png", "title.jpg", "title.jpeg", "title.webp"]
MENU_ITEMS = ["게임 시작하기", "모드 선택", "게임 방법", "기록실", "설정", "갤러리"]
MENU_BLOCKS = ["Y", "G", "P", "R", "Y", "G"]
# [직접 제작 #23] 끝
# [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
MENU_X = S(70)
MENU_Y = WIN_H * 42 // 100
MENU_GAP = S(54)
MENU_W = S(330)
# [AI 제작] 끝
# [AI 제작] 시작
img_title = None
TITLE_BG_FILE = "title_bg.png"
TITLE_DICE = [("dice_green.png", 358, 197, 0.0),
              ("dice_purple.png", 466, 284, 1.6),
              ("dice_yellow.png", 385, 365, 3.1),
              ("dice_red.png", 552, 376, 4.7)]
DICE_BOB = 6
DICE_SPEED = 2 * math.pi / 48
title_dice = []
title_k = 1.0
menu_pick = 0
notice = ""
notice_timer = 0
last_mouse = (0, 0)
def find_file(name):
    for folder in (APP_DIR, os.getcwd()):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            return path
    return None
def find_title():
    for name in TITLE_FILES:
        path = find_file(name)
        if path is not None:
            return path
    return None
baked_title_used = False
def load_title():
    global img_title, title_k
    dice_paths = [find_file(d[0]) for d in TITLE_DICE]
    bg_path = find_file(TITLE_BG_FILE)
    moving = bg_path is not None and None not in dice_paths
    path = bg_path if moving else find_title()
    if path is None:
        print("[타이틀 일러스트 없음] 게임 파일과 같은 폴더에 title.png 를 넣어 주세요.",
              "찾아본 폴더:", APP_DIR, os.getcwd())
        return
    try:
        if HAS_PIL:
            im = Image.open(path).convert("RGB")
            k = max(WIN_W / im.width, WIN_H / im.height)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            x0 = (im.width - WIN_W) // 2
            y0 = (im.height - WIN_H) // 2
            im = im.crop((x0, y0, x0 + WIN_W, y0 + WIN_H)).convert("RGBA")
            shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
            band = WIN_W * 45 // 100
            for x in range(band):
                a = int(190 * (1 - x / band) ** 1.5)
                shade.paste((12, 6, 24, a), (x, 0, x + 1, WIN_H))
            im.alpha_composite(shade)
            img_title = bake("title_" + ("bg" if moving else "full"), im)
        elif USE_ART and baked("title_" + ("bg" if moving else "full")) is not None:
            img_title = baked("title_" + ("bg" if moving else "full"))
            global baked_title_used
            baked_title_used = True
            src = tkinter.PhotoImage(file=path)
            k = max(WIN_W / src.width(), WIN_H / src.height())
            x0 = (round(src.width() * k) - WIN_W) // 2
            y0 = (round(src.height() * k) - WIN_H) // 2
            best = None
        else:
            img = tkinter.PhotoImage(file=path)
            w0 = img.width()
            need = max(WIN_W / img.width(), WIN_H / img.height())
            best = None
            for up in range(1, 7):
                for down in range(1, 13):
                    if up / down >= need and (best is None or up / down < best[0] / best[1]):
                        best = (up, down)
            img = small_zoom(img, best)
            k = best[0] / best[1]
            x0 = (round(w0 * k) - WIN_W) // 2
            y0 = (round(img.height()) - WIN_H) // 2
            img_title = img
        print("[타이틀 일러스트 불러옴]", path)
    except Exception as err:
        print("[타이틀 일러스트 읽기 실패]", path, err,
              "(Pillow가 없으면 png 파일만 읽을 수 있어요)")
        return
    if not moving:
        return
    title_k = k
    title_dice.clear()
    try:
        for i, ((name, x, y, phase), dpath) in enumerate(zip(TITLE_DICE, dice_paths)):
            if HAS_PIL:
                d = Image.open(dpath).convert("RGBA")
                d = d.resize((max(1, round(d.width * k)), max(1, round(d.height * k))),
                             Image.LANCZOS)
                dimg = bake("dice%d" % i, d)
            elif best is None:
                dimg = baked("dice%d" % i)
                if dimg is None:
                    raise FileNotFoundError("dice%d.png" % i)
            else:
                dimg = small_zoom(tkinter.PhotoImage(file=dpath), best)
            title_dice.append((dimg, round(x * k) - x0, round(y * k) - y0, phase))
    except Exception as err:
        print("[주사위 그림 읽기 실패]", err)
        title_dice.clear()
def small_zoom(img, best):
    if best[0] > 1:
        img = img.zoom(best[0])
    if best[1] > 1:
        img = img.subsample(best[1])
    return img
# [AI 제작] 끝
# [직접 제작 #24] 시작 — 메뉴를 일정 간격으로 놓고 클릭·키로 고르기 — 고양이 지수(y=160+40*i), 첫 번째 버튼(command), 야옹야옹(마우스 칸 계산)
def menu_at(x, y):
    for i in range(len(MENU_ITEMS)):
        cy = MENU_Y + i * MENU_GAP
        if x >= MENU_X - S(20) and x < MENU_X + MENU_W and y >= cy - S(26) and y < cy + S(26):
            return i
    return -1
def choose_menu(i):
    global notice, notice_timer
    global index, set_row, help_page
    play_sfx("click")
    if i == 0:
        start_wipe()
    elif MENU_ITEMS[i] == "모드 선택":
        open_mode_select()
    elif MENU_ITEMS[i] == "게임 방법":
        help_page = 0
        index = 9
    elif MENU_ITEMS[i] == "기록실":
        index = 10
    elif MENU_ITEMS[i] == "설정":
        set_row = 0
        index = 7
    elif MENU_ITEMS[i] == "갤러리":
        open_gallery()
    else:
        notice = MENU_ITEMS[i] + "은(는) 준비 중이에요"
        notice_timer = 40
def title_step():
    global menu_pick, notice_timer, last_mouse
    if notice_timer > 0:
        notice_timer = notice_timer - 1
    hover = menu_at(mouse_x, mouse_y)
    if hover >= 0 and (mouse_x, mouse_y) != last_mouse:
        if hover != menu_pick:
            play_sfx("menu")
        menu_pick = hover
    last_mouse = (mouse_x, mouse_y)
    for k in keys:
        title_secret(k)
        if k == "Up":
            menu_pick = (menu_pick - 1) % len(MENU_ITEMS)
            play_sfx("menu")
        elif k == "Down":
            menu_pick = (menu_pick + 1) % len(MENU_ITEMS)
            play_sfx("menu")
        elif k == "Return" or k == "space":
            choose_menu(menu_pick)
            return
    if mouse_c == 1 and hover >= 0:
        choose_menu(hover)
# [직접 제작 #24] 끝
# [직접 제작 #25] 시작 — 타이틀 화면 그리기 — 야옹야옹(index 0 타이틀 로고), 제비뽑기(배경 그림 + 글자)
def add_comma(n):
    text = str(n)
    result = ""
    count = 0
    i = len(text) - 1
    while i >= 0:
        result = text[i] + result
        count = count + 1
        if count % 3 == 0 and i > 0 and text[i - 1] != "-":
            result = "," + result
        i = i - 1
    return result
def draw_title():
    if img_title is not None:
        cvs.create_image(WIN_W // 2, WIN_H // 2, image=img_title, tag="DYN")
        for dimg, x, y, phase in title_dice:
            dy = round(DICE_BOB * title_k * math.sin(frame * DICE_SPEED + phase))
            cvs.create_image(x, y + dy, image=dimg, anchor="nw", tag="DYN")
    else:
        cvs.create_rectangle(0, 0, WIN_W, WIN_H, fill="#1d1430", outline="", tag="DYN")
    if not HAS_PIL and not (USE_ART and baked_title_used):
        cvs.create_rectangle(0, 0, WIN_W * 40 // 100, WIN_H, fill="#0c0618", outline="",
                             stipple="gray50", tag="DYN")
    # [직접 제작 #25] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    title_font = FONT_TITLE
    tx = MENU_X - S(6)
    titles = [["위치스", 46, "#f7d774"], ["콤보!", 62, "#ffffff"]]
    for i in range(len(titles)):
        txt = titles[i][0]
        size = titles[i][1]
        col = titles[i][2]
        y = WIN_H * 17 // 100 + i * S(78)
        fnt = (title_font, S(size), "bold")
        cvs.create_text(tx + S(4), y + S(4), text=txt, fill="#1a0f2b", font=fnt, anchor="w",
                        tag="DYN")
        cvs.create_text(tx, y, text=txt, fill=col, font=fnt, anchor="w", tag="DYN")
    # [AI 제작] 끝
    # [직접 제작 #26] 시작 — (이어서) 타이틀 화면 그리기 — 야옹야옹(index 0 타이틀 로고), 제비뽑기(배경 그림 + 글자)
    for i in range(len(MENU_ITEMS)):
        item = MENU_ITEMS[i]
        cy = MENU_Y + i * MENU_GAP
        if i == menu_pick:
            on = True
        else:
            on = False
        x = MENU_X
        if on:
            x = MENU_X + S(30)
        # [직접 제작 #26] 끝
        # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
        if on:
            hop = abs(math.sin(frame * HOP_SPEED)) * S(12)
            cvs.create_image(MENU_X + S(8), cy - round(hop), image=img_menu_block[MENU_BLOCKS[i]],
                             tag="DYN")
        if on:
            fnt = (FONT_KR, S(26), "bold")
            color = "#ffd23b"
        else:
            fnt = (FONT_KR, S(22), "bold")
            color = "#e8def5"
        cvs.create_text(x + S(2), cy + S(2), text=item, fill="#000000", font=fnt, anchor="w",
                        tag="DYN")
        cvs.create_text(x, cy, text=item, fill=color, font=fnt,
                        anchor="w", tag="DYN")
    if menu_pick == 0:
        fnt = (FONT_KR, S(26), "bold")
        tag_x = MENU_X + S(30) + text_w(MENU_ITEMS[0], fnt) + S(16)
        color = "#ffd23b"
    else:
        fnt = (FONT_KR, S(22), "bold")
        tag_x = MENU_X + 0 + text_w(MENU_ITEMS[0], fnt) + S(16)
        color = "#b8a8cc"
    # [AI 제작] 끝
    # [직접 제작 #27] 시작 — (이어서) 타이틀 화면 그리기 — 야옹야옹(index 0 타이틀 로고), 제비뽑기(배경 그림 + 글자)
    if mode_id == "stage":
        tag = "스테이지 " + str(stage_no)
    else:
        tag = MODE_BY_ID[mode_id]["name"] + " 모드"
    if best_score(mode_id) > 0:
        tag = tag + "   ·   최고 " + add_comma(best_score(mode_id))
    # [직접 제작 #27] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    cvs.create_text(tag_x, MENU_Y + S(3), text=tag, fill=color,
                    font=(FONT_KR, S(13), "bold"), anchor="w", tag="DYN")
    if index == 1:
        cvs.create_text(MENU_X, WIN_H - S(40), text="↑↓ 선택   Enter 결정   (마우스로 클릭해도 돼요)",
                        fill="#b8a8cc", font=(FONT_KR, S(11)), anchor="w", tag="DYN")
    if notice_timer > 0:
        y = MENU_Y + len(MENU_ITEMS) * MENU_GAP + S(10)
        cvs.create_text(MENU_X, y, text=notice, fill="#ff9ecb", font=(FONT_KR, S(14), "bold"),
                        anchor="w", tag="DYN")
# [AI 제작] 끝
# [AI 제작] 시작
SET_CX = WIN_W // 2
SET_CY = WIN_H // 2
SET_ROWS = [("배경음악", "bgm"), ("효과음", "sfx")]
FULL_ROW = 2
SHAKE_ROW = 3
HINT_ROW = 4
SPEED_ROW = 5
BACK_ROW = 6
TRACK_X0 = SET_CX - S(110)
TRACK_X1 = SET_CX + S(200)
BACK_Y = SET_CY + S(196)
set_row = 0
dragging = -1
# [AI 제작] 끝
# [직접 제작 #28] 시작 — 켜기/끄기 설정과 전체화면 — 체크 버튼(BooleanVar·cval.get), 말판 게임(범위 넘지 않게 막기)
def row_y(r):
    return SET_CY - S(160) + r * S(54)
def toggle_option(r, d):
    global shake_on, auto_hint, fall_speed
    if r == SHAKE_ROW:
        shake_on = not shake_on
    elif r == HINT_ROW:
        auto_hint = not auto_hint
    else:
        fall_speed = (fall_speed + d) % len(SPEED_NAMES)
    save_settings()
def get_volume(r):
    if r == 0:
        return bgm_volume
    else:
        return sfx_volume
def set_volume(r, v):
    global bgm_volume, sfx_volume
    v = max(0, min(100, int(round(v))))
    if r == 0:
        bgm_volume = v
        apply_volume()
    else:
        sfx_volume = v
def preview_sfx():
    play_sfx("menu")
def set_fullscreen(on):
    global fullscreen
    fullscreen = on
    root.attributes("-fullscreen", on)
def leave_settings():
    global index
    play_sfx("click")
    save_settings()
    index = 1
# [직접 제작 #28] 끝
# [직접 제작 #29] 시작 — 설정 화면 조작 — 체크 상태 확인, 실시간 키입력(Up/Down/Left/Right)
def settings_step():
    global set_row, dragging
    for k in keys:
        if k == "Escape":
            leave_settings()
            return
        if k == "Up":
            set_row = (set_row - 1) % (BACK_ROW + 1)
            play_sfx("menu")
        elif k == "Down":
            set_row = (set_row + 1) % (BACK_ROW + 1)
            play_sfx("menu")
        elif (k == "Left" or k == "Right" or k == "Return" or k == "space") and (set_row == SHAKE_ROW or set_row == HINT_ROW or set_row == SPEED_ROW):
            play_sfx("click")
            if k == "Left":
                toggle_option(set_row, -1)
            else:
                toggle_option(set_row, 1)
        elif (k == "Left" or k == "Right" or k == "Return" or k == "space") and set_row == FULL_ROW:
            play_sfx("click")
            set_fullscreen(not fullscreen)
        elif (k == "Left" or k == "Right") and set_row < 2:
            if k == "Right":
                set_volume(set_row, get_volume(set_row) + 5)
            else:
                set_volume(set_row, get_volume(set_row) - 5)
            if set_row == 1:
                preview_sfx()
        elif (k == "Return" or k == "space") and set_row == BACK_ROW:
            leave_settings()
            return
    if mouse_c == 1:
        for r in range(2):
            y = row_y(r)
            if mouse_x >= TRACK_X0 - S(20) and mouse_x <= TRACK_X1 + S(20) and abs(mouse_y - y) <= S(22):
                dragging = r
                set_row = r
        if abs(mouse_x - (TRACK_X0 + S(70))) <= S(80) and abs(mouse_y - row_y(FULL_ROW)) <= S(22):
            set_row = FULL_ROW
            play_sfx("click")
            set_fullscreen(not fullscreen)
        for r in [SHAKE_ROW, HINT_ROW, SPEED_ROW]:
            if abs(mouse_x - (TRACK_X0 + S(70))) <= S(80) and abs(mouse_y - row_y(r)) <= S(20):
                set_row = r
                play_sfx("click")
                toggle_option(r, 1)
        if abs(mouse_x - SET_CX) <= S(90) and abs(mouse_y - BACK_Y) <= S(26):
            leave_settings()
            return
    if dragging >= 0:
        if mouse_down:
            set_volume(dragging, (mouse_x - TRACK_X0) * 100 / (TRACK_X1 - TRACK_X0))
        else:
            if dragging == 1:
                preview_sfx()
            save_settings()
            dragging = -1
# [직접 제작 #29] 끝
# [AI 제작] 시작
BUTTON_GROW = 1.1
btn_scale = {}
def over_box(cx, cy, hw, hh):
    return abs(mouse_x - cx) <= hw and abs(mouse_y - cy) <= hh
def draw_button(name, cx, cy, hw, hh, text, fill, outline, text_fill, size, k=1.0):
    if over_box(cx, cy, hw * k, hh * k):
        target = BUTTON_GROW
    else:
        target = 1.0
    if name in btn_scale:
        g = btn_scale[name]
    else:
        g = 1.0
    g = g + (target - g) * 0.5
    btn_scale[name] = g
    w = hw * g * k
    h = hh * g * k
    cvs.create_rectangle(cx - w, cy - h, cx + w, cy + h, fill=fill, outline=outline,
                         width=max(1, round(S(1) * k)), tag="DYN")
    cvs.create_text(cx, cy, text=text, fill=text_fill,
                    font=(FONT_KR, max(1, round(S(size) * g * k)), "bold"), tag="DYN")
def draw_settings():
    dim_screen()
    win_frame(SET_CX - S(330), SET_CY - S(262), SET_CX + S(330), SET_CY + S(282), "설정",
              SET_CY - S(218))
    for r in range(len(SET_ROWS)):
        label = SET_ROWS[r][0]
        y = row_y(r)
        if r == set_row:
            on = True
            label_color = ACCENT
            rad = S(15)
            ring = PICK
        else:
            on = False
            label_color = INK
            rad = S(12)
            ring = GOLD_LIGHT
        v = get_volume(r)
        cvs.create_text(SET_CX - S(290), y, text=label, anchor="w",
                        fill=label_color, font=(FONT_KR, S(18), "bold"),
                        tag="DYN")
        cvs.create_rectangle(TRACK_X0, y - S(5), TRACK_X1, y + S(5), fill=WIN_TRACK,
                             outline="", tag="DYN")
        kx = TRACK_X0 + (TRACK_X1 - TRACK_X0) * v // 100
        cvs.create_rectangle(TRACK_X0, y - S(5), kx, y + S(5), fill="#c9a24a", outline="",
                             tag="DYN")
        cvs.create_oval(kx - rad, y - rad, kx + rad, y + rad, fill=CREAM, outline=ring,
                        width=S(3), tag="DYN")
        cvs.create_text(TRACK_X1 + S(55), y, text=str(v), fill=INK,
                        font=(FONT_EN, S(18), "bold"), tag="DYN")
    y = row_y(FULL_ROW)
    if set_row == FULL_ROW:
        label_color = ACCENT
        line_color = PICK
    else:
        label_color = INK
        line_color = GOLD_DARK
    if fullscreen:
        full_text = "켜짐"
        full_fill = BTN_ON
        full_ink = CREAM
    else:
        full_text = "꺼짐"
        full_fill = WIN_TRACK
        full_ink = SUB
    cvs.create_text(SET_CX - S(290), y, text="전체화면", anchor="w",
                    fill=label_color, font=(FONT_KR, S(18), "bold"), tag="DYN")
    bx0 = TRACK_X0 - S(10)
    bx1 = TRACK_X0 + S(150)
    draw_button("full", (bx0 + bx1) / 2, y, (bx1 - bx0) / 2, S(20),
                full_text, full_fill, line_color, full_ink, 15)
    cvs.create_text(bx1 + S(20), y, text="(F11로도 바꿀 수 있어요)", anchor="w", fill=SUB,
                    font=(FONT_KR, S(11)), tag="DYN")
    if shake_on:
        shake_text = "켜짐"
    else:
        shake_text = "꺼짐"
    if auto_hint:
        hint_text = "켜짐"
    else:
        hint_text = "꺼짐"
    options = [
        [SHAKE_ROW, "화면 흔들림", shake_text, shake_on, "(모양이 터질 때 화면이 흔들려요)"],
        [HINT_ROW, "자동 힌트", hint_text, auto_hint, "(6초 동안 망설이면 자리를 알려 줘요)"],
        [SPEED_ROW, "낙하 속도", SPEED_NAMES[fall_speed], True, "(←→로 느림 · 보통 · 빠름)"]]
    for opt in options:
        r = opt[0]
        label = opt[1]
        text = opt[2]
        lit = opt[3]
        note = opt[4]
        y = row_y(r)
        if set_row == r:
            label_color = ACCENT
            line_color = PICK
        else:
            label_color = INK
            line_color = GOLD_DARK
        if lit:
            btn_fill = BTN_ON
            btn_ink = CREAM
        else:
            btn_fill = WIN_TRACK
            btn_ink = SUB
        cvs.create_text(SET_CX - S(290), y, text=label, anchor="w", fill=label_color,
                        font=(FONT_KR, S(18), "bold"), tag="DYN")
        bx0 = TRACK_X0 - S(10)
        bx1 = TRACK_X0 + S(150)
        draw_button("opt" + str(r), (bx0 + bx1) / 2, y, (bx1 - bx0) / 2, S(18), text,
                    btn_fill, line_color, btn_ink, 15)
        cvs.create_text(bx1 + S(20), y, text=note, anchor="w", fill=SUB, font=(FONT_KR, S(11)),
                        tag="DYN")
    if set_row == BACK_ROW:
        draw_button("back", SET_CX, BACK_Y, S(90), S(26), "돌아가기", BTN_ON, PICK, INK, 16)
    else:
        draw_button("back", SET_CX, BACK_Y, S(90), S(26), "돌아가기", BTN_FILL, GOLD_LIGHT, INK, 16)
    if not HAS_MIXER and not HAS_MCI:
        note = "이 컴퓨터에서는 배경음악이 나오지 않고, 효과음은 0이면 꺼짐·1 이상이면 켜짐만 돼요"
    elif BGM_PATHS["title"] == None and BGM_PATHS["game"] == None:
        note = "sounds 폴더에 bgm_title.mp3(타이틀) · bgm_game.mp3(게임)를 넣으면 배경음악이 나와요"
    else:
        note = "↑↓ 고르기   ←→ 조절   Esc 돌아가기 (마우스로 끌어도 돼요)"
    if find_bgm("title"):
        title_mark = "O"
    else:
        title_mark = "X"
    if find_bgm("game"):
        game_mark = "O"
    else:
        game_mark = "X"
    note = note + "\n배경음악 파일: 타이틀 " + title_mark + " · 게임 " + game_mark
    cvs.create_text(SET_CX, SET_CY + S(252), text=note, fill=SUB, justify="center",
                    font=(FONT_KR, S(11)), tag="DYN")
def draw_band(y0, y1):
    cvs.create_rectangle(BOARD_X, y0, BOARD_X + BOARD_W, y1, fill="#04100b",
                         outline="", stipple="gray75", tag="DYN")
# [AI 제작] 끝
# [직접 제작 #30] 시작 — 일시정지·GAME OVER 글자 — 야옹야옹(draw_txt("GAME OVER")), if 조건문(life<=0이면 게임 오버)
def draw_pause():
    draw_band(BOARD_CY - S(70), BOARD_CY + S(70))
    draw_txt("PAUSE", BOARD_CX, BOARD_CY - S(15), S(44), "yellow", "DYN", FONT_EN)
    draw_txt("'계속하기' 버튼을 누르면 이어서 해요", BOARD_CX, BOARD_CY + S(40), S(14), "white",
             "DYN", FONT_KR, False)
# [직접 제작 #30] 끝
# [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
OVER_FALL_FRAMES = 6
OVER_BOUNCE = [0, -18, -26, -18, 0, -8, -10, -6, 0, -2, 0]
def draw_over():
    draw_band(BOARD_CY - S(100), BOARD_CY + S(80))
    target = BOARD_CY - S(20)
    if timer < OVER_FALL_FRAMES:
        start = BOARD_Y - S(40)
        t = timer / OVER_FALL_FRAMES
        y = start + (target - start) * t * t
    else:
        u = timer - OVER_FALL_FRAMES
        if u < len(OVER_BOUNCE):
            y = target + S(OVER_BOUNCE[u])
        else:
            y = target
    # [AI 제작] 끝
    # [직접 제작 #31] 시작 — (이어서) 일시정지·GAME OVER 글자 — 야옹야옹(draw_txt("GAME OVER")), if 조건문(life<=0이면 게임 오버)
    if over_reason == "time":
        title = "TIME UP"
        col = "red"
    elif over_reason == "clear":
        title = "STAGE CLEAR"
        col = "#ffe066"
    elif over_reason == "fail":
        title = "FAILED"
        col = "red"
    else:
        title = "GAME OVER"
        col = "red"
    if len(title) <= 9:
        draw_txt(title, BOARD_CX, y, S(40), col, "DYN", FONT_EN)
    else:
        draw_txt(title, BOARD_CX, y, S(35), col, "DYN", FONT_EN)
    if over_reason == "clear" and timer >= OVER_FALL_FRAMES:
        n = stage_stars()
        draw_txt("★" * n + "☆" * (3 - n), BOARD_CX, BOARD_CY - S(76), S(24), "#ffd23b", "DYN", FONT_KR)
    elif new_record and timer >= OVER_FALL_FRAMES:
        draw_txt("NEW RECORD!", BOARD_CX, BOARD_CY - S(76), S(18), "#ffe066", "DYN", FONT_EN)
    if timer >= OVER_FALL_FRAMES:
        line = "점수 " + add_comma(score)
        if not new_record and best_score(mode_id) > 0:
            line = line + "      최고 " + add_comma(best_score(mode_id))
        draw_txt(line, BOARD_CX, BOARD_CY + S(25), S(14), CREAM, "DYN", FONT_KR, False)
    if timer > 30:
        if mode_id == "stage":
            guide = "클릭하면 스테이지 선택으로"
        else:
            guide = "클릭하면 타이틀로"
        draw_txt(guide, BOARD_CX, BOARD_CY + S(56), S(15), "white", "DYN", FONT_KR)
# [직접 제작 #31] 끝
# [AI 제작] 시작
HOP_SPEED = math.pi / 8
WIPE_FRAMES = 8
wipe_phase = ""
wipe_t = 0
def start_wipe():
    global wipe_phase, wipe_t
    wipe_phase = "out"
    wipe_t = 0
def wipe_step():
    global wipe_phase, wipe_t
    if wipe_phase == "":
        return False
    wipe_t = wipe_t + 1
    if wipe_phase == "out":
        if wipe_t >= WIPE_FRAMES:
            start_game()
            wipe_phase = "in"
            wipe_t = 0
        return True
    if wipe_t >= WIPE_FRAMES:
        wipe_phase = ""
    return False
def draw_wipe():
    if wipe_phase == "":
        return
    W, H = WIN_W, WIN_H
    t = min(1.0, wipe_t / WIPE_FRAMES)
    if wipe_phase == "out":
        d = (W + H) * t * t
        edge = W - d
        cvs.create_polygon(edge, 0, W + H, 0, W + H, H, edge + H, H, fill="black",
                           outline="", tag="DYN")
    else:
        d = (W + H) * (1 - (1 - t) * (1 - t))
        edge = W - d
        cvs.create_polygon(-H, 0, edge, 0, edge + H, H, -H, H, fill="black", outline="",
                           tag="DYN")
PAUSE_CX = RIGHT_COL_CX
PAUSE_CY = PANEL_TOP + S(44)
paused_from = 2
confirm = ""
confirm_pick = 1
CONFIRM_SCALES = [0.3, 0.75, 1.06, 1.0]
confirm_opened = 0
CONFIRM_TEXT = {"quit": "게임을 종료하시겠습니까?", "title": "타이틀 화면으로 돌아가시겠습니까?"}
# [AI 제작] 끝
# [직접 제작 #32] 시작 — 버튼을 누르면 상태 바꾸기 + 예/아니오 확인 — 첫 번째 버튼(click_btn), 체크 버튼(참/거짓 뒤집기)
def on_pause_button():
    return abs(mouse_x - PAUSE_CX) <= S(54) and abs(mouse_y - PAUSE_CY) <= S(14)
def toggle_pause():
    global index, paused_from, pause_frame
    play_sfx("click")
    if index == 5:
        index = paused_from
        if frame - pause_frame >= AWAY_FRAMES:
            egg("away")
    elif index == 2 or index == 3 or index == 6:
        paused_from = index
        pause_frame = frame
        index = 5
def draw_pause_button():
    if index != 2 and index != 3 and index != 5 and index != 6:
        return
    hover = on_pause_button()
    # [직접 제작 #32] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    if index == 5:
        text = "▶ 계속하기"
        line_color = "#6dffa8"
    else:
        text = "Ⅱ 일시정지"
        line_color = GOLD_LIGHT
    if hover or index == 5:
        fill = "#24503e"
    else:
        fill = "#173328"
    draw_button("pause", PAUSE_CX, PAUSE_CY, S(54), S(14), text, fill, line_color, CREAM, 11)
# [AI 제작] 끝
# [직접 제작 #33] 시작 — (이어서) 버튼을 누르면 상태 바꾸기 + 예/아니오 확인 — 첫 번째 버튼(click_btn), 체크 버튼(참/거짓 뒤집기)
def open_confirm(kind):
    global confirm, confirm_pick
    global confirm_opened
    confirm = kind
    play_sfx("click")
    confirm_pick = 1
    confirm_opened = frame
def confirm_button(i):
    if i == 0:
        return WIN_W // 2 + S(-90), WIN_H // 2 + S(45)
    else:
        return WIN_W // 2 + S(90), WIN_H // 2 + S(45)
def decide(yes):
    global confirm, index
    kind = confirm
    confirm = ""
    play_sfx("click")
    if not yes:
        return False
    if kind == "quit":
        save_settings()
        save_stats()
        root.destroy()
        return True
    if kind == "title":
        save_unfinished()
        index = 0
    return False
def confirm_step():
    global confirm_pick
    for k in keys:
        if k == "Left" or k == "Right" or k == "Up" or k == "Down":
            confirm_pick = 1 - confirm_pick
            play_sfx("menu")
        elif k == "Return" or k == "space":
            return decide(confirm_pick == 0)
        elif k == "Escape":
            return decide(False)
    for i in range(2):
        bx, by = confirm_button(i)
        if abs(mouse_x - bx) <= S(70) and abs(mouse_y - by) <= S(26):
            confirm_pick = i
            if mouse_c == 1:
                return decide(i == 0)
    return False
def draw_confirm():
    # [직접 제작 #33] 끝
    # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
    cx = WIN_W // 2
    cy = WIN_H // 2
    p = frame - confirm_opened
    if p >= 0 and p < len(CONFIRM_SCALES):
        k = CONFIRM_SCALES[p]
    else:
        k = 1.0
    cvs.create_rectangle(0, 0, WIN_W, WIN_H, fill=DIM_COLOR, outline="", stipple="gray50",
                         tag="DYN")
    round_rect(cx - S(260) * k, cy - S(100) * k, cx + S(260) * k, cy + S(100) * k, S(24) * k,
               fill=PLAQUE_COLOR, outline=GOLD_LIGHT, width=max(1, round(S(4) * k)), tag="DYN")
    cvs.create_text(cx, cy - S(35) * k, text=CONFIRM_TEXT[confirm], fill=CREAM,
                    font=(FONT_KR, max(1, round(S(18) * k)), "bold"), tag="DYN")
    # [AI 제작] 끝
    # [직접 제작 #34] 시작 — (이어서) 버튼을 누르면 상태 바꾸기 + 예/아니오 확인 — 첫 번째 버튼(click_btn), 체크 버튼(참/거짓 뒤집기)
    labels = ["예", "아니오"]
    names = ["yes", "no"]
    for i in range(2):
        bx, by = confirm_button(i)
        bx = cx + (bx - cx) * k
        by = cy + (by - cy) * k
        # [직접 제작 #34] 끝
        # [AI 제작] 시작 — 세부 숫자 · 색 · 위치 조정값
        if i == confirm_pick:
            draw_button(names[i], bx, by, S(70), S(26), labels[i], "#1f6b4a", "#6dffa8", "white", 16, k)
        else:
            draw_button(names[i], bx, by, S(70), S(26), labels[i], "#173328", GOLD_LIGHT, CREAM, 16, k)
# [AI 제작] 끝
# [AI 제작] 시작
MODE_CARD_W = S(250)
MODE_CARD_H = S(300)
MODE_CARD_GAP = S(24)
MODE_CARD_Y = WIN_H // 2 + S(10)
MODE_BACK_Y = MODE_CARD_Y + MODE_CARD_H // 2 + S(62)
INK = CREAM
SUB = "#8fae9c"
ACCENT = "#f2d785"
PICK = "#6dffa8"
WIN_FILL = "#0d1814"
WIN_DEEP = "#070e0b"
WIN_LOCK = "#0a1310"
WIN_LINE = "#2c4237"
WIN_TRACK = "#1b2a24"
BTN_FILL = "#173328"
BTN_ON = "#24503e"
DIM_COLOR = "#020806"
FONT_HEAD = FONT_TITLE
HEAD_HAND = FONT_HEAD in (BUBBLE_FONT, BUBBLE_FONT_EN)
text_cache = {}
screen_mouse = (-1, -1)
def text_w(txt, fnt):
    key = (txt, fnt)
    if key not in text_cache:
        item = cvs.create_text(0, 0, text=txt, font=fnt, anchor="w")
        box = cvs.bbox(item)
        cvs.delete(item)
        text_cache[key] = box[2] - box[0] if box else len(txt) * fnt[1]
    return text_cache[key]
def mouse_moved():
    global screen_mouse
    moved = (mouse_x, mouse_y) != screen_mouse
    screen_mouse = (mouse_x, mouse_y)
    return moved
def dim_screen():
    cvs.create_rectangle(0, 0, WIN_W, WIN_H, fill=DIM_COLOR, outline="", stipple="gray50", tag="DYN")
def head_font(size):
    if HEAD_HAND:
        return (FONT_HEAD, S(round(size * 1.25)))
    return (FONT_HEAD, S(size), "bold")
def head(x, y, text, size=17, color=None, anchor="w"):
    if HEAD_HAND:
        text = text.replace(" · ", ", ")
    fnt = head_font(size)
    cvs.create_text(x + S(1), y + S(2), text=text, anchor=anchor, fill="#000000", font=fnt, tag="DYN")
    cvs.create_text(x, y, text=text, anchor=anchor, fill=color or ACCENT, font=fnt, tag="DYN")
def gem_mark(x, y, r):
    cvs.create_polygon(x, y - r, x + r, y, x, y + r, x - r, y, fill="#2fbf7a", outline=GOLD_LIGHT,
                       width=max(1, S(2)), tag="DYN")
    cvs.create_polygon(x, y - r // 2, x + r // 2, y, x, y, fill="#b8ffd8", outline="", tag="DYN")
def win_frame(x0, y0, x1, y1, title=None, ty=0):
    round_rect(x0 + S(6), y0 + S(8), x1 + S(6), y1 + S(8), S(22), fill="#000000", outline="",
               stipple="gray50", tag="DYN")
    round_rect(x0, y0, x1, y1, S(22), fill=WIN_FILL, outline=GOLD_LIGHT, width=S(3), tag="DYN")
    round_rect(x0 + S(8), y0 + S(8), x1 - S(8), y1 - S(8), S(16), fill="", outline=GOLD_DARK, width=1,
               tag="DYN")
    cx = (x0 + x1) / 2
    gem_mark(cx, y0, S(9))
    gem_mark(cx, y1, S(9))
    if title:
        head(cx, ty, title, 26, anchor="center")
        w = text_w(title, head_font(26)) / 2 + S(22)
        for sx in (-1, 1):
            cvs.create_line(cx + sx * w, ty, cx + sx * (w + S(70)), ty, fill=GOLD_DARK, width=S(2), tag="DYN")
            gem_mark(cx + sx * (w + S(76)), ty, S(4))
def mode_card_cx(i):
    total = len(MODES) * MODE_CARD_W + (len(MODES) - 1) * MODE_CARD_GAP
    return WIN_W // 2 - total // 2 + MODE_CARD_W // 2 + i * (MODE_CARD_W + MODE_CARD_GAP)
# [AI 제작] 끝
# [직접 제작 #35] 시작 — 모드 카드 배치·클릭 판정 — 고양이 지수(for로 버튼 배치), 야옹야옹(마우스 위치로 칸 계산)
def mode_at(x, y):
    for i in range(len(MODES)):
        if abs(x - mode_card_cx(i)) <= MODE_CARD_W // 2 and abs(y - MODE_CARD_Y) <= MODE_CARD_H // 2:
            return i
    return -1
def open_mode_select():
    global index, mode_pick
    for i in range(len(MODES)):
        if MODES[i]["id"] == mode_id:
            mode_pick = i
            break
    index = 8
def pick_mode(i):
    global mode_id
    mode_id = MODES[i]["id"]
    save_settings()
    if mode_id == "stage":
        open_stage_select()
    else:
        start_wipe()
def mode_step():
    global index, mode_pick
    for k in keys:
        if k == "Escape":
            play_sfx("click")
            index = 1
            return
        if k == "Left" or k == "Up":
            mode_pick = (mode_pick - 1) % len(MODES)
            play_sfx("menu")
        elif k == "Right" or k == "Down":
            mode_pick = (mode_pick + 1) % len(MODES)
            play_sfx("menu")
        elif k == "Return" or k == "space":
            play_sfx("click")
            pick_mode(mode_pick)
            return
    hover = mode_at(mouse_x, mouse_y)
    if hover >= 0 and mouse_moved():
        if hover != mode_pick:
            play_sfx("menu")
        mode_pick = hover
    if mouse_c == 1:
        if hover >= 0:
            play_sfx("click")
            pick_mode(hover)
        elif over_box(WIN_W // 2, MODE_BACK_Y, S(90), S(26)):
            play_sfx("click")
            index = 1
# [직접 제작 #35] 끝
# [AI 제작] 시작
def draw_icons(codes, cx, cy, gap):
    x0 = cx - (len(codes) - 1) * gap / 2
    for i, code in enumerate(codes):
        cvs.create_image(x0 + i * gap, cy, image=img_icon[code], tag="DYN")
def draw_mode_select():
    dim_screen()
    ty = MODE_CARD_Y - MODE_CARD_H // 2 - S(58)
    win_frame(WIN_W // 2 - S(566), ty - S(42), WIN_W // 2 + S(566), MODE_BACK_Y + S(36), "모드 선택", ty)
    for i, mode in enumerate(MODES):
        on = i == mode_pick
        cx = mode_card_cx(i)
        lift = S(10) if on else 0
        x0, x1 = cx - MODE_CARD_W // 2, cx + MODE_CARD_W // 2
        y0 = MODE_CARD_Y - MODE_CARD_H // 2 - lift
        y1 = MODE_CARD_Y + MODE_CARD_H // 2 - lift
        round_rect(x0, y0, x1, y1, S(20), fill=WIN_FILL, outline=PICK if on else GOLD_LIGHT,
                   width=S(4) if on else S(2), tag="DYN")
        round_rect(x0 + S(7), y0 + S(7), x1 - S(7), y1 - S(7), S(14), fill="", outline=GOLD_DARK,
                   width=1, tag="DYN")
        draw_icons(mode["icons"], cx, y0 + S(52), S(44))
        head(cx, y0 + S(108), mode["name"], 22, ACCENT if on else INK, "center")
        for j, line in enumerate(mode["desc"]):
            cvs.create_text(cx, y0 + S(152) + j * S(28), text=line, fill=INK, font=(FONT_KR, S(12)),
                            tag="DYN")
        if mode["id"] == "stage":
            got = sum(v["stars"] for v in stage_data.values())
            note = "별 %d / %d" % (got, 3 * len(STAGES))
        else:
            best = best_score(mode["id"])
            note = "최고 기록  {:,}".format(best) if best else "아직 기록 없음"
        cvs.create_text(cx, y1 - S(32), text=note, fill=SUB, font=(FONT_KR, S(13), "bold"), tag="DYN")
    draw_button("mode_back", WIN_W // 2, MODE_BACK_Y, S(90), S(26), "돌아가기", BTN_FILL,
                GOLD_LIGHT, INK, 16)
    cvs.create_text(WIN_W // 2, MODE_BACK_Y + S(66),
                    text="← → 고르기   Enter 시작   Esc 돌아가기   (카드를 클릭하면 바로 시작해요)",
                    fill="#b9cfc2", font=(FONT_KR, S(11)), tag="DYN")
STAGE_COLS = 4
STAGE_CARD_W = S(200)
STAGE_CARD_H = S(116)
STAGE_GAP = S(20)
STAGE_BACK_Y = WIN_H // 2 + S(258)
def stage_card_center(i):
    col, row = i % STAGE_COLS, i // STAGE_COLS
    rows = (len(STAGES) + STAGE_COLS - 1) // STAGE_COLS
    x = WIN_W // 2 + (col - (STAGE_COLS - 1) / 2) * (STAGE_CARD_W + STAGE_GAP)
    y = WIN_H // 2 - S(14) + (row - (rows - 1) / 2) * (STAGE_CARD_H + STAGE_GAP)
    return x, y
def stage_at(px, py):
    for i in range(len(STAGES)):
        x, y = stage_card_center(i)
        if abs(px - x) <= STAGE_CARD_W / 2 and abs(py - y) <= STAGE_CARD_H / 2:
            return i
    return -1
def open_stage_select():
    global index, stage_pick
    stage_pick = stage_no - 1
    for i in range(len(STAGES)):
        stars = 0
        if str(i + 1) in stage_data and "stars" in stage_data[str(i + 1)]:
            stars = stage_data[str(i + 1)]["stars"]
        if stage_unlocked(i + 1) and stars == 0:
            stage_pick = i
            break
    index = 11
def start_stage(i):
    global stage_no, mode_id
    if not stage_unlocked(i + 1):
        play_sfx("click")
        toast("앞 스테이지를 먼저 깨야 열려요")
        return
    stage_no = i + 1
    mode_id = "stage"
    play_sfx("click")
    save_settings()
    start_wipe()
def stage_step():
    global stage_pick
    for k in keys:
        if k == "Escape":
            play_sfx("click")
            open_mode_select()
            return
        step = 0
        if k == "Left":
            step = -1
        elif k == "Right":
            step = 1
        elif k == "Up":
            step = -STAGE_COLS
        elif k == "Down":
            step = STAGE_COLS
        if step != 0:
            stage_pick = (stage_pick + step) % len(STAGES)
            play_sfx("menu")
        elif k == "Return" or k == "space":
            start_stage(stage_pick)
            return
    hover = stage_at(mouse_x, mouse_y)
    if hover >= 0 and mouse_moved():
        if hover != stage_pick:
            play_sfx("menu")
        stage_pick = hover
    if mouse_c == 1:
        if hover >= 0:
            start_stage(hover)
        elif over_box(WIN_W // 2, STAGE_BACK_Y, S(90), S(24)):
            play_sfx("click")
            open_mode_select()
def draw_stage_select():
    dim_screen()
    got = sum(v["stars"] for v in stage_data.values())
    top = stage_card_center(0)[1] - STAGE_CARD_H / 2
    win_frame(WIN_W // 2 - S(462), top - S(104), WIN_W // 2 + S(462), STAGE_BACK_Y + S(34),
              "스테이지", top - S(62))
    cvs.create_text(WIN_W // 2, top - S(24), text="★ %d / %d" % (got, 3 * len(STAGES)),
                    fill="#ffd23b", font=(FONT_KR, S(15), "bold"), tag="DYN")
    for i, st in enumerate(STAGES):
        x, y = stage_card_center(i)
        open_ = stage_unlocked(i + 1)
        on = i == stage_pick
        data = stage_data.get(str(i + 1), {"stars": 0, "score": 0})
        x0, y0 = x - STAGE_CARD_W / 2, y - STAGE_CARD_H / 2
        x1, y1 = x + STAGE_CARD_W / 2, y + STAGE_CARD_H / 2
        round_rect(x0, y0, x1, y1, S(16), fill=WIN_FILL if open_ else WIN_LOCK,
                   outline=PICK if on else (GOLD_LIGHT if open_ else WIN_LINE), width=S(4) if on else S(2),
                   tag="DYN")
        cvs.create_text(x0 + S(16), y0 + S(24), text=str(i + 1), anchor="w",
                        fill=ACCENT if on else (INK if open_ else SUB), font=(FONT_EN, S(22), "bold"), tag="DYN")
        head(x0 + S(58), y0 + S(25), st["name"] if open_ else "잠김", 14, INK if open_ else SUB)
        stars = "★" * data["stars"] + "☆" * (3 - data["stars"])
        cvs.create_text(x, y + S(8), text=stars, fill="#ffd23b" if data["stars"] else "#3f5a4d",
                        font=(FONT_KR, S(20), "bold"), tag="DYN")
        info = "최고 %d점" % data["score"] if data["score"] else "블록 %d개" % st["blocks"]
        cvs.create_text(x, y1 - S(18), text=info if open_ else "앞 스테이지를 깨면 열려요", fill=SUB,
                        font=(FONT_KR, S(10)), tag="DYN")
    st = STAGES[stage_pick]
    goals = "  ·  ".join("%s %d" % (goal_name(g), goal_target(g)) for g in st["goals"])
    cvs.create_text(WIN_W // 2, STAGE_BACK_Y - S(48), text="%d. %s — 목표: %s  (블록 %d개)" % (
        stage_pick + 1, st["name"], goals, st["blocks"]), fill=INK, font=(FONT_KR, S(13), "bold"),
        tag="DYN")
    draw_button("stage_back", WIN_W // 2, STAGE_BACK_Y, S(90), S(24), "돌아가기", BTN_FILL,
                GOLD_LIGHT, INK, 16)
    cvs.create_text(WIN_W // 2, STAGE_BACK_Y + S(64),
                    text="화살표 고르기   Enter 시작   Esc 모드 선택   (남은 블록이 많을수록 별이 많아요)",
                    fill="#b9cfc2", font=(FONT_KR, S(11)), tag="DYN")
HELP_HALF_W = S(520)
HELP_HALF_H = S(300)
HELP_BACK_Y = WIN_H // 2 + HELP_HALF_H - S(42)
HELP_SHAPES = [("R", "빨강  ㅡ 일자", "가로·세로 3칸"), ("G", "초록  ㄱ 꺾임", "ㄱ ㄴ ┌ ┘  3칸"),
               ("P", "보라  ㅗ 볼록", "ㅗ ㅜ ㅏ ㅓ  4칸"), ("Y", "노랑  ㅁ 네모", "2×2  4칸")]
HELP_SPECIALS = [("W", "W"), ("B", "B"), ("S", "S"), ("r", "ice")]
HELP_KEYS = ["← → 이동    ↓ 빠르게    Space 바로 내리기",
             "1~5 아이템    C 홀드    H 힌트    P 일시정지"]
def help_step():
    global index, help_page
    for k in keys:
        if k == "Escape":
            play_sfx("click")
            index = 1
            return
        if k in ("Left", "Right"):
            help_page = 1 - help_page
            play_sfx("menu")
        elif k in ("Return", "space"):
            play_sfx("click")
            if help_page == 0:
                help_page = 1
            else:
                index = 1
            return
    if mouse_c == 1:
        if over_box(WIN_W // 2, HELP_BACK_Y, S(90), S(24)):
            play_sfx("click")
            index = 1
        elif over_box(WIN_W // 2 + S(200), HELP_BACK_Y, S(70), S(24)) and help_page == 0:
            help_page = 1
            play_sfx("menu")
        elif over_box(WIN_W // 2 - S(200), HELP_BACK_Y, S(70), S(24)) and help_page == 1:
            help_page = 0
            play_sfx("menu")
def help_frame(title):
    dim_screen()
    x0, y0 = WIN_W // 2 - HELP_HALF_W, WIN_H // 2 - HELP_HALF_H
    x1, y1 = WIN_W // 2 + HELP_HALF_W, WIN_H // 2 + HELP_HALF_H
    win_frame(x0, y0, x1, y1, title, y0 + S(42))
    return x0, y0, x1, y1
def kr(x, y, text, size=12, color=INK, bold=False, anchor="w"):
    fnt = (FONT_KR, S(size), "bold") if bold else (FONT_KR, S(size))
    cvs.create_text(x, y, text=text, anchor=anchor, fill=color, font=fnt, tag="DYN")
def draw_help():
    if help_page == 0:
        draw_help_rules()
    else:
        draw_help_extras()
    draw_button("help_back", WIN_W // 2, HELP_BACK_Y, S(90), S(24), "돌아가기", BTN_FILL, GOLD_LIGHT,
                INK, 16)
    if help_page == 0:
        draw_button("help_next", WIN_W // 2 + S(200), HELP_BACK_Y, S(70), S(24), "다음 ›", BTN_FILL,
                    GOLD_LIGHT, INK, 15)
    else:
        draw_button("help_prev", WIN_W // 2 - S(200), HELP_BACK_Y, S(70), S(24), "‹ 이전", BTN_FILL,
                    GOLD_LIGHT, INK, 15)
    kr(WIN_W // 2 + HELP_HALF_W - S(40), HELP_BACK_Y, "%d / 2" % (help_page + 1), 12, SUB, True, "e")
def draw_help_rules():
    x0, y0, x1, y1 = help_frame("게임 방법")
    lx = x0 + S(44)
    head(lx, y0 + S(92), "같은 색이 이 모양을 이루면 터져요")
    for i, (kind, name, how) in enumerate(HELP_SHAPES):
        y = y0 + S(140) + i * S(56)
        cvs.create_image(lx + S(18), y, image=img_icon[kind], tag="DYN")
        kr(lx + S(50), y, name, 14, INK, True)
        kr(lx + S(205), y, "%s · %d점" % (how, BLOCK_SCORES[kind]))
    head(lx, y0 + S(378), "조작")
    for i, line in enumerate(HELP_KEYS):
        kr(lx, y0 + S(412) + i * S(26), line)
    kr(lx, y0 + S(470), "블록 위 흰 무늬가 그 색이 만들어야 할 모양이에요.", 11, SUB)
    rx = x0 + S(548)
    head(rx, y0 + S(92), "특수 블록과 방해 블록")
    kr(rx + S(222), y0 + S(93), "(레벨 업 · 타임어택 · 스테이지)", 11, SUB)
    for i, (code, key) in enumerate(HELP_SPECIALS):
        y = y0 + S(140) + i * S(56)
        name, desc = SPECIAL_INFO[key]
        cvs.create_image(rx + S(18), y, image=img_icon[code], tag="DYN")
        kr(rx + S(50), y - S(11), name, 14, INK, True)
        kr(rx + S(50), y + S(12), desc, 11)
    head(rx, y0 + S(378), "연쇄")
    for i, line in enumerate(("터진 자리로 위 블록이 떨어져 또 모양이 맞으면 연쇄!",
                              "연쇄할수록 점수가 배로 늘어나요.")):
        kr(rx, y0 + S(412) + i * S(26), line)
def draw_help_extras():
    x0, y0, x1, y1 = help_frame("아이템과 이벤트")
    lx = x0 + S(44)
    head(lx, y0 + S(92), "아이템")
    kr(lx + S(78), y0 + S(93), "(숫자 키 1~5 · 아래 난간을 클릭)", 11, SUB)
    for i, item in enumerate(ITEMS):
        y = y0 + S(136) + i * S(46)
        cvs.create_image(lx + S(16), y, image=img_item[item["id"]], tag="DYN")
        kr(lx + S(44), y - S(10), "%s  %s" % (item["key"], item["name"]), 13, INK, True)
        kr(lx + S(44), y + S(11), item["desc"], 11)
    head(lx, y0 + S(378), "피버, 홀드, 힌트")
    for i, line in enumerate(("모양을 터뜨려 FEVER 게이지가 차면 블록 %d개 동안 점수 2배" % FEVER_TURNS,
                              "C 키: 지금 블록을 HOLD 칸에 맡겼다가 나중에 꺼내 써요",
                              "H 키: 놓으면 좋은 자리를 알려 줘요 (설정에서 자동 힌트)",
                              "모양 %d개마다 아이템 하나를 선물로 받아요" % ITEM_EVERY_POPS,
                              "타이틀 › 갤러리: 본 표정 · 대사와 숨겨진 반응이 모여요")):
        kr(lx, y0 + S(410) + i * S(24), line, 11)
    rx = x0 + S(548)
    head(rx, y0 + S(92), "돌발 이벤트")
    kr(rx + S(130), y0 + S(93), "(레벨 업 · 타임어택, 블록 %d개마다)" % EVENT_INTERVAL, 11, SUB)
    for i, (name, desc) in enumerate(EVENTS.values()):
        y = y0 + S(130) + i * S(30)
        kr(rx, y, name, 12, INK, True)
        kr(rx + S(96), y, desc, 11)
    head(rx, y0 + S(378), "선물 상자와 생쥐")
    for i, code in enumerate("XM"):
        y = y0 + S(420) + i * S(52)
        name, desc = SPECIAL_INFO[code]
        cvs.create_image(rx + S(18), y, image=img_icon[code], tag="DYN")
        kr(rx + S(50), y - S(11), name, 13, INK, True)
        kr(rx + S(50), y + S(11), desc, 11)
def records_step():
    global index
    for k in keys:
        if k in ("Escape", "Return", "space"):
            play_sfx("click")
            index = 1
            return
    if mouse_c == 1 and over_box(WIN_W // 2, HELP_BACK_Y, S(90), S(24)):
        play_sfx("click")
        index = 1
def draw_records():
    x0, y0, x1, y1 = help_frame("기록실")
    lx = x0 + S(40)
    head(lx, y0 + S(92), "모드별 최고 기록")
    y = y0 + S(128)
    for mode in MODES:
        if mode["id"] == "stage":
            got = sum(v["stars"] for v in stage_data.values())
            kr(lx, y, "스테이지", 13, INK, True)
            kr(lx + S(20), y + S(26), "★ %d / %d   (클리어 %d / %d)" % (
                got, 3 * len(STAGES), sum(1 for v in stage_data.values() if v["stars"]), len(STAGES)), 11)
            continue
        kr(lx, y, mode["name"], 13, INK, True)
        rows = records.get(mode["id"], [])[:3]
        if not rows:
            kr(lx + S(20), y + S(26), "아직 기록 없음", 11, SUB)
            y = y + S(60)
            continue
        for j, r in enumerate(rows):
            kr(lx + S(20), y + S(26) + j * S(22), "%d.  %d점   %s" % (j + 1, r["score"], r.get("date", "")),
               11)
        y = y + S(36) + len(rows) * S(22)
    mx = x0 + S(370)
    head(mx, y0 + S(92), "통계")
    for i, (key, label) in enumerate(STAT_LABELS):
        y = y0 + S(126) + i * S(24)
        kr(mx, y, label, 11)
        kr(mx + S(270), y, "{:,}".format(stats.get(key, 0)), 11, INK, True, "e")
    rx = x0 + S(700)
    done = sum(1 for a in ACHIEVEMENTS if a[0] in achievements)
    head(rx, y0 + S(92), "도전 과제  %d / %d" % (done, len(ACHIEVEMENTS)))
    for i, (aid, name, desc, test) in enumerate(ACHIEVEMENTS):
        y = y0 + S(126) + i * S(24)
        got = aid in achievements
        kr(rx, y, ("✓ " if got else "○ ") + name, 11, ACCENT if got else SUB, got)
        if over_box(rx + S(140), y, S(150), S(11)):
            kr(rx, y0 + S(126) + len(ACHIEVEMENTS) * S(24) + S(4), desc, 10, INK)
    draw_button("records_back", WIN_W // 2, HELP_BACK_Y, S(90), S(24), "돌아가기", BTN_FILL, GOLD_LIGHT,
                INK, 16)
GAL_COLS = 3
GAL_TILE_W = S(150)
GAL_TILE_H = S(135)
GAL_GAP_X = S(17)
GAL_GAP_Y = S(12)
GAL_SAY_FRAMES = 3500 // FRAME_MS
GAL_TAB_Y = WIN_H // 2 - HELP_HALF_H + S(84)
GAL_TABS = (WIN_W // 2 - S(110), WIN_W // 2 + S(110))
def gallery_images():
    global gal_ready
    if gal_ready:
        return
    gal_ready = True
    for name in FACE_LIST:
        try:
            if name in photo_src:
                src = photo_src[name]
                w, h = src.size
                gal_small[name] = bake("gal_s_" + name, src.resize((w // 4, h // 4), Image.LANCZOS))
                gal_big[name] = bake("gal_b_" + name, src.resize((w * 3 // 4, h * 3 // 4), Image.LANCZOS))
            elif name in img_photo:
                small = baked("gal_s_" + name) if USE_ART else None
                big = baked("gal_b_" + name) if USE_ART else None
                gal_small[name] = small or img_photo[name].subsample(4)
                gal_big[name] = big or img_photo[name].zoom(3).subsample(4)
        except Exception as err:
            print("[갤러리 사진 만들기 실패]", name, err)
def gal_left():
    return WIN_W // 2 - HELP_HALF_W
def gal_top():
    return WIN_H // 2 - HELP_HALF_H
def gal_tile_box(i):
    x0 = gal_left() + S(510) + (i % GAL_COLS) * (GAL_TILE_W + GAL_GAP_X)
    y0 = gal_top() + S(118) + (i // GAL_COLS) * (GAL_TILE_H + GAL_GAP_Y)
    return x0, y0, x0 + GAL_TILE_W, y0 + GAL_TILE_H
def gal_line_y(j):
    return gal_top() + S(460) + j * S(26)
def over_line(j):
    x0 = gal_tile_box(0)[0]
    return x0 <= mouse_x <= x0 + S(484) and abs(mouse_y - gal_line_y(j)) <= S(12)
def egg_card_box(i):
    w = (2 * HELP_HALF_W - S(72) - 2 * S(16)) // 3
    h = S(120)
    x0 = gal_left() + S(36) + (i % 3) * (w + S(16))
    y0 = gal_top() + S(116) + (i // 3) * (h + S(12))
    return x0, y0, x0 + w, y0 + h
def in_box(box):
    return box[0] <= mouse_x <= box[2] and box[1] <= mouse_y <= box[3]
def open_gallery():
    global index, gal_say, gal_page
    gallery_images()
    gal_say = ("", "", -1, -99)
    gal_page = 0
    index = 12
def gal_play(name, n=None):
    global gal_say
    got = seen_lines.get(name, [])
    if not got:
        return
    if n is None:
        last = gal_say[2] if gal_say[0] == name else -1
        later = [j for j in got if j > last]
        n = later[0] if later else got[0]
    gal_say = (name, SPEECH[name][n], n, frame)
    play_voice(name, n)
def gallery_step():
    global index, gal_page, gal_pick, egg_pick
    count = len(FACE_LIST) if gal_page == 0 else len(EGGS)
    for k in keys:
        if k == "Escape":
            play_sfx("click")
            index = 1
            return
        if k in ("Tab", "q", "Q", "e", "E", "Prior", "Next"):
            gal_page = 1 - gal_page
            play_sfx("menu")
            return
        step = {"Left": -1, "Right": 1, "Up": -GAL_COLS, "Down": GAL_COLS}.get(k, 0)
        if step and gal_page == 0:
            gal_pick = (gal_pick + step) % count
            play_sfx("menu")
        elif step:
            egg_pick = (egg_pick + step) % count
            play_sfx("menu")
        elif k in ("Return", "space") and gal_page == 0:
            gal_play(FACE_LIST[gal_pick])
    moved = mouse_moved()
    if gal_page == 0:
        for i in range(len(FACE_LIST)):
            if not in_box(gal_tile_box(i)):
                continue
            if moved and i != gal_pick:
                gal_pick = i
                play_sfx("menu")
            if mouse_c == 1:
                gal_pick = i
                gal_play(FACE_LIST[i])
        name = FACE_LIST[gal_pick]
        for j in seen_lines.get(name, []):
            if mouse_c == 1 and over_line(j):
                gal_play(name, j)
    else:
        for i in range(len(EGGS)):
            if moved and in_box(egg_card_box(i)) and i != egg_pick:
                egg_pick = i
                play_sfx("menu")
    if mouse_c == 1:
        for p, cx in enumerate(GAL_TABS):
            if over_box(cx, GAL_TAB_Y, S(100), S(16)) and p != gal_page:
                gal_page = p
                play_sfx("menu")
        if over_box(WIN_W // 2, HELP_BACK_Y, S(90), S(24)):
            play_sfx("click")
            index = 1
def draw_gallery():
    x0, y0, x1, y1 = help_frame("갤러리")
    total = sum(len(v) for v in SPEECH.values())
    got = sum(len(seen_lines.get(n, [])) for n in SPEECH)
    labels = ("표정 · 대사   %d / %d" % (got, total), "숨겨진 반응   %d / %d" % (len(eggs_found), len(EGGS)))
    for p, cx in enumerate(GAL_TABS):
        on = p == gal_page
        draw_button("gal_tab%d" % p, cx, GAL_TAB_Y, S(100), S(16), labels[p], BTN_ON if on else BTN_FILL,
                    PICK if on else GOLD_DARK, INK if on else SUB, 13)
    if gal_page == 0:
        draw_gallery_faces(x0, y0)
    else:
        draw_gallery_eggs()
    draw_button("gal_back", WIN_W // 2, HELP_BACK_Y, S(90), S(24), "돌아가기", BTN_FILL, GOLD_LIGHT,
                INK, 16)
def draw_gallery_faces(x0, y0):
    name = FACE_LIST[gal_pick]
    seen = seen_lines.get(name, [])
    px0, py0, px1, py1 = x0 + S(36), y0 + S(118), x0 + S(476), y0 + S(448)
    round_rect(px0, py0, px1, py1, S(18), fill=WIN_DEEP, outline=GOLD_LIGHT, width=S(3), tag="DYN")
    round_rect(px0 + S(7), py0 + S(7), px1 - S(7), py1 - S(7), S(13), fill="", outline=GOLD_DARK,
               width=1, tag="DYN")
    pcx, pcy = (px0 + px1) // 2, (py0 + py1) // 2
    if seen and name in gal_big:
        img = gal_big[name]
        cvs.create_image(pcx, py1 - S(10) - img.height() // 2, image=img, tag="DYN")
    elif seen:
        kr(pcx, pcy, "faces 폴더에 %s.png 를 넣어 주세요" % name, 12, HELP_COLOR, True, "center")
    else:
        cvs.create_text(pcx, pcy - S(24), text="?", fill=GOLD_DARK, font=(FONT_NUM, S(96), "bold"),
                        tag="DYN")
        kr(pcx, pcy + S(64), "아직 못 본 표정이에요", 13, HELP_COLOR, True, "center")
        kr(pcx, pcy + S(90), FACE_INFO[name][1] + " 나와요", 11, HELP_COLOR, False, "center")
    draw_gal_bubble(px0, py0, px1)
    kr(px0, y0 + S(476), "←→↑↓ 고르기    Enter 대사 듣기    Tab 다음 쪽    Esc 돌아가기", 11, SUB)
    for i, fname in enumerate(FACE_LIST):
        bx0, by0, bx1, by1 = gal_tile_box(i)
        on = i == gal_pick
        got = seen_lines.get(fname, [])
        round_rect(bx0, by0, bx1, by1, S(12), fill=WIN_DEEP, outline=PICK if on else GOLD_DARK,
                   width=S(4) if on else S(2), tag="DYN")
        tcx = (bx0 + bx1) // 2
        if got and fname in gal_small:
            img = gal_small[fname]
            cvs.create_image(tcx, by0 + S(8) + img.height() // 2, image=img, tag="DYN")
        else:
            cvs.create_text(tcx, by0 + S(54), text="?", fill=GOLD_DARK, font=(FONT_NUM, S(40), "bold"),
                            tag="DYN")
        cvs.create_text(bx0 + S(12), by1 - S(15), text=FACE_INFO[fname][0] if got else "? ? ?",
                        anchor="w", fill=CREAM if got else HELP_COLOR, font=(FONT_KR, S(12), "bold"),
                        tag="DYN")
        cvs.create_text(bx1 - S(12), by1 - S(15), text="%d/%d" % (len(got), len(SPEECH[fname])),
                        anchor="e", fill=LABEL_GOLD, font=(FONT_NUM, S(11), "bold"), tag="DYN")
    lx = gal_tile_box(0)[0]
    title = FACE_INFO[name][0] if seen else "? ? ?"
    head(lx, y0 + S(426), title, 17)
    kr(lx + text_w(title, head_font(17)) + S(14), y0 + S(427), "· " + FACE_INFO[name][1], 11, SUB)
    for j, line in enumerate(SPEECH[name]):
        y = gal_line_y(j)
        if j not in seen:
            kr(lx, y, "▷  ? ? ?", 13, "#4d6b5c")
            continue
        playing = gal_say[0] == name and gal_say[2] == j and frame - gal_say[3] < GAL_SAY_FRAMES
        col = ACCENT if playing or over_line(j) else INK
        kr(lx, y, ("▶  " if playing else "▷  ") + line, 13, col, playing)
def draw_gal_bubble(px0, py0, px1):
    name, text, n, start = gal_say
    p = frame - start
    if text == "" or name != FACE_LIST[gal_pick] or not 0 <= p < GAL_SAY_FRAMES:
        return
    bx0, bx1 = px0 + S(26), px1 - S(26)
    by0, by1 = py0 + S(18), py0 + S(66)
    round_rect(bx0 + S(4), by0 + S(5), bx1 + S(4), by1 + S(5), S(14), fill="#000000", outline="",
               stipple="gray50", tag="DYN")
    round_rect(bx0, by0, bx1, by1, S(14), fill=PARCHMENT, outline=GOLD_DARK, width=S(2), tag="DYN")
    size = S(24)
    left = (bx0 + bx1) / 2 - measure_text(text, size) / 2
    cvs.create_text(left, (by0 + by1) / 2, text=text[:(p + 1) * TYPE_SPEED], fill=BUBBLE_COLOR,
                    font=(FONT_BUBBLE, size), anchor="w", tag="DYN")
def draw_gallery_eggs():
    for i, (eid, name, hint, how, fname, line) in enumerate(EGGS):
        bx0, by0, bx1, by1 = egg_card_box(i)
        on = i == egg_pick
        found = eid in eggs_found
        round_rect(bx0, by0, bx1, by1, S(14), fill=WIN_DEEP if found else WIN_LOCK,
                   outline=PICK if on else (GOLD_DARK if found else WIN_LINE),
                   width=S(4) if on else S(2), tag="DYN")
        bcx, bcy = bx0 + S(32), by0 + S(32)
        cvs.create_oval(bcx - S(18), bcy - S(18), bcx + S(18), bcy + S(18),
                        fill="#c9a24a" if found else WIN_LINE, outline=GOLD_LIGHT if found else "", tag="DYN")
        cvs.create_text(bcx, bcy, text=str(i + 1) if found else "?", fill="#1a1206" if found else SUB,
                        font=(FONT_NUM, S(15), "bold"), tag="DYN")
        tx = bx0 + S(62)
        wrap = bx1 - tx - S(14)
        if found:
            head(tx, by0 + S(28), name, 15)
            kr(bx1 - S(14), by0 + S(28), eggs_found[eid], 10, SUB, False, "e")
            cvs.create_text(tx, by0 + S(48), text="\"%s\"" % line, anchor="nw", width=wrap, fill=INK,
                            font=(FONT_KR, S(12), "bold"), tag="DYN")
            kr(tx, by1 - S(16), how, 10, SUB)
        else:
            kr(tx, by0 + S(28), "? ? ?", 14, SUB, True)
            cvs.create_text(tx, by0 + S(50), text=hint, anchor="nw", width=wrap, fill=SUB,
                            font=(FONT_KR, S(11)), tag="DYN")
def save_unfinished():
    if index in (2, 3, 5, 6) and not game_counted and score > 0:
        record_score()
        finish_game_stats()
    else:
        save_stats()
def sync_title_mouse():
    global last_mouse
    last_mouse = (mouse_x, mouse_y)
def on_close():
    save_unfinished()
    save_settings()
    root.destroy()
# [AI 제작] 끝
# [직접 제작 #36] 시작 — 메인 루프와 창 만들기 — 야옹야옹(game_main + root.after, index 분기, bind), 첫 번째 윈도우(Tk·title·mainloop)
def game_main():
    global index, timer, frame, pop_timer, mouse_c
    frame = frame + 1
    keep_bgm_looping()
    if "F11" in keys:
        set_fullscreen(not fullscreen)
        save_settings()
    if wipe_step():
        keys.clear()
        mouse_c = 0
    elif confirm != "":
        if confirm_step():
            return
        keys.clear()
    elif "Escape" in keys and index == 1:
        open_confirm("quit")
        keys.clear()
    elif "Escape" in keys and (index == 2 or index == 3 or index == 4 or index == 5 or index == 6) and item_aim == "":
        open_confirm("title")
        keys.clear()
    elif (index == 2 or index == 3 or index == 5 or index == 6) and (("p" in keys or "P" in keys) or
                                    (mouse_c == 1 and on_pause_button())):
        toggle_pause()
        mouse_c = 0
    if confirm == "" and wipe_phase != "out":
        time_step()
    if confirm != "" or wipe_phase == "out":
        pass
    elif index == 0:
        for y in range(ROWS):
            board[y] = [""] * COLS
        next_blocks.clear()
        reset_face()
        sync_title_mouse()
        index = 1
    elif index == 1:
        title_step()
    elif index == 7:
        settings_step()
    elif index == 8:
        mode_step()
    elif index == 9:
        help_step()
    elif index == 10:
        records_step()
    elif index == 11:
        stage_step()
    elif index == 12:
        gallery_step()
    elif index == 2:
        play_step()
    elif index == 3:
        pop_timer = pop_timer - 1
        if pop_timer <= 0:
            remove_pops()
            index = 6
    elif index == 6:
        if drop_one_step() == False:
            after_settle()
    elif index == 4:
        timer = timer + 1
        if timer > 30 and mouse_c == 1:
            if mode_id == "stage":
                open_stage_select()
            else:
                index = 0
    if confirm == "" and wipe_phase != "out" and (index == 2 or index == 3 or index == 6):
        egg_play_step()
    set_bgm(bgm_for_screen())
    if confirm == "":
        update_face()
        if index != 5:
            update_dust()
    cvs.delete("DYN")
    if index == 1 or index == 7 or index == 8 or index == 9 or index == 10 or index == 11 or index == 12:
        draw_title()
        if index == 7:
            draw_settings()
        elif index == 8:
            draw_mode_select()
        elif index == 9:
            draw_help()
        elif index == 10:
            draw_records()
        elif index == 11:
            draw_stage_select()
        elif index == 12:
            draw_gallery()
    else:
        draw_scene_back()
        draw_danger_border()
        draw_board()
        draw_block()
        draw_hint()
        draw_dust()
        draw_floats()
        draw_character()
        draw_scene_front()
        draw_items()
        draw_next()
        draw_fog()
        draw_score()
        draw_hold()
        draw_chain()
        draw_mode_label()
        draw_banner()
        draw_aim()
        draw_pause_button()
        if index == 4:
            draw_over()
        elif index == 5:
            draw_pause()
    if index == 1 or index == 7 or index == 8 or index == 9 or index == 10 or index == 11 or index == 12:
        dust.clear()
    apply_shake()
    draw_toasts()
    draw_wipe()
    if confirm != "":
        draw_confirm()
    keys.clear()
    mouse_c = 0
    root.after(FRAME_MS, game_main)
root.title("위치스 콤보!")
root.resizable(False, False)
root.bind("<Motion>", mouse_move)
root.bind("<ButtonPress>", mouse_press)
root.bind("<ButtonRelease>", mouse_release)
root.bind("<Key>", key_down)
root.protocol("WM_DELETE_WINDOW", on_close)
cvs = tkinter.Canvas(root, width=WIN_W, height=WIN_H, highlightthickness=0, bg="#0a120f")
cvs.pack(expand=True)
root.configure(bg="black")
DATA_DIR = pick_data_dir()
load_settings()
load_records()
load_stats()
BGM_PATHS = {"title": find_bgm("title"), "game": find_bgm("game")}
for _t in BGM_PATHS:
    _p = BGM_PATHS[_t]
    if _p == None:
        print("[배경음악 없음]", _t, "- sounds 폴더에 bgm_" + _t + ".mp3 를 넣어 주세요.")
preopen_bgm()
load_images()
draw_background()
if fullscreen:
    set_fullscreen(True)
game_main()
root.mainloop()
# [직접 제작 #36] 끝
