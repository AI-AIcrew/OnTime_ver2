import json
import os
import re
from datetime import date, datetime, time, timedelta

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# =========================================================
# OnTime | Gemini AI 일정 분석 및 출발시간 계산 웹 서비스
# 실행: streamlit run app.py
# =========================================================

st.set_page_config(
    page_title="OnTime | 일정 출발시간 계산",
    page_icon="⏰",
    layout="wide",
)

load_dotenv()

MOBILITY_LABELS = {
    "walk": "도보",
    "bicycle": "자전거",
    "scooter": "킥보드",
    "car": "자동차",
}
LABEL_TO_MOBILITY = {v: k for k, v in MOBILITY_LABELS.items()}
BUFFER_OPTIONS = [5, 10, 15, 20, 30, 45, 60]


def get_gemini_client():
    """환경변수 또는 Streamlit Cloud Secrets에서 GEMINI_API_KEY를 안전하게 읽습니다."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
        except Exception:
            api_key = ""
    return genai.Client(api_key=api_key) if api_key else None


def parse_date(value, fallback):
    if not value:
        return fallback
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return fallback


def parse_time(value, fallback):
    if not value:
        return fallback
    try:
        match = re.search(r"(\d{1,2}):(\d{2})", str(value))
        if match:
            hour, minute = int(match.group(1)), int(match.group(2))
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                return time(hour, minute)
    except (TypeError, ValueError):
        pass
    return fallback


def normalize_mobility(value):
    if value in MOBILITY_LABELS:
        return value
    if value in LABEL_TO_MOBILITY:
        return LABEL_TO_MOBILITY[value]
    aliases = {
        "walking": "walk", "on foot": "walk",
        "bike": "bicycle", "cycling": "bicycle",
        "kickboard": "scooter", "electric scooter": "scooter",
        "자동차": "car", "차": "car", "도보": "walk",
        "자전거": "bicycle", "킥보드": "scooter",
    }
    return aliases.get(str(value).lower(), "walk")


def analyze_schedule_with_ai(user_text):
    """Gemini AI를 이용해 자연어 일정에서 입력 폼에 사용할 정보를 추출합니다."""
    client = get_gemini_client()
    if client is None:
        raise RuntimeError(
            "GEMINI_API_KEY가 설정되지 않았습니다. Streamlit Secrets 또는 .env 파일에 API 키를 입력해 주세요."
        )

    system_prompt = """
너는 일정 입력을 돕는 정보 추출 도우미다.
사용자가 입력한 문장에 실제로 포함된 정보만 추출한다.
모르는 값은 추측하지 말고 null로 둔다.
날짜는 YYYY-MM-DD, 시간은 HH:MM 형식으로 반환한다.
이동수단은 walk, bicycle, scooter, car 중 하나 또는 null로 반환한다.
반드시 아래 키를 가진 JSON 객체만 반환한다.
{
  "title": "일정 제목 또는 null",
  "location": "목적지 또는 null",
  "departure_location": "출발지 또는 null",
  "date": "YYYY-MM-DD 또는 null",
  "start_time": "HH:MM 또는 null",
  "mobility": "walk|bicycle|scooter|car 또는 null",
  "travel_minutes": 정수 또는 null,
  "preparation_minutes": 정수 또는 null,
  "buffer_minutes": 정수 또는 null,
  "memo": "메모 또는 빈 문자열"
}
현재 날짜나 시간 등 입력에 없는 정보는 만들어내지 않는다.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_text,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )
    content = response.text or "{}"
    result = json.loads(content)
    if not isinstance(result, dict):
        raise ValueError("AI 응답을 일정 정보로 해석하지 못했습니다.")
    return result


def make_summary(data, departure_dt, preparation_dt, event_dt):
    return (
        f"[OnTime 일정 요약]\n"
        f"일정: {data['title']}\n"
        f"날짜: {event_dt.strftime('%Y-%m-%d')}\n"
        f"목적지: {data['location']}\n"
        f"출발지: {data['departure_location'] or '미입력'}\n"
        f"이동수단: {MOBILITY_LABELS[data['mobility']]}\n"
        f"이동시간: {data['travel_minutes']}분\n"
        f"여유시간: {data['buffer_minutes']}분\n"
        f"준비시간: {data['preparation_minutes']}분\n"
        f"준비 시작시간: {preparation_dt.strftime('%Y-%m-%d %H:%M')}\n"
        f"실제 출발시간: {departure_dt.strftime('%Y-%m-%d %H:%M')}\n"
        f"일정 시작시간: {event_dt.strftime('%Y-%m-%d %H:%M')}\n"
        f"메모: {data['memo'] or '없음'}\n\n"
        "알림 계획: 출발시간 기준 5분 간격 최대 3회\n"
    )


# ---------- 세션 상태 초기화 ----------
defaults = {
    "confirmed": False,
    "schedule_data": None,
    "natural_text": "",
    "title": "",
    "location": "",
    "departure_location": "",
    "event_date": date.today(),
    "event_time": time(18, 0),
    "mobility": "walk",
    "travel_minutes": 30,
    "preparation_minutes": 30,
    "buffer_minutes": 10,
    "memo": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------- 메인 화면 UI ----------
st.title("⏰ OnTime")
st.caption("Gemini AI 일정 정보 추출 · 출발시간 역산 · 일정 요약 저장 웹 서비스")
st.write(
    "일정의 시작 시간과 이동·준비 시간을 입력하면, "
    "늦지 않도록 준비를 시작해야 하는 시간과 실제 출발시간을 계산합니다."
)

with st.sidebar:
    st.header("OnTime 사용 방법")
    st.markdown(
        """
1. 일정 내용을 자연어로 입력하거나 아래 입력폼을 직접 작성합니다.
2. 목적지와 일정 시작시간을 확인합니다.
3. 이동시간·준비시간·여유시간을 설정합니다.
4. **일정 확인 및 출발시간 계산**을 누릅니다.
5. 결과를 복사하거나 TXT·Markdown 파일로 저장합니다.
        """
    )
    st.divider()
    if get_gemini_client() is None:
        st.warning("AI 자동 추출을 사용하려면 GEMINI_API_KEY 설정이 필요합니다. (직접 입력 계산은 바로 사용 가능)")
    else:
        st.success("Gemini AI 일정 분석 사용 가능")


# ---------- 1. 자연어 입력 및 AI 분석 ----------
st.subheader("1. 일정 내용 입력")
st.text_area(
    "자연어 일정 입력",
    key="natural_text",
    height=100,
    max_chars=500,
    placeholder="예: 12월 10일 오후 4시에 학교에서 캡스톤 발표가 있어. 집에서 자동차로 25분 걸리고 준비는 40분 필요해. 노트북과 발표자료 챙기기.",
)
if st.button("🤖 Gemini AI로 일정 정보 추출", use_container_width=True):
    raw_text = st.session_state.natural_text.strip()
    if not raw_text:
        st.warning("먼저 일정 내용을 입력해 주세요.")
    else:
        try:
            with st.spinner("Gemini AI가 일정의 날짜·시간·장소·이동 정보를 확인하고 있습니다."):
                extracted = analyze_schedule_with_ai(raw_text)

            if extracted.get("title"):
                st.session_state.title = str(extracted["title"])[:30]
            if extracted.get("location"):
                st.session_state.location = str(extracted["location"])[:50]
            if extracted.get("departure_location"):
                st.session_state.departure_location = str(extracted["departure_location"])[:50]
            st.session_state.event_date = parse_date(
                extracted.get("date"), st.session_state.event_date
            )
            st.session_state.event_time = parse_time(
                extracted.get("start_time"), st.session_state.event_time
            )
            if extracted.get("mobility"):
                st.session_state.mobility = normalize_mobility(extracted["mobility"])
            for field in ("travel_minutes", "preparation_minutes", "buffer_minutes"):
                value = extracted.get(field)
                if value is not None:
                    try:
                        value = max(0, min(1440, int(value)))
                        if field == "buffer_minutes":
                            value = min(BUFFER_OPTIONS, key=lambda x: abs(x - value))
                        st.session_state[field] = value
                    except (TypeError, ValueError):
                        pass
            if extracted.get("memo") is not None:
                st.session_state.memo = str(extracted.get("memo") or "")[:200]
            st.session_state.confirmed = False
            st.success("일정 정보를 추출했습니다. 아래 입력값을 확인하고 수정해 주세요.")
            st.rerun()
        except Exception as exc:
            st.error(f"AI 일정 분석 중 오류가 발생했습니다: {exc}")


# ---------- 2. 일정 입력 폼 ----------
st.divider()
st.subheader("2. 일정 정보 확인 및 수정")
with st.form("schedule_form"):
    title = st.text_input(
        "일정 제목", key="title", max_chars=30, placeholder="예: AI 서비스 캡스톤디자인 발표"
    )
    location = st.text_input(
        "목적지", key="location", max_chars=50, placeholder="예: 가톨릭관동대학교"
    )
    departure_location = st.text_input(
        "출발지", key="departure_location", max_chars=50, placeholder="예: 집 또는 현재 위치"
    )

    c1, c2 = st.columns(2)
    with c1:
        event_date = st.date_input("일정 날짜", key="event_date")
    with c2:
        event_time = st.time_input("일정 시작 시간", key="event_time", step=300)

    c1, c2 = st.columns(2)
    with c1:
        mobility_label = st.selectbox(
            "이동수단",
            options=list(MOBILITY_LABELS.values()),
            index=list(MOBILITY_LABELS.keys()).index(st.session_state.mobility)
            if st.session_state.mobility in MOBILITY_LABELS else 0,
        )
        travel_minutes = st.number_input(
            "이동시간 (분)", min_value=0, max_value=1440,
            value=int(st.session_state.travel_minutes), step=5,
        )
    with c2:
        preparation_minutes = st.number_input(
            "준비시간 (분)", min_value=0, max_value=1440,
            value=int(st.session_state.preparation_minutes), step=5,
        )
        buffer_minutes = st.select_slider(
            "여유시간",
            options=BUFFER_OPTIONS,
            value=st.session_state.buffer_minutes
            if st.session_state.buffer_minutes in BUFFER_OPTIONS else 10,
            format_func=lambda x: f"{x}분",
        )

    memo = st.text_area("메모", key="memo", height=80, max_chars=200)
    confirm_clicked = st.form_submit_button(
        "✅ 일정 확인 및 출발시간 계산", use_container_width=True
    )

if confirm_clicked:
    blocked_keywords = ["화성", "달나라", "비트코인", "주식", "로또", "ㅋㅋ", "ㅎㅎ"]
    if any(word in title or word in location for word in blocked_keywords):
        st.error("⚠️ 실제 이동 가능한 일정 제목과 현실적인 목적지를 입력해 주세요. (도메인 외 입력 차단)")
        st.stop()
    if not title.strip() or len(title.strip()) < 2:
        st.warning("⚠️ 일정 제목을 2자 이상 정확히 입력해 주세요. (공백 입력 차단)")
        st.stop()
    if not location.strip() or len(location.strip()) < 2:
        st.warning("⚠️ 목적지를 2자 이상 정확히 입력해 주세요. (공백 입력 차단)")
        st.stop()
    if mobility_label not in LABEL_TO_MOBILITY:
        st.warning("이동수단을 선택해 주세요.")
        st.stop()
    if int(travel_minutes) <= 0 or int(travel_minutes) > 600:
        st.warning("⚠️ 현실적인 이동시간(1분 ~ 600분 이내)을 입력해 주세요.")
        st.stop()

    st.session_state.schedule_data = {
        "title": title.strip(),
        "location": location.strip(),
        "departure_location": departure_location.strip(),
        "date": event_date,
        "start_time": event_time,
        "mobility": LABEL_TO_MOBILITY[mobility_label],
        "travel_minutes": int(travel_minutes),
        "preparation_minutes": int(preparation_minutes),
        "buffer_minutes": int(buffer_minutes),
        "memo": memo.strip(),
    }
    st.session_state.confirmed = True


# ---------- 3. 계산 결과 ----------
if st.session_state.confirmed and st.session_state.schedule_data:
    data = st.session_state.schedule_data
    event_dt = datetime.combine(data["date"], data["start_time"])
    departure_dt = event_dt - timedelta(
        minutes=data["travel_minutes"] + data["buffer_minutes"]
    )
    preparation_dt = departure_dt - timedelta(minutes=data["preparation_minutes"])

    st.divider()
    st.subheader("3. 출발 계획 결과")
    st.markdown(
        f"**{data['title']}** · {data['date'].strftime('%Y년 %m월 %d일')} · {data['location']}"
    )
    st.caption(
        f"출발지: {data['departure_location'] or '미입력'}"
        f" | 이동수단: {MOBILITY_LABELS[data['mobility']]}"
    )

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("실제 출발시간", departure_dt.strftime("%H:%M"))
    metric2.metric("준비 시작시간", preparation_dt.strftime("%H:%M"))
    metric3.metric("일정 시작시간", event_dt.strftime("%H:%M"))

    st.success(
        f"{departure_dt.strftime('%H:%M')}까지 출발해 주세요. "
        f"이동 {data['travel_minutes']}분과 여유 {data['buffer_minutes']}분을 반영했습니다."
    )

    with st.expander("시간 계산 근거 및 알림 계획 보기"):
        st.write(f"- 일정 시작시간: {event_dt.strftime('%Y-%m-%d %H:%M')}")
        st.write(f"- 이동시간: {data['travel_minutes']}분")
        st.write(f"- 여유시간: {data['buffer_minutes']}분")
        st.write(f"- 준비시간: {data['preparation_minutes']}분")
        st.write(f"- 실제 출발시간: {departure_dt.strftime('%Y-%m-%d %H:%M')}")
        st.write(f"- 준비 시작시간: {preparation_dt.strftime('%Y-%m-%d %H:%M')}")
        st.write("- 알림 계획: 출발시간 기준 5분 간격 최대 3회")

    st.subheader("4. 일정 복사 및 다운로드")
    summary = make_summary(data, departure_dt, preparation_dt, event_dt)
    st.caption("아래 요약 블록의 복사 아이콘을 이용해 일정을 복사할 수 있습니다.")
    st.code(summary, language="text")

    safe_title = "".join(
        char if char.isalnum() or char in ("-", "_") else "_"
        for char in data["title"]
    ).strip("_") or "OnTime"

    markdown_summary = (
        f"# {data['title']}\n\n"
        f"- 날짜: {data['date'].strftime('%Y-%m-%d')}\n"
        f"- 시작 시간: {data['start_time'].strftime('%H:%M')}\n"
        f"- 출발지: {data['departure_location'] or '미입력'}\n"
        f"- 목적지: {data['location']}\n"
        f"- 이동수단: {MOBILITY_LABELS[data['mobility']]}\n"
        f"- 이동시간: {data['travel_minutes']}분\n"
        f"- 여유시간: {data['buffer_minutes']}분\n"
        f"- 준비시간: {data['preparation_minutes']}분\n"
        f"- 준비 시작시간: {preparation_dt.strftime('%Y-%m-%d %H:%M')}\n"
        f"- 실제 출발시간: {departure_dt.strftime('%Y-%m-%d %H:%M')}\n"
        f"- 메모: {data['memo'] or '없음'}\n\n"
        "> 알림 계획: 출발시간 기준 5분 간격 최대 3회\n"
    )

    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            "📥 TXT 파일 다운로드",
            data=summary,
            file_name=f"{safe_title}_OnTime.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "📥 Markdown 파일 다운로드",
            data=markdown_summary,
            file_name=f"{safe_title}_OnTime.md",
            mime="text/markdown",
            use_container_width=True,
        )


# ---------- 초기화 ----------
st.divider()
if st.button("🔄 초기화하고 처음부터 다시 입력하기", use_container_width=True):
    for key in defaults:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()
