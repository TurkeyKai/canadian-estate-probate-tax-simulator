"""Warm editorial HTML + inline SVG report for Canadian Estate & Probate Simulator."""

from __future__ import annotations

from pathlib import Path

from .engine import EstateComparisonReport


def render_estate_report_html(rep: EstateComparisonReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm SVG net-to-heirs comparison across estate structures."""
    outs = [rep.unplanned_no_beneficiary, rep.named_beneficiaries_no_spouse, rep.spousal_rollover_joint]
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 240, 64, 24, 28, 42
    max_v = max(o.gross_estate for o in outs) * 1.12
    step = (w - pad_l - pad_r) / len(outs)
    bars = []
    cols = ["#b91c1c", "#c2410c", "#15803d"]
    for i, o in enumerate(outs):
        x = pad_l + i * step + 36
        bw = max(60.0, step - 72)
        bh = (o.net_to_heirs / max_v) * (h - pad_t - pad_b)
        y = h - pad_b - bh
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="6" fill="{cols[i]}"/>'
            f'<text x="{x+bw/2:.1f}" y="{y-6:.1f}" font-size="11" text-anchor="middle" fill="#2c1d13">C${o.net_to_heirs/1e6:.2f}M</text>'
            f'<text x="{x+bw/2:.1f}" y="{h-pad_b+18:.1f}" font-size="10" text-anchor="middle" fill="#6b4c3b">{o.label[:24]}</text>'
        )
    rows = "\n".join(
        f"<tr><td>{o.label}</td><td>C${o.gross_estate:,.0f}</td><td>C${o.probate_fee:,.0f}</td>"
        f"<td>C${o.terminal_income_tax:,.0f}</td><td><strong>C${o.net_to_heirs:,.0f}</strong></td><td>{o.effective_erosion_pct:.1%}</td></tr>"
        for o in outs
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Canadian Ontario Estate & Probate Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:18px}}
th,td{{padding:8px 10px;border-bottom:1px solid #f1dfce;text-align:right}} th:first-child,td:first-child{{text-align:left}}
th{{background:#fff4e6;color:#7c2d12}}
</style></head><body><div class="wrap">
<h1>Ontario Estate Administration Tax (Probate) &amp; Deemed-Disposition Simulator</h1>
<p class="sub">Probate Saved via Beneficiary Designations: <strong>C${rep.probate_saved_by_designations:,.0f}</strong> · Tax Deferred via Spousal Rollover: <strong>C${rep.tax_deferred_by_spousal_rollover:,.0f}</strong></p>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  {"".join(bars)}
</svg>
<table><thead><tr><th>Estate Plan</th><th>Gross Estate</th><th>Ontario Probate</th><th>CRA Terminal Tax</th><th>Net to Heirs</th><th>Erosion %</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
