from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


OUTPUT = Path("AI_Pitch_Coach_Presentation_Brief.docx")

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def xml_escape(text):
    return escape(str(text), quote=False)


def run(text, bold=False, italic=False, size=22, color="14181F"):
    props = [
        '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>',
        f'<w:sz w:val="{size}"/>',
        f'<w:color w:val="{color}"/>',
    ]
    if bold:
        props.append("<w:b/>")
    if italic:
        props.append("<w:i/>")
    return f"<w:r><w:rPr>{''.join(props)}</w:rPr><w:t>{xml_escape(text)}</w:t></w:r>"


def paragraph(text="", style=None, bold=False, italic=False, size=22, color="14181F", before=0, after=120, align=None):
    ppr = [f'<w:spacing w:before="{before}" w:after="{after}" w:line="264" w:lineRule="auto"/>']
    if style:
        ppr.insert(0, f'<w:pStyle w:val="{style}"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{run(text, bold, italic, size, color)}</w:p>"


def heading(text, level=1):
    if level == 1:
        return paragraph(text, "Heading1", True, False, 32, "2E74B5", before=320, after=160)
    if level == 2:
        return paragraph(text, "Heading2", True, False, 26, "2E74B5", before=240, after=120)
    return paragraph(text, "Heading3", True, False, 24, "1F4D78", before=160, after=80)


def bullet(text):
    return (
        '<w:p><w:pPr><w:pStyle w:val="ListParagraph"/>'
        '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
        '<w:spacing w:after="80" w:line="280" w:lineRule="auto"/></w:pPr>'
        f"{run(text)}</w:p>"
    )


def numbered(text):
    return (
        '<w:p><w:pPr><w:pStyle w:val="ListParagraph"/>'
        '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>'
        '<w:spacing w:after="80" w:line="280" w:lineRule="auto"/></w:pPr>'
        f"{run(text)}</w:p>"
    )


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def cell(text, width, fill=None, bold=False, color="14181F"):
    fill_xml = f'<w:shd w:fill="{fill}"/>' if fill else ""
    return (
        f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{fill_xml}'
        '<w:tcMar><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
        '<w:start w:w="120" w:type="dxa"/><w:end w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>'
        f"{paragraph(text, bold=bold, size=20, color=color, after=0)}</w:tc>"
    )


def table(headers, rows, widths):
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for width in widths)
    xml = [
        '<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
        '<w:tblInd w:w="120" w:type="dxa"/>'
        '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="DADCE0"/>'
        '<w:left w:val="single" w:sz="4" w:color="DADCE0"/>'
        '<w:bottom w:val="single" w:sz="4" w:color="DADCE0"/>'
        '<w:right w:val="single" w:sz="4" w:color="DADCE0"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="DADCE0"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="DADCE0"/></w:tblBorders></w:tblPr>',
        f"<w:tblGrid>{grid}</w:tblGrid>",
        "<w:tr>" + "".join(cell(h, widths[i], "F2F4F7", True, "1F4D78") for i, h in enumerate(headers)) + "</w:tr>",
    ]
    for row in rows:
        xml.append("<w:tr>" + "".join(cell(value, widths[i]) for i, value in enumerate(row)) + "</w:tr>")
    xml.append("</w:tbl>")
    xml.append(paragraph("", after=120))
    return "".join(xml)


def callout(title, body):
    return table([title], [[body]], [9360]).replace('<w:shd w:fill="F2F4F7"/>', '<w:shd w:fill="E8EEF5"/>', 1)


def bullets(items):
    return "".join(bullet(item) for item in items)


def numbers(items):
    return "".join(numbered(item) for item in items)


def slide(title, items, note):
    return heading(title, 2) + bullets(items) + callout("Speaker note", note)


def document_body():
    parts = []
    parts.append(paragraph("HACKATHON PRESENTATION BRIEF", bold=True, size=20, color="2E74B5", after=160))
    parts.append(paragraph("AI Pitch Coach", bold=True, size=56, color="14181F", after=160))
    parts.append(paragraph("Voice-first startup mentorship for founders: practice your pitch, get scored, answer investor follow-ups, and improve instantly.", size=26, color="59606B", after=260))
    parts.append(callout("Core message", "AI Pitch Coach scales startup mentorship from 1-to-1 to 1-to-everyone by combining Gemini reasoning, browser voice input, and ElevenLabs voice feedback."))
    parts.append(table(
        ["Judging Lens", "How the project scores", "Demo proof"],
        [
            ["Service Integration", "Gemini handles reasoning and structured scoring; ElevenLabs turns the output into spoken coaching.", "Live API-backed analysis and voice playback."],
            ["Innovation", "The product behaves like a pitch rehearsal room, not a static chatbot.", "Follow-up investor questions plus pitch rewriting."],
            ["User Impact", "Student founders and hackathon teams get instant coaching without needing mentor access.", "Clear before-and-after improvement loop."],
        ],
        [2200, 3600, 3560],
    ))
    parts.append(page_break())

    parts.append(heading("1. Project Overview"))
    parts.append(paragraph("AI Pitch Coach is a voice-first startup mentor that helps founders test, improve, and rehearse their ideas. A user speaks or types a startup pitch, and the app turns that rough idea into structured investor-style feedback."))
    parts.append(paragraph("The system scores the idea, identifies strengths and risks, asks deeper follow-up questions, and rewrites the pitch into stronger 30-second and 60-second versions. ElevenLabs then speaks the feedback aloud, creating the feeling of a real mentor responding in the room."))
    parts.append(heading("Positioning", 2))
    parts.append(bullets([
        "Not a chatbot: an interactive pitch rehearsal room.",
        "Not just scoring: it challenges assumptions and improves the pitch.",
        "Not only text: voice input and spoken coaching create a stronger demo moment.",
    ]))

    parts.append(heading("2. Slide Deck Content"))
    slides = [
        ("Slide 1 - Title", ["AI Pitch Coach", "Voice-first startup mentorship for founders", "Practice your pitch. Get scored. Improve instantly."], "We built AI Pitch Coach, an AI mentor that helps founders turn rough startup ideas into stronger, clearer, investor-ready pitches."),
        ("Slide 2 - Problem", ["Startup feedback is hard to access.", "Mentors and investors are limited.", "Founders often struggle with market clarity, moat, business model, and delivery.", "Generic chatbots give long answers but not focused pitch coaching."], "Early founders often have ideas, but they do not know whether the pitch is clear, investable, or realistic. We wanted to make quality feedback instantly available."),
        ("Slide 3 - Solution", ["Speak or type your startup idea.", "Get startup-specific scoring.", "Receive strengths, risks, and suggestions.", "Answer investor follow-up questions.", "Get a rewritten pitch and spoken feedback."], "Our app creates a complete coaching loop. It listens, evaluates, challenges, improves, and speaks back."),
        ("Slide 4 - Demo Flow", ["Founder records or enters a pitch.", "Gemini analyzes it.", "The app shows scores and feedback.", "AI asks follow-up investor questions.", "Founder answers.", "AI gives a revised verdict and rewritten pitch.", "ElevenLabs speaks the result."], "The key experience is voice-first and interactive. The app feels closer to a mentor session than a form submission."),
        ("Slide 5 - AI Integration", ["Gemini: scoring, reasoning, follow-up questions, and pitch rewriting.", "ElevenLabs: realistic mentor voice output.", "Browser Speech Recognition: pitch capture.", "Structured JSON: reliable UI rendering."], "Gemini is the reasoning engine, and ElevenLabs is the emotional layer that makes the result memorable."),
        ("Slide 6 - Differentiation", ["Voice-first experience.", "Investor persona modes.", "Structured scoring.", "Second-round follow-up questions.", "30-second and 60-second pitch rewrite.", "Spoken mentor response."], "Most AI tools stop at text. Our app keeps the founder in an active coaching loop."),
        ("Slide 7 - User Impact", ["Student founders.", "Hackathon teams.", "Accelerators and incubators.", "Entrepreneurship clubs.", "First-time founders."], "This is especially useful for people who do not have immediate access to mentors or investors."),
        ("Slide 8 - Future Scope", ["Pitch deck generator.", "Downloadable feedback report.", "Real investor persona library.", "Multilingual pitch coaching.", "Progress tracking over multiple practice rounds.", "Team rehearsal mode."], "The MVP proves the core loop. The roadmap turns it into a larger founder coaching platform."),
        ("Slide 9 - Closing", ["AI Pitch Coach", "Because every great idea deserves a chance to be heard.", "Voice-first mentor. Startup scoring. Investor follow-ups. Pitch rewriting. Spoken coaching."], "Our goal is to make high-quality startup mentorship available to anyone, anytime."),
    ]
    parts.extend(slide(*s) for s in slides)

    parts.append(heading("3. Main Presentation Pitch"))
    parts.append(paragraph("Use this as the 60- to 90-second spoken pitch before or during the demo.", italic=True, color="59606B"))
    pitch_paragraphs = [
        "Hi everyone. We built AI Pitch Coach, a voice-first AI mentor for startup founders.",
        "The problem is that early founders often have ideas, but they do not know if their pitch is clear, investable, or realistic. Access to good mentorship is limited, especially for students and first-time founders.",
        "Our app lets users speak or type their startup idea. Gemini analyzes the pitch and scores it on innovation, market demand, execution difficulty, and overall potential. It gives strengths, risks, and suggestions, then asks investor-style follow-up questions. After the founder answers, the app gives a deeper verdict and rewrites the pitch into stronger 30-second and 60-second versions. ElevenLabs then speaks the feedback like a real mentor.",
        "This is not just a chatbot. It is an interactive pitch rehearsal room. It listens, evaluates, challenges, improves, and speaks back.",
        "Our vision is simple: scale startup mentorship from 1-to-1 to 1-to-everyone.",
    ]
    parts.extend(paragraph(p, bold=p.startswith("Our vision"), color="1F4D78" if p.startswith("Our vision") else "14181F") for p in pitch_paragraphs)

    parts.append(heading("4. Demo Script"))
    parts.append(numbers([
        "Open the app and show the setup panel briefly. Mention Gemini powers the analysis and ElevenLabs powers the spoken coach.",
        "Paste or record a startup pitch: 'We are building an AI platform that helps college students find internships by matching their skills and projects with recruiter needs.'",
        "Click Analyze pitch. Point out the score strip: innovation, market demand, execution difficulty, and overall score.",
        "Read one strength, one risk, and one suggestion. Keep this short so the demo stays energetic.",
        "Click Ask follow-ups. Explain that the app now behaves like an investor and pushes on missing details.",
        "Answer the three questions quickly. Use practical answers about first users, recruiter payment, and defensibility.",
        "Click Analyze deeper. Show the revised verdict, biggest risk, go-to-market moves, and next moves.",
        "Click Rewrite pitch. Show the before-and-after transformation.",
        "Click Speak. Let the voice output play for a few seconds as the final memorable moment.",
    ]))
    parts.append(callout("Demo tip", "Keep the live demo under three minutes. The strongest moment is the transition from rough pitch to investor follow-up to improved pitch."))

    parts.append(heading("5. Judge Q&A Prep"))
    parts.append(table(
        ["Question", "Strong Answer", "Why it works"],
        [
            ["Why is this not just ChatGPT?", "It is a guided pitch workflow with scoring, persona modes, follow-up questions, rewrites, and voice output.", "Shows product thinking beyond a basic prompt wrapper."],
            ["Who would use it?", "Student founders, hackathon teams, entrepreneurship clubs, accelerators, and first-time founders.", "Clear target users."],
            ["What is the biggest technical risk?", "Reliable structured outputs and safe API-key handling. The MVP uses JSON prompts, and production would add a backend.", "Honest and mature."],
            ["How does it use AI services?", "Gemini performs reasoning and structured analysis; ElevenLabs produces realistic spoken feedback.", "Directly maps services to user value."],
            ["How would you monetize?", "Freemium pitch practice, paid accelerator dashboards, team workspaces, and downloadable reports.", "Shows business potential."],
        ],
        [2600, 4200, 2560],
    ))

    parts.append(heading("6. Improvement Roadmap"))
    parts.append(heading("Near-term improvements", 2))
    parts.append(bullets([
        "Move Gemini and ElevenLabs calls to a small backend for safer API-key handling.",
        "Add downloadable PDF reports for mentors, judges, and founders.",
        "Add a pitch history view so founders can compare progress over time.",
        "Add better voice selection and voice preview for ElevenLabs.",
    ]))
    parts.append(heading("Advanced version", 2))
    parts.append(bullets([
        "Pitch deck generator with slide titles and suggested content.",
        "Investor persona library with YC, Shark Tank, angel investor, and domain expert modes.",
        "Multilingual pitch coaching for regional founders.",
        "Benchmarking against startup categories like edtech, fintech, healthtech, and developer tools.",
        "Team rehearsal mode where each cofounder can practice a section.",
    ]))

    parts.append(heading("7. Closing Line Options"))
    parts.append(bullets([
        "AI Pitch Coach turns startup feedback into a conversation.",
        "Every founder deserves a mentor before they enter the room.",
        "We are not replacing mentors; we are making the first round of mentorship available to everyone.",
        "Because every great idea deserves a chance to be heard.",
    ]))

    return "".join(parts)


def styles_xml():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="320" w:after="160"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="2E74B5"/><w:sz w:val="32"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="2E74B5"/><w:sz w:val="26"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="80"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="1F4D78"/><w:sz w:val="24"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:ind w:left="720"/></w:pPr></w:style>
</w:styles>'''


def numbering_xml():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:tabs><w:tab w:val="num" w:pos="720"/></w:tabs><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>
  <w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:tabs><w:tab w:val="num" w:pos="720"/></w:tabs><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
  <w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
</w:numbering>'''


def document_xml():
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="{NS["w"]}" xmlns:r="{NS["r"]}">
  <w:body>
    {document_body()}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>
      <w:cols w:space="720"/>
      <w:docGrid w:linePitch="360"/>
    </w:sectPr>
  </w:body>
</w:document>'''


def write_docx():
    files = {
        "[Content_Types].xml": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>''',
        "_rels/.rels": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>''',
        "word/_rels/document.xml.rels": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
</Relationships>''',
        "word/document.xml": document_xml(),
        "word/styles.xml": styles_xml(),
        "word/numbering.xml": numbering_xml(),
        "docProps/core.xml": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>AI Pitch Coach Presentation Brief</dc:title><dc:creator>Codex</dc:creator><cp:lastModifiedBy>Codex</cp:lastModifiedBy></cp:coreProperties>''',
        "docProps/app.xml": '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Codex</Application></Properties>''',
    }
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)


if __name__ == "__main__":
    write_docx()
