import streamlit as st
import pandas as pd
import os

# 페이지 설정
st.set_page_config(page_title="AI 교육 유형 진단", page_icon="🎓")

# 데이터 파일 경로
DATA_FILE = "data.csv"

# 관리자 비밀번호 (원하는 대로 변경하세요)
ADMIN_PASSWORD = "1234"

# 데이터 로드 함수
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=["name", "type", "q1", "q2"])

# 데이터 저장 함수
def save_data(name, res_type, q1, q2):
    df = load_data()
    new_data = pd.DataFrame([[name, res_type, q1, q2]], columns=["name", "type", "q1", "q2"])
    df = pd.concat([df, new_data], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

# 데이터 초기화 함수 (관리자용)
def reset_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
        st.success("데이터가 초기화되었습니다!")
        st.rerun()

# 세션 상태 초기화
if 'step' not in st.session_state:
    st.session_state.step = 0
if 'answers' not in st.session_state:
    st.session_state.answers = {}

# --- UI 시작 ---

st.title("🤖 AI 교육자 유형 진단")

# 1단계: 이름 입력
if st.session_state.step == 0:
    st.markdown("### 강의 시작 전, 당신의 AI 교육 스타일을 알아봅니다.")
    name = st.text_input("닉네임(또는 성함)을 입력해주세요")
    if st.button("진단 시작하기"):
        if name:
            st.session_state.name = name
            st.session_state.step = 1
            st.rerun()
        else:
            st.warning("이름을 입력해주세요.")

# 2단계: 질문 1
elif st.session_state.step == 1:
    st.subheader(f"{st.session_state.name}님, 첫 번째 질문입니다.")
    q1 = st.radio(
        "Q1. 새로운 AI 도구 출시 소식을 들었을 때 나는?",
        ("A) 오, 당장 써봐야지! 완벽하지 않아도 일단 적용해 본다.", 
         "B) 좀 더 지켜보고 결정해야지. 후기나 사례를 찾아보고 천천히 익힌다.")
    )
    if st.button("다음"):
        st.session_state.answers['q1'] = 'A' if q1.startswith('A') else 'B'
        st.session_state.step = 2
        st.rerun()

# 3단계: 질문 2
elif st.session_state.step == 2:
    st.subheader("마지막 질문입니다.")
    q2 = st.radio(
        "Q2. 교육에서 AI의 역할에 대해 나는?",
        ("A) AI는 교육의 가능성을 확장한다. 교사와 학생 모두에게 새로운 기회를 준다.", 
         "B) AI는 신중하게 접근해야 한다. 교육의 본질이 훼손될까 우려된다.")
    )
    if st.button("결과 보기"):
        st.session_state.answers['q2'] = 'A' if q2.startswith('A') else 'B'
        
        # 유형 판별 로직
        res_key = st.session_state.answers['q1'] + st.session_state.answers['q2']
        type_mapping = {
            "AA": "🚀 선도적 혁신가형",
            "BA": "🌳 성장적 전략가형",
            "BB": "🛡️ 신중한 수호자형",
            "AB": "⚖️ 비판적 실험가형"
        }
        res_type = type_mapping[res_key]
        
        # 데이터 저장
        save_data(st.session_state.name, res_type, st.session_state.answers['q1'], st.session_state.answers['q2'])
        
        st.session_state.result_type = res_type
        st.session_state.step = 3
        st.rerun()

# 4단계: 결과 및 통계
elif st.session_state.step == 3:
    st.success(f"{st.session_state.name}님의 유형은...")
    st.header(f"{st.session_state.result_type}")
    
    # 유형별 멘트
    comments = {
        "🚀 선도적 혁신가형": "당신의 실행력은 최고입니다! 기술 너머의 '교육적 깊이'를 더해보세요.",
        "🌳 성장적 전략가형": "준비된 교사만이 기회를 잡죠. 검증된 도구로 전략을 완성해보세요.",
        "🛡️ 신중한 수호자형": "AI 시대일수록 당신이 필요합니다. AI가 인간성을 돕도록 이끌어주세요.",
        "⚖️ 비판적 실험가형": "통찰력이 있으시군요! 비판적 시각을 '창의적 활용'으로 바꿔봅시다."
    }
    st.info(comments[st.session_state.result_type])
    
    st.divider()
    
    # 통계 보기 버튼
    if st.checkbox("📊 실시간 참가자 통계 보기"):
        df = load_data()
        if not df.empty:
            st.write(f"현재 총 {len(df)}명이 참여했습니다.")
            st.bar_chart(df['type'].value_counts())
            st.dataframe(df)
        else:
            st.write("아직 데이터가 없습니다.")

    st.divider()
    
    # 관리자 영역
    with st.expander("관리자 메뉴 (결과 초기화)"):
        pwd = st.text_input("관리자 비밀번호", type="password")
        if st.button("전체 결과 삭제"):
            if pwd == ADMIN_PASSWORD:
                reset_data()
            else:
                st.error("비밀번호가 틀렸습니다.")
    
    if st.button("처음으로 돌아가기"):
        st.session_state.step = 0
        st.rerun()
