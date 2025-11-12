from pix2text import Pix2Text
from PIL import Image
import re, glob, os
import cv2
import re
import logging
from transformers.utils import logging as hf_logging

# HF 경고/정보 숨기기
hf_logging.set_verbosity_error()

# RapidOCR/transformers/optimum 로그 줄이기
for name in ["RapidOCR", "transformers", "optimum", "onnxruntime"]:
    logging.getLogger(name).setLevel(logging.ERROR)


def extract_time(text: str):
    # 콜론(:)이 ; . - 로 잘못 읽힌 경우까지 허용
    m = re.search(r'\b([0-5]?\d)\s*[:;.\-]\s*([0-5]\d)\b', text)
    if not m:
        return None
    mm, ss = int(m.group(1)), int(m.group(2))
    return f"{mm}:{ss:02d}"

# 쿼터는 1ST/2ND/3RD/4TH, 2Q/3Q, 'Q'의 오인식(G, O, 0), 3R(=3RD) 같은 노이즈를 보정
def extract_quarter(text: str):
    up = text.upper()

    # 1) 1ST/2ND/3RD/4TH
    m = re.search(r'\b([1234])\s*(ST|ND|RD|TH)\b', up)
    if m:
        return int(m.group(1))

    # 2) 2Q / 3Q / 4Q (Q가 G/O/0으로 잘못 읽힌 경우도 허용)
    m = re.search(r'\b([1234ZEAIL])\s*[QGO0]\b', up)
    if m:
        ch = m.group(1)
        alt = {
            "1": {"1","I","L"},
            "2": {"2","Z"},
            "3": {"3","E"},
            "4": {"4","A"},
        }
        for num, alts in alt.items():
            if ch in alts:
                return int(num)
        if ch in "1234":
            return int(ch)

    # 3) 3R → 3RD에서 D가 누락된 흔한 케이스
    m = re.search(r'\b([1234])\s*R\b', up)
    if m:
        return int(m.group(1))

    # 4) 라인 단위 휴리스틱: ST/ND/RD/TH/Q 등이 보이면 단독 숫자 라인을 쿼터로 해석
    lines = [l.strip().upper() for l in text.splitlines() if l.strip()]
    if any(re.search(r'\b(ST|ND|RD|TH|QTR|Q)\b', l) for l in lines):
        for l in lines:
            if re.fullmatch(r'[1234]', l):
                return int(l)

    return None

if __name__=='__main__':

    IMG_DIR = r'C:\Users\ejh99\deleteplease\samples'
    EXTS = ('*.png','*.jpg','*.jpeg')
    files=[p for ext in EXTS for p in glob.glob(os.path.join(IMG_DIR,ext))]
    files.sort()

    results = []

    for i,img_path in enumerate(files,1):

        img = cv2.imread(img_path)
        if img is None:
            raise FileNotFoundError(img_path)
        resized = cv2.resize(img,(1280,720))
        print(resized.shape)

        # 아래 20%만 크롭
        H, W = resized.shape[:2]
        roi = resized[int(H*0.8):H, int(W*0.6):int(W*0.8)]

        roi_rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        roi_pil = Image.fromarray(roi_rgb)

        total_config = {
            'text': {'languages': ('en',)},
        }
        p2t = Pix2Text.from_config(total_configs=total_config)         

        out = p2t.recognize_text(roi_pil, return_text=True,
                                        enable_spell_checker=False)

        q = extract_quarter(out or "")
        time = extract_time(out or "")
        results.append((q,time))
        # print(out)
        # print('------------------------')
        # print(q)
        # print(time)

print(results)

