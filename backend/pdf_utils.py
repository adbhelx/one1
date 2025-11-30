from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from arabic_reshaper import reshape
from bidi.algorithm import get_display
from io import BytesIO
from datetime import datetime

def get_arabic_text(text):
    """Convert Arabic text to display correctly in PDF"""
    reshaped_text = reshape(text)
    bidi_text = get_display(reshaped_text)
    return bidi_text

def create_student_report_pdf(student, dashboard_data, behaviors, alerts):
    """Generate comprehensive student report PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    story = []
    styles = getSampleStyleSheet()
    
    # Create custom styles for Arabic
    title_style = ParagraphStyle(
        'ArabicTitle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        fontSize=18,
        textColor=colors.HexColor('#4338ca'),
        spaceAfter=20
    )
    
    header_style = ParagraphStyle(
        'ArabicHeader',
        parent=styles['Heading2'],
        alignment=TA_RIGHT,
        fontSize=14,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=12
    )
    
    normal_style = ParagraphStyle(
        'ArabicNormal',
        parent=styles['Normal'],
        alignment=TA_RIGHT,
        fontSize=11,
        leading=16
    )
    
    # Title
    title = Paragraph(get_arabic_text(f"تقرير الطالب - {student['full_name']}"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.2 * inch))
    
    # Report Date
    date_text = Paragraph(get_arabic_text(f"تاريخ التقرير: {datetime.now().strftime('%Y-%m-%d')}"), normal_style)
    story.append(date_text)
    story.append(Spacer(1, 0.3 * inch))
    
    # Student Info Section
    story.append(Paragraph(get_arabic_text("معلومات الطالب"), header_style))
    student_data = [
        [get_arabic_text("الاسم"), get_arabic_text(student['full_name'])],
        [get_arabic_text("رقم الطالب"), student['id'][:8]],
        [get_arabic_text("الحالة"), get_arabic_text(student.get('status', 'نشط'))]
    ]
    student_table = Table(student_data, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e7ff')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(student_table)
    story.append(Spacer(1, 0.3 * inch))
    
    # Academic Performance
    story.append(Paragraph(get_arabic_text("الأداء الأكاديمي"), header_style))
    academic = dashboard_data.get('academic', {})
    academic_data = [
        [get_arabic_text("المتوسط العام"), f"{academic.get('average_grade', 0)}%"],
        [get_arabic_text("عدد الدرجات المسجلة"), str(academic.get('total_grades', 0))]
    ]
    academic_table = Table(academic_data, colWidths=[3*inch, 3*inch])
    academic_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dcfce7')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(academic_table)
    story.append(Spacer(1, 0.3 * inch))
    
    # Attendance
    story.append(Paragraph(get_arabic_text("الحضور والالتزام"), header_style))
    attendance = dashboard_data.get('attendance', {})
    attendance_data = [
        [get_arabic_text("نسبة الحضور"), f"{attendance.get('percentage', 100)}%"],
        [get_arabic_text("أيام الغياب"), str(attendance.get('absent', 0))],
        [get_arabic_text("مرات التأخير"), str(attendance.get('late', 0))]
    ]
    attendance_table = Table(attendance_data, colWidths=[3*inch, 3*inch])
    attendance_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#fef3c7')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(attendance_table)
    story.append(Spacer(1, 0.3 * inch))
    
    # Homework
    story.append(Paragraph(get_arabic_text("الواجبات المنزلية"), header_style))
    assignments = dashboard_data.get('assignments', {})
    homework_data = [
        [get_arabic_text("نسبة الإنجاز"), f"{assignments.get('completion_rate', 0)}%"],
        [get_arabic_text("الواجبات المكتملة"), f"{assignments.get('completed', 0)} / {assignments.get('total', 0)}"]
    ]
    homework_table = Table(homework_data, colWidths=[3*inch, 3*inch])
    homework_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dbeafe')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(homework_table)
    story.append(Spacer(1, 0.3 * inch))
    
    # Behavior
    if behaviors and len(behaviors) > 0:
        story.append(Paragraph(get_arabic_text("السلوك والملاحظات"), header_style))
        behavior_data = [[get_arabic_text("التاريخ"), get_arabic_text("النوع"), get_arabic_text("الملاحظة")]]
        for b in behaviors[:5]:  # Last 5 behaviors
            behavior_type = "إيجابي" if b['type'] == 'positive' else "سلبي خفيف" if b['type'] == 'negative_minor' else "سلبي خطير"
            behavior_data.append([
                b['date'],
                get_arabic_text(behavior_type),
                get_arabic_text(b['title'])
            ])
        behavior_table = Table(behavior_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        behavior_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e0e7ff')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(behavior_table)
        story.append(Spacer(1, 0.3 * inch))
    
    # Alerts
    if alerts and len(alerts) > 0:
        story.append(Paragraph(get_arabic_text("التنبيهات النشطة"), header_style))
        alert_data = [[get_arabic_text("النوع"), get_arabic_text("الخطورة"), get_arabic_text("الرسالة")]]
        for a in alerts[:5]:
            alert_type = "غياب" if a['type'] == 'absence' else "درجات" if a['type'] == 'grade' else "تأخير" if a['type'] == 'late' else "واجبات"
            severity = "عالية" if a['severity'] == 'high' else "متوسطة" if a['severity'] == 'medium' else "منخفضة"
            alert_data.append([
                get_arabic_text(alert_type),
                get_arabic_text(severity),
                get_arabic_text(a['message'])
            ])
        alert_table = Table(alert_data, colWidths=[1.5*inch, 1.5*inch, 3*inch])
        alert_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#fee2e2')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(alert_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

def create_class_report_pdf(class_info, students_data):
    """Generate class performance report PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ArabicTitle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        fontSize=18,
        textColor=colors.HexColor('#4338ca'),
        spaceAfter=20
    )
    
    header_style = ParagraphStyle(
        'ArabicHeader',
        parent=styles['Heading2'],
        alignment=TA_RIGHT,
        fontSize=14,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=12
    )
    
    # Title
    title = Paragraph(get_arabic_text(f"تقرير الفصل - {class_info['name']}"), title_style)
    story.append(title)
    story.append(Spacer(1, 0.3 * inch))
    
    # Class Info
    story.append(Paragraph(get_arabic_text("معلومات الفصل"), header_style))
    class_data = [
        [get_arabic_text("اسم الفصل"), get_arabic_text(class_info['name'])],
        [get_arabic_text("المستوى"), get_arabic_text(class_info['grade_level'])],
        [get_arabic_text("السنة الدراسية"), class_info['year']],
        [get_arabic_text("عدد الطلاب"), str(len(students_data))]
    ]
    class_table = Table(class_data, colWidths=[2*inch, 4*inch])
    class_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e7ff')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(class_table)
    story.append(Spacer(1, 0.3 * inch))
    
    # Students Performance
    story.append(Paragraph(get_arabic_text("أداء الطلاب"), header_style))
    students_table_data = [[get_arabic_text("الاسم"), get_arabic_text("المعدل"), get_arabic_text("الحضور"), get_arabic_text("التنبيهات")]]
    
    for student in students_data:
        students_table_data.append([
            get_arabic_text(student['full_name']),
            f"{student.get('average_grade', 0)}%",
            f"{student.get('attendance_rate', 100)}%",
            str(student.get('active_alerts', 0))
        ])
    
    students_table = Table(students_table_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1*inch])
    students_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dcfce7')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(students_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer
