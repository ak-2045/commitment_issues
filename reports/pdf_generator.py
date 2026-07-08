import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf_report(profile, metrics, insights):
    user = profile['user']
    repos = profile['repositories']
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    primary_color = colors.HexColor('#4f46e5')
    secondary_color = colors.HexColor('#7c3aed')
    text_color = colors.HexColor('#1e293b')
    border_color = colors.HexColor('#e2e8f0')
    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=24, leading=28, textColor=primary_color, spaceAfter=6)
    subtitle_style = ParagraphStyle('DocSubtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, textColor=colors.HexColor('#64748b'), spaceAfter=20)
    h1_style = ParagraphStyle('Heading1_Custom', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=primary_color, spaceBefore=14, spaceAfter=10, keepWithNext=True)
    body_style = ParagraphStyle('Body_Custom', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, textColor=text_color, spaceAfter=8)
    metric_label_style = ParagraphStyle('MetricLabel', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=12, textColor=colors.HexColor('#475569'))
    metric_val_style = ParagraphStyle('MetricVal', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=14, leading=16, textColor=secondary_color)
    story = []
    story.append(Paragraph('COMMITMENT ISSUES', title_style))
    story.append(Paragraph(f"Developer Analytics Portfolio & Insights Report &bull; Compiled on {datetime.now().strftime('%Y-%m-%d %H:%M')}", subtitle_style))
    story.append(Spacer(1, 10))
    profile_data = [[Paragraph(f'<b>Developer Profile:</b> {user.name or user.username} (@{user.username})', body_style), Paragraph(f"<b>Developer Tier:</b> {metrics['developer_rank']}", body_style)], [Paragraph(f"<b>Company:</b> {user.company or 'N/A'}", body_style), Paragraph(f"<b>Location:</b> {user.location or 'N/A'}", body_style)], [Paragraph(f'<b>Followers / Following:</b> {user.followers} / {user.following}', body_style), Paragraph(f'<b>Public Repositories:</b> {user.public_repos}', body_style)]]
    t_profile = Table(profile_data, colWidths=[260, 260])
    t_profile.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')), ('BOX', (0, 0), (-1, -1), 1, border_color), ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color), ('TOPPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 10), ('LEFTPADDING', (0, 0), (-1, -1), 12), ('RIGHTPADDING', (0, 0), (-1, -1), 12)]))
    story.append(t_profile)
    story.append(Spacer(1, 20))
    story.append(Paragraph('Executive Performance Metrics', h1_style))
    score_data = [[Paragraph('Activity Score', metric_label_style), Paragraph('Consistency Score', metric_label_style), Paragraph('Language Diversity', metric_label_style), Paragraph('Burnout Risk Index', metric_label_style)], [Paragraph(f"{metrics['activity_score']}/100", metric_val_style), Paragraph(f"{metrics['consistency_score']}/100", metric_val_style), Paragraph(f"{metrics['lang_diversity_score']}/100", metric_val_style), Paragraph(f"{metrics['burnout_score']}/100", metric_val_style)]]
    t_scores = Table(score_data, colWidths=[130, 130, 130, 130])
    t_scores.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')), ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#f8fafc')), ('BOX', (0, 0), (-1, -1), 1, border_color), ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color), ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)]))
    story.append(t_scores)
    story.append(Spacer(1, 20))
    story.append(Paragraph('Repository Profile Breakdown', h1_style))
    repo_headers = [Paragraph('<b>Repository</b>', metric_label_style), Paragraph('<b>Language</b>', metric_label_style), Paragraph('<b>Stars</b>', metric_label_style), Paragraph('<b>Forks</b>', metric_label_style), Paragraph('<b>Open Issues</b>', metric_label_style)]
    repo_table_data = [repo_headers]
    for r in sorted(repos, key=lambda x: x.stars_count, reverse=True)[:8]:
        repo_table_data.append([Paragraph(f'<b>{r.name}</b>', body_style), Paragraph(r.primary_language or 'N/A', body_style), Paragraph(str(r.stars_count), body_style), Paragraph(str(r.forks_count), body_style), Paragraph(str(r.open_issues_count), body_style)])
    t_repos = Table(repo_table_data, colWidths=[200, 100, 70, 70, 80])
    t_repos.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')), ('BOX', (0, 0), (-1, -1), 1, border_color), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]), ('INNERGRID', (0, 0), (-1, -1), 0.5, border_color), ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6), ('LEFTPADDING', (0, 0), (-1, -1), 8), ('ALIGN', (2, 0), (-1, -1), 'CENTER')]))
    story.append(t_repos)
    story.append(Spacer(1, 20))
    story.append(PageBreak())
    story.append(Paragraph('Intelligent Developer Insights', h1_style))
    story.append(Paragraph('Personalized recommendations and observations derived from contribution activity logs and documentation quality patterns:', body_style))
    story.append(Spacer(1, 10))
    for ins in insights[:10]:
        category_indicator = '<b>[STRENGTH]</b>' if ins['category'] == 'positive' else '<b>[WARNING]</b>' if ins['category'] == 'warning' else '<b>[INFO]</b>'
        story.append(Paragraph(f"{category_indicator} <b>{ins['title']}</b> - {ins['description']}", body_style))
        story.append(Spacer(1, 4))
    story.append(Spacer(1, 20))
    story.append(Spacer(1, 15))
    story.append(Paragraph("<font color='#64748b'>Report compiled by Commitment Issues Analytics. All metrics are derived directly from the GitHub REST and GraphQL interfaces. This report serves as an overview of engineering output and repository design compliance.</font>", subtitle_style))
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()