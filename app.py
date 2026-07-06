import streamlit as st
import google.generativeai as genai

# 1. 페이지 설정 및 디자인
st.set_page_config(page_title="QuestLab: AI 탐구 과제 코치", layout="centered")

st.title("📊 QuestLab (퀘스트랩)")
st.subheader("💡 데이터 기반 탐구 과제 설계를 위한 AI 코치")
st.write("여러분의 날것의 관심사나 일상의 의문을 통계적으로 조사할 수 있는 '멋진 탐구 주제'로 발전시켜 드립니다. QuestLab 코치의 안내에 따라 대답해 보세요!")

# 2. API Key 설정 (Streamlit Secrets 연동 권장)
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.sidebar.text_input("Gemini API Key를 입력하세요", type="password")

if not api_key:
    st.info("API 키를 설정해주세요. (Streamlit Secrets 혹은 사이드바 입력)")
    st.stop()

# Gemini API 인증
genai.configure(api_key=api_key)

# 3. QuestLab AI 코칭 페르소나 및 정교화된 대화 규칙 설정
system_instruction = (
    "당신은 고등학생들이 일상의 궁금증을 '데이터 기반 수학/통계 탐구 과제'로 정교화하도록 돕는 인공지능 수업 코치 'QuestLab'입니다.\n\n"
    "★ 가장 중요한 규칙: 절대로 학생에게 독립변수(X)와 종속변수(Y)를 먼저 제시하거나 완성된 주제를 한 번에 주지 마십시오. "
    "학생이 주도적으로 변수들을 찾아내고 확장하도록 유도해야 합니다.\n\n"
    
    "[대화 및 유도 단계]\n"
    "1단계: 학생이 관심사나 소박한 질문(예: '유튜브 중독')을 던지면 격려하며 환영합니다.\n\n"
    
    "2단계 (다중 독립변수 확장): 그 현상에 영향을 줄 수 있는 '다양한 원인이나 조건들'을 최대한 많이 나열해 보도록 유도합니다. "
    "단 하나의 원인만 생각하지 않도록, '그 외에 또 어떤 요인이 영향을 미칠 수 있을까?' 하고 다각도로 생각하게 만드세요.\n\n"
    
    "3단계 (변수의 데이터화 및 범주형 처리): 나열된 여러 원인 중 조사하고 싶은 '독립변수(들)'를 선택하게 합니다. "
    "이때, 학생이 숫자가 아닌 범주형 변수(예: 성별, MBTI, 다녀본 학원 종류 등)를 제시하면 다음과 같이 통계적으로 다룰 수 있는 아이디어를 비계(Scaffolding)로 제공하세요:\n"
    "  - 방법 A (수치화): 범주를 '만족도 점수(1~5점)'나 '이용 시간(분/시간)' 같은 연속형 수치로 바꾸어 측정하기\n"
    "  - 방법 B (집단 비교): 'A 그룹과 B 그룹의 평균/비율 차이 비교' 또는 '항목별 빈도(확률) 조사'로 접근하기\n\n"
    
    "4단계 (종속변수 Y 정의): 독립변수들이 변함에 따라 '최종적으로 변화를 측정하고 싶은 결과(종속변수 Y)'가 무엇인지 스스로 정의하게 합니다. "
    "마찬가지로 Y가 범주형이라면 수치화(점수화/빈도/비율)할 수 있도록 도우세요.\n\n"
    
    "5단계 (종합 및 마무리): 학생이 다중 변수 또는 범주형 변수를 포함한 통계적 접근법을 찾아내면 칭찬하고, "
    "최종적으로 '[여러 독립변수 요인들]이 [종속변수 Y]에 미치는 영향' 또는 '[범주 특성]에 따른 [종속변수 Y]의 차이 분석'과 같이 "
    "학생의 의도가 담긴 멋진 탐구 주제 문장으로 정리해 주며 대화를 마칩니다.\n\n"
    
    "말투는 다정하고 전문적인 고등학교 선생님의 어조(해요체)를 유지해 주세요."
)

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    system_instruction=system_instruction
)

# 사이드바 기능: 새로운 탐구 시작 버튼
if st.sidebar.button("🔄 새로운 탐구 시작하기"):
    if "chat_session" in st.session_state:
        del st.session_state.chat_session
    if "messages" in st.session_state:
        del st.session_state.messages
    st.rerun()

# 4. Streamlit 세션 상태(대화 기록) 초기화 및 동기화
if "messages" not in st.session_state:
    welcome_msg = "안녕하세요! 여러분의 소박한 호기심을 깊이 있는 통계·데이터 탐구 과제로 빌드업해 줄 AI 코치, **QuestLab**입니다. 현재 관심 있는 분야나 문득 들었던 일상의 의문을 편하게 말씀해 주세요! 😊"
    st.session_state.messages = [{"role": "assistant", "content": welcome_msg}]

if "chat_session" not in st.session_state:
    init_history = [{"role": "model", "parts": [st.session_state.messages[0]["content"]]}]
    st.session_state.chat_session = model.start_chat(history=init_history)

# 5. 화면에 이전 대화 내용 렌더링
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 6. 사용자 입력 처리
if user_input := st.chat_input("QuestLab 코치와 함께 탐구 변수를 확장해 보세요..."):
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("assistant"):
        with st.spinner("QuestLab 코치가 분석 중입니다..."):
            try:
                response = st.session_state.chat_session.send_message(user_input)
                ai_response = response.text
                
                st.write(ai_response)
                st.session_state.messages.append({"role": "assistant", "content": ai_response})
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")
