# 💼 Professional AI Resume Analyzer & Career Advisor

An end-to-end, high-fidelity portfolio project designed to showcase the intersection of **NLP**, **Data Analytics**, and **Generative AI**. This application provides job seekers with a comprehensive audit of their professional profile, offering both quantitative metrics and qualitative AI-driven feedback.

## 🌟 Key Features

- **Multi-Theme Engine**: Seamlessly switch between a sleek **Dark Mode** and a crisp **Light Mode**.
- **Deep Text Intelligence**: 
  - Automated extraction of contact info and 20+ technical skills.
  - Structural analysis (Education, Experience, Projects, Certifications).
- **Advanced Scoring Algorithm**: ATS-compatibility score (out of 100) based on content density and structural integrity.
- **Career Matching Engine**: 
  - Ranks suitability for top roles (Data Scientist, ML Engineer, etc.).
  - Identifies skill gaps and provides targeted course recommendations.
- **Generative AI Feedback**: Integrated with **Google Gemini 1.5 Flash** for expert-level resume auditing.
- **Portability**: Generate and download a professional **PDF Analysis Report** for offline review.

## 🚀 Technology Stack

- **Frontend**: Streamlit + Custom CSS (Glassmorphism & Ultra-modern Typography)
- **NLP**: PyPDF2, Re (Regex), NLTK/Spacy
- **LLM**: Google Gemini API
- **Analytics**: Pandas, Matplotlib/Streamlit Charts
- **PDF Engine**: FPDF

## 🛠️ Setup & Execution

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**:
   - Obtain a key from [Google AI Studio](https://aistudio.google.com/app/apikey).
   - Enter it directly in the app's secure sidebar.

4. **Launch the platform**:
   ```bash
   streamlit run app.py
   ```

## 📂 Project Architecture

- `app.py`: Entry point; handles UI state, routing, and high-level component rendering.
- `utils.py`: The core engine; contains logic for PDF parsing, skill extraction, scoring algorithms, and AI integration.
- `style.css`: Advanced design system using CSS variables for theme management and smooth transitions.

---
*Created as a high-fidelity portfolio project to demonstrate professional Python application development and AI integration.*
