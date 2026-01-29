import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="저장형 투표 앱", layout="wide")
st.title("💾 실시간 데이터 저장 투표 앱")

# --- 파일 저장 및 불러오기 함수 ---
DB_FILE = "poll_data.csv"

def load_data():
    if os.path.exists(DB_FILE):
        # 파일이 있으면 불러오기
        df = pd.read_csv(DB_FILE)
        # 데이터를 앱에서 쓰기 편한 구조로 변환
        polls = []
        for _, row in df.iterrows():
            # 문자열로 저장된 선택지를 딕셔너리로 복구
            opts = eval(row['votes']) 
            polls.append({"id": int(row['id']), "question": row['question'], "votes": opts})
        return polls
    else:
        # 파일이 없으면 기본 데이터 생성
        return [
            {"id": 0, "question": "오늘 점심 메뉴는?", "votes": {"짜장면": 0, "짬뽕": 0}},
            {"id": 1, "question": "주말에 뭐할까?", "votes": {"영화": 0, "운동": 0, "잠": 0}}
        ]

def save_data():
    # 현재 세션의 데이터를 데이터프레임으로 변환 후 CSV 저장
    save_list = []
    for p in st.session_state.poll_data:
        save_list.append([p['id'], p['question'], str(p['votes'])])
    df = pd.DataFrame(save_list, columns=['id', 'question', 'votes'])
    df.to_csv(DB_FILE, index=False, encoding='utf-8-sig')

# --- 데이터 초기화 ---
if 'poll_data' not in st.session_state:
    st.session_state.poll_data = load_data()

if 'voted_questions' not in st.session_state:
    st.session_state.voted_questions = set()

# --- 사이드바: 새로운 질문 등록 ---
st.sidebar.header("➕ 새로운 질문 만들기")
with st.sidebar.form("new_poll_form", clear_on_submit=True):
    new_q = st.text_input("질문 내용")
    new_opts = st.text_input("선택지 (쉼표로 구분)")
    submit_btn = st.form_submit_button("질문 등록하기")

    if submit_btn:
        if new_q and new_opts:
            opts_dict = {opt.strip(): 0 for opt in new_opts.split(",")}
            new_id = len(st.session_state.poll_data)
            st.session_state.poll_data.append({"id": new_id, "question": new_q, "votes": opts_dict})
            save_data() # 파일에 저장
            st.rerun()

# --- 메인 화면: 질문 순회 ---
for item in st.session_state.poll_data:
    q_id = item["id"]
    q_text = item["question"]
    votes_dict = item["votes"]

    with st.container():
        st.markdown(f"### ❓ {q_text}")
        col1, col2 = st.columns([1, 2])

        with col1:
            has_voted = q_id in st.session_state.voted_questions
            if not has_voted:
                selected = st.radio("항목 선택", list(votes_dict.keys()), key=f"radio_{q_id}")
                if st.button("투표하기", key=f"btn_{q_id}"):
                    st.session_state.poll_data[q_id]["votes"][selected] += 1
                    st.session_state.voted_questions.add(q_id)
                    save_data() # 투표 즉시 파일에 저장
                    st.success("투표 완료! 데이터가 저장되었습니다.")
                    st.rerun()
            else:
                st.info("✅ 이미 투표에 참여하셨습니다.")

        with col2:
            chart_data = pd.DataFrame(list(votes_dict.items()), columns=["항목", "득표수"]).set_index("항목")
            st.bar_chart(chart_data, height=300)
        
        st.divider()
# 사이드바 하단에 초기화 버튼 추가
st.sidebar.divider()
if st.sidebar.button("데이터 전체 초기화 (파일 삭제)"):
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE) # 파일 삭제
        st.session_state.clear() # 세션 데이터 비우기
        st.rerun() # 앱 재시작
