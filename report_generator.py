from reportlab.pdfgen import canvas

def create_report(score):

    c = canvas.Canvas("report.pdf")

    c.drawString(100,750,"Plagiarism Report")

    c.drawString(100,700,f"Plagiarism Score: {score}%")

    c.save()