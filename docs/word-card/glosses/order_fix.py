# from→to pairs the rule gets wrong (keep the first reading), and pairs it leaves that should move
KEEP={('e)n','ei)s'),('ti/s','tis'),('ou)de/','ou)do/s1'),('pw=s','pws'),('pw=s2','pws'),('xra/omai','xra/w2'),('po/te','pote/'),('e(/ws','h)w/s'),('do/ca','doke/w'),('pote/','pro/s'),
('braxi/wn','braxu/s'),('ei)=mi','ei)mi/'),('nai/','nau=s'),('h(me/ra','h(mero/w'),('a)/nw2','a)nw/teros'),('u(ste/ra','u(stere/w'),('mousikh/','mousiko/s'),('a)po/fasis1','a)po/fhmi'),('pa/ssw','ph/gnumi'),('su/mfuton','sumfu/w')}
MOVE={('ti/nw','tis'):'ti/s',('ka/lh','kale/w'):'kalo/s',('a)ndrei/a','a)ndrei=os'):'a)ndrei/a'}
# (the first readings, the one to put first): wherever both are readings of a form and the first stands in front
PAIRS=[l.split() for l in '''ai)/tios ai)ti/a
h(/meros h(me/ra
pra/ssw pra=cis
ka/tos ka/tw
fi/lios fili/a
a)riqme/w a)riqmo/s
futa/s futo/n
yu/xw yuxh/
yuxa/zw yuxh/
skopa/w skope/w
fwne/w fwnh/
ku/w ku/wn
ei)/domai ei)/sw
o(ra/w w(/ra
a)ekou/sios a)kou/sios
o)/gkos1 o)/gkos2
h)re/mios h)remi/a
swfro/sunos swfrosu/nh
ou)damo/s ou)damw=s
ou)damo/s ou)damou=
paidi/a paidi/on
mesh/mbrios meshmbri/a
i)/sos i)/sws
e)/oika ei)ko/s
e)oiko/tws ei)ko/tws
pe/ra pe/ras
ko/ilos koi=los
karpe/w karpo/s1
ne/os new/teros
ma/th ma/thn
*gai=a gh=
xra/w2 xrh=sis
a(/ptw a(fh/
a)fora/w a)pore/w
dio/risis diorismo/s
nei nei=kos
tima/w timh/
teleuta/w teleuth/
tugxa/nw tu/xh
lupe/w lu/ph
o)rga/w o)rgh/
kri/non kri/nw
ti/nw ti/s
fulakeu/s fulakh/
qew/rios qewri/a
bi/a bi/os
smikro/s mikro/s'''.split('\n')]
# only these spellings: the accent settles it
ONLY={('ai)/tios','ai)ti/a'):r"^ai\)ti/",('pra/ssw','pra=cis'):r"^pra/c(eis|ewn|ei|esi|esin)$",('yu/xw','yuxh/'):r"^yuxh=\|$",('a(/ptw','a(fh/'):r"^a\(fh=\|$",('lupe/w','lu/ph'):r"^$",('tugxa/nw','tu/xh'):r"^$",('bi/a','bi/os'):r"^$",('ku/w','ku/wn'):r"^ku/wn$",
('tima/w','timh/'):r"^timh=",('teleuta/w','teleuth/'):r"^teleuth=",('xra/w2','xrh=sis'):r"^xrh/s(eis|ewn|ei|esi|esin)$",('a)riqme/w','a)riqmo/s'):r"^a\)riqm(ou=|w=\||w=n|oi=s)$",('fwne/w','fwnh/'):r"^fwn(h=s|h=\||w=n)$",('i)/sos','i)/sws'):r"^i\)/sws$",('ne/os','new/teros'):r"^new/?te",('e)/oika','ei)ko/s'):r"^ei\)k(o/s|o/ta|o/tos|o/twn|o/ti|o/tos)$",('ti/nw','ti/s'):r"^ti/n",('o(ra/w','w(/ra'):r"^(w\(/r|w\(r)",('ou)damo/s','ou)damw=s'):r"^ou\)damw=s$",('ou)damo/s','ou)damou='):r"^ou\)damou=$",('ei)/domai','ei)/sw'):r"^ei\)/sw$",('fi/lios','fili/a'):r"^fili/?[a]",('ka/tos','ka/tw'):r"^ka/tw$",('a)fora/w','a)pore/w'):r"^a\)por"}
