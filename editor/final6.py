from build import build;from specs6 import S6;from cover import cover
for k,n in {'burger':'byilhan06_burger','billy':'byilhan07_billy'}.items(): build(S6[k],f'/home/claude/out/{n}.mp4',cover=cover(k))
