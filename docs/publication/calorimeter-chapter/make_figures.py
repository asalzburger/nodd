#!/usr/bin/env python3
"""Draw vector chapter figures from the retained implementation and response data.

No detector export, native execution or fit is performed. ReportLab is used only
for PDF drawing. --check needs only the Python standard library.
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REVISION = 'd2b7e382c993804b0654f6ec88e16449ae6455da'
TDR_REVISION = '80a6c998cb9002d0d116bd8c4a414193e904bbd2'
SOURCES = [
    'detector/config/ecal-baseline.json',
    'tools/calorimeter_baselines/export.py',
    'tools/lar_calorimeter/restored-sampling.json',
    'tools/lar_calorimeter/compact_prototype.py',
    'tools/lar_calorimeter/barrel_geometry.py',
    'tools/lar_calorimeter/endcap_geometry.py',
    'tools/lar_calorimeter/barrel_services.py',
    'tools/lar_calorimeter/endcap_services.py',
    'tools/lar_calorimeter/services.json',
    'tools/hcal_response/config.json',
    'tools/hcal_response/model.py',
    'tools/hcal_response/edge_units.py',
    'tools/hcal_readout/config.json',
    'tools/forward_calorimeter/inputs.json',
    'tools/fcal_response/export.py',
    'tools/fcal_response/README.md',
    'docs/layouts/LAYOUT-002-restored.json',
    'docs/validation/lar-restored/material-summary.json',
    'docs/validation/lar-restored/native-controls.json',
    'docs/validation/lar-restored/original-summary.json',
    'docs/validation/lar-restored/original-calibrated-summary.json',
    'docs/validation/hcal50-edge/geometry.json',
    'docs/validation/hcal50-edge/angular-summary.json',
    'docs/validation/hcal50-edge/fixed-summary.json',
    'docs/validation/fcal50/summary.json',
    'docs/validation/fcal50/controls/native-geometry.json',
    'docs/validation/DES-039/geometry.json',
    'software/source/ActsExamples/Calorimeter/README.md',
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    evidence_path = HERE / 'evidence.json'
    if args.check:
        evidence = json.loads(evidence_path.read_text())
        for path, expected in evidence['source_sha256'].items():
            assert sha(ROOT / path) == expected, 'Changed source: ' + path
        for path, expected in evidence['artifact_sha256'].items():
            assert sha(HERE / path) == expected, 'Changed artifact: ' + path
        assert evidence['source_revision'] == REVISION
        print('Verified chapter source pins and all five vector figure hashes.')
        return

    import math
    import reportlab
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor, Color, white

    fontdir = Path(reportlab.__file__).parent / 'fonts'
    pdfmetrics.registerFont(TTFont('CaloSans', str(fontdir / 'Vera.ttf')))
    pdfmetrics.registerFont(TTFont('CaloBold', str(fontdir / 'VeraBd.ttf')))
    ink = HexColor('#222222')
    line = HexColor('#b8b8b8')
    ec = HexColor('#cccc00')
    hc = HexColor('#cc6600')
    fc = HexColor('#99ccff')
    grey = HexColor('#dddddd')
    W = 460
    generated = []

    def start(name, height):
        path = HERE / 'figures' / name
        c = canvas.Canvas(str(path), pagesize=(W, height), invariant=1)
        c.setTitle(name.removesuffix('.pdf').replace('-', ' '))
        c.setAuthor('nODD calorimeter chapter')
        generated.append(path)
        return c

    def text(c, x, y, s, size=9, bold=False, align='left'):
        c.setFillColor(ink)
        c.setFont('CaloBold' if bold else 'CaloSans', size)
        getattr(c, {'left': 'drawString', 'center': 'drawCentredString',
                    'right': 'drawRightString'}[align])(x, y, s)

    def rect(c, x, y, w, h, color):
        c.setFillColor(color)
        c.setStrokeColor(ink)
        c.setLineWidth(.45)
        c.rect(x, y, w, h, fill=1, stroke=1)

    layout = json.loads((ROOT / 'docs/layouts/LAYOUT-002-restored.json').read_text())
    # ECAL dimensions come from retained maintained envelopes. The deep HCAL
    # config is used separately, never the shallow context in that layout file.
    hcal = json.loads((ROOT / 'tools/hcal_response/config.json').read_text())
    c = start('calorimeter-rz.pdf', 260)
    left, bottom, ww, hh = 42, 36, 400, 176
    X = lambda z: left + z / 10 * ww
    Y = lambda r: bottom + r / 6 * hh
    for z in range(0, 11, 2):
        c.setStrokeColor(line); c.setLineWidth(.3)
        c.line(X(z), bottom, X(z), bottom+hh)
        text(c, X(z), bottom-13, str(z), 8, align='center')
    for r in range(0, 7):
        c.setStrokeColor(line); c.line(left, Y(r), left+ww, Y(r))
        text(c, left-7, Y(r)-3, str(r), 8, align='right')
    text(c, left+ww/2, 4, '|z| [m]', 9, align='center')
    c.saveState();c.translate(10,bottom+hh/2);c.rotate(90)
    text(c,0,0,'r or apothem [m]',9,align='center');c.restoreState()
    def box(z0,z1,r0,r1,col):
        rect(c,X(z0),Y(r0),X(z1)-X(z0),Y(r1)-Y(r0),col)
    pale_ec = Color(.94,.94,.63)
    box(0,4.1,1.7,2.6417,pale_ec)
    box(0,3.91,1.7728,2.35,ec)
    box(5.1,6.26,.301,2.949,pale_ec)
    for r0,r1 in [(410,764.260466913),(774.260466913,1460.235153216),
                  (1470.235153216,2790)]:
        box(5.21,5.86,r0/1000,r1/1000,ec)
    b=hcal['barrel']; e=hcal['endcap']
    box(0,b['half_z_mm']/1000,b['front_apothem_mm']/1000,b['outer_apothem_mm']/1000,hc)
    box(e['front_abs_z_mm']/1000,e['back_abs_z_mm']/1000,
        e['inner_apothem_mm']/1000,e['outer_apothem_mm']/1000,hc)
    text(c,X(2.5),Y(4.4),'HCAL barrel',10,bold=True,align='center')
    c.saveState();c.translate(X(8.05),Y(2.8));c.rotate(90)
    text(c,0,0,'HCAL endcap',10,bold=True,align='center');c.restoreState()
    text(c,X(2),Y(1.95),'ECAL barrel',9,align='center')
    text(c,X(5.65),Y(3.02),'ECAL endcap',8,align='center')
    text(c,42,240,'ECAL',10,bold=True);rect(c,78,237,14,9,ec)
    text(c,115,240,'HCAL',10,bold=True);rect(c,154,237,14,9,hc)
    text(c,442,240,'Envelope schematic',8,align='right')
    c.save()

    c=start('ecal-period.pdf',155)
    strips=[('Pb',54,grey),('Glue',9,Color(.9,.9,.9)),('Steel',12,grey),
            ('Active LAr',105,ec),('PCB',45,Color(.82,.82,.65)),
            ('Active LAr',105,ec),('Steel',12,grey),('Glue',9,Color(.9,.9,.9))]
    x=32
    for name,width,col in strips:
        rect(c,x,44,width,66,col)
        if width>20:text(c,x+width/2,72,name,9,align='center')
        x+=width
    text(c,230,136,'One repeated material period',10,bold=True,align='center')
    text(c,59,23,'1.8 mm core',8,align='center')
    text(c,235,23,'1.2 mm electrode',8,align='center')
    text(c,432,6,'Normal-to-plate view; gaps not to scale',8,align='right')
    c.save()

    config=json.loads((ROOT/'tools/hcal_readout/config.json').read_text())
    c=start('hcal-carrier.pdf',345)
    scale=.9; ox=59; oy=76
    px=lambda x:ox+scale*(x+190)
    py=lambda y:oy+scale*(y+120)
    rect(c,ox,oy,380*scale,240*scale,Color(1,.95,.9))
    for bx,by in config['carrier']['board_centres_xy_mm']:
        rect(c,px(bx-92),py(by-92),184*scale,184*scale,Color(1,.86,.72))
        for i in range(6):
            for j in range(6):
                rect(c,px(bx+(i-2.5)*30-14.85),py(by+(j-2.5)*30-14.85),29.7*scale,29.7*scale,hc)
    rect(c,px(-175),py(85),350*scale,30*scale,grey)
    text(c,230,py(98),'Service board and connectors',8,align='center')
    text(c,230,318,'380 x 240 mm common carrier face',10,bold=True,align='center')
    c.setStrokeColor(HexColor('#777777'));c.setLineWidth(2)
    for x in config['carrier']['tube_x_mm']: c.line(px(x),oy,px(x),oy+240*scale)
    text(c,230,63,'Two 6 x 6 tile arrays; two local cooling branches',8,align='center')
    for i,(label,col) in enumerate([('Tile cores',hc),('Boards and packages',grey),
                                  ('Cu coldplate',HexColor('#dfb08c'))]):
        rect(c,58,42-i*13,344,11,col)
        text(c,230,45-i*13,label,7.5,align='center')
    c.save()

    fcal=json.loads((ROOT/'tools/forward_calorimeter/inputs.json').read_text())
    c=start('fcal-body.pdf',220)
    x0,y0=30,92; sx=400/1800
    colors=[grey,fc,Color(.78,.87,.96),Color(.68,.81,.95),grey,Color(.9,.94,.98),grey]
    x=x0
    labels=['Front','Sampling','Fanout','Sensors','Electronics','Interface','Rear']
    for zone,col,label in zip(fcal['module']['zones'],colors,labels):
        width=zone['length_mm']*sx
        rect(c,x,y0,width,57,col)
        if width>48:text(c,x+width/2,y0+25,label,8,align='center')
        x+=width
    c.setStrokeColor(ink);c.setLineWidth(.5)
    for z in [0,20,1220,1520,1610,1710,1780,1800]:
        x=x0+z*sx;c.line(x,y0,x,y0-5)
    for z in [0,1220,1520,1800]:text(c,x0+z*sx,y0-18,str(z),8,align='center')
    text(c,230,50,'Local package z [mm]',9,align='center')
    c.setStrokeColor(HexColor('#446688'));c.setLineWidth(2)
    c.line(x0+20*sx,127,x0+1220*sx,127)
    c.setDash(3,2);c.line(x0+120*sx,110,x0+1220*sx,110);c.setDash([])
    text(c,52,159,'Long 1200 mm',8)
    text(c,175,159,'Short 1100 mm',8)
    cx,cy=386,190
    for radius,col in [(19,white),(17,Color(.9,.9,.9)),(13,fc)]:
        c.setFillColor(col);c.setStrokeColor(ink);c.circle(cx,cy,radius,fill=1,stroke=1)
    text(c,35,198,'Fibre lattice pitch 3 mm',9,bold=True)
    text(c,35,183,'Hole / buffer / core radius 0.45 / 0.40 / 0.30 mm',8)
    text(c,230,15,'Allocated rear space; fibre fanout is not fully populated',8,align='center')
    c.save()

    summary=json.loads((ROOT/'docs/validation/lar-restored/original-summary.json').read_text())
    rows=summary['models']['candidate']['projections']['broad_eta']['bins']
    c=start('ecal-response.pdf',195)
    left,bottom,ww,hh=48,37,385,130
    for v in [0,2,4,6,8,10]:
        y=bottom+v/10*hh;c.setStrokeColor(line);c.setLineWidth(.3)
        c.line(left,y,left+ww,y);text(c,left-7,y-3,str(v),8,align='right')
    labels=['0 to 1.2','1.2 to 1.5','1.5 to 3']
    for i,(row,label) in enumerate(zip(rows,labels)):
        v=100*row['fractional_width']
        lo,hi=[100*x for x in row['fractional_width_bootstrap']['ci95']]
        x=left+(i+.5)*ww/3;y=bottom+v/10*hh
        rect(c,x-30,bottom,60,y-bottom,ec)
        c.setStrokeColor(ink);c.setLineWidth(.8)
        c.line(x,bottom+lo/10*hh,x,bottom+hi/10*hh)
        for a in [lo,hi]:c.line(x-5,bottom+a/10*hh,x+5,bottom+a/10*hh)
        text(c,x,bottom-15,label,8.5,align='center')
        text(c,x,y+14,f'{v:.2f}%',8.5,align='center')
    c.saveState();c.translate(13,bottom+hh/2);c.rotate(90)
    text(c,0,0,'SD(R) / mean(R) [%]',9,align='center');c.restoreState()
    text(c,left+ww/2,5,'|eta| region',9,align='center')
    c.save()

    evidence={
        'source_revision':REVISION,
        'tdr_template_revision':TDR_REVISION,
        'scope':'Calorimeter chapter for the existing tracker TDR; maintained restored 1 m-gap ECAL, standalone 60-layer sector-edge HCAL and FCAL body.',
        'claims':{
            'ecal_geometry':SOURCES[0:9]+[SOURCES[16],SOURCES[17]],
            'hcal_geometry':SOURCES[9:13]+[SOURCES[21]],
            'fcal_geometry':[SOURCES[13],SOURCES[14],SOURCES[15],SOURCES[25],SOURCES[26]],
            'response':SOURCES[18:25],
            'io':[SOURCES[27]],
        },
        'source_sha256':{p:sha(ROOT/p) for p in SOURCES},
        'artifact_sha256':{p.relative_to(HERE).as_posix():sha(p) for p in generated},
        'drawing_notes':'RZ is an envelope schematic, not native combined geometry. Period, carrier and FCAL drawings explain topology. ECAL response plot shows only current candidate data without refitting.',
        'new_simulation':False,
    }
    evidence_path.write_text(json.dumps(evidence,indent=2)+'\n')
    print('Wrote five deterministic vector figures and separate evidence manifest.')


if __name__ == '__main__':
    main()
