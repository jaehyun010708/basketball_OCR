from pix2text import Pix2Text


total_config = {
    'text': {'languages': ('en')},
}
p2t = Pix2Text.from_config(total_configs=total_config)         
img_path = r"C:\Users\ejh99\deleteplease\roi2.jpg"
out_img = r"C:\Users\ejh99\OneDrive\바탕 화면\P2T\p2t_debug6.jpg"
out = p2t.recognize_text(img_path,use_fast=True,
                                 return_text=True,
                                 enable_spell_checker=False)




import re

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

q = extract_quarter(out)
time = extract_time(out)
print(out)
print('------------------------')
print(q)
print(time)

