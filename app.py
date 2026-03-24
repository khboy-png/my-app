import streamlit as st
from docx import Document
from fpdf import FPDF
from pypdf import PdfReader
import io
import os

# 앱 설정
st.set_page_config(page_title="대본 상호 변환기", page_icon="🔄")
st.title("🔄 대본 생성 & 추출 도구")

# --- 공통 함수들 ---
def make_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    if os.path.exists("font.ttf"):
        pdf.add_font('Hangeul', '', "font.ttf")
        pdf.set_font('Hangeul', size=12)
        pdf.multi_cell(0, 10, txt=text)
        return bytes(pdf.output())
    return None

def make_word(text, title):
    doc = Document()
    doc.add_heading(title, 0)
    doc.add_paragraph(text)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# --- 화면 구성 (탭) ---
tab1, tab2 = st.tabs(["✍️ 대본 → 파일 (만들기)", "📂 파일 → 대본 (추출하기)"])

# [탭 1] 대본 작성 및 저장
with tab1:
    st.subheader("대본을 입력하고 파일로 저장하세요")
    file_title = st.text_input("파일 제목 입력:", value="새_대본", key="title_in")
    script_input = st.text_area("내용 입력:", height=250, key="content_in")
    
    if script_input:
        c1, c2 = st.columns(2)
        with c1:
            st.download_button("📄 Word로 저장", make_word(script_input, file_title), f"{file_title}.docx")
        with c2:
            pdf_data = make_pdf(script_input)
            if pdf_data:
                st.download_button("📕 PDF로 저장", pdf_data, f"{file_title}.pdf", mime="application/pdf")

# [탭 2] 파일에서 대본 추출
with tab2:
    st.subheader("Word나 PDF 파일을 넣으면 내용을 꺼내드립니다")
    uploaded_file = st.file_uploader("파일을 선택하세요 (.docx 또는 .pdf)", type=["docx", "pdf"])
    
    extracted_text = ""
    
    if uploaded_file:
        # Word 파일일 때
        if uploaded_file.name.endswith(".docx"):
            doc = Document(uploaded_file)
            extracted_text = "\n".join([p.text for p in doc.paragraphs])
        
        # PDF 파일일 때
        elif uploaded_file.name.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            for page in reader.pages:
                extracted_text += page.extract_text() + "\n"
        
        st.success(f"✅ '{uploaded_file.name}'에서 내용을 성공적으로 꺼냈습니다!")
        
        # 꺼낸 내용 보여주기 및 수정 가능하게 만들기
        final_text = st.text_area("추출된 대본 내용 (수정 가능):", value=extracted_text, height=300)
        
        # 수정된 내용을 다시 파일로 저장하는 기능
        if final_text:
            st.write("---")
            st.write("💡 이 내용을 다시 다른 파일로 저장하시겠습니까?")
            new_title = st.text_input("새 파일 제목:", value="추출된_대본")
            c3, c4 = st.columns(2)
            with c3:
                st.download_button("📄 새 Word로 저장", make_word(final_text, new_title), f"{new_title}.docx")
            with c4:
                new_pdf = make_pdf(final_text)
                if new_pdf:
                    st.download_button("📕 새 PDF로 저장", new_pdf, f"{new_title}.pdf", mime="application/pdf")