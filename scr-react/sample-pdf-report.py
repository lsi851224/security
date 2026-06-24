#!/usr/bin/env python3
"""SCR 요약 보고서 PDF 샘플 생성"""
import json
import math
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String, Circle, Wedge, Line
from reportlab.graphics import renderPDF
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 한글 폰트 등록
try:
    pdfmetrics.registerFont(TTFont('D2Coding', '/home/ec2-user/D2CodingAll/D2Coding-Ver1.3.2-20180524-all.ttc', subfontIndex=0))
    FONT = 'D2Coding'
except:
    FONT = 'Helvetica'

with open('/tmp/summary-check.json') as f:
    data = json.load(f)

meta = data['metadata']
summary = data['summary']
checks = data['checks']

# PDF 생성
doc = SimpleDocTemplate(
    '/tmp/scr-summary-report.pdf',
    pagesize=A4,
    topMargin=20*mm, bottomMargin=15*mm, leftMargin=15*mm, rightMargin=15*mm
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='KR', fontName=FONT, fontSize=9, leading=13))
styles.add(ParagraphStyle(name='KRTitle', fontName=FONT, fontSize=18, leading=22, textColor=colors.HexColor('#1e2235')))
styles.add(ParagraphStyle(name='KRH2', fontName=FONT, fontSize=13, leading=17, textColor=colors.HexColor('#333'), spaceBefore=12, spaceAfter=6))
styles.add(ParagraphStyle(name='KRH3', fontName=FONT, fontSize=11, leading=14, textColor=colors.HexColor('#555'), spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name='KRSmall', fontName=FONT, fontSize=8, leading=11, textColor=colors.HexColor('#888')))

elements = []

# ===== 표지 =====
elements.append(Spacer(1, 60*mm))
elements.append(Paragraph('SCR 보안 점검 요약 보고서', styles['KRTitle']))
elements.append(Spacer(1, 5*mm))
elements.append(Paragraph('Security Compliance Review Summary Report', ParagraphStyle('sub', fontName=FONT, fontSize=11, textColor=colors.HexColor('#5b6abf'))))
elements.append(Spacer(1, 20*mm))

info_data = [
    ['점검 대상', f"{meta.get('customer_name', '')} ({meta.get('account_id', '')})"],
    ['점검 프레임워크', 'Saltware SCR (KISA ISMS-P 2023)'],
    ['점검 일시', meta.get('generated_at', '')[:10]],
    ['총 점검 항목', f"{summary['total_checks']}개"],
    ['준수율', f"{summary['pass_rate']}%"],
]
info_table = Table(info_data, colWidths=[40*mm, 120*mm])
info_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, -1), 10),
    ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#888')),
    ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#333')),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ('TOPPADDING', (0, 0), (-1, -1), 6),
    ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#eee')),
]))
elements.append(info_table)
elements.append(Spacer(1, 15*mm))
elements.append(Paragraph('Saltware Inc. | SCR Automation Platform', styles['KRSmall']))

# ===== 페이지 2: 점검 결과 요약 =====
from reportlab.platypus import PageBreak
elements.append(PageBreak())
elements.append(Paragraph('1. 점검 결과 요약', styles['KRH2']))

# 준수율 요약 카드
summary_data = [
    ['총 점검 항목', '준수 항목', '위반 항목', '준수율'],
    [str(summary['total_checks']), str(summary['passed_checks']), str(summary['failed_checks']), f"{summary['pass_rate']}%"],
]
summary_table = Table(summary_data, colWidths=[42*mm]*4)
summary_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, 0), 9),
    ('FONTSIZE', (0, 1), (-1, 1), 14),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#888')),
    ('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#333')),
    ('TEXTCOLOR', (1, 1), (1, 1), colors.HexColor('#27ae60')),
    ('TEXTCOLOR', (2, 1), (2, 1), colors.HexColor('#e74c3c')),
    ('TEXTCOLOR', (3, 1), (3, 1), colors.HexColor('#5b6abf')),
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
    ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#fff')),
    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#ddd')),
    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#eee')),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
]))
elements.append(summary_table)
elements.append(Spacer(1, 8*mm))

# ===== 심각도별 분포 =====
elements.append(Paragraph('2. 심각도별 위반 현황', styles['KRH2']))

sev_order = ['critical', 'high', 'medium', 'low']
sev_colors_map = {'critical': '#e74c3c', 'high': '#e67e22', 'medium': '#f1c40f', 'low': '#3498db'}
sev_kr = {'critical': 'Critical', 'high': 'High', 'medium': 'Medium', 'low': 'Low'}

sev_data = [['심각도', '전체', '준수', '위반', '준수율']]
for sev in sev_order:
    d = summary['by_severity'].get(sev, {})
    if not d:
        continue
    rate = round(d['passed'] / d['total'] * 100, 1) if d['total'] > 0 else 0
    sev_data.append([sev_kr[sev], str(d['total']), str(d['passed']), str(d['failed']), f"{rate}%"])

sev_table = Table(sev_data, colWidths=[30*mm, 25*mm, 25*mm, 25*mm, 25*mm])
sev_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, -1), 9),
    ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#666')),
    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#ddd')),
    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#eee')),
    ('TOPPADDING', (0, 0), (-1, -1), 6),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
]))
# 위반 열 빨간색
for i in range(1, len(sev_data)):
    sev_table.setStyle(TableStyle([('TEXTCOLOR', (3, i), (3, i), colors.HexColor('#e74c3c'))]))
elements.append(sev_table)
elements.append(Spacer(1, 8*mm))

# ===== 서비스별 위반 Top 10 =====
elements.append(Paragraph('3. 서비스별 위반 현황 (Top 10)', styles['KRH2']))

svc_data = [['서비스', '전체', '준수', '위반']]
for svc, d in list(summary['by_service'].items())[:10]:
    svc_data.append([d.get('display_name', svc), str(d['total']), str(d['passed']), str(d['failed'])])

svc_table = Table(svc_data, colWidths=[60*mm, 25*mm, 25*mm, 25*mm])
svc_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, -1), 9),
    ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#666')),
    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#ddd')),
    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#eee')),
    ('TOPPADDING', (0, 0), (-1, -1), 5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
]))
for i in range(1, len(svc_data)):
    svc_table.setStyle(TableStyle([('TEXTCOLOR', (3, i), (3, i), colors.HexColor('#e74c3c'))]))
elements.append(svc_table)

# ===== 페이지 3: Critical/High 위반 항목 =====
elements.append(PageBreak())
elements.append(Paragraph('4. Critical / High 위반 항목', styles['KRH2']))

crit_high = []
for cid, c in checks.items():
    if c['status'] == 'FAIL' and c['severity'].lower() in ('critical', 'high'):
        crit_high.append(c)

crit_high.sort(key=lambda x: 0 if x['severity'].lower() == 'critical' else 1)

vh_data = [['심각도', '점검 항목', '서비스']]
for c in crit_high:
    title = c.get('title_kr') or c.get('title', '')
    if len(title) > 50:
        title = title[:50] + '...'
    vh_data.append([c['severity'].upper(), title, c['service']])

vh_table = Table(vh_data, colWidths=[20*mm, 115*mm, 35*mm])
vh_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('ALIGN', (0, 0), (0, -1), 'CENTER'),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#666')),
    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#ddd')),
    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#eee')),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
]))
# Critical 빨강, High 주황
for i in range(1, len(vh_data)):
    if vh_data[i][0] == 'CRITICAL':
        vh_table.setStyle(TableStyle([('TEXTCOLOR', (0, i), (0, i), colors.HexColor('#e74c3c'))]))
    else:
        vh_table.setStyle(TableStyle([('TEXTCOLOR', (0, i), (0, i), colors.HexColor('#e67e22'))]))
elements.append(vh_table)

elements.append(Spacer(1, 10*mm))
elements.append(Paragraph(f'총 {len(crit_high)}건의 Critical/High 위반 항목이 발견되었습니다.', styles['KR']))
elements.append(Spacer(1, 5*mm))
elements.append(Paragraph('※ 상세 점검 결과는 HTML 보고서를 참조하시기 바랍니다.', styles['KRSmall']))

# 빌드
doc.build(elements)
print("PDF generated: /tmp/scr-summary-report.pdf")
