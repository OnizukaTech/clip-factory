
import cv2,numpy as np
R='/home/claude/jobs/6/raw/'
def fr(f,t):
    c=cv2.VideoCapture(R+f+'.mp4'); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); return c.read()[1]
def card(f,t,bids=True,price=None):
    price=bids if price is None else price
    im=fr(f,t); can=np.full((1100,1080,3),253,np.uint8)
    can[148:272]=(16,14,14)
    if bids: b=cv2.resize(im[14:100,370:970],(930,133),interpolation=cv2.INTER_CUBIC); can[6:139,75:1005]=b; can[148:272]=(16,14,14)
    a=cv2.resize(im[150:612,38:1042],(1000,460),interpolation=cv2.INTER_AREA); can[290:750,40:1040]=a
    if price: q=cv2.resize(im[838:998,30:606],(720,200),interpolation=cv2.INTER_CUBIC); can[760:960,180:900]=q
    return can
NOTE="\\N{\\fs30\\b0}Extrait : Byilhan · collaboration commerciale leboncoin"
cov=dict(freeze=('6/raw/v6a',12),box=(285,330,510,430),cap_y=1235)
bur=dict(freeze=('6/raw/v6a',12),box=(395,528,310,232),cap_y=920)
S6={}
S6['burger']=dict(cam='auto',banner="LE STEAK EST TROP GROS"+NOTE,bsize=66,gap=1.1,parts=[
 dict(f='6/raw/v6b',s=0.25,e=10.6,gap=1.2,**bur,txt="Le steak, il a pris la place de la salade. Il a dû la mettre sur le côté. La salade elle s'est dit c'est trop pour moi ça, vas-y, continuez sans moi !"),
 dict(f='6/raw/v6a',s=3.5,e=10.9,**cov,txt="Fast Good Cuisine, les recettes rapides, simples et saines. Attends, il n'y a pas l'année d'écrit, mais ça c'est un bon 2017 prime, avec cette shape, ce petit visage et tout."),
 dict(f='6/raw/v6a',s=27.3,e=61.2,broll=(29.3,33.4,22.0),gap=1.4,**bur,txt="Ce qui me tue, c'est la taille du steak dans le burger. C'est quoi ce délire ? C'est quoi ce délire les gars ? Mais faut la bouche... Faut être Hulk pour avaler ce truc là, c'est pas possible. Mais qui fait un burger ça comme... Le steak ! Et pourquoi il y a un mini, c'est quoi ? Une mini pomme de terre ? Je crois frérot il a utilisé de l'IA alors que c'était en 2016. Il l'a fait comment ? Il l'avait déjà"),
 dict(f='6/raw/v6b',s=42.0,e=50.1,gap=1.4,**bur,txt="Frérot je te parle, ça c'est un steak de au moins 1 kilo 200. 1 kilo 200 les gars ! Putain c'est pas possible."),
])
S6['billy']=dict(cam='auto',cap_y=1030,banner="BILLY TRICHE SUR LES PRIX"+NOTE,bsize=62,parts=[
 dict(f='6/raw/v6d',s=36.1,e=41.3,still=card('v6d',28),txt="j'ai dit 80. Purée, j'ai oublié un 100 balles qui traîne. T'as failli m'avoir !"),
 dict(f='6/raw/v6g',s=12.7,e=14.5,still=card('v6g',12.5,False),txt="Frérot, ne regarde pas le chat, t'es en train de tricher, là."),
 dict(f='6/raw/v6c',s=9.6,e=22.0,still=card('v6c',14),txt="Pour moi c'est un... vas-y je vais dire mon prix, 41 euros. Je vais dire 42 euros. 42 ou 41 ? OK. Soit c'est moins de 41 et t'as gagné, soit c'est plus et j'ai gagné."),
 dict(f='6/raw/v6c',s=28.6,e=30.3,still=card('v6c',14),txt="3, 2, 1 !"),
 dict(f='6/raw/v6c',s=30.3,e=49.6,still=card('v6c',42),gap=1.2,txt="Oh ! T'as dit 220 frère ! Attends, 220 balles ! Frérot, pourquoi t'as pas dit 220 direct ? Non, parce que je voulais juste te troll en disant 42, un de plus que toi, pour faire tout ce... infini tu vois. Mais frérot, c'est trop là."),
 dict(f='6/raw/v6d',s=8.0,e=15.9,still=card('v6d',13),txt="Je vais mettre 80. Moi je vais mettre un 110. Pour une Scuf. 3, 2, 1 !"),
 dict(f='6/raw/v6d',s=17.3,e=45.9,still=card('v6d',28),gap=1.0,txt="180 ! J'ai dit pile le bon prix ! T'as dit 80 ? Non, c'est 180. Ah t'as cru que je disais c'est 80 ? Ah t'as dit 180 ? T'as cru que je disais c'est 80 ? T'as dit 180 ? Ben, lis le chat. Non, j'ai dit 80. Purée, j'ai oublié un 100 balles qui traîne. T'as failli m'avoir ! En vrai, l'excuse elle était trop bien. Ouais, c'était vraiment bien."),
])

COV6={
 'burger':(('6/raw/v6b',9.3),"BYILHAN · LEBONCOIN · 1/2",["LE STEAK","EST *TROP *GROS"]),
 'billy':(('6/raw/v6c',34),"BYILHAN · LEBONCOIN · 2/2",["BILLY *TRICHE","SUR LES PRIX"]),
}
