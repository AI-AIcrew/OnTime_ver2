import calendar
import json
import os
import re
import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from streamlit_js_eval import get_geolocation

st.set_page_config(
    page_title="OnTime",
    page_icon="data:image/png;base64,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",
    layout="wide",
    initial_sidebar_state="auto",
)
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=False)

# ============================================================================
# 데이터 모델 및 로컬 저장소 (단일 파일 동작)
# ============================================================================
DATA_FILE = Path(__file__).resolve().parent / "schedules.json"


@dataclass
class Schedule:
    id: str
    title: str
    location: str
    departure_location: str
    date: str
    start_time: str
    departure_time: str
    travel_minutes: int
    buffer_minutes: int
    preparation_minutes: int
    mobility_mode: str
    memo: str = ""
    punctuality: str = ""  # "", "on_time", "late"

    @classmethod
    def create(cls, **kwargs):
        return cls(id=str(uuid.uuid4())[:8], **kwargs)


def load_schedules():
    if not DATA_FILE.exists():
        return []
    raw = json.loads(DATA_FILE.read_text(encoding="utf-8") or "[]")
    items = []
    for item in raw:
        item.setdefault("punctuality", "")
        items.append(Schedule(**item))
    return items


def _save_all(items):
    DATA_FILE.write_text(
        json.dumps([asdict(x) for x in items], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def add_schedule(schedule):
    items = load_schedules()
    items.append(schedule)
    _save_all(items)


def update_schedule(schedule_id, **fields):
    items = load_schedules()
    for i, item in enumerate(items):
        if item.id == schedule_id:
            data = asdict(item)
            data.update(fields)
            items[i] = Schedule(**data)
            break
    _save_all(items)


def delete_schedule(schedule_id):
    items = [x for x in load_schedules() if x.id != schedule_id]
    _save_all(items)


# ============================================================================
# OnTime 웜 베이지 색상 체계 및 상수
# ============================================================================
BG = "#FBF9F5"
PRIMARY = "#8B5A3C"
DARK = "#5A3320"
TEXT = "#5A3A28"
BORDER = "#EBD7BC"
MOBILITY = {"walk": "도보", "bicycle": "자전거", "scooter": "킥보드", "car": "자동차"}
LABEL_TO_MOBILITY = {v: k for k, v in MOBILITY.items()}
BUFFER_OPTIONS = [5, 10, 15, 20, 30, 45, 60]
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
MAX_TEXT_LEN = 100
MIN_LEAD_MINUTES = 10  # 현재 시각 + 10분 이후부터 등록 가능
KST = ZoneInfo("Asia/Seoul")

# 자주 가는 장소 프리셋
FAVORITE_PLACES = [
    {"label": "🏫 학교", "title": "학교 수업", "location": "가톨릭관동대학교", "mobility": "도보"},
    {"label": "🚉 강릉역", "title": "기차/역 이동", "location": "강릉역", "mobility": "자동차"},
    {"label": "☕ 카페", "title": "카페 작업", "location": "안목해변 카페거리", "mobility": "자동차"},
    {"label": "🏠 집", "title": "귀가", "location": "강릉 내곡동", "mobility": "도보"},
]

UNREALISTIC_PATTERN = re.compile(
    r"(수성|금성|화성|목성|토성|천왕성|해왕성|명왕성|달나라|우주|은하계|안드로메다|블랙홀|외계|"
    r"이세계|천국|지옥|용궁|무릉도원|아틀란티스|호그와트|타임머신|과거여행|미래여행|차원|텔레포트|"
    r"비트코인|주식|로또|도박|[ㄱ-ㅎㅏ-ㅣ]{2,})"
)


def now_kst():
    return datetime.now(KST)


def get_gemini_client():
    key = os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        try:
            key = str(
                st.secrets.get("GEMINI_API_KEY", "") or st.secrets.get("GOOGLE_API_KEY", "")
            ).strip()
        except Exception:
            key = ""
    return genai.Client(api_key=key) if key else None


def check_unrealistic_input(title="", location="", departure=""):
    combined = f"{title} {location} {departure}".strip()
    if not combined:
        return False, ""

    match = UNREALISTIC_PATTERN.search(combined)
    if match:
        return (
            True,
            f"비현실적이거나 이동 불가능한 키워드('{match.group(0)}')가 감지되었습니다. 실제 지구상의 일정과 장소를 입력해 주세요.",
        )

    client = get_gemini_client()
    if client is not None:
        try:
            judge_prompt = (
                "너는 일정 관리 서비스의 입력 현실성 검증기다. "
                "주어진 일정 이름, 출발지, 목적지가 현대 지구상에서 사람이 실제로 이동하여 수행할 수 있는 현실적인 일정인지 판별하라. "
                "우주/타 행성(목성, 화성 등), 판타지/가상 공간(호그와트, 용궁 등), 시간여행, 장난성 불가능 일정이면 realistic을 false로 반환하라. "
                "학교, 역, 카페, 회사, 병원, 일반 지명 등 현실적인 장소라면 true로 반환하라. "
                '반드시 JSON만 반환: {"realistic": true 또는 false, "reason": "차단 시 짧은 한국어 사유"}'
            )
            query = f"일정: {title or '미입력'} / 출발지: {departure or '미입력'} / 목적지: {location or '미입력'}"
            res = client.models.generate_content(
                model=(os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"),
                contents=query,
                config=types.GenerateContentConfig(
                    system_instruction=judge_prompt,
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )
            verdict = json.loads(res.text or "{}")
            if isinstance(verdict, dict) and verdict.get("realistic") is False:
                reason = verdict.get("reason") or "현실적으로 이동 가능한 일정이나 장소가 아닙니다."
                return True, f"{reason}"
        except Exception:
            pass

    return False, ""


# ============================================================================
# 날씨 조회 (Open-Meteo 무료 API · 별도 키 불필요)
# ============================================================================
@st.cache_data(ttl=900, show_spinner=False)
def fetch_current_weather(lat=37.7519, lon=128.8761):
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": round(lat, 3),
            "longitude": round(lon, 3),
            "current": "temperature_2m,weather_code",
            "timezone": "Asia/Seoul",
        }
        resp = requests.get(url, params=params, timeout=4)
        resp.raise_for_status()
        cur = resp.json().get("current", {})
        temp = cur.get("temperature_2m")
        code = int(cur.get("weather_code", 0))

        if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99):
            return {"temp": temp, "label": "🌧️ 비/소나기", "is_bad": True, "tip": "비가 오니 우산을 챙기고 평소보다 20% 일찍 출발해요."}
        if code in (71, 73, 75, 77, 85, 86):
            return {"temp": temp, "label": "❄️ 눈", "is_bad": True, "tip": "눈길 미끄럼 주의! 이동시간에 여유를 20% 더했어요."}
        if code in (45, 48):
            return {"temp": temp, "label": "🌫️ 안개", "is_bad": False, "tip": "안개가 짙으니 시야 확보에 유의하세요."}
        if code in (1, 2, 3):
            return {"temp": temp, "label": "⛅ 구름/흐림", "is_bad": False, "tip": "이동하기 무난한 날씨입니다."}
        return {"temp": temp, "label": "☀️ 맑음", "is_bad": False, "tip": "쾌적한 날씨입니다."}
    except Exception:
        return None


def apply_weather_buffer(travel_minutes, mobility_code, weather):
    if weather and weather.get("is_bad") and mobility_code in ("walk", "bicycle", "scooter"):
        extra = max(5, round(travel_minutes * 0.2))
        return travel_minutes + extra, extra
    return travel_minutes, 0


# 곰돌이 이미지(파일 없이 코드에 내장)
BEARS = {
    "clock_bear": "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",
    "top_bear": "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",
}


def bear(name, width, cls=""):
    st.markdown(
        f'<img class="{cls}" alt="곰돌이" style="display:block;width:{width};max-width:100%;margin-left:auto;margin-right:auto" src="data:image/png;base64,{BEARS[name]}">',
        unsafe_allow_html=True,
    )


def brand(image_width, font_size):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:8px">'
        f'<img alt="곰돌이" style="width:{image_width}" src="data:image/png;base64,{BEARS["clock_bear"]}">'
        f'<span style="font-family:Jua,\'Malgun Gothic\',sans-serif;font-size:{font_size};color:#5A3320">OnTime</span></div>',
        unsafe_allow_html=True,
    )


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Jua&display=swap');
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stHeader"]{background:#FBF9F5;color:#5A3A28}
.stApp p,.stApp label,.stApp input,.stApp textarea{font-family:"Gowun Dodum","Malgun Gothic",sans-serif}
.block-container{max-width:100%!important;padding:4rem 2.2rem 3rem!important}
h1,h2,h3,h4{font-family:"Jua","Malgun Gothic",sans-serif!important;color:#5A3320!important;font-weight:400!important}
[data-testid="stMarkdownContainer"] p,[data-testid="stCaptionContainer"],label{color:#5A3A28!important}
[data-testid="stSidebar"],[data-testid="stSidebar"]>div{background:#FFF1DC}
[data-testid="stSidebar"] *{color:#5A3320}
input,textarea,[data-baseweb="select"]>div,[data-baseweb="input"],[data-baseweb="textarea"]{background:#FFFDF9!important;color:#5A3A28!important;-webkit-text-fill-color:#5A3A28;min-height:3.2rem!important;font-size:1.1rem!important}
[data-baseweb="popover"] ul,[role="option"]{background:#FFFDF9!important;color:#5A3A28!important;font-size:1.05rem!important}
.stButton>button,.stFormSubmitButton>button{background:#FFFDF9;border:1.5px solid #EBD7BC;border-radius:16px;min-height:3.4rem!important;font-size:1.1rem!important;padding:0.65rem 1rem!important}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#FFEBD0;border-color:#8B5A3C}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:#8B5A3C;border-color:#8B5A3C}
.stButton>button[kind="primary"] p,.stFormSubmitButton>button[kind="primary"] p{color:#FFF!important}
.stButton>button:disabled{opacity:.4}
.st-key-cal,.st-key-today,div[data-testid="stExpander"],div[data-testid="stMetric"]{background:#FFFDF9;border:1.5px solid #EBD7BC;border-radius:20px;width:100%!important}
div[data-testid="stExpander"] details,
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary:hover,
div[data-testid="stExpander"] summary:focus{
    background:#FFFDF9!important;
    color:#5A3320!important;
    border-radius:20px!important;
}
div[data-testid="stExpander"] summary p{
    color:#5A3320!important;
}
div[data-testid="stExpander"] summary svg{
    fill:#5A3320!important;
    color:#5A3320!important;
}
div[data-testid="stExpander"] summary:hover{
    background:#FFEBD0!important;
}
.st-key-cal{padding:20px 18px 28px!important;text-align:center}
.st-key-today{border:2px solid #8B5A3C;background:#FFF3E0;padding:44px 24px 24px!important}
div[data-testid="stMetric"]{padding:18px 20px!important}
.st-key-monthbar [data-testid="stHorizontalBlock"],.st-key-cal [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;gap:8px}
.st-key-monthbar [data-testid="stColumn"],.st-key-cal [data-testid="stColumn"]{min-width:0}
.st-key-cal .stButton>button{min-height:3.8rem!important;font-size:1.15rem!important;border-radius:14px;padding:6px!important}
.st-key-cal [data-testid="stMarkdownContainer"],.st-key-cal [data-testid="stMarkdownContainer"] p{width:100%;text-align:center;font-size:1.1rem!important}
.st-key-ontime_auto_gps{height:0;overflow:hidden;margin-bottom:-1rem}
.st-key-monthbar button p{white-space:nowrap;font-size:1rem!important}
:root{--sit:clamp(95px,24vw,140px)}
.sitting{position:relative;z-index:2;margin-bottom:calc(var(--sit) * -0.18);pointer-events:none}
.ontime-card{background:#FFFDF9;border:1.5px solid #EBD7BC;border-left:7px solid #F7C66B;border-radius:20px;padding:20px 24px!important;margin:10px 0;line-height:1.8;width:100%!important;font-size:1.08rem}
.ontime-card b{color:#5A3320;font-size:1.25rem}
.ontime-muted{color:#8C7160;font-size:1rem}
.ontime-pill{display:inline-block;background:#FFEBD0;color:#7A4A2E;border-radius:20px;padding:3px 12px;font-size:.92rem}
.countdown-banner{border-radius:22px;padding:20px 26px!important;margin:10px 0 16px;border:2px solid #8B5A3C;width:100%!important}
.countdown-normal{background:#FFEBD0}
.countdown-warn{background:#FFE0AE}
.countdown-urgent{background:#FBD5C8;border-color:#C8553D}
@media (max-width:640px){
.block-container{padding:2.5rem .8rem 2rem!important}
.st-key-cal{padding:12px 6px 20px!important}
.st-key-cal [data-testid="stHorizontalBlock"]{gap:3px}
.st-key-cal .stButton>button{min-height:2.6rem!important;border-radius:10px;font-size:.9rem!important}
.st-key-monthbar h3{font-size:1.2rem}
.st-key-monthbar button{padding:4px 6px!important}
.st-key-presets [data-testid="stHorizontalBlock"]{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.st-key-presets [data-testid="stColumn"]{width:auto!important;min-width:0!important}
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def reverse_geocode_coords(lat, lon):
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lon, "format": "json", "accept-language": "ko"}
    headers = {"User-Agent": "OnTime-WebApp/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=6)
    resp.raise_for_status()
    data = resp.json()
    addr = data.get("address", {})
    parts = [
        addr.get("city") or addr.get("county") or "",
        addr.get("suburb") or addr.get("borough") or addr.get("town") or addr.get("village") or "",
        addr.get("road") or addr.get("amenity") or addr.get("building") or "",
    ]
    short_addr = " ".join(p for p in parts if p).strip()
    return (short_addr or data.get("display_name", f"{round(lat, 4)}, {round(lon, 4)}"))[:MAX_TEXT_LEN]


def geocode_place(place_name):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": place_name, "format": "json", "limit": 1, "countrycodes": "kr"}
    headers = {"User-Agent": "OnTime-WebApp/1.0"}
    resp = requests.get(url, params=params, headers=headers, timeout=6)
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise ValueError(f"'{place_name}'의 위치 좌표를 찾을 수 없습니다.")
    return round(float(results[0]["lat"]), 5), round(float(results[0]["lon"]), 5)


def estimate_route_minutes(departure_name, destination_name, mobility_code, dep_coords_override=None):
    if dep_coords_override:
        dep_lat, dep_lon = round(dep_coords_override[0], 5), round(dep_coords_override[1], 5)
    else:
        dep_lat, dep_lon = geocode_place(departure_name)
    dst_lat, dst_lon = geocode_place(destination_name)

    osrm_url = f"http://router.project-osrm.org/route/v1/driving/{dep_lon},{dep_lat};{dst_lon},{dst_lat}"
    resp = requests.get(osrm_url, params={"overview": "false"}, timeout=6)
    resp.raise_for_status()
    data = resp.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("두 좌표 간의 이동 경로를 계산할 수 없습니다.")

    route = data["routes"][0]
    distance_km = round(route["distance"] / 1000.0, 2)
    car_minutes = max(1, round(route["duration"] / 60.0))

    if mobility_code == "car":
        est_minutes = car_minutes
    elif mobility_code == "walk":
        est_minutes = max(1, round((distance_km / 4.0) * 60))
    elif mobility_code == "bicycle":
        est_minutes = max(1, round((distance_km / 15.0) * 60))
    elif mobility_code == "scooter":
        est_minutes = max(1, round((distance_km / 18.0) * 60))
    else:
        est_minutes = car_minutes

    return {
        "dep_coords": (dep_lat, dep_lon),
        "dst_coords": (dst_lat, dst_lon),
        "distance_km": distance_km,
        "minutes": min(600, est_minutes),
    }


def auto_detect_current_location():
    if st.session_state.get("detected_dep") or st.session_state.get("gps_failed"):
        return
    loc_data = get_geolocation(component_key="ontime_auto_gps")
    if loc_data:
        if "coords" in loc_data:
            lat, lon = loc_data["coords"]["latitude"], loc_data["coords"]["longitude"]
            try:
                addr = reverse_geocode_coords(lat, lon)
            except Exception:
                addr = f"현재 위치 ({round(lat, 4)}, {round(lon, 4)})"
            st.session_state.detected_dep = addr
            st.session_state.gps_coords = (lat, lon)
            st.session_state.gps_failed = False
            st.rerun()
        elif "error" in loc_data:
            st.session_state.gps_failed = True


def parse_date(value, fallback):
    try:
        return date.fromisoformat(str(value)[:10]) if value else fallback
    except (TypeError, ValueError):
        return fallback


def parse_time(value, fallback):
    try:
        m = re.search(r"(\d{1,2}):(\d{2})", str(value))
        if m:
            h, minute = int(m.group(1)), int(m.group(2))
            if 0 <= h <= 23 and 0 <= minute <= 59:
                return time(h, minute)
    except (TypeError, ValueError):
        pass
    return fallback


def schedule_dt(s):
    return datetime.combine(parse_date(s.date, date.min), parse_time(s.start_time, time.min)).replace(tzinfo=KST)


def schedule_departure_dt(s):
    dep_str = s.departure_time or s.start_time
    return datetime.combine(parse_date(s.date, date.min), parse_time(dep_str, time.min)).replace(tzinfo=KST)


# 1번 기능: 출발 임박 카운트다운 배너 (1초마다 자동 갱신)
@st.fragment(run_every="1s")
def show_countdown_banner(schedules):
    now = now_kst()
    upcoming = [s for s in schedules if schedule_dt(s) >= now]
    upcoming.sort(key=schedule_departure_dt)

    clock_line = f"**{now.strftime('%Y년 %m월 %d일')} · {WEEKDAYS[now.weekday()]}요일** `{now.strftime('%H:%M:%S')}`"
    st.markdown(clock_line)

    if not upcoming:
        return

    nxt = upcoming[0]
    dep_dt = schedule_departure_dt(nxt)
    diff_sec = int((dep_dt - now).total_seconds())

    if diff_sec <= 0:
        css_cls = "countdown-urgent"
        status_txt = f"🚨 지금 출발해야 해요! ({nxt.start_time} 시작)"
    elif diff_sec <= 600:
        css_cls = "countdown-urgent"
        mins, secs = divmod(diff_sec, 60)
        status_txt = f"🔥 출발까지 {mins}분 {secs:02d}초 남음"
    elif diff_sec <= 1800:
        css_cls = "countdown-warn"
        mins, secs = divmod(diff_sec, 60)
        status_txt = f"⏳ 출발까지 {mins}분 {secs:02d}초 남음"
    else:
        css_cls = "countdown-normal"
        hours, rem = divmod(diff_sec, 3600)
        mins = rem // 60
        status_txt = f"🚪 출발까지 약 {hours}시간 {mins}분 남음" if hours else f"🚪 출발까지 {mins}분 남음"

    st.markdown(
        f"""<div class="countdown-banner {css_cls}">
        <b style="font-size:1.25rem; color:{DARK};">다음 일정: {nxt.title}</b> · <span class="ontime-pill">{nxt.departure_time} 출발</span><br>
        <span style="font-size:1.12rem; font-weight:700; color:{TEXT};">{status_txt}</span>
        <span class="ontime-muted"> (📍 {nxt.location})</span>
        </div>""",
        unsafe_allow_html=True,
    )


def normalize_mobility(value):
    aliases = {
        "walking": "walk", "on foot": "walk", "bike": "bicycle", "cycling": "bicycle",
        "kickboard": "scooter", "electric scooter": "scooter", "자동차": "car", "차": "car",
        "도보": "walk", "자전거": "bicycle", "킥보드": "scooter",
    }
    return value if value in MOBILITY else aliases.get(str(value).lower(), LABEL_TO_MOBILITY.get(value, "walk"))


def analyze_schedule_with_ai(text, default_date_str):
    client = get_gemini_client()
    if client is None:
        raise RuntimeError("일정 분석 서비스가 일시적으로 준비되지 않았습니다.")
    prompt = f"""너는 일정 정보 추출 도우미다. 기준 날짜는 {default_date_str} 이다.
사용자 문장에서 일정 정보를 추출하라. 날짜 언급이 없으면 기준 날짜({default_date_str})를 사용하라.
시간 언급이 없으면 "09:00", 이동수단 언급이 없으면 "walk"로 둔다.
출발지는 문장에 없으면 빈 문자열("")로 둔다.
이동수단은 walk/bicycle/scooter/car 중 하나.
반드시 JSON 객체만 반환: {{"title":"일정명","location":"목적지","departure_location":"","date":"YYYY-MM-DD",
"start_time":"HH:MM","mobility":"walk","travel_minutes":15,"preparation_minutes":20,"buffer_minutes":10,"memo":""}}"""
    response = client.models.generate_content(
        model=(os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"),
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=prompt,
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )
    result = json.loads(response.text or "{}")
    if not isinstance(result, dict):
        raise ValueError("응답 형식이 올바르지 않습니다.")
    return result


def departure_values(day, start, travel, buffer, preparation):
    event_dt = datetime.combine(day, start)
    departure_dt = event_dt - timedelta(minutes=int(travel) + int(buffer))
    preparation_dt = departure_dt - timedelta(minutes=int(preparation))
    return event_dt, departure_dt, preparation_dt


def load_all():
    try:
        return sorted(load_schedules(), key=lambda x: (x.date, x.start_time))
    except Exception:
        return []


def show_schedule_card(s, show_actions=True, show_punctuality=False, key_prefix="card"):
    dep = s.departure_time or "미계산"
    badge = ""
    if s.punctuality == "on_time":
        badge = " <span class='ontime-pill' style='background:#E2EFE0 !important; color:#3B6638 !important;'>✅ 정시 출발</span>"
    elif s.punctuality == "late":
        badge = " <span class='ontime-pill' style='background:#FBE0DD !important; color:#9C3D34 !important;'>😅 지각</span>"

    st.markdown(
        f"""<div class="ontime-card"><b>{s.title}</b> <span class="ontime-pill">{MOBILITY.get(s.mobility_mode, "도보")}</span>{badge}<br>
    <span class="ontime-muted">{s.date} · {s.start_time} 시작 · {dep} 출발</span><br>
    📍 {s.location} 🚩 {s.departure_location or "현재 위치"}<br>
    <span class="ontime-muted">이동 {s.travel_minutes}분 · 여유 {s.buffer_minutes}분 · 준비 {s.preparation_minutes}분</span></div>""",
        unsafe_allow_html=True,
    )

    if show_punctuality:
        if s.punctuality in ("on_time", "late"):
            st.caption("이미 출발 기록이 완료된 일정입니다.")
        else:
            now = now_kst()
            planned_dep = schedule_departure_dt(s)
            diff_minutes = (planned_dep - now).total_seconds() / 60

            if diff_minutes > 30:
                st.button(
                    "🚀 지금 출발하기 (출발 30분 전부터 가능)",
                    key=f"depart_{key_prefix}_{s.id}",
                    use_container_width=True,
                    disabled=True,
                )
            else:
                if st.button("🚀 지금 출발하기", key=f"depart_{key_prefix}_{s.id}", type="primary", use_container_width=True):
                    if now <= planned_dep:
                        update_schedule(s.id, punctuality="on_time")
                        st.success(f"✅ 정시 출발로 기록되었습니다! (실제 출발: {now.strftime('%H:%M')} / 예정: {s.departure_time})")
                    else:
                        late_min = max(1, int((now - planned_dep).total_seconds() // 60))
                        update_schedule(s.id, punctuality="late")
                        st.warning(f"😅 예정보다 {late_min}분 늦어 지각으로 기록되었습니다. (실제 출발: {now.strftime('%H:%M')} / 예정: {s.departure_time})")
                    st.rerun()

    with st.expander(f"상세 내용 · {s.title}", expanded=False):
        st.write(f"**일정 시작:** {s.date} {s.start_time}")
        st.write(f"**출발 시간:** {s.departure_time or '미계산'}")
        st.write(f"**목적지:** {s.location}")
        st.write(f"**출발지:** {s.departure_location or '현재 위치'}")
        st.write(f"**이동수단:** {MOBILITY.get(s.mobility_mode, s.mobility_mode)}")
        st.write(f"**메모:** {s.memo or '없음'}")
        if show_actions:
            c1, c2 = st.columns(2)
            if c1.button("✏️ 수정", key=f"edit_{key_prefix}_{s.id}", use_container_width=True):
                st.session_state.edit_schedule_id = s.id
                st.session_state.show_inline_editor = True
                st.session_state.selected_day = parse_date(s.date, st.session_state.selected_day)
                st.session_state.pop("form_init_key", None)
                st.rerun()
            if c2.button("🗑️ 삭제", key=f"del_{key_prefix}_{s.id}", use_container_width=True):
                delete_schedule(s.id)
                st.success("일정을 삭제했습니다.")
                st.rerun()


def calendar_view(schedules, selected_day, month):
    today = now_kst().date()
    first_weekday, days_in_month = calendar.monthrange(month.year, month.month)
    cells = [None] * first_weekday + list(range(1, days_in_month + 1))
    while len(cells) % 7:
        cells.append(None)
    grouped = {}
    for s in schedules:
        if s.date.startswith(month.strftime("%Y-%m")):
            d = int(s.date[-2:])
            grouped[d] = grouped.get(d, 0) + 1
    cols = st.columns(7)
    for i, wd in enumerate(WEEKDAYS):
        cols[i].markdown(f"**{wd}**")
    for row_start in range(0, len(cells), 7):
        cols = st.columns(7)
        for i, day_num in enumerate(cells[row_start : row_start + 7]):
            with cols[i]:
                if day_num is None:
                    st.write(" ")
                else:
                    clicked_date = date(month.year, month.month, day_num)
                    is_past = clicked_date < today
                    marker = f" ·{grouped[day_num]}" if day_num in grouped else ""
                    label = f"{day_num}{marker}"
                    is_selected = (
                        selected_day.day == day_num
                        and selected_day.month == month.month
                        and selected_day.year == month.year
                    )
                    if st.button(
                        label,
                        key=f"cal_{month.year}_{month.month}_{day_num}",
                        use_container_width=True,
                        type="primary" if is_selected else "secondary",
                        disabled=is_past,
                    ):
                        st.session_state.selected_day = clicked_date
                        st.session_state.show_inline_editor = True
                        st.session_state.edit_schedule_id = None
                        st.session_state.pop("preset_data", None)
                        st.session_state.pop("form_init_key", None)
                        st.rerun()
    st.markdown(
        "<div class='ontime-muted' style='text-align:center; margin-top:8px;'>오늘 이후 날짜를 누르면 바로 일정을 등록할 수 있습니다. (지난 날짜는 선택 불가)</div>",
        unsafe_allow_html=True,
    )


def schedule_form_section(weather, is_inline=False):
    now = now_kst()
    today = now.date()
    existing = None
    edit_id = st.session_state.get("edit_schedule_id")
    if edit_id:
        existing = next((x for x in load_all() if x.id == edit_id), None)

    preset = st.session_state.get("preset_data")
    selected_day = st.session_state.selected_day
    if not existing and selected_day < today:
        selected_day = today
        st.session_state.selected_day = today

    if is_inline:
        hc1, hc2 = st.columns([5, 1])
        with hc1:
            st.subheader(
                f"✏️ 일정 수정 · {existing.title}"
                if existing
                                else f"![곰돌이](data:image/png;base64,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) {selected_day.month}월 {selected_day.day}일 일정 바로 등록"

            )
        with hc2:
            if st.button("✖ 닫기", key="close_inline_editor", use_container_width=True):
                st.session_state.show_inline_editor = False
                st.session_state.edit_schedule_id = None
                st.session_state.pop("preset_data", None)
                st.session_state.pop("form_init_key", None)
                st.rerun()
    else:
        st.title("![곰돌이](data:image/png;base64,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)  " + ("일정 수정" if existing else "일정 등록"))
        st.caption(f"현재 시각 +{MIN_LEAD_MINUTES}분 이후 일정부터 등록할 수 있습니다.")

    detected_dep = st.session_state.get("detected_dep")
    if detected_dep:
        st.caption(f"📡 **출발지 (자동 감지):** {detected_dep}")
    elif st.session_state.get("gps_failed"):
        st.caption("📡 위치 권한이 꺼져 있어 출발지가 자동 입력되지 않습니다. 브라우저에서 위치 권한을 허용해 주세요.")

    if not existing:
        ai_text = st.text_area(
            "도착지와 시간을 편하게 한 문장으로 적어주세요",
            key="quick_ai_text",
            height=110,
            max_chars=MAX_TEXT_LEN,
            placeholder="예: 오후 2시 가톨릭관동대학교 수업. 자동차로 이동, 준비 20분.",
        )

        run_quick = st.button("한 번에 일정 등록", type="primary", use_container_width=True)

        if run_quick:
            raw_ai = ai_text.strip()
            if not raw_ai:
                st.warning("도착지와 일정 내용을 입력해 주세요.")
            else:
                is_bad, bad_msg = check_unrealistic_input(title=raw_ai)
                if is_bad:
                    st.error(f"⚠️ {bad_msg}")
                else:
                    try:
                        with st.spinner("일정 분석 및 출발시간을 계산하고 있습니다..."):
                            d = analyze_schedule_with_ai(raw_ai, selected_day.isoformat())
                            clean_title = str(d.get("title") or raw_ai)[:MAX_TEXT_LEN].strip()
                            clean_loc = str(d.get("location") or "미지정")[:MAX_TEXT_LEN].strip()
                            clean_dep = str(
                                d.get("departure_location") or st.session_state.get("detected_dep") or ""
                            )[:MAX_TEXT_LEN].strip()

                            is_bad_ext, bad_ext_msg = check_unrealistic_input(
                                title=clean_title, location=clean_loc, departure=clean_dep
                            )
                            if is_bad_ext:
                                st.error(f"⚠️ {bad_ext_msg}")
                            else:
                                day = parse_date(d.get("date"), selected_day)
                                start = parse_time(d.get("start_time"), time(9, 0))
                                target_dt = datetime.combine(day, start).replace(tzinfo=KST)
                                min_allowed_dt = now_kst() + timedelta(minutes=MIN_LEAD_MINUTES)
                                if target_dt < min_allowed_dt:
                                    st.error(
                                        f"⚠️ 현재 시각보다 최소 {MIN_LEAD_MINUTES}분 이후({min_allowed_dt.strftime('%m/%d %H:%M')} 이후) 일정만 등록할 수 있습니다."
                                    )
                                else:
                                    mob_code = normalize_mobility(d.get("mobility"))
                                    travel = int(d.get("travel_minutes") or 15)
                                    prep = int(d.get("preparation_minutes") or 20)
                                    buffer = int(d.get("buffer_minutes") or 10)
                                    if buffer not in BUFFER_OPTIONS:
                                        buffer = 10

                                    if clean_dep and clean_loc and clean_loc != "미지정":
                                        try:
                                            r_info = estimate_route_minutes(
                                                clean_dep,
                                                clean_loc,
                                                mob_code,
                                                dep_coords_override=st.session_state.get("gps_coords"),
                                            )
                                            travel = r_info["minutes"]
                                        except Exception:
                                            pass

                                    travel, weather_extra = apply_weather_buffer(travel, mob_code, weather)
                                    _, departure_dt, _ = departure_values(day, start, travel, buffer, prep)
                                    add_schedule(
                                        Schedule.create(
                                            title=clean_title,
                                            location=clean_loc,
                                            departure_location=clean_dep,
                                            date=day.isoformat(),
                                            start_time=start.strftime("%H:%M"),
                                            departure_time=departure_dt.strftime("%H:%M"),
                                            travel_minutes=max(1, min(600, travel)),
                                            buffer_minutes=buffer,
                                            preparation_minutes=max(0, min(1440, prep)),
                                            mobility_mode=mob_code,
                                            memo=str(d.get("memo") or "")[:MAX_TEXT_LEN],
                                        )
                                    )
                                    st.session_state.selected_day = day
                                    st.session_state.show_inline_editor = False
                                    st.session_state.pop("quick_ai_text", None)
                                    st.session_state.page = "홈"
                                    extra_msg = f" (날씨 보정 +{weather_extra}분 반영)" if weather_extra else ""
                                    st.success(f"✅ '{clean_title}' 등록 완료! 출발 시각: {departure_dt.strftime('%H:%M')}{extra_msg}")
                                    st.rerun()
                    except Exception as exc:
                        st.error(f"일정 등록 중 문제가 발생했습니다: {exc}")

    with st.expander("상세 정보 직접 입력·수정하기", expanded=bool(existing or preset)):
        preset_key = preset["location"] if preset else ""
        current_init_key = f"edit_{edit_id}" if existing else f"day_{selected_day.isoformat()}_{preset_key}_{bool(detected_dep)}"
        if st.session_state.get("form_init_key") != current_init_key:
            st.session_state.f_title = existing.title if existing else (preset["title"] if preset else "")
            st.session_state.f_location = existing.location if existing else (preset["location"] if preset else "")
            st.session_state.f_departure = (
                existing.departure_location if existing else (st.session_state.get("detected_dep") or "")
            )
            st.session_state.f_day = parse_date(existing.date, selected_day) if existing else selected_day
            st.session_state.f_start = parse_time(existing.start_time, time(9, 0)) if existing else time(9, 0)
            st.session_state.f_mobility = (
                MOBILITY.get(existing.mobility_mode, "도보")
                if existing
                else (preset["mobility"] if preset else "도보")
            )
            st.session_state.f_travel = existing.travel_minutes if existing else 15
            st.session_state.f_prep = existing.preparation_minutes if existing else 20
            st.session_state.f_buffer = (
                existing.buffer_minutes if (existing and existing.buffer_minutes in BUFFER_OPTIONS) else 10
            )
            st.session_state.f_memo = existing.memo if existing else ""
            st.session_state.form_init_key = current_init_key

        with st.form("schedule_editor", clear_on_submit=False):
            title = st.text_input("일정 이름", key="f_title", max_chars=MAX_TEXT_LEN)
            st.text_input("도착지 (목적지)", key="f_location", max_chars=MAX_TEXT_LEN, placeholder="예: 가톨릭관동대학교")
            st.text_input("출발지 (비워두면 현재 위치 자동 적용)", key="f_departure", max_chars=MAX_TEXT_LEN)
            c1, c2, c3 = st.columns(3)
            with c1:
                min_day = None if existing else today
                day = st.date_input("일정 날짜", key="f_day", min_value=min_day)
            with c2:
                start = st.time_input("시작 시간", key="f_start", step=300)
            with c3:
                st.selectbox("이동수단", list(MOBILITY.values()), key="f_mobility")
            c1, c2, c3 = st.columns(3)
            with c1:
                travel = st.number_input("이동시간(분)", 0, 1440, key="f_travel", step=5)
            with c2:
                prep = st.number_input("준비시간(분)", 0, 1440, key="f_prep", step=5)
            with c3:
                buffer = st.select_slider(
                    "여유시간", options=BUFFER_OPTIONS, key="f_buffer", format_func=lambda x: f"{x}분"
                )
            memo = st.text_area("메모", key="f_memo", height=80, max_chars=MAX_TEXT_LEN)
            save = st.form_submit_button("저장 (경로·날씨 반영 출발시간 자동 계산)", use_container_width=True)

        if save:
            clean_title = title.strip()[:MAX_TEXT_LEN]
            clean_loc = st.session_state.f_location.strip()[:MAX_TEXT_LEN]
            clean_dep = (
                st.session_state.f_departure.strip() or st.session_state.get("detected_dep") or ""
            )[:MAX_TEXT_LEN]
            clean_memo = memo.strip()[:MAX_TEXT_LEN]
            target_dt = datetime.combine(day, start).replace(tzinfo=KST)
            min_allowed_dt = now_kst() + timedelta(minutes=MIN_LEAD_MINUTES)

            if len(clean_title) < 2 or len(clean_loc) < 2:
                st.error("⚠️ 일정 이름과 도착지는 2자 이상 필수입니다.")
            elif not existing and target_dt < min_allowed_dt:
                st.error(
                    f"⚠️ 현재 시각보다 최소 {MIN_LEAD_MINUTES}분 이후({min_allowed_dt.strftime('%m/%d %H:%M')} 이후) 일정만 등록할 수 있습니다."
                )
            else:
                is_bad, bad_msg = check_unrealistic_input(clean_title, clean_loc, clean_dep)
                if is_bad:
                    st.error(f"⚠️ {bad_msg}")
                else:
                    mob_code = LABEL_TO_MOBILITY[st.session_state.f_mobility]
                    calc_travel = int(travel)
                    if clean_dep and clean_loc:
                        try:
                            r_info = estimate_route_minutes(
                                clean_dep,
                                clean_loc,
                                mob_code,
                                dep_coords_override=st.session_state.get("gps_coords")
                                if clean_dep == st.session_state.get("detected_dep")
                                else None,
                            )
                            calc_travel = r_info["minutes"]
                        except Exception:
                            pass

                    calc_travel, _ = apply_weather_buffer(calc_travel, mob_code, weather)
                    _, departure, _ = departure_values(day, start, calc_travel, buffer, prep)
                    fields = dict(
                        title=clean_title,
                        location=clean_loc,
                        departure_location=clean_dep,
                        date=day.isoformat(),
                        start_time=start.strftime("%H:%M"),
                        departure_time=departure.strftime("%H:%M"),
                        travel_minutes=max(1, min(600, calc_travel)),
                        buffer_minutes=int(buffer),
                        preparation_minutes=max(0, min(1440, int(prep))),
                        mobility_mode=mob_code,
                        memo=clean_memo,
                    )
                    if existing:
                        update_schedule(existing.id, **fields)
                        st.success("일정을 수정했습니다.")
                    else:
                        add_schedule(Schedule.create(**fields))
                        st.success("일정을 저장했습니다.")
                    st.session_state.pop("edit_schedule_id", None)
                    st.session_state.pop("preset_data", None)
                    st.session_state.pop("form_init_key", None)
                    st.session_state.show_inline_editor = False
                    st.session_state.selected_day = day
                    st.session_state.page = "홈"
                    st.rerun()


def change_page():
    st.session_state.page = st.session_state.sidebar_navigation
    if st.session_state.page != "일정 등록":
        st.session_state.pop("edit_schedule_id", None)
        st.session_state.pop("preset_data", None)
        st.session_state.pop("form_init_key", None)


for key, default in {
    "page": "홈",
    "selected_day": now_kst().date(),
    "calendar_month": now_kst().date().replace(day=1),
    "show_inline_editor": False,
    "sound_enabled": True,
    "edit_schedule_id": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

auto_detect_current_location()

coords = st.session_state.get("gps_coords")
weather = fetch_current_weather(coords[0], coords[1]) if coords else fetch_current_weather()

with st.sidebar:
    brand("44px", "1.6rem")
    st.caption("늦지 않도록, 여유롭게")

    st.radio(
        "메뉴",
        ["홈", "전체 일정", "지난 일정", "일정 등록"],
        key="sidebar_navigation",
        on_change=change_page,
    )

    st.divider()
    if weather:
        temp_txt = f" {weather['temp']}°C" if weather["temp"] is not None else ""
        st.caption(f"현재 날씨: **{weather['label']}{temp_txt}**")
    st.toggle("소리 알림 설정", key="sound_enabled")

schedules = load_all()

if st.session_state.page == "일정 등록":
    schedule_form_section(weather, is_inline=False)
elif st.session_state.page == "홈":
    brand("clamp(56px,12vw,96px)", "clamp(2rem,6vw,2.9rem)")
    show_countdown_banner(schedules)

    if weather:
        st.caption(f"{weather['label']} ({weather['temp']}°C) · {weather['tip']}")

    # 1) 일정 등록을 달력(날짜)보다 위로 이동!
    st.markdown("**자주 가는 장소 빠른 등록**")
    fav_cols = st.container(key="presets").columns(len(FAVORITE_PLACES))
    for i, fav in enumerate(FAVORITE_PLACES):
        if fav_cols[i].button(fav["label"], key=f"fav_{i}", use_container_width=True):
            st.session_state.preset_data = fav
            st.session_state.edit_schedule_id = None
            st.session_state.show_inline_editor = True
            st.session_state.pop("form_init_key", None)
            st.rerun()

    if st.session_state.get("show_inline_editor"):
        with st.container(border=True):
            schedule_form_section(weather, is_inline=True)
    else:
        with st.container(border=True):
            schedule_form_section(weather, is_inline=True)

    # 2) 달력(날짜)을 일정 등록 아래로 배치
    m1, m2, m3 = st.container(key="monthbar").columns([1, 2, 1], vertical_alignment="center")
    with m1:
        if st.button("◀ 이전 달", use_container_width=True):
            m = st.session_state.calendar_month
            st.session_state.calendar_month = (m.replace(day=1) - timedelta(days=1)).replace(day=1)
            st.rerun()

    with m2:
        st.markdown(
            f"<h3 style='text-align:center'>{st.session_state.calendar_month.year}년 {st.session_state.calendar_month.month}월</h3>",
            unsafe_allow_html=True,
        )

    with m3:
        if st.button("다음 달 ▶", use_container_width=True):
            m = st.session_state.calendar_month
            st.session_state.calendar_month = (m.replace(day=28) + timedelta(days=4)).replace(day=1)
            st.rerun()

    with st.container(key="cal"):
        calendar_view(schedules, st.session_state.selected_day, st.session_state.calendar_month)

    selected = st.session_state.selected_day
    heading = f"{selected.month}월 {selected.day}일 일정"
    st.subheader(heading)
    bear("top_bear", "var(--sit)", "sitting")
    day_schedules = [s for s in schedules if s.date == selected.isoformat()]
    day_schedules.sort(key=lambda x: x.start_time)
    with st.container(key="today"):
        if not day_schedules:
            st.write("선택한 날짜에 등록된 일정이 없습니다.")
        for s in day_schedules:
            show_schedule_card(s, key_prefix="home", show_punctuality=True)

elif st.session_state.page == "전체 일정":
    st.title("![곰돌이](data:image/png;base64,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) 전체 일정")

    mode = st.radio("보기 방식", ["월별", "주별", "전체"], horizontal=True)
    if mode == "월별":
        month = st.date_input("조회할 월", value=now_kst().date().replace(day=1), key="all_month")
        items = [s for s in schedules if s.date[:7] == month.strftime("%Y-%m")]
    elif mode == "주별":
        anchor = st.date_input("조회할 날짜", value=now_kst().date(), key="all_week")
        start = anchor - timedelta(days=anchor.weekday())
        end = start + timedelta(days=6)
        items = [s for s in schedules if start <= date.fromisoformat(s.date) <= end]
        st.caption(f"{start} ~ {end}")
    else:
        items = schedules
    items.sort(key=lambda x: (x.date, x.start_time))
    if not items:
        st.info("등록된 일정이 없습니다.")
    for s in items:
        show_schedule_card(s, key_prefix="all")

elif st.session_state.page == "지난 일정":
    st.title("![곰돌이](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFAAAABCCAMAAAD30aEPAAAAwFBMVEV4TzJeMBLcs5aabk7ljnKUWza1knRzbhp6JyfcxauTak10TDDesqSTb1Sslm7w3tC6oIj/AAD/fHyRcV24ppWuiW54UTZXU1PgybL03sf34sn238bsqpX//wC0hmbymIU/HwCscjmEWz3ukn1jORx9XkV+WUCZMwCAWT63moH/fwDukn3//3/y1rzu1LwAAAD86ND+89v107f+9+T//v6LWjePZkjsyq713MJ0SCjHqIysh2mZc1V/f3+qVVXJl2xb+PS9AAAAQHRSTlPj/f3y+f35BwP+pp8bXhsb/gECIRpZYwMZYKPLZwGYnAQErKBzUa0Fe08CPQJknQD+/f7+BPz6/v38/v7+AgP/c5T6+AAABhRJREFUeNqtmId2ozoQhoVkY4Nprmm72XZ7ExJCAgT4/d9qR4AxdkwW77k6SZxCPv/TBxB954jF56V5ren0g97526KlCvhS/R/Amgp/5doSffUbOICruvp54AMN5mWhYq4KufI6uXCWy/qngDU9SBUzFpvPAu0ahY9br3XD/UDD40BrT2JbKyQRkpK4q0MAMs0167qqqonAjzRAJ54RiUnhKM454wXWxAWFtVi2kasnARfiN9vwnNnxiBtqApab3xgnaOQbo3db3w+uHYBGArJLM/jvAni2zuKrwxyC9o8rVOpSuv5lUt0GLumhBCUKeEcVvz2MYZnbGUjOlF6FdP1j4MpYDLwiZvGtwzLNWOthjR6X1U1gvdj0wD+0Ac5wPHrOKaBXg+K8Urg++XBRwqUYs3jKIYcz8Qys6B4cXHffh1IlPwQdjzPjYVaszoWEzp1gT+bSW1edxEOJ+Y+ABRCNUzgRfVx6YADAlLgD7TKeIPF4NK9y0afOCbgIavpKUhm0xIpuJ/Bi3KVVuX8DhPM7defSFcYbYinIlIDwFsjKLQ2ugHtI+GVoz8mjea8t9ctJ8YVMhTriaNtHBfUBIXtKvVefVpWp+iaxT2URj4rFJihJsRKXUa7B2BTM9U6NXwjUFzBTJC/GiKrJfOmfy7kBbujelgbpLb/UNHRXkuTnZphblpW9Y3ZiI7EQb/IweAWrw/WC/oo0Vso2qjLogLECngV4liRtqrPkmreD/nkF/GLsDALTZlKnaXsqd2LeHFAoGeAimxsUwxEfeIBrFAzn7EmhEMIztocIM2NfBg2KqwaoSh2DugyEOgnUmWXlZw9IBN2rvu6HUMY2IcT1aupr1l3NJG6JsZEHJ7JklsQJAfA5SMjrBsylQiHT+ZyQENKlz2dWyKxRaPwE9iaRNl5MpFF6uiiDOFYe3ayvFAqXSPIaQDahQYNOlZHYOD7hJjRRFCWJk1sk413j4GlI/zIIbyMGQEEfPzy2jXUAZFEZ89Z+UGbNybx1IsRKKdX8hWEEw+8D/ubdarBNv3aHOZwWXYYAcAbtex6ByWBno7xxRfQLpSGezT54oEgMgMITrUJXD1MCdV0WnKcMMW5SsY2VAomMQAv4e2YOnoXV2xFQ0SDlw3GJnJ7IseGZH02sWudCTMB9s/a0EtH1QF4N2xZzoGBYs+Ak7WmVK+NE+KUZT2vR8r6JzY0htYEJzy+mpY0du+BXzQE0gsEJTnd0vYGgAO+Ttxa35jIsSeTivxNsISsnmdFpxCYD+fJP6KtQY58ANzbooW+gi2bFSA6NyMpx4TDHLkvdGcASDG31POBPuf1mc6jo7pIIuDSdmx6W5lYOH41QxnW674pOrNebf8ZXkQDcOCCy0gCBAzLTuUGrzCm0RIfwsojHd5sadsNj3/WZbIHwxbKab7GWZZn7ZvJM3GChaX8t+/pHAEklsPLcCJynTcfAJQqmKmz2vUOu1UkhcKwc5dZcAhDpLs4R2k/fsaHthC4iDRBbFsq1mUc5+HDe90IYXv6N9X18aT9NUsax0y7D0LjA7sE+p907biuqbc7Pg7kj2FI6w8qE0qsmK7y1O3R7e9GnlfTptLsAGPe+PTbdmSpPmvFKLKcC3VEgJDvuZ8rjVVzeAY6vX4nW/Ta8nejD5WVjvFJY6G7YKCQmAj9fTpfrHal02mkIifMwVaH/zgrL2zrKNAqvU3v8flkgPioxQ25a2jqF++iPUxP7AaIyemPBCd35B39L3/DeqRTqyfH7CrK4uFGa+BDDVWx0x1zRh+WyuucRgaCCnIBmpDM2pA/X9DuAp6hwfNSRrQe3Vmy4p081WaBzZ1FHlJcXLiXB7UcZ7z1muajmMrrMS7jn2txnsvdxO2hgTDoRGaRRlu92wT1A8+47OZz3RYyKZBjmu57bCBo+vWQpPxNkwdV5X4wQf3l+umNI0SeTLHYaJ82awJICmR0ux0nCEpbpvBmJzztxFzCLNdKFw5VTlAibnRCnZVTYJSI8M/3rWWzuMPn5BYjKLiWc0ubdKQjRRbNrNiaLyUExV4ZP/z4/P780u+AJaCx9efnv6SkceaD2He85g5Bh+X+yAAAAAElFTkSuQmCC) 지난 일정")
    now = now_kst()
    items = [s for s in schedules if schedule_dt(s) < now]
    items.sort(key=schedule_dt, reverse=True)

    recorded = [s for s in items if s.punctuality in ("on_time", "late")]
    on_time_cnt = sum(1 for s in recorded if s.punctuality == "on_time")
    late_cnt = sum(1 for s in recorded if s.punctuality == "late")
    rate = round((on_time_cnt / len(recorded)) * 100) if recorded else 0

    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("정시 출발률", f"{rate}%" if recorded else "-")
    mc2.metric("정시 출발", f"{on_time_cnt}회")
    mc3.metric("지각", f"{late_cnt}회")
    st.divider()

    if not items:
        st.info("지난 일정이 없습니다.")
    else:
        for s in items:
            show_schedule_card(s, key_prefix="past", show_actions=False, show_punctuality=True)

st.divider()
st.caption("OnTime · 일정 관리 및 출발시간 계산")
