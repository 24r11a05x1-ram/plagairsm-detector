from flask import Flask, render_template, request
import os
import PyPDF2
import docx
import nltk

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from googlesearch import search

# download tokenizer
nltk.download('punkt')

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# -------- Extract text from files --------
def extract_text(file):

    text = ""

    if file.filename.endswith(".pdf"):

        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            text += page.extract_text() or ""

    elif file.filename.endswith(".docx"):

        doc = docx.Document(file)

        for para in doc.paragraphs:
            text += para.text

    elif file.filename.endswith(".txt"):

        text = file.read().decode("utf-8")

    return text


# -------- Plagiarism Detection --------
def sentence_similarity(text):

    sentences = nltk.sent_tokenize(text)

    if len(sentences) < 2:
        return 0, [], sentences

    vectorizer = TfidfVectorizer()

    tfidf_matrix = vectorizer.fit_transform(sentences)

    similarity_matrix = cosine_similarity(tfidf_matrix)

    plag_sentences = []

    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):

            if similarity_matrix[i][j] > 0.8:
                plag_sentences.append(sentences[i])

    score = similarity_matrix.mean() * 100

    return round(score, 2), plag_sentences, sentences


# -------- Find Possible Sources --------
def find_sources(sentence):

    sources = []

    try:
        for url in search(sentence, num_results=3):
            sources.append(url)

    except:
        pass

    return sources


# -------- Home Page --------
@app.route("/")
def home():
    return render_template("index.html")


# -------- Check Plagiarism --------
@app.route("/check", methods=["POST"])
def check():

    text = ""

    # manual text input
    if request.form.get("text"):
        text = request.form["text"]

    # file upload
    if "file" in request.files:

        file = request.files["file"]

        if file.filename != "":
            text = extract_text(file)

    # plagiarism analysis
    score, plag_sentences, all_sentences = sentence_similarity(text)

    # find sources
    sources = {}

    for sentence in plag_sentences:
        sources[sentence] = find_sources(sentence)

    word_count = len(text.split())
    sentence_count = len(all_sentences)

    return render_template(
        "result.html",
        score=score,
        plag_sentences=plag_sentences,
        sentences=all_sentences,
        sources=sources,
        words=word_count,
        sent_count=sentence_count
    )


if __name__ == "__main__":
    app.run(debug=True)