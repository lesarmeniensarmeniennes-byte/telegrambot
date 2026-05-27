from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os


class ArmenieInfoImageGenerator:

    def __init__(self):
        self.W = 1080
        self.H = 1350
        self.image_height = 675

        self.bg_color = (45, 45, 50)

        self.logo_ai_size = 125
        self.logo_ai_x = 28
        self.logo_ai_y = 28

        self.logo_banner_w = 560
        self.logo_bottom_margin = 70

        self.text_top_margin = 70
        self.text_bottom_safe = 110

        self.font_path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if os.path.exists("Anton-Regular.ttf"):
            self.font_path = "Anton-Regular.ttf"
        elif os.path.exists("/System/Library/Fonts/HelveticaNeue.ttc"):
            self.font_path = "/System/Library/Fonts/HelveticaNeue.ttc"

    def _extract_color(self, img):
        arr = np.array(img)
        bottom = arr[int(arr.shape[0] * 0.55):, :]
        avg = np.mean(bottom, axis=(0, 1))
        return (
            max(8, int(avg[0] * 0.35)),
            max(8, int(avg[1] * 0.35)),
            max(12, int(avg[2] * 0.35)),
        )

    def _cover_resize(self, img, target_w, target_h):
        sw, sh = img.size
        target_ratio = target_w / target_h
        src_ratio = sw / sh

        if src_ratio > target_ratio:
            crop_h = sh
            crop_w = int(sh * target_ratio)
            sx = (sw - crop_w) // 2
            sy = 0
        else:
            crop_w = sw
            crop_h = int(sw / target_ratio)
            sx = 0
            sy = max(0, (sh - crop_h) // 2)

        return img.crop((sx, sy, sx + crop_w, sy + crop_h)).resize(
            (target_w, target_h),
            Image.Resampling.LANCZOS
        )

    def _text_width(self, draw, text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0]

    def _wrap_balanced(self, draw, text, font, max_width, mode):
        words = text.upper().split()

        if not words:
            return []

        lines = []
        current = ""

        for word in words:
            test = f"{current} {word}".strip()

            if self._text_width(draw, test, font) <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word

        if current:
            lines.append(current)

        # évite les lignes finales trop seules
        if len(lines) >= 2 and len(lines[-1].split()) <= 1:
            previous_words = lines[-2].split()
            if len(previous_words) > 2:
                moved = previous_words.pop()
                lines[-2] = " ".join(previous_words)
                lines[-1] = f"{moved} {lines[-1]}"

        return lines

    def _get_layout_mode(self, title):
        words = title.split()
        count = len(words)

        if count <= 8:
            return {
                "name": "short",
                "align": "center",
                "start_size": 82,
                "min_size": 66,
                "width_ratio": 0.84,
                "line_spacing": 1.06,
            }

        if count <= 16:
            return {
                "name": "medium",
                "align": "center",
                "start_size": 76,
                "min_size": 62,
                "width_ratio": 0.86,
                "line_spacing": 1.08,
            }

        return {
            "name": "long",
            "align": "left",
            "start_size": 72,
            "min_size": 58,
            "width_ratio": 0.90,
            "line_spacing": 1.05,
        }

    def _fit_text(self, draw, title, text_area_h):
        mode = self._get_layout_mode(title)

        max_width = int(self.W * mode["width_ratio"])

        best_font = None
        best_lines = []
        best_size = mode["min_size"]

        size = mode["start_size"]

        while size >= mode["min_size"]:
            font = ImageFont.truetype(self.font_path, size)
            lines = self._wrap_balanced(draw, title, font, max_width, mode)

            line_h = int(size * mode["line_spacing"])
            total_h = len(lines) * line_h

            if total_h <= text_area_h:
                best_font = font
                best_lines = lines
                best_size = size
                break

            size -= 2

        if best_font is None:
            best_font = ImageFont.truetype(self.font_path, mode["min_size"])
            best_lines = self._wrap_balanced(draw, title, best_font, max_width, mode)
            best_size = mode["min_size"]

        return best_font, best_lines, best_size, mode, max_width

    def create_image(self, bg_img, title, cat="", src=""):
        img = Image.new("RGB", (self.W, self.H), self.bg_color)
        draw = ImageDraw.Draw(img)

        if bg_img:
            photo = self._cover_resize(bg_img.convert("RGB"), self.W, self.image_height)
            img.paste(photo, (0, 0))

            try:
                self.bg_color = self._extract_color(photo)
            except Exception:
                pass

        draw.rectangle(
            [(0, self.image_height), (self.W, self.H)],
            fill=self.bg_color
        )

        if os.path.exists("logo_ai.png"):
            logo_ai = Image.open("logo_ai.png").convert("RGBA")
            logo_ai = logo_ai.resize((self.logo_ai_size, self.logo_ai_size))
            img.paste(logo_ai, (self.logo_ai_x, self.logo_ai_y), logo_ai)

        banner = None
        logo_h = 0

        if os.path.exists("logo_banner.jpeg"):
            banner = Image.open("logo_banner.jpeg").convert("RGB")
            ratio = self.logo_banner_w / banner.width
            logo_h = int(banner.height * ratio)
            banner = banner.resize((self.logo_banner_w, logo_h))

        text_area_top = self.image_height + self.text_top_margin
        banner_top = self.H - self.logo_bottom_margin - logo_h
        text_area_bottom = banner_top - self.text_bottom_safe
        text_area_h = text_area_bottom - text_area_top

        font, lines, size, mode, max_width = self._fit_text(
            draw,
            title,
            text_area_h
        )

        line_h = int(size * mode["line_spacing"])
        total_text_h = len(lines) * line_h

        text_y = text_area_top + max(0, (text_area_h - total_text_h) // 2)

        if mode["align"] == "left":
            text_x = 60
        else:
            text_x = None

        for line in lines:
            line_w = self._text_width(draw, line, font)

            if mode["align"] == "center":
                x = (self.W - line_w) // 2
            else:
                x = text_x

            draw.text(
                (x, text_y),
                line,
                fill="white",
                font=font
            )

            text_y += line_h

        if banner:
            logo_x = (self.W - self.logo_banner_w) // 2
            logo_y = self.H - self.logo_bottom_margin - logo_h
            img.paste(banner, (logo_x, logo_y))

        return img


print("✅ STYLE ARMENIE INFO ADAPTATIF OK")
