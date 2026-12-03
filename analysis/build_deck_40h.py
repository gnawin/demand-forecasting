"""Build the 40-hour demonstrator deck from the hackathon deck's template.

Usage: python3 -I build.py <hackathon_deck.html> <output.html>
Reuses the hackathon <style> block (TNO colours, logo, backgrounds) and navigation script.
All numbers are taken from docs/tables/result-*/ in the repository.
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()

head = t[: t.find("</style>")]
head = head.replace(
    "<title>Do standard gas profiles get the cold days right?</title>",
    "<title>What measured data adds to the standard gas profiles</title>",
)
bgs = re.findall(r'<section class="slide dark" style="(--bg:url\(\'data:[^"]+)"', t)
BG_TITLE, BG_MID, BG_WISH, BG_END = bgs[0], bgs[1], bgs[2], bgs[3]
GRAD = "--bg:linear-gradient(135deg,#002484,#123EB7 60%,#3369FF)"

EXTRA_CSS = """
/* additions for the 40-hour demonstrator deck */
.d h1{font-size:42px;max-width:1420px;line-height:1.12}
.d .kicker{font-size:19px;margin-bottom:10px}
.p{font-size:20px;line-height:1.45;color:#1E2638}
.p+.p{margin-top:12px}
.p b{color:var(--dark)}
.lead{font-size:23px;line-height:1.4;color:#1E2638;margin-top:18px;max-width:1420px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-top:24px;align-items:start}
.g64{display:grid;grid-template-columns:1.35fr 1fr;gap:40px;margin-top:22px;align-items:start}
.g46{display:grid;grid-template-columns:1fr 1.25fr;gap:40px;margin-top:22px;align-items:start}
.box{background:white;border-radius:18px;padding:20px 26px;box-shadow:0 10px 30px rgba(0,36,132,.08)}
.box h3{font-size:22px;color:var(--blue);margin-bottom:8px}
.box.o{border-left:8px solid var(--orange)} .box.b{border-left:8px solid var(--blue)}
.box ul{padding-left:22px} .box li{font-size:18.5px;line-height:1.38;margin:5px 0;color:#1E2638}
table.t{margin-top:0;font-size:19px} table.t th{font-size:17px} table.t td,table.t th{padding:9px 12px}
table.t td.l,table.t th.l{text-align:left}
.src{font-size:16px;color:#5A6478;line-height:1.4;margin-top:12px}
.k3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:18px}
.k4{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:22px}
.kp{background:white;border-radius:18px;padding:18px 22px;box-shadow:0 10px 30px rgba(0,36,132,.08);border-top:7px solid var(--c,var(--blue))}
.kp .v{font-family:"PP Object Sans Heavy","Segoe UI Black",sans-serif;font-size:50px;line-height:1;color:var(--c,var(--blue))}
.kp .l{font-size:18px;color:#3C465C;margin-top:8px;line-height:1.35}
.ai{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:22px}
.ai .kp{min-height:205px} .ai .kp b{display:block;font-size:22px;color:var(--dark);margin-bottom:8px}
.ai .kp span{font-size:17.5px;line-height:1.38;color:#3C465C}
.st{display:inline-block;font-size:15px;font-weight:800;letter-spacing:1px;text-transform:uppercase;border-radius:20px;padding:3px 12px;color:white;background:var(--blue)}
.st.o{background:var(--orange)} .st.g{background:#8A93A6}
.dark .lead{color:white;opacity:.95}
.dark .sub2{font-size:24px;line-height:1.4;margin-top:18px;max-width:1300px;opacity:.95}
.dark .big div{font-size:20px;max-width:400px;line-height:1.35}
.dark .big b{font-size:76px}
.app{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:26px}
.app .fl{min-height:290px;padding:24px} .app .fl b{font-size:25px;margin:8px 0 10px} .app .fl span{font-size:18.5px}
.fl3 .fl{min-height:300px} .fl3 .fl span{font-size:20px}
svg text{font-family:inherit}
.rc{display:flex;flex-direction:column;gap:14px;margin-top:22px}
.rr{display:grid;grid-template-columns:400px 1fr;gap:24px;align-items:center}
.rn2 b{display:block;font-size:22px;color:var(--dark)} .rn2 span{font-size:17px;color:#3C465C;line-height:1.3}
.rb{display:flex;gap:4px;height:74px}
.seg{border-radius:12px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:19px;font-weight:700;padding:0 12px;line-height:1.2}
.trow{display:grid;grid-template-columns:330px 1fr;gap:20px;align-items:center;margin-top:16px}
.tl{font-size:20px;line-height:1.35;color:#1E2638} .tl b{color:var(--dark);font-size:22px;display:block}
.tt{display:grid;grid-template-columns:repeat(11,1fr);gap:8px}
.yr2{height:64px;border-radius:12px;background:var(--blue);color:white;font-size:20px;font-weight:800;display:grid;place-items:center}
.yr2.hid{background:white;color:var(--orange);border:3px dashed var(--orange)}
.yr2.off{background:#DDE3F0;color:#8A93A6}
.steps4{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:22px}
.stp{background:white;border-radius:16px;padding:16px 20px;box-shadow:0 10px 30px rgba(0,36,132,.08);position:relative}
.stp .n{width:38px;height:38px;border-radius:50%;background:var(--blue);color:white;font-weight:800;font-size:20px;display:grid;place-items:center;margin-bottom:8px}
.steps4.col .stp::after{display:none}
.stp b{display:block;font-size:21px;color:var(--dark);margin-bottom:4px} .stp span{font-size:17.5px;line-height:1.38;color:#3C465C}
.stp:not(:last-child)::after{content:"\\2192";position:absolute;right:-17px;top:42%;font-size:22px;color:var(--orange);font-weight:800}
.d .legend{font-size:16.5px;gap:8px 20px;margin-top:6px}
.d .legend i{width:20px}
"""

# ---------------------------------------------------------------- data
OR, GR, BL, DK, INK, MUT = "#F57118", "#8A93A6", "#123EB7", "#002484", "#1E2638", "#5A6478"

YEARS_FWD = [2018, 2019, 2020, 2021, 2022, 2023]
PROFILE_ONLY = [17.3, 17.6, 18.3, 18.6, 20.1, 18.9]   # result-6/by_year, profile applied to all demand
OFFICIAL = [7.9, 8.3, 9.5, 9.4, 13.2, 9.8]            # result-9/by_year, best official reconstruction
LEARNED = [4.9, 4.2, 5.1, 5.9, 11.4, 6.3]             # result-9/by_year, 52-term model, all earlier years

SHARE = {2015: 63.7, 2016: 66.4, 2017: 65.6, 2018: 66.3, 2019: 65.2, 2020: 63.9, 2021: 65.1, 2022: 63.6, 2023: 59.5}
NORM = {2015: 179.0, 2016: 178.1, 2017: 181.5, 2018: 178.8, 2019: 177.1, 2020: 175.8, 2021: 170.1,
        2022: 147.0, 2023: 142.1, 2024: 145.0, 2025: 136.2}  # result-11, TWh at common weather


def txt(x, y, s, size=17, fill=MUT, anchor="middle", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def bar(x, y0, y1, w, fill, tip, delay=0.0, down=False):
    top, h = min(y0, y1), abs(y1 - y0)
    cls = "bar down" if down else "bar"
    return (f'<rect class="{cls}" x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{fill}" '
            f'style="animation-delay:{delay:.2f}s"><title>{tip}</title></rect>')


def grouped(series, labels, names, colors, W=860, H=430, ymax=22, step=5, unit="%"):
    L, R, T, B = 60, 10, 14, 44
    y = lambda v: H - B - v / ymax * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in range(0, ymax + 1, step):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, f"{v}{unit}", 16, MUT, "end"))
    gw = (W - L - R) / len(labels)
    n = len(series)
    bw = min(40, (gw - 26) / n - 2)
    for g, lab in enumerate(labels):
        x0 = L + g * gw + (gw - n * (bw + 2)) / 2
        for k, s in enumerate(series):
            x = x0 + k * (bw + 2)
            o.append(bar(x, y(0), y(s[g]), bw, colors[k], f"{lab} · {names[k]}: {s[g]:.1f}{unit}", 0.15 + 0.05 * g + 0.04 * k))
            o.append(txt(x + bw / 2, y(s[g]) - 6, f"{s[g]:.1f}", 14, INK, "middle", 600))
        o.append(txt(L + g * gw + gw / 2, H - B + 28, str(lab), 18, INK, "middle", 600))
    o.append("</svg>")
    return "".join(o)


def simple_bars(vals, labels, colors, W=640, H=380, ymax=12, step=2, unit="%", ref=None, ref_label="", dec=1):
    L, R, T, B = 60, 14, 16, 70
    y = lambda v: H - B - v / ymax * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in range(0, ymax + 1, step):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, f"{v}{unit}", 16, MUT, "end"))
    gw = (W - L - R) / len(vals)
    bw = min(90, gw * 0.56)
    for g, (v, lab) in enumerate(zip(vals, labels)):
        x = L + g * gw + (gw - bw) / 2
        o.append(bar(x, y(0), y(v), bw, colors[g], f"{lab[0]} {lab[1]}: {v:.{dec}f}{unit}", 0.2 + 0.12 * g))
        o.append(txt(x + bw / 2, y(v) - 8, f"{v:.{dec}f}{unit}", 19, INK, "middle", 700))
        o.append(txt(x + bw / 2, H - B + 26, lab[0], 17, INK, "middle", 600))
        o.append(txt(x + bw / 2, H - B + 48, lab[1], 15, MUT))
    if ref is not None:
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(ref):.1f}" y2="{y(ref):.1f}" stroke="{OR}" stroke-width="2.5" stroke-dasharray="8 6"/>')
        o.append(txt(W - R - 4, y(ref) - 8, ref_label, 16, "#C2530A", "end", 700))
    o.append("</svg>")
    return "".join(o)


def share_chart(W=760, H=330):
    L, R, T, B = 60, 10, 14, 40
    y = lambda v: H - B - v / 100 * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in (0, 25, 50, 75, 100):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, f"{v}%", 16, MUT, "end"))
    gw = (W - L - R) / len(SHARE)
    bw = gw * 0.62
    for g, (yr, s) in enumerate(SHARE.items()):
        x = L + g * gw + (gw - bw) / 2
        o.append(bar(x, y(0), y(s) + 1, bw, BL, f"{yr} · covered by standard profiles: {s:.1f}%", 0.15 + 0.05 * g))
        o.append(bar(x, y(s) - 1, y(100), bw, "#C9D1E3", f"{yr} · no standard profile: {100-s:.1f}%", 0.15 + 0.05 * g))
        o.append(txt(x + bw / 2, y(s) + 24, f"{s:.0f}%", 16, "white", "middle", 700))
        o.append(txt(x + bw / 2, H - B + 26, str(yr), 16, INK, "middle", 600))
    o.append("</svg>")
    return "".join(o)


def norm_chart(W=820, H=400):
    L, R, T, B = 60, 10, 20, 40
    ymax = 200
    y = lambda v: H - B - v / ymax * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in (0, 50, 100, 150, 200):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, str(v), 16, MUT, "end"))
    gw = (W - L - R) / len(NORM)
    bw = gw * 0.62
    for g, (yr, v) in enumerate(NORM.items()):
        x = L + g * gw + (gw - bw) / 2
        col = BL if yr <= 2021 else OR
        o.append(bar(x, y(0), y(v), bw, col, f"{yr}: {v:.1f} TWh at common weather", 0.15 + 0.05 * g))
        o.append(txt(x + bw / 2, y(v) - 7, f"{v:.0f}", 16, INK, "middle", 700))
        o.append(txt(x + bw / 2, H - B + 26, str(yr), 16, INK, "middle", 600))
    o.append("</svg>")
    return "".join(o)


def spell_chart(W=640, H=380):
    L, R, T, B = 60, 14, 40, 20
    ymin = -10
    y = lambda v: T + (v / ymin) * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in (0, -2, -4, -6, -8, -10):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, f"{v}%", 16, MUT, "end"))
    data = [("Feb–Mar 2018", [-1.1, -1.8, -7.6]), ("Feb 2021", [-2.5, -6.1, -8.9])]
    names = ["Linear regression", "Regression + trees", "Trees only"]
    cols = [BL, "#3369FF", OR]
    gw = (W - L - R) / 2
    bw = 70
    for g, (lab, vals) in enumerate(data):
        x0 = L + g * gw + (gw - 3 * (bw + 4)) / 2
        o.append(txt(L + g * gw + gw / 2, T - 16, lab, 18, INK, "middle", 700))
        for k, v in enumerate(vals):
            x = x0 + k * (bw + 4)
            o.append(bar(x, y(0), y(v), bw, cols[k], f"{lab} · {names[k]}: {v:.1f}%", 0.2 + 0.1 * (g * 3 + k), down=True))
            o.append(txt(x + bw / 2, y(v) + 22, f"{v:.1f}%", 17, INK, "middle", 700))
    o.append("</svg>")
    return "".join(o)


def legend(items):
    return '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in items) + "</div>"


ICON = {
    "search": '<circle cx="21" cy="21" r="12"/><path d="M30 30l11 11"/>',
    "bulb": '<path d="M18 40h12M17 30c-4-3-6-7-6-11a13 13 0 0126 0c0 4-2 8-6 11v4H17z"/>',
    "doc": '<path d="M12 6h16l8 8v28H12zM28 6v8h8M18 24h12M18 31h12"/>',
    "code": '<path d="M17 14L7 24l10 10M31 14l10 10-10 10M27 9l-6 30"/>',
    "check": '<circle cx="24" cy="24" r="18"/><path d="M15 24l7 7 12-14"/>',
    "teach": '<path d="M4 18l20-9 20 9-20 9zM12 22v10c6 5 18 5 24 0V22M44 18v12"/>',
    "chart": '<path d="M7 41h34M12 35V23M22 35V11M32 35V19M42 35V27"/>',
    "globe": '<circle cx="24" cy="24" r="18"/><path d="M6 24h36M24 6c8 8 8 28 0 36M24 6c-8 8-8 28 0 36"/>',
    "bolt": '<path d="M27 4L10 27h12l-3 17 19-25H26z"/>',
    "clock": '<circle cx="24" cy="24" r="18"/><path d="M24 13v11l8 5"/>',
    "model": '<rect x="6" y="8" width="36" height="26" rx="3"/><path d="M16 42h16M24 34v8M13 27l7-8 6 5 9-10"/>',
    "open": '<circle cx="24" cy="24" r="18"/><path d="M18 19a6 6 0 1110 5c-2 1.500-4 3-4 5M24 35v.5"/>',
    "use": '<path d="M6 34V14l18-8 18 8v20l-18 8zM6 14l18 8 18-8M24 22v20"/>',
}


def icon(name, stroke="#F57118", size=38):
    return (f'<svg viewBox="0 0 48 48" width="{size}" height="{size}" fill="none" stroke="{stroke}" stroke-width="3" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')



# measured daily demand vs temperature, 650 days sampled from 2015-2021 (data/processed/heat.parquet)
SCATTER = [[8.6,518],[14.0,202],[1.2,852],[9.4,553],[18.3,145],[4.5,963],[14.4,161],[6.8,857],[17.2,202],[2.8,1047],[15.4,186],[11.3,406],[10.2,381],[-3.0,1178],[7.5,769],[18.2,172],[6.1,703],[-0.9,1233],[15.3,381],[18.5,145],[15.0,178],[14.0,251],[13.7,214],[7.8,714],[16.9,184],[10.5,548],[7.0,687],[12.6,441],[12.9,390],[10.6,340],[9.3,430],[18.7,142],[19.0,177],[10.2,505],[5.1,672],[16.5,232],[7.5,799],[10.3,496],[8.3,261],[14.8,219],[1.4,1056],[19.7,194],[17.5,164],[6.8,796],[20.6,185],[19.1,172],[11.8,491],[4.6,792],[15.4,180],[5.3,897],[6.8,515],[11.6,333],[3.9,699],[20.3,132],[13.8,239],[5.2,971],[10.2,383],[10.3,494],[10.3,589],[4.2,820],[8.4,378],[9.4,434],[9.6,467],[9.7,550],[8.4,657],[17.9,197],[0.6,943],[8.5,463],[17.6,167],[18.9,214],[5.6,761],[16.7,161],[8.4,657],[10.9,299],[17.1,171],[5.7,893],[21.3,139],[7.0,665],[7.3,773],[14.0,189],[6.0,803],[3.9,758],[12.3,357],[17.5,170],[-5.5,1425],[4.4,792],[11.1,217],[8.1,403],[4.9,822],[16.5,228],[17.5,209],[8.1,480],[17.8,217],[17.9,164],[2.1,1022],[20.6,139],[1.2,968],[13.1,234],[18.7,166],[14.8,189],[9.0,755],[12.0,387],[16.1,295],[17.0,187],[18.1,153],[17.4,190],[12.5,366],[14.2,216],[17.8,179],[11.7,390],[12.3,322],[10.6,399],[7.3,634],[14.7,220],[-2.3,1289],[19.1,190],[1.8,984],[17.0,143],[12.1,283],[8.2,503],[17.8,170],[12.3,341],[4.8,887],[14.0,272],[8.3,547],[21.8,175],[14.5,245],[12.1,380],[12.6,434],[16.5,190],[16.6,154],[19.3,179],[10.1,392],[10.5,308],[12.6,489],[9.9,688],[14.6,258],[8.4,665],[18.4,176],[19.9,166],[2.9,1030],[6.6,734],[11.6,368],[9.2,494],[13.3,255],[14.9,227],[-1.0,1056],[10.4,333],[7.2,863],[6.2,808],[7.3,492],[8.3,574],[21.6,161],[13.6,231],[12.8,237],[8.0,815],[19.8,146],[13.1,435],[9.1,483],[14.5,212],[7.8,609],[5.4,802],[6.1,671],[5.1,809],[22.5,144],[9.0,449],[8.1,609],[5.3,852],[17.5,237],[1.6,1041],[8.2,650],[14.4,166],[14.9,144],[16.3,152],[16.3,186],[14.7,221],[10.3,318],[14.2,217],[6.0,636],[15.1,231],[19.5,196],[-2.1,1252],[19.3,174],[15.0,209],[0.8,1087],[24.6,157],[11.1,508],[8.6,409],[9.7,464],[18.2,198],[18.0,170],[2.0,988],[1.8,859],[17.2,139],[2.9,944],[5.3,797],[4.4,699],[13.4,339],[20.8,152],[3.6,900],[16.5,197],[2.9,841],[11.9,482],[3.9,1028],[17.7,179],[7.8,564],[4.3,1079],[2.0,891],[16.1,145],[18.3,203],[0.4,1049],[16.9,213],[3.5,778],[20.4,172],[7.3,753],[14.4,297],[16.4,154],[6.8,718],[15.3,250],[18.1,177],[14.1,235],[4.6,976],[7.8,455],[15.3,195],[9.5,526],[7.5,875],[6.8,769],[6.9,626],[9.6,368],[12.9,353],[16.2,222],[8.8,660],[15.6,196],[18.7,189],[7.8,416],[16.9,185],[17.0,217],[4.0,891],[8.4,791],[7.1,770],[11.3,422],[17.3,196],[19.8,168],[5.3,839],[14.8,258],[6.3,848],[7.8,537],[14.9,277],[6.0,605],[18.0,247],[7.5,725],[14.7,211],[7.5,825],[20.8,179],[8.6,473],[8.1,531],[5.3,764],[8.5,496],[17.2,190],[6.0,807],[5.7,763],[4.5,870],[9.2,425],[14.5,199],[11.8,268],[2.7,1002],[16.3,143],[15.4,217],[6.5,571],[20.3,173],[9.4,483],[6.5,863],[3.6,1122],[6.7,813],[13.5,310],[9.8,477],[7.8,562],[4.5,771],[1.9,936],[18.3,180],[-2.2,1256],[19.5,209],[13.8,298],[4.9,786],[15.0,190],[18.1,169],[8.0,644],[3.1,705],[18.4,201],[14.1,415],[3.4,805],[19.3,147],[15.0,187],[16.6,183],[10.4,530],[13.6,342],[18.6,170],[2.5,965],[5.6,708],[25.2,132],[13.4,297],[20.2,152],[4.9,800],[8.6,489],[17.5,132],[2.3,948],[12.9,262],[6.9,557],[19.8,165],[2.3,919],[23.1,144],[8.5,581],[19.8,183],[18.0,193],[5.6,946],[13.7,231],[20.9,139],[17.5,207],[15.2,176],[15.3,220],[11.1,358],[8.9,641],[11.1,345],[7.9,447],[17.2,198],[5.1,838],[6.2,822],[17.1,184],[9.6,326],[4.6,811],[14.1,212],[18.7,167],[3.3,843],[11.5,336],[18.9,185],[13.5,360],[20.0,128],[15.1,207],[5.4,806],[3.4,978],[10.3,675],[10.4,566],[6.7,755],[17.5,186],[11.2,390],[18.7,144],[18.5,190],[18.5,171],[13.8,356],[14.9,224],[2.0,890],[9.8,370],[20.3,131],[-4.1,1405],[12.2,446],[16.1,173],[8.6,645],[18.8,141],[7.7,476],[14.5,284],[6.5,665],[5.7,614],[6.9,823],[19.3,161],[19.2,173],[15.5,215],[8.0,568],[14.5,257],[6.8,717],[14.3,207],[7.8,815],[4.4,1075],[12.3,388],[5.8,716],[13.4,373],[7.6,799],[11.9,369],[11.0,344],[11.1,428],[18.3,146],[4.5,815],[19.1,169],[9.5,681],[9.5,630],[18.1,188],[1.1,955],[13.2,250],[3.0,879],[-1.2,1313],[3.5,922],[0.7,1120],[9.2,620],[17.2,178],[3.8,917],[4.9,876],[3.8,845],[7.7,511],[26.8,112],[2.4,916],[15.3,182],[15.2,174],[6.2,519],[5.5,826],[9.8,359],[12.1,251],[4.6,768],[6.9,773],[13.6,294],[2.1,1019],[13.3,365],[8.4,603],[20.6,154],[16.1,146],[23.7,163],[10.0,453],[19.2,173],[18.0,189],[7.7,537],[8.2,780],[6.2,578],[19.5,135],[13.4,263],[5.8,758],[12.8,305],[13.2,231],[2.0,950],[11.7,366],[15.5,215],[8.4,472],[5.0,950],[10.6,375],[10.8,545],[6.0,670],[17.3,192],[6.1,807],[7.6,787],[10.6,709],[15.9,267],[10.8,344],[18.4,177],[14.8,294],[0.9,1036],[2.5,1052],[4.9,910],[7.9,665],[12.2,439],[22.0,157],[8.6,433],[7.9,446],[0.9,1092],[7.5,801],[4.9,918],[21.2,143],[5.9,806],[6.4,782],[18.9,129],[1.6,822],[17.3,142],[6.2,615],[10.1,592],[19.7,180],[6.4,662],[15.5,202],[12.4,235],[17.8,159],[10.4,560],[15.5,176],[8.8,730],[8.1,581],[20.8,177],[17.6,237],[8.0,678],[21.5,177],[11.0,459],[9.7,656],[18.8,201],[6.8,700],[1.6,1084],[8.9,741],[4.4,706],[2.1,1016],[16.4,188],[10.6,455],[2.5,1048],[4.5,724],[11.3,365],[6.9,612],[4.3,710],[9.3,520],[17.1,205],[5.9,713],[6.3,673],[9.4,679],[6.6,885],[22.9,159],[1.9,1082],[14.8,239],[14.1,222],[7.5,716],[7.2,702],[4.3,956],[4.0,904],[19.4,161],[10.2,621],[22.6,144],[19.3,146],[2.3,852],[6.8,705],[9.5,596],[18.5,194],[18.3,188],[14.2,208],[12.7,289],[12.5,214],[20.5,196],[1.8,995],[9.3,528],[8.2,559],[16.0,221],[15.3,168],[11.6,339],[10.7,456],[17.6,185],[-1.5,1338],[11.5,357],[17.2,160],[10.8,389],[9.0,550],[12.5,269],[10.2,398],[12.7,480],[13.5,322],[11.5,416],[22.8,160],[6.8,790],[6.2,723],[7.1,524],[16.8,196],[17.4,193],[9.1,600],[5.4,723],[7.5,797],[16.6,206],[12.3,227],[11.4,349],[5.5,901],[7.5,689],[9.6,606],[4.3,823],[10.1,299],[15.5,160],[6.4,813],[1.4,985],[15.9,318],[9.5,328],[15.0,187],[20.3,151],[14.2,275],[12.8,321],[0.1,1089],[12.4,255],[19.0,174],[8.0,569],[5.8,755],[-3.2,1364],[16.7,196],[6.0,899],[13.8,254],[15.8,192],[15.3,288],[8.9,558],[7.9,800],[21.8,118],[-1.2,1285],[15.7,214],[15.0,306],[19.8,167],[18.2,168],[5.6,722],[16.3,205],[11.8,408],[20.2,194],[15.6,174],[10.6,363],[3.0,914],[4.6,751],[10.5,460],[21.2,134],[6.2,893],[19.9,175],[4.5,902],[19.4,140],[10.2,611],[5.9,704],[16.7,181],[9.2,459],[10.9,278],[15.5,200],[14.1,239],[2.1,983],[16.3,184],[3.7,1018],[6.8,518],[-0.0,1206],[16.9,195],[5.4,703],[2.8,1163],[7.1,693],[17.7,187],[22.4,115],[16.7,185],[6.3,602],[6.5,858],[7.2,750],[-1.8,1249],[5.5,912],[13.5,191],[9.0,498],[12.9,234],[7.2,505],[9.0,463],[11.8,357],[7.1,695],[8.2,615],[4.4,850],[8.8,405],[8.6,702],[7.7,597],[8.3,623],[8.5,848],[11.5,485],[11.0,474],[2.0,997],[19.5,178],[16.6,219],[8.9,624],[4.8,926],[8.8,695],[1.8,1070],[5.5,773],[7.3,631],[1.2,1072],[16.7,219],[15.7,198],[20.4,128],[7.5,696],[13.7,205],[8.6,635],[18.0,143],[13.6,216]]
HINGE_A, HINGE_B = 175.1, 60.48   # single-term illustration: demand = A + B * max(0, 15.5 - T)


def scatter_chart(W=760, H=440):
    L, R, T, B = 70, 16, 16, 52
    x = lambda t: L + (t + 8) / 38 * (W - L - R)
    y = lambda v: H - B - v / 1700 * (H - B - T)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    for v in (0, 500, 1000, 1500):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#D5DBEA"/>')
        o.append(txt(L - 10, y(v) + 6, f"{v:,}", 16, MUT, "end"))
    for t in (-5, 0, 5, 10, 15, 20, 25, 30):
        o.append(txt(x(t), H - B + 24, f"{t}", 16, MUT))
    o.append(txt((L + W - R) / 2, H - 6, "Mean temperature of the day (&deg;C)", 16, MUT))
    o.append(f'<text transform="translate(18,{(T+H-B)/2:.0f}) rotate(-90)" font-size="16" fill="{MUT}" text-anchor="middle">Measured demand (GWh per day)</text>')
    o.append("".join(f'<circle cx="{x(t):.1f}" cy="{y(v):.1f}" r="3" fill="{BL}" fill-opacity=".28"/>' for t, v in SCATTER))
    o.append(f'<line x1="{x(15.5):.1f}" x2="{x(15.5):.1f}" y1="{T}" y2="{H-B}" stroke="{MUT}" stroke-dasharray="5 5"/>')
    o.append(txt(x(15.5) + 8, T + 16, "heating threshold 15.5 &deg;C", 15, MUT, "start"))
    hy = lambda t: HINGE_A + HINGE_B * max(0.0, 15.5 - t)
    o.append(f'<path class="draw" pathLength="1" d="M{x(-7):.1f},{y(hy(-7)):.1f} L{x(15.5):.1f},{y(hy(15.5)):.1f} L{x(30):.1f},{y(hy(30)):.1f}" fill="none" stroke="{OR}" stroke-width="4" stroke-linejoin="round"/>')
    o.append(txt(x(23), y(HINGE_A) - 14, "base demand", 16, "#C2530A", "middle", 700))
    o.append(txt(x(3.5), y(1400), "about 60 GWh per day more", 16, "#C2530A", "start", 700))
    o.append(txt(x(3.5), y(1400) + 20, "for each degree colder", 16, "#C2530A", "start", 700))
    o.append("</svg>")
    return "".join(o)


def extrap_chart(W=640, H=230):
    L, R, T, B = 16, 16, 30, 34
    x0, x1 = L, W - R
    cut = L + 0.36 * (x1 - x0)                       # coldest day in the training data
    yl = lambda x: T + 14 + (x - x0) / (x1 - x0) * (H - B - T - 22)   # true response: higher demand when colder (left)
    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img">']
    o.append(f'<rect x="{x0}" y="{T}" width="{cut-x0:.1f}" height="{H-B-T}" fill="#FDE9DB"/>')
    o.append(txt((x0 + cut) / 2, T - 10, "colder than any training day", 15, "#C2530A", "middle", 700))
    o.append(txt((cut + x1) / 2, T - 10, "range seen in training", 15, MUT, "middle", 600))
    o.append(f'<line x1="{x0}" x2="{x1}" y1="{H-B}" y2="{H-B}" stroke="#8A93A6"/>')
    o.append(txt(x0, H - 10, "&larr; colder", 15, MUT, "start"))
    o.append(txt(x1, H - 10, "warmer &rarr;", 15, MUT, "end"))
    o.append(f'<line x1="{x0}" y1="{yl(x0):.1f}" x2="{x1}" y2="{yl(x1):.1f}" stroke="{BL}" stroke-width="4"/>')
    steps, n = [], 6
    for k in range(n):
        xa = cut + k * (x1 - cut) / n
        xb = cut + (k + 1) * (x1 - cut) / n
        ym = yl((xa + xb) / 2)
        steps.append((xa, xb, ym))
    d = f"M{x0},{steps[0][2]:.1f} L{steps[0][1]:.1f},{steps[0][2]:.1f}"
    for xa, xb, ym in steps[1:]:
        d += f" L{xa:.1f},{ym:.1f} L{xb:.1f},{ym:.1f}"
    o.append(f'<path d="{d}" fill="none" stroke="{OR}" stroke-width="4" stroke-linejoin="round"/>')
    o.append(txt(x1, T + 18, "demand", 15, MUT, "end"))
    o.append(txt(x0 + 70, yl(x0 + 70) - 12, "linear model", 16, BL, "start", 700))
    o.append(txt(x0 + 12, steps[0][2] + 24, "tree model stays flat", 16, "#C2530A", "start", 700))
    o.append("</svg>")
    return "".join(o)


def blocks(rows):
    out = ['<div class="rc">']
    for name, parts, note in rows:
        segs = "".join(f'<div class="seg" style="flex:{w};background:{c};color:{fc}">{t}</div>' for w, c, fc, t in parts)
        out.append(f'<div class="rr rise"><div class="rn2"><b>{name}</b><span>{note}</span></div><div class="rb">{segs}</div></div>')
    out.append("</div>")
    return "".join(out)


def tiles(hidden, train, label):
    cells = []
    for yr in range(2015, 2026):
        cls = "yr2 hid" if yr == hidden else ("yr2" if yr in train else "yr2 off")
        cells.append(f'<div class="{cls}">{yr}</div>')
    return f'<div class="trow"><div class="tl">{label}</div><div class="tt">{"".join(cells)}</div></div>'


LOGO = '<span class="logo"></span>'
S = []

# 1 ---------------------------------------------------------------- title
S.append(f"""<section class="slide dark" style="{BG_TITLE}">
<div style="margin-top:140px"><div class="kicker light">Machine learning in energy system modelling &middot; TES demonstrator</div>
<h1 class="white" style="font-size:76px;max-width:1100px">Can machine learning improve energy demand profiles?</h1>
<div class="sub" style="max-width:1000px">A demonstration on gas demand in the Dutch regional grids</div></div>
<div class="names">Ni Wang &middot; TNO &middot; December 2026</div>{LOGO}</section>""")

# 1b ---------------------------------------------------------------- why
S.append(f"""<section class="slide dark" style="{GRAD}"><div class="kicker light">Why it matters</div>
<h1 class="white" style="font-size:54px;max-width:1300px">Energy system models depend on knowing when energy is needed</h1>
<div class="sub2" style="max-width:1320px">A scenario states how much energy is demanded in a year. The demand profile states when: on which days and in which hours. Because the coldest weeks determine how much capacity and storage a system requires, the profile influences the outcome of the model, yet it is usually taken as a given input.</div>
<div class="big" style="margin-top:46px">
<div class="rise" style="animation-delay:.3s"><b>10&times;</b>more gas is used on the coldest day of a year than on a day in July.</div>
<div class="rise" style="animation-delay:.5s"><b>11</b>years of measured daily demand are publicly available for the Dutch regional grids.</div>
<div class="rise" style="animation-delay:.7s"><b>?</b>How well do the profiles in use describe what was actually measured, and can learning from the measurements do better?</div>
</div>
<div class="sub2 rise" style="animation-delay:.9s;max-width:1320px">Gas demand for heating was chosen as the test case because an official profile, public measurements and public weather data all exist for it. The question itself applies to every demand profile.</div>{LOGO}</section>""")

# 1c ---------------------------------------------------------------- already ML
S.append(f"""<section class="slide light d"><div class="kicker">The starting point</div>
<h1>The standard profiles are already learned from data; this work takes the next step</h1>
<p class="lead">The official Dutch standard gas profile is a regression: for every hour, three parameters describe how demand responds to temperature, and they are re-estimated each year from past allocation data. Learning demand from data is therefore established practice. The question is not whether to use machine learning, but how much better it can be made.</p>
<div class="g2"><div class="box"><table class="t"><tr><th class="l"></th><th class="l">Official standard profile</th><th class="l">This work</th></tr>
<tr><td class="l"><b>Learned from</b></td><td class="l">allocation data of households and small businesses</td><td class="l">measured demand of the entire regional grids</td></tr>
<tr><td class="l"><b>Age of the data</b></td><td class="l">two to four years</td><td class="l">up to the preceding year</td></tr>
<tr><td class="l"><b>Information used</b></td><td class="l">one effective temperature, which combines temperature, wind and sun</td><td class="l">the same weather variables, plus calendar, curvature and interactions</td></tr>
<tr><td class="l"><b>Demand covered</b></td><td class="l">about two thirds</td><td class="l">all</td></tr>
<tr><td class="l"><b>Purpose</b></td><td class="l">allocating gas volumes to suppliers</td><td class="l">a demand profile for energy system models</td></tr></table></div>
<div><div class="k3" style="grid-template-columns:1fr;margin-top:0;gap:16px">
<div class="kp rise" style="animation-delay:.2s"><div class="l" style="font-size:20px;margin-top:0"><b style="color:var(--dark)">Same principle.</b> Both approaches estimate the response of demand to weather from observed data, and both are transparent regressions.</div></div>
<div class="kp rise" style="animation-delay:.35s"><div class="l" style="font-size:20px;margin-top:0"><b style="color:var(--dark)">Different purpose.</b> The official profile was designed for allocating gas volumes and is not intended to describe total demand. Using it as a demand profile takes it outside its scope.</div></div>
<div class="kp rise" style="--c:var(--orange);animation-delay:.5s"><div class="l" style="font-size:20px;margin-top:0"><b style="color:var(--dark)">The upgrade.</b> Learning directly from measured total demand, with recent data and more information, is examined here and compared with the best that the official material allows.</div></div></div></div></div>{LOGO}</section>""")

# 2 ---------------------------------------------------------------- hackathon recap
S.append(f"""<section class="slide light d"><div class="kicker">Previous step &middot; AI hackathon</div>
<h1>The hackathon gave a first signal and left four questions open</h1>
<div class="g46"><div>
<p class="p">In a two-day AI hackathon (2&ndash;3 November 2026, with Thije Teunis), the official standard gas profile was compared with eleven years of measured daily demand. Each year was reconstructed without using its own measurements and then compared with what had actually been measured.</p>
<div class="k3" style="grid-template-columns:1fr 1fr"><div class="kp rise" style="--c:var(--orange);animation-delay:.2s"><div class="v">+12%</div><div class="l">overestimate of the coldest week by the official profile, in each of the 11 years</div></div>
<div class="kp rise" style="animation-delay:.35s"><div class="v">&minus;3%</div><div class="l">deviation of a regression learned from the measured data, in the same weeks</div></div></div>
<p class="p" style="margin-top:16px">The official profile was too high in the coldest week of every year, whereas a simple model learned from the measurements was close. Two days were not sufficient to establish why, and the hackathon closed with four open questions. The present work begins with the first of them.</p>
</div><div class="box"><table class="t"><tr><th class="l">Open question after the hackathon</th><th class="l">Status after 40 hours</th></tr>
<tr><td class="l"><b>Profile or scope?</b><br>How much of the overestimate is due to the profile itself?</td><td class="l"><span class="st">answered</span><br>It is scope: the profiles cover about two thirds of the measured demand.</td></tr>
<tr><td class="l"><b>Can it handle extreme winters?</b><br>One method could not go below the coldest day it had seen.</td><td class="l"><span class="st">addressed</span><br>A linear component is required; the evidence rests on two cold spells.</td></tr>
<tr><td class="l"><b>Does it work for electricity?</b></td><td class="l"><span class="st g">open</span><br>Not investigated; listed as an application.</td></tr>
<tr><td class="l"><b>Can physics and data be combined?</b><br>(WPG heat model)</td><td class="l"><span class="st g">open</span><br>Not investigated.</td></tr></table></div></div>{LOGO}</section>""")

# 3 ---------------------------------------------------------------- headline
S.append(f"""<section class="slide dark" style="{GRAD}"><div class="kicker light">Main result</div>
<h1 class="white" style="font-size:50px;max-width:1380px">A model learned from measured demand describes the regional grids more accurately than any reconstruction from official material</h1>
<div class="big" style="margin-top:44px">
<div class="rise" style="animation-delay:.3s"><b>&#8532;</b>of regional-grid gas demand is covered by the official standard profiles. The remaining third has no usable profile.</div>
<div class="rise" style="animation-delay:.5s"><b>6.3<small>%</small></b>daily error of the learned model, against 9.7% for the best reconstruction from official material and 18.5% for the standard profile applied to all demand.</div>
<div class="rise" style="animation-delay:.7s"><b>6<small> of 6</small></b>years in which the learned model was more accurate, when each year was predicted from earlier years only (2018&ndash;2023).</div>
</div>
<div class="sub2 rise" style="animation-delay:.9s">The model requires only measured daily demand and weather. Its additional accuracy originates in the third of demand that the official profiles do not describe.</div>{LOGO}</section>""")


# M1 ---------------------------------------------------------------- method: learning a response
S.append(f"""<section class="slide light d"><div class="kicker">Method &middot; 1 of 3</div>
<h1>The principle: learning how demand responds to weather</h1>
<div class="g64"><div><div class="panel" style="padding:14px 18px">{scatter_chart()}</div>
<div class="src">Each dot is one measured day (650 days sampled from 2015&ndash;2021). The orange line is the simplest possible model, with a base level and one slope; it is shown for illustration only.</div></div>
<div><div class="steps4 col" style="grid-template-columns:1fr;gap:14px;margin-top:0">
<div class="stp rise" style="animation-delay:.2s"><div class="n">1</div><b>Observe</b><span>Past days provide pairs of weather and measured demand.</span></div>
<div class="stp rise" style="animation-delay:.35s"><div class="n">2</div><b>Learn</b><span>A regression estimates the base demand and the additional demand per degree of cold, and then the effects of wind, sun and calendar.</span></div>
<div class="stp rise" style="animation-delay:.5s"><div class="n">3</div><b>Apply</b><span>Given the weather of any year, the model produces a demand value for every day of that year.</span></div></div>
<p class="p" style="margin-top:14px">The official profile and the model of this work both follow this principle. They differ in the data from which they learn and in the number of effects they represent.</p></div></div>{LOGO}</section>""")

# M2 ---------------------------------------------------------------- method: what is compared
P_OR, P_GR, P_BL = (OR, "white"), (GR, "white"), (BL, "white")
S.append(f"""<section class="slide light d"><div class="kicker">Method &middot; 2 of 3</div>
<h1>What is compared: four ways to describe total regional-grid demand</h1>
<p class="lead">Regional-grid demand consists of two parts: about two thirds from households and small businesses, for which an official profile exists, and about one third from larger metered users, for which none exists. The approaches differ in how each part is described.</p>
<div class="rr" style="margin-top:20px"><div></div><div class="rb" style="height:34px"><div class="seg" style="flex:66;background:none;color:#3C465C;font-size:17px">households and small businesses &middot; about two thirds</div><div class="seg" style="flex:34;background:none;color:#3C465C;font-size:17px">larger users &middot; about one third</div></div></div>
{blocks([
 ("Standard profile only", [(100, OR, "white", "official profile, applied to all demand")], "The practice examined in the hackathon."),
 ("Best official reconstruction", [(66, OR, "white", "official profile"), (34, GR, "white", "publisher&rsquo;s curve for large users")], "The strongest reference that official material allows."),
 ("Official profile + learning", [(66, OR, "white", "official profile"), (34, BL, "white", "learned from measurements")], "Isolates where the gain arises."),
 ("Learned", [(100, BL, "white", "learned from measured total demand")], "The approach of this work."),
])}
<div class="src" style="margin-top:16px">None of the official approaches is fitted to measured demand. The two-thirds share is taken from the allocated volumes in the publisher&rsquo;s annual reports.</div>{LOGO}</section>""")

# M3 ---------------------------------------------------------------- method: how it is tested
S.append(f"""<section class="slide light d"><div class="kicker">Method &middot; 3 of 3</div>
<h1>How it is tested: every year is predicted without its own measurements</h1>
{tiles(2021, range(2015, 2021), "<b>Forward test</b>Only earlier years are used for learning. This is the main test.")}
{tiles(2021, [y for y in range(2015, 2026) if y != 2021], "<b>Leave-one-year-out test</b>All other years are used for learning. More years can be tested.")}
<div class="legend" style="margin-top:12px;margin-left:350px"><span><i style="background:{BL}"></i>used for learning</span><span><i style="background:white;border:2px dashed {OR}"></i>predicted and then compared with its measurements (2021 as an example)</span><span><i style="background:#DDE3F0"></i>not used</span></div>
<div class="steps4">
<div class="stp rise" style="animation-delay:.2s"><div class="n">1</div><b>Predict</b><span>The model receives the weather and calendar of the withheld year and produces a value for each day.</span></div>
<div class="stp rise" style="animation-delay:.35s"><div class="n">2</div><b>Scale</b><span>Every method is scaled to the measured annual total, so that only the distribution over the days is compared.</span></div>
<div class="stp rise" style="animation-delay:.5s"><div class="n">3</div><b>Compare</b><span>The reconstructed days are compared with the measured days of that year.</span></div>
<div class="stp rise" style="animation-delay:.65s"><div class="n">4</div><b>Summarise</b><span>The daily error is the typical deviation on a day, expressed as a percentage of the mean daily demand.</span></div></div>
<div class="src" style="margin-top:14px">A check in which the measured days of the predicted year were shuffled left every prediction unchanged; the predictions therefore depend on that year only through its annual total.</div>{LOGO}</section>""")

# 4 ---------------------------------------------------------------- scope
S.append(f"""<section class="slide light d"><div class="kicker">Finding 1 &middot; scope</div>
<h1>The official standard profiles cover about two thirds of regional-grid demand</h1>
<div class="g64"><div><div class="panel" style="padding:16px 20px">{share_chart()}
{legend([("Households and small businesses (standard profiles G1A, G2)", BL), ("Larger, metered users on the regional grids (no standard profile)", "#C9D1E3")])}</div>
<div class="src">Share = gas volume allocated to profile users (annual reports of the profile publisher) divided by measured regional-grid demand (JRC ENaGaD, column DIS). The 2023 value is taken from the first publication of that year and may be revised.</div></div>
<div><p class="p">The measured series contains all gas delivered through the regional grids. Standard profiles exist only for users without real-time metering. Larger users are allocated on the basis of their own measurements and therefore need no profile. Power plants and large industry are connected directly to the transmission grid and are not part of the series.</p>
<div class="box o" style="margin-top:16px"><h3>Consequence for the hackathon result</h3>
<p class="p">When the profile is applied to all regional-grid demand, the coldest week is overestimated by <b>12.3%</b>. When the uncovered third is instead assumed to be constant, the coldest week is underestimated by <b>13.1%</b>.</p>
<p class="p">The sign of the error is thus determined by the assumption made for the uncovered third, and not by the quality of the profile. The hackathon figure of +12% is hereby corrected.</p></div></div></div>{LOGO}</section>""")

# 5 ---------------------------------------------------------------- comparison
S.append(f"""<section class="slide light d"><div class="kicker">Finding 2 &middot; accuracy</div>
<h1>Learning from measured demand reduced the daily error in every year</h1>
<div class="g64"><div><div class="panel" style="padding:16px 20px">{grouped([PROFILE_ONLY, OFFICIAL, LEARNED], YEARS_FWD, ["Standard profile applied to all demand", "Best reconstruction from official material", "Learned from measured demand"], [OR, GR, BL])}
{legend([("Standard profile applied to all demand", OR), ("Best reconstruction from official material", GR), ("Learned from measured demand", BL)])}</div>
<div class="src">Daily error = root-mean-square deviation between reconstructed and measured daily demand, relative to the mean daily demand of the year. Every method receives the actual weather and the measured annual total of the predicted year; the comparison therefore concerns the distribution of a known annual volume over the days.</div></div>
<div><div class="k3" style="margin-top:0"><div class="kp" style="--c:var(--orange)"><div class="v">18.5%</div><div class="l">standard profile applied to all demand</div></div>
<div class="kp" style="--c:#8A93A6"><div class="v">9.7%</div><div class="l">best official reconstruction</div></div>
<div class="kp"><div class="v">6.3%</div><div class="l">learned from measured demand</div></div></div>
<p class="p" style="margin-top:16px"><b>Forward test.</b> Each year from 2018 to 2023 was predicted by a model trained exclusively on earlier years. A second test, in which each year was predicted from all other years (2016&ndash;2023), gave the same ranking: 17.9%, 9.3% and 6.1%, with the learned model ahead in 8 of 8 years.</p>
<p class="p"><b>Best official reconstruction.</b> The standard profiles are used for the two thirds they cover, and the publisher&rsquo;s curve for large metered users is used for the remainder. No step is fitted to measured demand.</p>
<p class="p"><b>Coldest week.</b> The mean absolute deviation in the coldest week of each year was 3.1% for the official reconstruction and 1.5% for the learned model. With six years, this is reported as an observation only.</p>
<p class="p">All three methods were least accurate in 2022, the first year of the demand reduction shown later.</p></div></div>{LOGO}</section>""")

# 6 ---------------------------------------------------------------- where the gain is
S.append(f"""<section class="slide light d"><div class="kicker">Finding 2 &middot; interpretation</div>
<h1>The gain originates in the third of demand that has no profile</h1>
<div class="g2"><div class="box"><h3>Five ways to reconstruct regional-grid demand (2016&ndash;2023, each year predicted from all other years)</h3>
<table class="t"><tr><th class="l">Covered two thirds</th><th class="l">Remaining third</th><th>Daily error</th><th>Coldest week</th></tr>
<tr><td class="l" colspan="2">Standard profile applied to all demand</td><td>17.9%</td><td>+12.3%</td></tr>
<tr><td class="l">Standard profile</td><td class="l">Constant</td><td>15.0%</td><td>&minus;13.1%</td></tr>
<tr><td class="l">Standard profile</td><td class="l">Publisher&rsquo;s curve for large users</td><td>9.3%</td><td>+1.2%</td></tr>
<tr class="hl"><td class="l">Standard profile</td><td class="l">Learned</td><td>5.9%</td><td>&minus;0.7%</td></tr>
<tr class="hl"><td class="l" colspan="2">Learned for all demand</td><td>6.1%</td><td>&minus;1.4%</td></tr></table>
<p class="p" style="margin-top:14px">The last two rows are almost identical. Within their own scope, the standard profiles are therefore as accurate as the learned model; the difference arises entirely in the uncovered third.</p></div>
<div><div class="box b"><h3>What each approach requires</h3>
<table class="t"><tr><th class="l"></th><th class="l">Official reconstruction</th><th class="l">Learned model</th></tr>
<tr><td class="l">Measured daily demand</td><td class="l">not used for the shape</td><td class="l">about three years</td></tr>
<tr><td class="l">Weather</td><td class="l">yes, in the publisher&rsquo;s formula</td><td class="l">yes</td></tr>
<tr><td class="l">Yearly profile parameters</td><td class="l">yes</td><td class="l">no</td></tr>
<tr><td class="l">Allocated volumes from annual reports</td><td class="l">yes</td><td class="l">no</td></tr>
<tr><td class="l">Curve for large users</td><td class="l">yes</td><td class="l">no</td></tr>
<tr><td class="l">Delineation of scope</td><td class="l">yes</td><td class="l">not needed</td></tr></table></div>
<p class="p" style="margin-top:14px"><b>Amount of data.</b> In the forward test, training on the three preceding years gave an error of 6.7%, against 6.3% with all earlier years. A single year was not sufficient: 2023 predicted from 2022 alone gave 12.5%, which is worse than the official reconstruction (9.8%).</p>
<p class="p"><b>Robustness.</b> When the assumed share of profile users was varied from 56% to 81%, the error of the official reconstruction remained between 8.5% and 12.7%.</p></div></div>{LOGO}</section>""")

# 7 ---------------------------------------------------------------- model
ladder = simple_bars([10.4, 8.2, 6.3], [("7 terms", "weather, weekend"), ("24 terms", "+ month, heating-day sun"), ("52 terms", "+ curvature, interactions")],
                     [GR, "#3369FF", BL], ref=9.7, ref_label="best official reconstruction 9.7%")
S.append(f"""<section class="slide light d"><div class="kicker">Finding 3 &middot; the model</div>
<h1>The accuracy derives from a few physically interpretable terms</h1>
<div class="g46"><div><div class="panel" style="padding:16px 20px">{ladder}</div>
<div class="src">Daily error in the forward test, 2018&ndash;2023. All three models are ridge regressions on standardised inputs with the same data, target and evaluation; they differ only in their input terms.</div>
<p class="p" style="margin-top:10px">The smallest model does not outperform the official reconstruction. The advantage of learning therefore depends on an adequate model, and adequacy here means that the model is informed about the time of year.</p></div>
<div><div class="box"><table class="t"><tr><th class="l">Information added</th><th class="l">Interpretation</th><th>Gain</th></tr>
<tr><td class="l">Month of the year</td><td class="l">At identical weather, demand in January exceeds demand in April.</td><td>0.8&ndash;1.6</td></tr>
<tr><td class="l">Solar radiation on heating days</td><td class="l">Solar gains offset heating; their effect is twice as large on heating days.</td><td>0.8&ndash;1.3</td></tr>
<tr><td class="l">Curvature of the temperature response</td><td class="l">Demand per degree changes as it becomes colder; coldest-week bias falls from &minus;4.0% to &minus;0.6%.</td><td>0.3&ndash;0.9</td></tr>
<tr><td class="l">Wind and sun &times; temperature</td><td class="l">Wind and sun matter more on cold days.</td><td>0.7</td></tr>
<tr><td class="l">Day of week, seasonal waves</td><td class="l">Almost no contribution.</td><td>&le;&nbsp;0.15</td></tr></table>
<div class="src">Gain in percentage points of daily error. Each group was measured twice: by removing it alone and by adding it; a range is given where the two differ, which indicates that groups partly substitute for one another.</div></div>
<p class="p" style="margin-top:12px;font-size:19px"><b>Model class.</b> Adding gradient-boosted trees changed the error by 1.3% in relative terms (interval &minus;1.9% to +4.9%); a more complex model class gave no reliable improvement.</p>
<p class="p" style="font-size:19px"><b>Transparency.</b> Like the official profile, the model is a regression whose every term can be inspected; the gain does not come from an opaque model.</p></div></div>{LOGO}</section>""")

# 8 ---------------------------------------------------------------- extremes
S.append(f"""<section class="slide light d"><div class="kicker">Finding 4 &middot; extreme winters</div>
<h1>A linear component is required for days colder than any seen before</h1>
<div class="g46"><div><div class="panel" style="padding:16px 20px">{spell_chart()}
{legend([("Linear regression (52 terms)", BL), ("Regression + trees", "#3369FF"), ("Trees only", OR)])}</div>
<div class="src">Deviation of mean reconstructed demand from mean measured demand during the two cold spells (24 Feb&ndash;4 Mar 2018 and 7&ndash;14 Feb 2021); each year predicted from all other years, 2015&ndash;2025.</div></div>
<div><div class="panel" style="padding:12px 16px">{extrap_chart()}</div>
<p class="p" style="margin-top:12px;font-size:19px">A tree model treats a day colder than any training day as the coldest day already seen, whereas a linear model continues along its slope. In both cold spells the tree model underestimated demand by 8&ndash;9%, and the linear regression remained within 1&ndash;3%.</p>
<div class="box o" style="margin-top:12px;padding:14px 22px"><h3>Strength of this evidence</h3><ul>
<li>The period contains only two cold spells, both before the demand reduction of 2022.</li>
<li>The linear figure depends on the training period: &minus;2.5% with ten training years and &minus;4.3% with seven (2021).</li></ul></div></div></div>{LOGO}</section>""")

# 9 ---------------------------------------------------------------- 2022
S.append(f"""<section class="slide light d"><div class="kicker">Finding 5 &middot; what the measurements show</div>
<h1>Since 2022, demand at identical weather has been about one fifth lower</h1>
<div class="g64"><div><div class="panel" style="padding:16px 20px">{norm_chart()}
{legend([("Response of 2015–2021", BL), ("Response of 2022–2025", OR)])}</div>
<div class="src">Regional-grid demand in TWh per year that the weather response fitted to each single year would produce under a common set of weather years (2015&ndash;2025). The level is thereby made comparable between cold and mild years.</div></div>
<div><p class="p">Weather-normalised demand was 176&ndash;182 TWh per year from 2015 to 2020 and 136&ndash;147 TWh from 2022 to 2025. The additional demand per degree of cooling fell from about 65 to about 50 GWh per day. No rebound is visible up to 2025.</p>
<p class="p">The official system registers the same change with a delay. Its profile parameters are estimated from allocation data that are two to four years old, and the publisher&rsquo;s own yearly correction factor fell from 0.98&ndash;1.01 to 0.87 in 2022 and 0.89 in 2023.</p>
<div class="box o" style="margin-top:16px"><h3>What can and cannot be concluded</h3><ul>
<li>The change is directly visible in the measured data; its cause is not identified by these data.</li>
<li>Neither approach followed the change in 2022 itself (13.2% official, 11.4% learned). The learned model returned to 6.3% in 2023, once the changed behaviour was present in its training data.</li>
<li>All errors in this work assume a known annual total. The level of demand is an input, not a result.</li></ul></div></div></div>{LOGO}</section>""")

# 10 ---------------------------------------------------------------- use in TES
S.append(f"""<section class="slide light d"><div class="kicker">Relation to existing work</div>
<h1>Use in the TES energy system models</h1>
<p class="lead">Energy system models require an hourly demand profile for each weather year, while the annual volume is supplied by the scenario. The present work provides the step in between: the distribution of a given annual volume over the days of a given weather year, on the full scope of the regional grids.</p>
<div class="k3"><div class="box b"><h3>{icon("use", "#123EB7", 30)} &nbsp;What is delivered</h3><ul>
<li>A reproducible pipeline with 69 automated tests.</li>
<li>A daily demand model for the Dutch regional grids, with all terms documented.</li>
<li>An hourly demand profile for the evaluated years, obtained by distributing each daily total with the official intraday shares.</li>
<li>A technical document that records definitions, results and their verification status.</li></ul></div>
<div class="box b"><h3>{icon("model", "#123EB7", 30)} &nbsp;How it can be used</h3><ul>
<li>Select a weather year and take the annual gas volume from the scenario.</li>
<li>Let the model distribute that volume over the days according to temperature, wind, solar radiation and calendar.</li>
<li>Apply the intraday shares to obtain the hourly profile required as model input.</li>
<li>Use the same procedure to compare an existing demand profile with measured demand.</li></ul></div>
<div class="box o"><h3>{icon("open", "#F57118", 30)} &nbsp;What it does not provide</h3><ul>
<li>The annual level of demand, which remains a scenario input.</li>
<li>A validated hourly shape: no hourly measurements of regional-grid demand are available, so the hourly profile is an output with documented provenance and not a tested result.</li>
<li>Profiles for a changed building stock or for heat pumps; the model describes today&rsquo;s weather response of gas demand.</li></ul></div></div>
<div class="src" style="margin-top:14px">Which demand profiles the TES models currently use has not been established within these 40 hours. A comparison with those profiles, and the effect of replacing them on model results, are therefore not part of this work.</div>{LOGO}</section>""")

# 11 ---------------------------------------------------------------- AI use
ai_cards = [
    ("search", "Finding and reading sources", "The assistant located the allocation volumes in the publisher&rsquo;s annual reports, read the official protocol, and checked the measured series against a second public source."),
    ("bulb", "Scoping and critical discussion", "The research question was narrowed in dialogue. The assistant proposed the comparison design, and each proposal was challenged until it could be defended."),
    ("doc", "Writing specifications", "Definitions of models, indicators and tests were written down and frozen before any result was produced, so that the code could be generated without further decisions."),
    ("code", "Writing code unattended", "A coding agent implemented the specification in two unattended runs, including tests and result tables."),
    ("teach", "Teaching and code review", "While the evaluation chain was rewritten by hand in Python, the assistant supplied definitions and expected values, and reviewed the code step by step."),
    ("check", "Independent verification", "Expected results were computed separately and compared year by year. A shuffle experiment confirmed that predictions depend on the predicted year only through its annual total."),
    ("chart", "Analysis of results", "The contribution of each group of model terms was isolated, and each claim was entered in a ledger with its number, conditions and verification status."),
    ("use", "Reporting", "Progress hand-overs, the technical document and this presentation were drafted with the assistant and revised by the researcher."),
]
S.append(f"""<section class="slide light d"><div class="kicker">Method &middot; use of AI</div>
<h1>AI assistants were used at every stage, not only for programming</h1>
<div class="ai">{"".join(f'<div class="kp rise" style="animation-delay:{0.15+0.07*k:.2f}s">{icon(i, "#123EB7", 34)}<b>{h}</b><span>{b}</span></div>' for k, (i, h, b) in enumerate(ai_cards))}</div>
<div class="ask rise" style="animation-delay:.8s;margin-top:20px;font-size:19.5px;padding:14px 24px;max-width:1290px"><b>The limitation that shaped the method.</b> &nbsp;AI output was produced faster than it could be understood, and it was occasionally wrong: several fluent, quantified statements were withdrawn after scrutiny, for example that a complex model was 10% better and that one year of data would suffice. For this reason the evaluation chain was re-implemented by hand, and it reproduced the generated results year by year.</div>{LOGO}</section>""")

# 12 ---------------------------------------------------------------- validity
S.append(f"""<section class="slide light d"><div class="kicker">Validity</div>
<h1>Conditions, verification and limitations of the results</h1>
<div class="g2"><div><div class="box b"><h3>Conditions under which the results hold</h3><ul>
<li>The results concern daily demand. Every method receives the actual weather and the measured annual total; they are reconstructions and not forecasts.</li>
<li>Whole years are withheld from training. Two tests were applied, and both lead to the same conclusions.</li>
<li>The official reconstruction was defined in advance and contains no step fitted to measured demand. It is the most accurate of three reconstructions from official material.</li></ul></div>
<div class="box b" style="margin-top:18px"><h3>Verification status</h3>
<table class="t"><tr><th class="l">Element</th><th class="l">Status</th></tr>
<tr><td class="l">Data reading, annual totals, share of profile users</td><td class="l">recomputed by hand</td></tr>
<tr><td class="l">Indicators, both tests, rescaling, leakage check</td><td class="l">re-implemented by hand; agreement to rounding</td></tr>
<tr><td class="l">Models with 7 and 24 terms</td><td class="l">two independent implementations agree</td></tr>
<tr><td class="l">Model with 52 terms, official reconstructions, tree models</td><td class="l">one implementation</td></tr></table></div></div>
<div class="box o"><h3>Limitations</h3><ul>
<li>The best official reconstruction is a construction of this project. The publisher does not present it as a method for total regional-grid demand, and its curve for large users is a provisional estimate for allocation.</li>
<li>That profile users are connected to the regional grids follows from the purpose of the profiles and from the stability of the share; no document was found that states it explicitly. Whether the annual reports cover all grid areas was not verified.</li>
<li>The allocated volumes were transcribed from the annual reports and were not spot-checked against the originals.</li>
<li>The weather inputs were taken from the generated pipeline and were not rebuilt from the raw station files.</li>
<li>The period contains two cold spells. No statement is made about accuracy in extreme weather.</li>
<li>The terms of the 52-term model were selected after an initial look at results; they were frozen before the tests reported here.</li>
<li>The effect of a more accurate demand profile on the results of an energy system model was not examined.</li></ul></div></div>{LOGO}</section>""")

# 13 ---------------------------------------------------------------- impact
apps = [
    ("model", "Energy system model runs", "Replace the demand profile in a TES model by the learned profile and quantify the change in peak capacity, storage and cost. This step converts accuracy of the profile into impact on model results."),
    ("globe", "Other countries", "The method requires only measured daily demand and weather, which are public for most European countries. An exploratory calculation for twelve countries pointed in the same direction; it has not been verified."),
    ("bolt", "Other energy carriers", "Official standard profiles exist for electricity as well. The evaluation procedure can be transferred unchanged, whereas the model terms have to be designed anew."),
    ("clock", "Hourly resolution", "Peak hours determine network and capacity questions. The approach can be extended wherever hourly measurements exist; for the Dutch regional gas grids they are not public."),
]
S.append(f"""<section class="slide dark" style="{BG_WISH}"><div class="kicker light">Impact and next steps</div>
<h1 class="white" style="font-size:46px;max-width:1240px">A validated procedure that can be applied wherever measured demand is available</h1>
<div class="sub2">The work has produced two transferable assets: an evaluation procedure that tests any demand profile against measured data, and a compact, interpretable model that outperformed the best official reconstruction in each of six years. The next step is to select the application for which there is demand.</div>
<div class="app">{"".join(f'<div class="fl rise" style="animation-delay:{0.2+0.15*k:.2f}s"><div>{icon(i, "white", 44)}</div><b>{h}</b><span>{b}</span></div>' for k, (i, h, b) in enumerate(apps))}</div>
<div class="ask rise" style="animation-delay:.9s;margin-top:22px;font-size:22px;padding:16px 26px"><b>Question to the audience.</b> &nbsp;For which of these applications is there a project or a client that needs it?</div>{LOGO}</section>""")

# 14 ---------------------------------------------------------------- summary
S.append(f"""<section class="slide dark" style="{BG_END}"><div class="kicker light">In short</div>
<h1 class="white" style="font-size:50px">From a signal to a result</h1>
<div class="follow fl3"><div class="fl rise" style="animation-delay:.2s"><div>{icon("check", "white", 48)}</div><b>What was found</b><span>Learning from measured demand improves on established practice. The official standard profiles cover about two thirds of regional-grid demand; the overestimate reported in the hackathon was caused by scope. A model learned from measured demand reached a daily error of 6.3%, against 9.7% for the best reconstruction from official material, and was more accurate in every year.</span></div>
<div class="fl rise" style="animation-delay:.4s"><div>{icon("use", "white", 48)}</div><b>What is available</b><span>A reproducible pipeline, a documented daily model, an hourly demand profile for use in the TES energy system models, and an evaluation chain that was verified by an independent implementation.</span></div>
<div class="fl rise" style="animation-delay:.6s"><div>{icon("open", "white", 48)}</div><b>What remains open</b><span>The effect on energy system model results, the transfer to other countries and carriers, the hourly level, and the prediction of the annual level. Accuracy in extreme weather cannot be judged from two cold spells.</span></div></div>
<div class="ask rise" style="animation-delay:.9s;font-size:21px;padding:16px 26px">The code, the result tables and the technical document are available on request.</div>{LOGO}</section>""")

SCRIPT = """<script>
const slides=[...document.querySelectorAll('.slide')];let i=0;
function fit(){const s=Math.min(innerWidth/1600,innerHeight/900);const st=document.getElementById('stage');
 st.style.transform=`translate(-50%,-50%) scale(${s})`;st.style.transformOrigin='center';}
const STATIC=location.search.includes('static');if(STATIC)document.body.classList.add('static');
function show(n){i=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,k)=>{s.classList.toggle('active',k===i)});
 document.getElementById('progress').style.width=((i+1)/slides.length*100)+'%';
 document.getElementById('count').textContent=(i+1)+' / '+slides.length;history.replaceState(null,'','#'+(i+1));}
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();show(i+1)}
 if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault();show(i-1)}
 if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key==='f')document.documentElement.requestFullscreen?.()});
addEventListener('click',e=>{if(e.target.closest('button,a,rect'))return;if(e.clientX>innerWidth*0.25)show(i+1);else show(i-1)});
addEventListener('resize',fit);fit();
show((parseInt(location.hash.slice(1))||1)-1);</script>"""

html = (head + EXTRA_CSS + "</style></head><body><div id=\"progress\"></div><div id=\"stage\">" + "".join(S)
        + "</div><div id=\"nav\">&larr; &rarr; to navigate &middot; F for full screen &middot; add ?static to disable animations</div><div id=\"count\"></div>"
        + SCRIPT + "</body></html>")
open(out, "w", encoding="utf-8").write(html)
print(len(S), "slides,", len(html) // 1024, "KiB")
