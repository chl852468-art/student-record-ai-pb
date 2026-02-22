import os
# 🚨 윈도우 환경 한글 인코딩 에러 방지용 마법의 코드 (반드시 맨 윗줄에 위치!)
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"

import streamlit as st
from google import genai
from PyPDF2 import PdfReader

# 1. 페이지 설정 및 디자인
st.set_page_config(page_title="AI 입시 컨설턴트", layout="centered")

st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        background-color: #4A90E2;
        color: white;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🎓 AI 입시 컨설턴트: 생기부 분석")
st.write("학생의 생활기록부를 바탕으로 맞춤형 입시 전략을 도출합니다.")

# 2. 사이드바 - API 키 입력
with st.sidebar:
    api_key = st.text_input("Google Gemini API Key를 입력하세요", type="password")
    st.info("이 키는 서버에 저장되지 않고 분석에만 사용됩니다.")

# 3. 메인 화면 구성
st.subheader("1. 생기부 데이터 입력")
upload_option = st.radio("입력 방식 선택", ["텍스트 직접 붙여넣기", "PDF 파일 업로드"])

raw_text = ""
if upload_option == "텍스트 직접 붙여넣기":
    raw_text = st.text_area("생활기록부 내용을 여기에 붙여넣으세요.", height=300)
else:
    uploaded_file = st.file_uploader("PDF 파일을 업로드하세요", type="pdf")
    if uploaded_file:
        pdf_reader = PdfReader(uploaded_file)
        for page in pdf_reader.pages:
            raw_text += page.extract_text()
        st.success("PDF 파일에서 텍스트를 성공적으로 추출했습니다.")

st.subheader("2. 희망 목표")
target_info = st.text_input("희망 대학 및 학과를 입력하세요 (예: 서울대학교 컴퓨터공학부)")

# 4. 분석 로직
if st.button("🚀 분석 시작"):
    if not api_key:
        st.error("API Key를 입력해주세요.")
    elif not raw_text or not target_info:
        st.error("생기부 내용과 희망 대학/학과를 모두 입력해주세요.")
    else:
        try:
            client = genai.Client(api_key=api_key)
            
            with st.spinner("AI 컨설턴트가 생기부를 정밀 분석 중입니다..."):
                prompt = f"""
                당신은 대한민국 최고의 대입 수시 컨설턴트입니다. 
                다음 학생의 생활기록부 내용을 바탕으로 {target_info} 지원을 위한 분석 보고서를 작성하세요.

                [학생 생기부 내용]
                {raw_text}

                [결과 출력 가이드라인]
                다음 4단계 구조로 답변하되, 가독성을 위해 마크다운 표나 불렛포인트를 사용하세요.

                1. 계열 중심 활동 요약: 교과 세특, 창체 활동 중 주요 주제 요약.
                2. 강약점 분석: {target_info} 전공 적합성을 기준으로 학생의 강약점 분석.
                3. 보완 활동 추천: 약점을 보완할 수 있는 탐구 주제 2가지 이상 추천.
                4. 진학 맞춤 전략: 면접 대비 핵심 포인트 및 향후 생기부 관리 전략.
                """

                # 분석 요청
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                
                result = response.text

                # 결과 출력
                st.markdown("---")
                st.subheader("📊 AI 분석 결과 보고서")
                st.markdown(result)
                
        except Exception as e:
            st.error(f"분석 중 오류가 발생했습니다: {e}")