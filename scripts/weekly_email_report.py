"""
Bonus B5: Automated Weekly HTML Performance Email Report Generator
Bluestock Fintech - Mutual Fund Analytics Capstone

Generates a styled HTML weekly performance summary at
reports/weekly_performance_report.html and optionally sends it via SMTP
when --send is passed and SMTP_* environment variables are configured.
"""

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
import argparse
import datetime
import os
import smtplib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"


def build_html_report() -> str:
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv").head(5)
    var_df = pd.read_csv(PROCESSED_DIR / "var_cvar_report.csv").head(3)
    sip_df = pd.read_csv(PROCESSED_DIR / "04_monthly_sip_inflows.csv").iloc[-1]

    top_rows = "".join(
        f"<tr><td>#{int(r['scorecard_rank'])}</td><td>{r['scheme_name']}</td>"
        f"<td>{r['sub_category']}</td><td>{r['cagr_3yr_pct']:.2f}%</td>"
        f"<td>{r['sharpe_ratio']:.2f}</td><td><b>{r['composite_score']:.2f}</b></td></tr>"
        for _, r in scorecard.iterrows()
    )
    risk_rows = "".join(
        f"<li><b>{r['scheme_name']}</b> ({r['sub_category']}): 95% Daily VaR = {r['var_95_daily_pct']:.2f}% | CVaR = {r['cvar_95_daily_pct']:.2f}%</li>"
        for _, r in var_df.iterrows()
    )
    today = datetime.date.today().strftime("%d %b %Y")

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: Segoe UI, Arial, sans-serif; background: #f1f5f9; color: #0f172a; padding: 24px; }}
  .container {{ max-width: 760px; margin: auto; background: #ffffff; border-radius: 10px; overflow: hidden; border: 1px solid #cbd5e1; }}
  .header {{ background: #0a2540; color: #ffffff; padding: 20px 24px; border-bottom: 4px solid #f59e0b; }}
  .content {{ padding: 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }}
  th {{ background: #0a2540; color: #ffffff; text-align: left; padding: 8px; }}
  td {{ padding: 8px; border-bottom: 1px solid #e2e8f0; }}
  .kpi {{ display: inline-block; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px 14px; margin-right: 10px; }}
</style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h2 style="margin:0;">BLUESTOCK <span style="color:#f59e0b;">FINTECH</span> — Weekly MF Summary</h2>
      <p style="margin:4px 0 0;color:#cbd5e1;font-size:13px;">Generated on {today}</p>
    </div>
    <div class="content">
      <div class="kpi"><b>Latest SIP Inflow:</b> Rs. {int(sip_df['sip_inflow_crore']):,} Cr</div>
      <div class="kpi"><b>Active SIP Accounts:</b> {sip_df['active_sip_accounts_crore']:.2f} Cr</div>
      <div class="kpi"><b>SIP AUM:</b> Rs. {sip_df['sip_aum_lakh_crore']:.2f}L Cr</div>

      <h3>Top 5 Mutual Fund Schemes (Composite Scorecard)</h3>
      <table>
        <tr><th>Rank</th><th>Scheme</th><th>Category</th><th>3Y CAGR</th><th>Sharpe</th><th>Score</th></tr>
        {top_rows}
      </table>

      <h3>Highest Tail-Risk Watchlist (95% Daily VaR)</h3>
      <ul>{risk_rows}</ul>
      <p style="font-size:12px;color:#64748b;margin-top:20px;">Automated report by Bluestock Mutual Fund Analytics Platform.</p>
    </div>
  </div>
</body>
</html>"""


def send_email(html_body: str) -> None:
    host = os.getenv("SMTP_HOST", "")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER", "")
    password = os.getenv("SMTP_PASS", "")
    recipient = os.getenv("RECIPIENT_EMAIL", "")
    if not all([host, user, password, recipient]):
        raise RuntimeError("Set SMTP_HOST, SMTP_USER, SMTP_PASS, and RECIPIENT_EMAIL env vars to send email.")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Bluestock Fintech — Weekly Mutual Fund Performance Summary"
    msg["From"] = user
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(user, password)
        server.sendmail(user, [recipient], msg.as_string())
    print(f"[OK] Weekly HTML email sent to {recipient}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate (and optionally email) weekly HTML MF report.")
    parser.add_argument("--send", action="store_true", help="Send via SMTP using env vars.")
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    html = build_html_report()
    out_html = REPORTS_DIR / "weekly_performance_report.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"[OK] Generated {out_html}")

    if args.send:
        send_email(html)


if __name__ == "__main__":
    main()
