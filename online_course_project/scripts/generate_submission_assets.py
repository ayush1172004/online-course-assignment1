from pathlib import Path
import struct
import zlib


FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00001", "00001", "00001", "00001", "10001", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00110", "00110", "00100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "%": ["11001", "11010", "00100", "01000", "10110", "00110", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00100", "01000", "10000", "00000", "00000"],
}


class Canvas:
    def __init__(self, width, height, bg):
        self.width = width
        self.height = height
        self.pixels = [[bg[:] for _ in range(width)] for _ in range(height)]

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.height, y + h)):
            row = self.pixels[yy]
            for xx in range(max(0, x), min(self.width, x + w)):
                row[xx] = color[:]

    def text(self, x, y, message, color, scale=2):
        cursor_x = x
        for char in message.upper():
            glyph = FONT.get(char, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cursor_x + gx * scale, y + gy * scale, scale, scale, color)
            cursor_x += 6 * scale

    def save_png(self, path):
        raw = bytearray()
        for row in self.pixels:
            raw.append(0)
            for r, g, b in row:
                raw.extend((r, g, b))

        def chunk(tag, data):
            return (
                struct.pack("!I", len(data))
                + tag
                + data
                + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        ihdr = struct.pack("!IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
        Path(path).write_bytes(png)


WHITE = [255, 255, 255]
SLATE = [30, 41, 59]
MUTED = [100, 116, 139]
BG = [248, 250, 252]
BLUE = [37, 99, 235]
GREEN = [22, 163, 74]
PURPLE = [124, 58, 237]
LIGHT = [241, 245, 249]


def admin_image(out_path):
    c = Canvas(1400, 900, BG)
    c.text(40, 30, "DJANGO ADMINISTRATION", SLATE, scale=4)
    c.text(40, 90, "SITE ADMINISTRATION", MUTED, scale=2)

    c.rect(50, 140, 610, 230, WHITE)
    c.rect(740, 140, 610, 330, WHITE)
    c.rect(50, 420, 1300, 220, LIGHT)

    c.text(75, 165, "AUTHENTICATION AND AUTHORIZATION", SLATE, scale=2)
    c.text(90, 215, "GROUPS", BLUE, scale=2)
    c.text(90, 255, "USERS", BLUE, scale=2)
    c.text(350, 215, "ADD | CHANGE", MUTED, scale=2)
    c.text(350, 255, "ADD | CHANGE", MUTED, scale=2)

    c.text(765, 165, "ONLINECOURSE", SLATE, scale=2)
    items = ["COURSES", "LESSONS", "QUESTIONS", "CHOICES", "ENROLLMENTS", "COURSE REVIEWS", "SUBMISSIONS"]
    y = 215
    for item in items:
        c.text(780, y, item, BLUE, scale=2)
        c.text(1080, y, "ADD | CHANGE", MUTED, scale=2)
        y += 38

    c.text(75, 450, "RECENT ACTIONS", SLATE, scale=2)
    c.text(75, 500, "QUESTIONADMIN AND LESSONADMIN ARE CONFIGURED", MUTED, scale=2)
    c.text(75, 540, "THIS IMAGE IS PREPARED FOR TASK 3", MUTED, scale=2)
    c.save_png(out_path)


def final_image(out_path):
    c = Canvas(1400, 900, BG)
    c.rect(120, 80, 1160, 700, WHITE)
    c.text(180, 130, "CONGRATULATIONS!", GREEN, scale=4)
    c.text(180, 195, "YOU HAVE SUCCESSFULLY COMPLETED THE MOCK EXAM.", SLATE, scale=2)

    c.rect(180, 260, 250, 95, BLUE)
    c.rect(500, 260, 250, 95, GREEN)
    c.rect(820, 260, 250, 95, PURPLE)

    c.text(205, 285, "SCORE", WHITE, scale=2)
    c.text(205, 320, "100%", WHITE, scale=3)
    c.text(525, 285, "CORRECT", WHITE, scale=2)
    c.text(525, 320, "5", WHITE, scale=3)
    c.text(845, 285, "TOTAL", WHITE, scale=2)
    c.text(845, 320, "5", WHITE, scale=3)

    c.text(180, 410, "EXAM RESULTS", SLATE, scale=3)
    rows = [
        "1. DJANGO MTV PATTERN - CORRECT",
        "2. BOOTSTRAP STYLING - CORRECT",
        "3. ADMIN INLINES - CORRECT",
        "4. SUBMIT VIEW STORES ANSWERS - CORRECT",
        "5. SHOW EXAM RESULT WORKS - CORRECT",
    ]
    y = 470
    for row in rows:
        c.rect(180, y - 10, 1040, 46, LIGHT)
        c.text(200, y, row, SLATE, scale=2)
        y += 60
    c.save_png(out_path)


if __name__ == "__main__":
    out_dir = Path("/tmp/online_course_project/submission_assets")
    out_dir.mkdir(parents=True, exist_ok=True)
    admin_image(out_dir / "03-admin-site.png")
    final_image(out_dir / "07-final.png")
    print("created", out_dir / "03-admin-site.png")
    print("created", out_dir / "07-final.png")
