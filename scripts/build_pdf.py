"""Build the five-page rental PDF from the text in index.html.
Requires reportlab and Pillow; run from any directory.
"""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[1]
class TextById(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts={}; self.active=None; self.depth=0
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if self.active is not None:
            if tag not in {'br','img','meta','link','input','hr'}: self.depth+=1
            if tag=='br': self.parts[self.active].append(' ')
        elif tag=='p' and attrs.get('id'):
            self.active=attrs['id']; self.parts[self.active]=[]; self.depth=1
    def handle_endtag(self, tag):
        if self.active is not None:
            self.depth-=1
            if self.depth==0:self.active=None
    def handle_data(self, data):
        if self.active is not None:self.parts[self.active].append(data)
reader=TextById();reader.feed((ROOT/'index.html').read_text())
TEXT={k:' '.join(''.join(v).split()) for k,v in reader.parts.items()}
FONTS=ROOT/'assets/fonts'
for name,file in [('Serif','instrument-serif-normal-400.ttf'),('Italic','instrument-serif-italic-400.ttf'),('Body','dm-sans-normal-400.ttf'),('Bold','dm-sans-normal-600.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONTS/file)))
W,H=595.276,841.89
PAPER='#f8f5ed';INK='#242b24';MUTED='#50594e';RUST='#974c30';GREEN='#2e3c35';LIGHT='#fcf7e9'
out=ROOT/'assets/Alena-and-Kristina.pdf'
c=canvas.Canvas(str(out),pagesize=(W,H))
c.setTitle('Alena & Kristina | A home in Spain')
c.setAuthor('Alena Mumladze and Kristina Fedorova')
c.setSubject('Our careers, life at home and contact details')

def para(text,x,top,width,size=12,leading=18,font='Body',color=INK):
    style=ParagraphStyle('text',fontName=font,fontSize=size,leading=leading,textColor=HexColor(color))
    p=Paragraph(escape(text),style);_,height=p.wrap(width,H)
    if top+height>H-62 and top<H-50:raise ValueError(f'Text overflow: {text[:50]}')
    p.drawOn(c,x,H-top-height)
    return top+height

def label(text,x,top,color=RUST):
    return para(text.upper(),x,top,510,9,12,'Bold',color)

def page(n,dark=False):
    bg=GREEN if dark else PAPER;fg=LIGHT if dark else INK
    c.setFillColor(HexColor(bg));c.rect(0,0,W,H,fill=1,stroke=0)
    para('Alena & Kristina',44,28,300,18,22,'Italic',fg)
    c.setStrokeColor(HexColor('#637167' if dark else '#cccbbb'))
    c.line(44,H-64,W-44,H-64);c.line(44,55,W-44,55)
    para('A HOME IN SPAIN',44,H-43,250,8,10,'Body',fg)
    para(f'{n} / 5',W-78,H-43,40,9,10,'Body',fg)

def photo(name,x,top,width,height):
    im=Image.open(ROOT/'assets'/name).convert('RGB')
    bio=BytesIO();im.save(bio,format='JPEG',quality=95);bio.seek(0)
    c.drawImage(ImageReader(bio),x,H-top-height,width,height,mask='auto',preserveAspectRatio=True,anchor='c')

def link(text,url,x,top,color=RUST,size=12):
    bottom=para(text,x,top,490,size,17,'Body',color)
    c.linkURL(url,(x,H-bottom,x+pdfmetrics.stringWidth(text,'Body',size),H-top),relative=0,thickness=0)
    return bottom

page(1)
label('A rental introduction',44,92)
para('Alena & Kristina',44,120,515,65,71,'Serif')
para('A place to call home in Spain.',44,201,510,30,35,'Italic')
photo('family.webp',44,275,218,246)
para(TEXT['intro-description'],292,280,259,12.5,19)
label('Flexible move-in · English & Russian',292,461)
label('Our work and income',44,564)
para(TEXT['income-description'],44,589,507,12,18)
para('Top 20',44,692,105,30,35,'Italic',RUST)
para(TEXT['ranking-description'],163,691,388,10.5,15)
c.showPage()

for n,person,role,sections,links in [
 (2,'Alena','IT business owner · Consultant · Educator',[
 ('Business and experience','alena-intro'),('Strategy and consulting','alena-expertise'),('Teaching','alena-teaching'),('Speaking','alena-speaking')],
 [('Personal website: mumladze.ru','https://mumladze.ru/'),('Our agency: hot-head.ru','https://hot-head.ru/')]),
 (3,'Kristina','IT analyst · Agency co-founder',[
 ('Technology and business','kristina-intro'),('NBSE Consulting','kristina-nbse'),('Agency leadership and consulting','kristina-business'),('Beyond work','kristina-life')],
 [('My employer: nbseconsulting.com','https://www.nbseconsulting.com/'),('Our agency: hot-head.ru','https://hot-head.ru/')])]:
    page(n);label('Professional background',44,92)
    photo(person.lower()+'.webp',44,127,103,112)
    para(person,173,133,378,65,72,'Serif')
    para(role,173,212,378,11,16,'Bold',RUST)
    y=276
    for heading,key in sections:
        y=label(heading,44,y)+8
        y=para(TEXT[key],44,y,507,11.3,17)+18
    if y>700:raise ValueError(f'Profile too long: {person}, {y}')
    for i,(text,url) in enumerate(links):link(text,url,44,713+i*25)
    c.showPage()

page(4,True)
label('How we live',44,92,'#edc8a8')
para('Life at home.',44,122,507,65,72,'Serif',LIGHT)
para(TEXT['home-description'],44,216,507,20,27,'Serif',LIGHT)
y=330
for n,heading,key in [('01','Clean and organised','home-clean'),('02','Careful with your property','home-care'),('03','Work, then quiet downtime','home-routine'),('04','Considerate neighbours','home-neighbours')]:
    label(n,44,y+2,'#edc8a8')
    para(heading,85,y,466,23,27,'Serif',LIGHT)
    y=para(TEXT[key],85,y+36,466,11.3,17,'Body','#e2e8dc')+23
c.showPage()

page(5)
label('Get in touch',44,92)
para('Let’s arrange',44,128,507,66,72,'Serif')
para('a viewing.',44,200,507,66,72,'Italic',RUST)
para(TEXT['contact-description'],44,307,459,14,21)
for name,display,number,top in [('Alena','+34 743 001 843','+34743001843',447),('Kristina','+34 743 002 214','+34743002214',589)]:
    para(name,44,top,507,30,36,'Serif')
    para(display,44,top+42,507,32,38,'Serif')
    link('Call','tel:'+number,44,top+92)
    link('Send SMS','sms:'+number,112,top+92)
link('Our introduction online','https://chat-downloader.com/alena-and-kristina/',44,737,size=10)
c.showPage();c.save()
print(f'Created {out}')
