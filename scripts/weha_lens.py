#!/usr/bin/env python3
"""MARKET LENS (cuối ngày) — thiết kế mới, 1 ảnh 1080x1920 (xuất 2160x3840).
Chạy: python3 scripts/weha_lens.py du_lieu_lens.json bantin/YYYY-MM-DD-cuoi.png
Font: Inter (toàn bộ chữ), Anton (số lớn), nạp từ assets/fonts. Không chữ xám, không viền màu, không màu nhạt, không biểu đồ tròn.
Thoát mã 2 nếu nội dung tràn quá 1920px (không được push ảnh đó)."""
import json, os, sys, base64, asyncio, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
NAVY, YEL, BG, UP, DN, INK = "#0D2660", "#F1DA54", "#F3F6FB", "#1F8A5B", "#D0453A", "#111111"

def esc(s): return html.escape(str(s), quote=False)

def vn(x, dec=0, sign=False):
    s = f"{abs(x):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if sign:
        return ("+" if x > 0 else "−" if x < 0 else "") + s
    return ("−" if x < 0 else "") + s

def sg(t):
    return ('<span class="sg">' + t[0] + '</span>' + t[1:]) if t[:1] in '−+' else t

def cls(x): return "up" if x > 0 else ("dn" if x < 0 else "")

FACES = "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url('file://{FONTS}/Inter-{n}.otf')}}" for w, n in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold"), (800, "ExtraBold"))) + f"@font-face{{font-family:Anton;font-weight:400;src:url('file://{FONTS}/Anton-Regular.ttf')}}"

CSS = f"""{FACES}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:{BG};font-family:Inter,sans-serif;color:{INK};width:1080px}}
.page{{width:1080px;min-height:1920px;padding:24px 30px 22px;background:{BG};display:flex;flex-direction:column;gap:16px}}
.card{{background:#fff;border-radius:24px;padding:18px 24px}}
.top{{display:flex;justify-content:space-between;align-items:stretch;padding:14px 24px}}
.top img{{height:60px;display:block}}
.ed{{display:flex;flex-direction:column;justify-content:space-between;align-items:flex-end;height:60px}}
.ed b{{font-size:40px;line-height:1;font-weight:800;color:{NAVY};letter-spacing:.5px}}
.ed span{{font-size:25px;line-height:1;font-weight:700;color:{INK}}}
.band{{background:{NAVY};border-radius:24px;padding:16px 24px;color:#fff;display:flex;gap:22px;align-items:center}}
.chip{{background:{YEL};color:{NAVY};font-weight:800;font-size:32px;border-radius:14px;padding:12px 16px;line-height:1;flex:none}}
.band .t{{font-size:31px;font-weight:700;line-height:1.22}}
.band .s{{font-size:23px;font-weight:400;margin-top:6px;line-height:1.3}}
.big{{font-family:Anton,Impact,sans-serif;font-weight:400;line-height:1;letter-spacing:.5px}}
.sg{{font-family:Inter,sans-serif;font-weight:800;font-size:.62em;vertical-align:.18em;margin-right:2px}}
.up{{color:{UP}}} .dn{{color:{DN}}} .nv{{color:{NAVY}}}
.hero{{display:grid;grid-template-columns:1fr;gap:8px}}
.hero .lab{{font-size:28px;font-weight:600;color:{NAVY}}}
.hero .vni{{font-size:112px;color:{NAVY};margin-top:2px}}
.hl{{display:flex;flex-direction:column;justify-content:space-between}}
.sp{{background:{BG};border-radius:18px;padding:10px 12px 6px}} .sl{{font-size:22px;font-weight:700}}
.hero .chg{{text-align:left!important;display:flex;align-items:baseline;gap:14px;font-size:30px}} .hero .chg .big{{font-size:56px!important;display:inline!important}}
.hero .chg{{font-size:40px;font-weight:800;text-align:right;line-height:1.15}} .hero .chg .big{{font-size:62px;display:block}} .hr{{display:grid;grid-template-columns:1fr 450px;gap:16px;align-items:stretch;margin-top:0}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.pair .cell{{background:{BG};border-radius:18px;padding:10px 16px}}
.cell .lab{{font-size:23px;font-weight:500;color:{INK}}}
.cell .n{{font-size:62px;margin-top:0}}
.cell .u{{font-size:24px;font-weight:800;margin-left:6px}}
.cell .sub{{font-size:22px;font-weight:400;margin-top:4px;line-height:1.3}}
h2{{font-size:28px;font-weight:700;color:{NAVY};display:flex;align-items:center;gap:10px;margin-bottom:4px}}
h2 i{{font-style:normal;background:{YEL};color:{NAVY};border-radius:9px;padding:3px 9px;font-size:22px}}
.cap{{font-size:22px;font-weight:400;margin-bottom:2px;line-height:1.3}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
svg{{display:block;width:100%;height:auto}}
.foot{{margin-top:auto;background:{NAVY};border-radius:20px;padding:11px 24px;color:#fff;font-size:26px;font-weight:700;display:flex;justify-content:space-between;align-items:center}}
.foot small{{font-size:20px;font-weight:400}}
.row{{display:grid;grid-template-columns:70px 1fr 100px;align-items:center;gap:8px;margin:2px 0;font-size:24px}}
.row b{{font-weight:800}} .row .bar{{height:22px;border-radius:5px}} .row .v{{text-align:right;font-weight:800}}
.tl{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .tb{{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 0 0 1px #E3E8F0}} .tbh{{color:#fff;text-align:center;font-size:23px;font-weight:800;line-height:1.1;padding:6px 0 5px}} .tbh small{{display:block;font-size:17px;font-weight:600;margin-top:1px}} .tb .tr{{padding:3px 10px;border-top:1px solid #E3E8F0;font-size:23px}} .th{{font-size:23px;font-weight:500;margin:2px 0 4px}}
.tr{{display:flex;justify-content:space-between;font-size:24px;padding:1px 0}} .tr b{{font-weight:500}} .tr span{{font-weight:600}}
.chg5{{font-size:40px;font-weight:800;text-align:right;line-height:1.15}} .chg5 .big{{font-size:62px;display:block}} .hr5{{display:flex;justify-content:space-between;align-items:flex-end;margin-top:4px}}
.row2{{display:grid;grid-template-columns:290px 1fr 150px 110px;align-items:center;gap:12px;margin:2px 0;font-size:24px}}
.row2 b{{font-weight:800;white-space:nowrap}} .row2 .bar{{height:26px;border-radius:5px}} .row2 .v{{text-align:right;font-weight:800}} .row2 .pc{{text-align:right;font-weight:800}} .row2.hd{{font-size:21px;font-weight:700;margin:0 0 2px}} .row2 .pc{{text-align:right;font-weight:600}}
.h7{{display:grid;grid-template-columns:1fr 430px;gap:16px;align-items:stretch}} .hl7{{display:flex;flex-direction:column;justify-content:center}} .chg7{{margin-top:8px;display:flex;align-items:baseline;gap:14px}} .chg7 .big{{font-size:56px}} .chg7 .pt{{font-size:30px;font-weight:800}} .col7{{display:flex;flex-direction:column;gap:12px}} .rw{{display:flex;align-items:baseline;justify-content:space-between;gap:10px}} .col7 .rw .sub{{font-size:19px;margin:0}} .hero .vni{{font-size:96px}}
.col7{{gap:8px}} .col7 .cell{{flex:1;background:{BG};border-radius:16px;padding:6px 14px}} .col7 .cell .lab{{font-size:21px}} .col7 .cell .n{{font-size:46px;line-height:1.05}} .col7 .cell .u{{font-size:20px}} .col7 .cell .sub{{font-size:20px;margin-top:1px}}
.row3{{display:grid;grid-template-columns:262px 118px 84px 1fr;align-items:center;gap:20px;padding:4px 0;border-top:1px solid #E3E8F0;font-size:24px}} .row3 b{{font-weight:500;white-space:nowrap}} .row3 .r{{text-align:right;font-weight:500}} .row3 .pc{{font-weight:600}} .row3.hd{{font-size:20px;font-weight:400;border-top:0;padding:0 0 4px}} .row3.hd .r{{font-weight:400}} .dist{{display:flex;height:24px;border-radius:12px;overflow:hidden;gap:3px}} .dist i{{display:block;height:100%;min-width:0}} .lgd i{{display:inline-block;width:14px;height:14px;border-radius:4px;margin:0 5px 0 12px;vertical-align:-1px}} .lgd i:first-child{{margin-left:0}}
.sub2{{font-size:23px;font-weight:500;margin:2px 0 2px}}
.seg{{display:flex;height:44px;border-radius:12px;overflow:hidden;margin:6px 0 8px}}
.seg div{{display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:28px}}
.lg{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;font-size:23px;font-weight:700;line-height:1.35}}
.lg b{{font-weight:800}}
"""

HATCH = f'<defs><pattern id="h" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="16" fill="#fff"/></pattern></defs>'

def line_chart(pts, W=952, H=330, B=46):
    """pts: [[nhãn, giá trị]]. Đường navy; điểm cuối đánh dấu; nhãn cao/thấp/cuối."""
    ys = [p[1] for p in pts]; lo, hi = min(ys), max(ys); pad = (hi - lo) * 0.3 or 1
    lo -= pad; hi += pad
    L, R, T = 8, 8, 34
    x = lambda i: L + (W - L - R) * (i + 0.5) / len(pts)
    y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    path = " ".join(("M" if i == 0 else "L") + f"{x(i):.1f},{y(v):.1f}" for i, (_, v) in enumerate(pts))
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">']
    o.append(f'<path d="{path}" fill="none" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>')
    imax, imin = ys.index(max(ys)), ys.index(min(ys))
    for i, (d, v) in enumerate(pts):
        last = i == len(pts) - 1
        o.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="{11 if last else 6}" fill="{NAVY}"/>')
        if last: o.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4.5" fill="{YEL}"/>')
    for i, (d, v) in enumerate(pts):
        nb = [ys[j] for j in (i - 1, i + 1) if 0 <= j < len(ys)]
        up_lab = v >= sum(nb) / len(nb)
        ty = y(v) - 16 if up_lab else y(v) + 28
        o.append(f'<text x="{x(i):.1f}" y="{ty:.1f}" text-anchor="middle" font-size="20" font-weight="400" fill="{INK}" stroke="#fff" stroke-width="5" paint-order="stroke">{vn(v, 2)}</text>')
    for i, (d, v) in enumerate(pts):
        o.append(f'<text x="{x(i):.1f}" y="{H - 8}" text-anchor="middle" font-size="19" font-weight="500" fill="{INK}">{esc(d)}</text>')
    o.append("</svg>")
    return "".join(o)

def bar_chart(rows, W=952, H=300, unit_dec=0, signed=False, color=NAVY, label_size=24, dates=True):
    """rows: [[nhãn, giá trị]]; cột cuối (phiên hiện tại) thêm gạch chéo.
    signed=True: xanh (dương)/đỏ (âm) đậm; ngược lại một màu navy."""
    n = len(rows); vals = [r[1] for r in rows]
    mx = max(max(vals), 0); mn = min(min(vals), 0)
    L, T, B = 8, 30, 40
    negpad = 28 if mn < 0 else 0
    base_h = H - T - B - negpad; span = (mx - mn) or 1
    zero = T + base_h * mx / span
    bw = (W - 2 * L) / n; gap = bw * 0.2
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">{HATCH}']
    for i, (d, v) in enumerate(rows):
        h = abs(v) / span * base_h; h = max(h, 2)
        c = (UP if v >= 0 else DN) if signed else color
        x0 = L + i * bw + gap / 2; w = bw - gap
        y0 = zero - h if v >= 0 else zero
        o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}" rx="3"/>')
        if i == n - 1: o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#h)" rx="3"/>')
        ty = y0 - 10 if v >= 0 else y0 + h + 26
        o.append(f'<text x="{x0 + w/2:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="{label_size}" font-weight="600" fill="{INK}">{vn(v, unit_dec)}</text>')
        o.append(f'<text x="{x0 + w/2:.1f}" y="{H-14}" text-anchor="middle" font-size="{label_size-2}" font-weight="{600 if i==n-1 else 400}" fill="{INK}">{d}</text>')
    o.append(f'<line x1="{L}" x2="{W-L}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="{INK}" stroke-width="2"/>')
    o.append("</svg>")
    return "".join(o)

def hbars(items, color, unit="", dec=1, signed=True):
    """items: [[mã, giá trị]] đã xếp theo độ lớn."""
    m = max(abs(v) for _, v in items) or 1
    r = []
    for s, v in items:
        w = abs(v) / m * 100
        r.append(f'<div class="row"><b>{esc(s)}</b><div><div class="bar" style="width:{w:.1f}%;background:{color}"></div></div><span class="v" style="color:{color}">{vn(v, dec, signed)}</span></div>')
    return "".join(r)

def stack_chart(rows, avg, W=952, H=250):
    """rows: [[nhãn, khớp lệnh, thỏa thuận]]; khớp navy, thỏa thuận vàng; phiên cuối gạch chéo; đường TB nét đứt."""
    n = len(rows); mx = max(a + b for _, a, b in rows)
    L, T, B = 8, 12, 72; bh = H - T - B; bw = (W - 2 * L) / n; gap = bw * 0.2
    y = lambda v: T + bh * (1 - v / mx); base = T + bh
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">{HATCH}']
    o.append(f'<line x1="{L}" x2="{W-L}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{INK}" stroke-width="3" stroke-dasharray="10 7"/>')
    for i, (dte, k, t) in enumerate(rows):
        x0 = L + i * bw + gap / 2; w = bw - gap
        o.append(f'<rect x="{x0:.1f}" y="{y(k):.1f}" width="{w:.1f}" height="{base - y(k):.1f}" fill="{NAVY}"/>')
        o.append(f'<rect x="{x0:.1f}" y="{y(k + t):.1f}" width="{w:.1f}" height="{y(k) - y(k + t):.1f}" fill="{YEL}"/>')
        if i == n - 1: o.append(f'<rect x="{x0:.1f}" y="{y(k + t):.1f}" width="{w:.1f}" height="{base - y(k + t):.1f}" fill="url(#h)"/>')
        if base - y(k) >= 22: o.append(f'<text x="{x0 + w/2:.1f}" y="{(y(k) + base) / 2 + 7:.1f}" text-anchor="middle" font-size="19" font-weight="400" fill="#fff" stroke="{NAVY}" stroke-width="6" paint-order="stroke" stroke-linejoin="round">{vn(k)}</text>')
        if y(k) - y(k + t) >= 22: o.append(f'<text x="{x0 + w/2:.1f}" y="{(y(k) + y(k + t)) / 2 + 7:.1f}" text-anchor="middle" font-size="19" font-weight="400" fill="{INK}" stroke="{YEL}" stroke-width="6" paint-order="stroke" stroke-linejoin="round">{vn(t)}</text>')
        elif t > 0: o.append(f'<text x="{x0 + w/2:.1f}" y="{y(k + t) - 6:.1f}" text-anchor="middle" font-size="19" font-weight="400" fill="{INK}">{vn(t)}</text>')
        o.append(f'<text x="{x0 + w/2:.1f}" y="{H-40}" text-anchor="middle" font-size="21" font-weight="{600 if i==n-1 else 400}" fill="{INK}">{dte}</text>')
        o.append(f'<text x="{x0 + w/2:.1f}" y="{H-12}" text-anchor="middle" font-size="23" font-weight="600" fill="{INK}">{vn(k + t)}</text>')
    o.append("</svg>")
    return "".join(o)

def liq_chart(rows, avg, W=952, H=205):
    """Cột khớp lệnh một màu navy, mỗi cột có nhãn số; phiên cuối gạch chéo; nét đứt = TB."""
    n = len(rows); vals = [r[1] for r in rows]; mx = max(vals)
    L, T, B = 8, 38, 40; bh = H - T - B; bw = (W - 2 * L) / n; gap = bw * 0.2
    y = lambda v: T + bh * (1 - v / mx); base = T + bh
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">{HATCH}']
    o.append(f'<line x1="{L}" x2="{W-L}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{INK}" stroke-width="3" stroke-dasharray="10 7"/>')
    for i, r in enumerate(rows):
        dte, v = r[0], r[1]; x0 = L + i * bw + gap / 2; w = bw - gap
        o.append(f'<rect x="{x0:.1f}" y="{y(v):.1f}" width="{w:.1f}" height="{base - y(v):.1f}" fill="{NAVY}" rx="3"/>')
        if i == n - 1: o.append(f'<rect x="{x0:.1f}" y="{y(v):.1f}" width="{w:.1f}" height="{base - y(v):.1f}" fill="url(#h)" rx="3"/>')
        o.append(f'<text x="{x0 + w/2:.1f}" y="{y(v) - 9:.1f}" text-anchor="middle" font-size="23" font-weight="800" fill="{INK}" stroke="#fff" stroke-width="7" paint-order="stroke" stroke-linejoin="round">{vn(v)}</text>')
        o.append(f'<text x="{x0 + w/2:.1f}" y="{H-12}" text-anchor="middle" font-size="21" font-weight="{600 if i==n-1 else 400}" fill="{INK}">{dte}</text>')
    o.append("</svg>")
    return "".join(o)

def top_lists(top, n=5, dec=1):
    def col(items, color, title):
        rows = "".join(f'<div class="tr"><b>{esc(m)}</b><span style="color:{color}">{vn(v, dec, True)}</span></div>' for m, v in items[:n])
        return f'<div class="tb"><div class="tbh" style="background:{color}">{title}<small>GT ròng, tỷ đồng</small></div>{rows}</div>'
    return f'<div class="tl">{col(top["buy"], UP, "Top 5 mua ròng")}{col(top["sell"], DN, "Top 5 bán ròng")}</div>'

def build(d):
    ix = d["indices"]; name, close, ref = ix[0]; chg = close - ref; pct = chg / ref * 100
    fn = d["foreign_net"]; f10 = d["foreign10"]
    verb = "giảm" if chg < 0 else "tăng"; fv = "bán ròng" if fn < 0 else "mua ròng"
    head = f"VN-Index {verb} {vn(abs(chg), 2)} điểm, khối ngoại {fv} {vn(abs(fn))} tỷ"
    sub = " · ".join(f'{n} {vn((c - r) / r * 100, 2, True)}%' for n, c, r in ix[1:])
    logo = base64.b64encode(open(d["_logo"], "rb").read()).decode()
    lq = d.get("liq10")
    if lq:
        tots = [k for _, k, t in lq]; avg = sum(tots) / len(tots); lt = tots[-1]; lpct = (lt / avg - 1) * 100
        third = (f'<div class="cell"><div class="lab">Thanh khoản khớp lệnh</div><div class="rw"><div class="big n nv">{vn(lt)}<span class="u">tỷ</span></div>'
                 f'<div class="sub"><b class="{cls(lpct)}">{vn(lpct, 1, True)}%</b> so với TB 10 phiên</div></div></div>')
    else:
        vol = d["vol10"]; vt = vol[-1][1]; va = sum(v for _, v in vol[:-1]) / (len(vol) - 1); vp = (vt / va - 1) * 100
        third = (f'<div class="cell"><div class="lab">Khối lượng VN-Index</div><div class="big n nv">{vn(vt)}<span class="u">triệu cp</span></div>'
                 f'<div class="sub"><b class="{cls(vp)}">{vn(vp, 1, True)}%</b> so với TB 9 phiên</div></div>')
    p = []; n = [0]
    def sec(title, body):
        n[0] += 1; return f'<div class="card"><h2><i>{n[0]:02d}</i>{title}</h2>{body}</div>'
    p.append(f'<div class="card top"><img src="data:image/png;base64,{logo}"><div class="ed"><b>MARKET LENS</b><span>{esc(d["date_label"])}</span></div></div>')
    p.append(f'<div class="band"><div class="chip">{esc(d["session_label"])}</div><div><div class="t">{esc(head)}</div><div class="s">{sub}</div></div></div>')
    ver = d.get("ver", "5")
    hh = d.get("hist10") or [["", 0], ["", 0]]; dd = hh[-1][1] - hh[0][1]
    if ver == "5":
        p.append(f'''<div class="card hero"><div class="h7"><div class="hl7"><div class="lab">VN-Index đóng cửa</div>
<div class="big vni">{vn(close, 2)}</div><div class="chg7 {cls(chg)}"><span class="big">{vn(pct, 2, True)}%</span><span class="pt">{vn(chg, 2, True)} điểm</span></div></div>
<div class="col7">{third}
<div class="cell"><div class="lab">Khối ngoại ròng HOSE</div><div class="rw"><div class="big n {cls(fn)}">{vn(fn, 0, True)}<span class="u">tỷ</span></div><div class="sub">Mua {vn(d["foreign_buy"])} · Bán {vn(d["foreign_sell"])} tỷ</div></div></div></div></div></div>''')
    else:
        p.append(f'''<div class="card hero"><div class="hr"><div class="hl"><div class="lab">VN-Index đóng cửa</div>
    <div class="big vni">{vn(close, 2)}</div>
    <div class="chg {cls(chg)}"><span class="big">{sg(vn(pct, 2, True))}%</span><b>{vn(chg, 2, True)} điểm</b></div></div>
    <div class="sp"><div class="sl">{len(hh)} phiên <b class="{cls(dd)}">{vn(dd, 2, True)} điểm</b></div>{line_chart(hh, W=440, H=190, B=34)}</div></div>
    <div class="pair">
    <div class="cell"><div class="lab">Khối ngoại ròng HOSE</div><div class="big n {cls(fn)}">{sg(vn(fn, 0, True))}<span class="u">tỷ</span></div><div class="sub">Mua {vn(d["foreign_buy"])} · Bán {vn(d["foreign_sell"])} tỷ</div></div>
    {third}</div></div>''')
    if lq:
        if d.get('line'): p.append(sec(f'VN-Index {len(hh)} phiên · <span class="{cls(dd)}">{vn(dd, 2, True)} điểm</span>', line_chart(hh, H=146, B=44)))
        tavg = sum(k for _, k, t in lq) / len(lq)
        sw = lambda c: f'<span style="display:inline-block;width:16px;height:16px;background:{c};vertical-align:-2px"></span>'
        leg = f'{sw(NAVY)} Khớp lệnh &nbsp; {sw(YEL)} Thỏa thuận &nbsp; nét đứt: TB khớp lệnh <b>{vn(tavg)}</b> tỷ'
        p.append(sec("Thanh khoản HOSE (tỷ đồng)", f'<div class="cap">{leg}</div>{stack_chart(lq, tavg, H=238 if ver == "5" else 338)}'))
    else:
        p.append(sec("Khối lượng VN-Index (triệu cổ phiếu)", bar_chart(d["vol10"], H=240, label_size=22)))
    p.append(sec("Khối ngoại HOSE (tỷ đồng)", f'<div class="grid2"><div><div class="sub2">Ròng {len(f10)} phiên</div>{bar_chart(f10, W=450, H=200, signed=True, label_size=21)}</div><div>{top_lists(d["foreign_top"])}</div></div>'))
    if d.get("prop5"):
        p.append(sec("Tự doanh HOSE (tỷ đồng)", f'<div class="grid2"><div><div class="sub2">Ròng {len(d["prop5"])} phiên</div>{bar_chart(d["prop5"], W=450, H=200, signed=True, label_size=21)}</div><div>{top_lists(d["prop_top"])}</div></div>'))
    sc = d.get("sector")
    if sc:
        rr = [f'<div class="row3 hd"><span>Ngành</span><span class="r">Biến động</span><span class="r">GT (tỷ)</span><span class="lgd"><i style="background:{UP}"></i>Tăng<i style="background:{YEL}"></i>Đứng<i style="background:{DN}"></i>Giảm</span></div>']
        for nme, pc, v, a_, f_, d_ in sc["rows"]:
            rr.append(f'<div class="row3"><b>{esc(nme)}</b><span class="r pc {cls(pc)}">{vn(pc, 2, True)}%</span><span class="r v">{vn(v)}</span><div class="dist"><i style="width:{a_}%;background:{UP}"></i><i style="width:{f_}%;background:{YEL}"></i><i style="width:{d_}%;background:{DN}"></i></div></div>')
        p.append(sec("Dòng tiền theo ngành", "".join(rr)))
    if d.get("impact"):
        p.append(sec("Mã kéo và đè VN-Index (điểm)", f'<div class="grid2"><div><div class="sub2 up">Kéo lên</div>{hbars(d["impact"]["up"][:3], UP, dec=2)}</div><div><div class="sub2 dn">Đè xuống</div>{hbars(d["impact"]["down"][:3], DN, dec=2)}</div></div>'))
    br = d.get("breadth")
    if br:
        tot = br["up"] + br["down"] + br["flat"]; wu, wf, wd = br["up"] / tot * 100, br["flat"] / tot * 100, br["down"] / tot * 100
        p.append(sec(f'Độ rộng HOSE ({tot} mã)', f'''<div class="seg"><div style="width:{wu:.1f}%;background:{UP}">{br["up"]}</div><div style="width:{wf:.1f}%;background:{NAVY}">{br["flat"]}</div><div style="width:{wd:.1f}%;background:{DN}">{br["down"]}</div></div>
<div class="lg"><div><b class="up">{br["up"]} mã tăng</b><br>GT {vn(br["val_up"])} tỷ</div><div style="text-align:center"><b class="nv">{br["flat"]} đứng giá</b><br>GT {vn(br["val_flat"])} tỷ</div><div style="text-align:right"><b class="dn">{br["down"]} mã giảm</b><br>GT {vn(br["val_down"])} tỷ</div></div>'''))
    p.append(f'<div class="foot"><span>Nguyễn Hoài · 0396 336 096</span><small>Tham khảo, không phải khuyến nghị đầu tư</small></div>')
    return f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="page" style="gap:{16 if ver == "5" else 16}px">{"".join(p)}</div></body></html>'

async def render(d, out_png):
    import tempfile
    from playwright.async_api import async_playwright
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    tmp = os.path.join(tempfile.mkdtemp(), "lens.html")
    open(tmp, "w", encoding="utf-8").write(build(d))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        await pg.goto("file://" + tmp); await pg.wait_for_timeout(500)
        await pg.evaluate("document.fonts.ready")
        h = await pg.evaluate("document.querySelector('.page').scrollHeight")
        fam = await pg.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + f.weight)")
        await (await pg.query_selector(".page")).screenshot(path=out_png)
        await b.close()
    print(f"chiều cao nội dung {h}px (đích 1920); font nạp: {sorted(set(fam))}")
    if h > 1920:
        print("LỖI: nội dung tràn", h - 1920, "px, không dùng ảnh này"); sys.exit(2)
    return out_png

if __name__ == "__main__":
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    d["_logo"] = os.path.join(ROOT, "assets", "weha-logo.png")
    print(asyncio.run(render(d, sys.argv[2])))
