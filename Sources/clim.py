# /// script
# requires-python = ">=3.13"
# dependencies = ["greeclimate==4.5.0"]
# ///
"""Lit l'état de la clim, après un réglage éventuel : clim.py IP [power|mode|temp|fan valeur]"""
import asyncio, json, logging, sys
from ipaddress import AddressValueError, IPv4Address
from greeclimate.air_conditioner import AirConditionerDevice
from greeclimate.cipher import CipherV1, CipherV2
from greeclimate.discovery import Discovery
from greeclimate.exceptions import DeviceTimeoutError
from greeclimate.network import Response

logging.disable(logging.CRITICAL)
COLONNES = ["Pow", "Mod", "SetTem", "TemUn", "TemRec", "TemSen", "WdSpd", "Quiet", "Tur", "Add0.5", "hid"]
REGLAGES = {
    "power": (range(2), lambda v: {"power": v}),
    "mode": (range(5), lambda v: {"mode": v}),
    "temp": (range(16, 31), lambda v: {"target_temperature": v}),
    # Silence et Turbo priment sur la vitesse : les couper pour que le choix prenne effet.
    "fan": (range(6), lambda v: {"fan_speed": v, "quiet": 0, "turbo": 0}),
}

async def identifier(ip):
    recherche = Discovery()
    try:
        for _ in range(3):
            await recherche.search_devices(target_addresses=[ip])
            for _ in range(40):
                await asyncio.sleep(.05)
                if recherche.devices: return recherche.devices[0]
        raise DeviceTimeoutError
    finally: recherche.close()

async def connecter(d):
    # bind() seul commence par CipherV1 et perd 10 s sur les modules qui ne parlent que CipherV2.
    for chiffrement in (CipherV2, CipherV1) * 2:
        try: return await d.bind(cipher=chiffrement())
        except DeviceTimeoutError: pass
    raise DeviceTimeoutError

async def executer(ip, voulu):
    d = AirConditionerDevice(await identifier(ip), bind_timeout=3)
    recu = asyncio.Event()
    d.add_handler(Response.DATA, lambda *_: recu.set())

    async def lire():
        for _ in range(3):
            recu.clear()
            await d.update_state(COLONNES)
            try: return await asyncio.wait_for(recu.wait(), 2)
            except TimeoutError: pass
        raise DeviceTimeoutError

    def applique(): return all(getattr(d, k) == v for k, v in voulu.items())

    try:
        await connecter(d)
        await lire()
        fahrenheit = "target_temperature" in voulu and d.temperature_units == 1
        # L'UDP peut perdre une commande : relire l'état réel, et renvoyer s'il n'a pas changé.
        for _ in range(3):
            if fahrenheit or applique(): break
            for k, v in voulu.items(): setattr(d, k, v)
            await d.push_state_update()
            await asyncio.sleep(.3)
            await lire()
        return {
            "ambiance": d.current_temperature, "consigne": d.target_temperature,
            "unite": "°F" if d.temperature_units == 1 else "°C",
            "marche": d.power, "mode": d.mode, "ventilation": d.fan_speed,
            "erreur": "Clim réglée en °F : consigne non gérée" if fahrenheit else None if applique() else "Réglage non pris en compte par la clim",
        }
    finally: d.close()

def main(ip, *args):
    voulu = {}
    if args:
        valeurs, reglage = REGLAGES[args[0]]
        if int(args[1]) not in valeurs: raise ValueError(f"valeur hors limites : {args[1]}")
        voulu = reglage(int(args[1]))
    return asyncio.run(executer(IPv4Address(ip), voulu))

if __name__ == "__main__":
    try: print(json.dumps(main(*sys.argv[1:]), ensure_ascii=False))
    except AddressValueError: print("Adresse IP invalide : corrigez-la dans « Adresse IP… »")
    except DeviceTimeoutError: print("La clim ne répond pas (Wi-Fi ou réseau local)")
    except Exception as e: print("Erreur :", type(e).__name__, str(e)[:120])
