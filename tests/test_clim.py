"""Teste clim.py contre une fausse clim sur 127.0.0.1:7000, sans toucher à la vraie."""
import asyncio, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "Sources"))
import clim as pilote
from greeclimate.cipher import CipherV1, CipherV2

CLE, MAC = "0123456789abcdef", "aabbccddeeff"

class FausseClim(asyncio.DatagramProtocol):
    def __init__(self, perdre=0, refuser=False, chiffrement=CipherV2, **etat):
        self.chiffrement = chiffrement
        self.etat = dict(Pow=0, Mod=4, SetTem=19, TemUn=0, TemRec=0, TemSen=58, WdSpd=4, Quiet=2, Tur=1) | etat
        self.perdre, self.refuser, self.commandes = perdre, refuser, 0
    def connection_made(self, t): self.t = t
    def datagram_received(self, data, addr):
        m = json.loads(data)
        c = self.chiffrement()
        if m["t"] == "scan": p = m
        else:
            if m["i"] != 1: c.key = CLE
            try: p = c.decrypt(m["pack"], m.get("tag"))
            except Exception: return  # mauvais chiffrement : une vraie clim se tait
        if p["t"] == "scan": r = dict(t="dev", name="test", mid="10001")
        elif p["t"] == "bind": r = dict(t="bindok", key=CLE, r=200)
        elif p["t"] == "status":
            r = dict(t="dat", cols=p["cols"], dat=[self.etat.get(k, 0) for k in p["cols"]])
        else:
            self.commandes += 1
            if self.commandes <= self.perdre: return
            if not self.refuser: self.etat.update(zip(p["opt"], p["p"]))
            r = dict(t="res", r=200, opt=p["opt"], p=p["p"])
        pack, tag = c.encrypt(dict(r, mac=MAC))
        self.t.sendto(json.dumps(dict(t="pack", i=m.get("i", 1), cid=MAC, pack=pack, tag=tag)).encode(), addr)

async def essai(voulu, **options):
    t, clim = await asyncio.get_running_loop().create_datagram_endpoint(
        lambda: FausseClim(**options), local_addr=("127.0.0.1", 7000))
    try: return await pilote.executer("127.0.0.1", voulu), clim
    finally: t.close()

def regler(nom, valeur, **options): return asyncio.run(essai(pilote.REGLAGES[nom][1](valeur), **options))

r, clim = asyncio.run(essai({}))
assert clim.commandes == 0, "une lecture ne doit rien envoyer"
assert (r["ambiance"], r["consigne"], r["marche"], r["mode"], r["ventilation"], r["erreur"]) == (18, 19, False, 4, 4, None), r
for nom, champ, valeurs in [("power", "Pow", [1]), ("mode", "Mod", range(4)), ("temp", "SetTem", [16, 30]), ("fan", "WdSpd", [0, 1, 2, 3, 5])]:
    for v in valeurs:
        r, clim = regler(nom, v)
        assert clim.etat[champ] == v and r["erreur"] is None, (nom, v, r)
r, clim = regler("power", 0, Pow=1)
assert clim.etat["Pow"] == 0 and r["marche"] is False
r, clim = regler("fan", 4)
assert (clim.etat["Quiet"], clim.etat["Tur"]) == (0, 0), "Silence/Turbo doivent être coupés"
r, clim = regler("temp", 22, perdre=1)
assert clim.etat["SetTem"] == 22 and clim.commandes == 2, "commande perdue : à renvoyer"
r, clim = regler("temp", 22, refuser=True)
assert r["erreur"] and r["consigne"] == 19, "un refus doit montrer l'état réel"
r, clim = regler("temp", 22, chiffrement=CipherV1)
assert clim.etat["SetTem"] == 22, "les modules CipherV1 doivent marcher aussi"
r, clim = regler("temp", 22, TemUn=1)
assert "°F" in r["erreur"] and r["ambiance"] and clim.commandes == 0, "en °F : message clair, sans vider le menu"
sortie = subprocess.run([sys.executable, pilote.__file__, "192.168.1"], capture_output=True, text=True)
assert sortie.stdout.startswith("Adresse IP invalide") and sortie.returncode == 0, sortie
try: pilote.main("127.0.0.1", "temp", "31")
except ValueError: pass
else: raise AssertionError("31 °C doit être refusé")
print("OK")
