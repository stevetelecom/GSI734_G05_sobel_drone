# compare.py : preuve d'identite des 3 resultats (valeur par valeur + SHA-256).  Usage : python3 compare.py data
import hashlib, os, sys

d = sys.argv[1]
res = {p: open(os.path.join(d, f"resultat_{p}.txt")).read().split() for p in ("cpu", "gpu", "hw")}
ok = True
for p in ("gpu", "hw"):
    diff = [i for i, (a, b) in enumerate(zip(res["cpu"], res[p])) if a != b]
    egal = len(res["cpu"]) == len(res[p]) and not diff
    ok &= egal
    print(f"CPU vs {p.upper():3s} : {'IDENTIQUE' if egal else 'DIFFERENT (%d valeurs, 1re a la position %s)' % (len(diff), diff[:1])}")
for p in res:
    print(f"SHA-256 {p:3s} : {hashlib.sha256(' '.join(res[p]).encode()).hexdigest()}")
sys.exit(0 if ok else 1)
