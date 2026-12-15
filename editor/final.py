from build import build;from specs import S;from cover import cover
N={'1_parents':'byilhan01_parents','5_casino':'byilhan02_casino','2_anglais':'byilhan03_bilingue','3_bn':'byilhan04_bn','4_chien':'byilhan05_chien'}
for k,n in N.items(): build(S[k],f'/home/claude/out/{n}.mp4',cover=cover(k))
