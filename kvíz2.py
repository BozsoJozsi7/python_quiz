import json
import datetime
import unidecode
from difflib import SequenceMatcher
import random
from abc import ABC, abstractmethod


def egyszerűsít(szöveg):
    return unidecode.unidecode(szöveg.strip().lower())

def szökőév_e(év):
    return év % 4 == 0 and (év % 100 != 0 or év % 400 == 0)

class Kérdés(ABC):
    def __init__(self, kérdés, helyes_válasz):
        self.kérdés = kérdés
        self.helyes_válasz = helyes_válasz

    def kérdést_feltesz(self):
        print(f'\n{self.kérdés}')
        válasz = self.választ_bekér()
        helyes_e, üzenet, pont = self.értékel(válasz)
        print(üzenet)
        return pont

    @abstractmethod
    def választ_bekér(self):
        pass

    @abstractmethod
    def értékel(self, válasz):
        pass

class SzövegesKérdés(Kérdés):
    def választ_bekér(self):
        return input('Válasz: ')

    def értékel(self, válasz):
        if egyszerűsít(válasz) == egyszerűsít(self.helyes_válasz):
            return True, 'A válasz helyes!', 1
        elif SequenceMatcher(None, válasz, self.helyes_válasz).ratio() >= 0.75:
            return False, f'A válasz majdnem helyes, a teljesen helyes válasz {self.helyes_válasz} lett volna.', 0.5
        else:
            return False, f'A válasz helytelen, a helyes válasz {self.helyes_válasz} lett volna.', 0

class SzámKérdés(Kérdés):
    def választ_bekér(self):
        return input('Válasz (egész szám): ')

    def értékel(self, válasz):
        try:
            válasz_szám = int(válasz)
            helyes_szám = int(self.helyes_válasz)
            eltérés = válasz_szám - helyes_szám
            eltérés_százalék = eltérés / helyes_szám * 100
            if válasz_szám == helyes_szám:
                return True, 'A válasz helyes!', 1
            elif -20 <= eltérés_százalék <= 25:
                return False, f'A válasz majdnem jó. A helyes válasz: {helyes_szám} lett volna. Az eltérés: {eltérés}. Az eltérés százaléka: {eltérés_százalék:.3g} %', 0.5
            else:
                return False, f'A válasz helytelen, a helyes válasz: {helyes_szám} lett volna. Eltérés: {eltérés}. Az eltérés százaléka {eltérés_százalék:.3g} %', 0
        except ValueError:
            return False, 'Nem számot adtál meg.', 0

class LebegőPontosKérdés(Kérdés):
    def választ_bekér(self):
        return input('Válasz (szám): ')

    def értékel(self, válasz):
        try:
            válasz_szám = float(válasz)
            helyes_szám = float(self.helyes_válasz)
            eltérés = válasz_szám - helyes_szám
            eltérés_százalék = eltérés / helyes_szám * 100
            if válasz_szám == helyes_szám:
                return True, 'A válasz helyes!', 1
            elif -1 <= eltérés_százalék <= 1:
                return False, f'A válasz majdnem jó. A helyes válasz: {helyes_szám} lett volna. Az eltérés: {eltérés}. Az eltérés százaléka: {eltérés_százalék:.3g} %', 0.5
            else:
                return False, f'A válasz helytelen, a helyes válasz: {helyes_szám} lett volna. Eltérés: {eltérés}. Az eltérés százaléka {eltérés_százalék:.3g} %', 0
        except ValueError:
            return False, 'Nem számot adtál meg.', 0

class DátumKérdés(Kérdés):
    def választ_bekér(self):
        return input('Dátum: ')

    def értékel(self, válasz):
        try:
            válasz_dátum = datetime.date.fromisoformat(válasz.strip())
            helyes_válasz_dátum = datetime.date.fromisoformat(self.helyes_válasz)
            eltérés_nap = abs((válasz_dátum - helyes_válasz_dátum).days)
            if eltérés_nap == 0:
                return True, 'A válasz helyes!', 1
            elif eltérés_nap <= 10:
                return False, f'A válasz majdnem jó. A helyes válasz: {self.helyes_válasz} lett volna. Az eltérés: {eltérés_nap} nap.', 0.5
            else:
                return False, f'A válasz helytelen, a helyes válasz: {self.helyes_válasz} lett volna. Eltérés: {eltérés_nap} nap.', 0
        except ValueError:
            return False, 'Nem megfelelő dátumformátum: éééé-hh-nn (pl. 2024-10-05).', 0

class ListaKérdés(Kérdés):
    def választ_bekér(self):
        print('Írj 5 bolygót egyenként. Írd be: "vége" ha előbb befejeznéd.')
        válaszok = set()
        while len(válaszok) < 5:
            tipp = input(f'{len(válaszok) + 1}. tipp: ').strip()
            if egyszerűsít(tipp) == 'vége':
                break
            elif tipp == '':
                continue
            elif egyszerűsít(tipp) in válaszok:
                print("Ezt már beírtad.")
                continue
            válaszok.add(egyszerűsít(tipp))
        return válaszok

    def értékel(self, válaszok):
        helyes_bolygók = set(egyszerűsít(v) for v in self.helyes_válasz)
        eltalált = helyes_bolygók & válaszok
        hianyzó = helyes_bolygók - válaszok
        hibás = válaszok - helyes_bolygók

        if len(eltalált) == 5:
            return True, 'A válasz helyes!', 1
        elif len(eltalált) >= 3:
            return False, f'A válasz majdnem helyes. Eltalált: {", ".join(eltalált)}. Hiányzó: {", ".join(hianyzó)}. Hibás: {", ".join(hibás)}.', 0.5
        else:
            return False, f'A válasz nem jó. Eltalált: {", ".join(eltalált) if eltalált else "nincs eltalált válasz"}. Hiányzó: {", ".join(hianyzó)}. Hibás: {", ".join(hibás)}.', 0

class FeleletVálasztósKérdés(Kérdés):
    def __init__(self, kérdés, helyes_válasz, válaszlehetőségek):
        super().__init__(kérdés, helyes_válasz)
        if helyes_válasz not in válaszlehetőségek:
            válaszlehetőségek.append(helyes_válasz)
        self.válaszok = list(set(válaszlehetőségek))
        if len(self.válaszok) > 4:
            self.válaszok = random.sample([v for v in self.válaszok if v != helyes_válasz], 3) + [helyes_válasz]
        random.shuffle(self.válaszok)

    def választ_bekér(self):
        betűk = ['A', 'B', 'C', 'D']
        választér = {betűk[i]: self.válaszok[i] for i in range(len(self.válaszok))}
        for betű, szöveg in választér.items():
            print(f' {betű}. {szöveg}')
        while True:
            tipp = input('Válasz betűjele: ').upper()
            if tipp in választér:
                return választér[tipp]
            print('Érvénytelen választás, próbáld újra.')



    def értékel(self, válasz):
        if válasz is None:
            return False, 'Érvénytelen válasz. ', 0
        if válasz == self.helyes_válasz:
            return True, 'A válasz helyes!', 1
        else:
            return False, f'A válasz helytelen. A helyes válasz: {self.helyes_válasz} lett volna.', 0

class SzökőévKérdés(Kérdés):
    def __init__(self, kérdés):
        self.év = random.randint(1900, 2024)
        super().__init__(f'{kérdés} ({self.év}) [igen/nem]', szökőév_e(self.év))

    def választ_bekér(self):
        válasz = input('Válasz: ').strip().lower()
        if válasz in ['igen', 'i', 'true', 't']:
            return True
        elif válasz in ['nem', 'n', 'false', 'f']:
            return False
        else:
            return None

    def értékel(self, válasz):
        if válasz is None:
            return False, 'Érvénytelen válasz. Írd: igen vagy nem.', 0
        if válasz == self.helyes_válasz:
            return True, 'A válasz helyes!', 1
        else:
            return False, f'A válasz helytelen. A helyes válasz: {"igen" if self.helyes_válasz else "nem"}.', 0

def kérdés_gyár(adat):
    típus = adat.get('típus')
    kérdés = adat.get('kérdés')
    helyes_válasz = adat.get('helyes_válasz')
    if típus == 1:
        return SzövegesKérdés(kérdés, helyes_válasz)
    elif típus == 2:
        return SzámKérdés(kérdés, helyes_válasz)
    elif típus == 3:
        return LebegőPontosKérdés(kérdés, helyes_válasz)
    elif típus == 4:
        return DátumKérdés(kérdés, helyes_válasz)
    elif típus == 5:
        return ListaKérdés(kérdés, helyes_válasz)
    elif típus == 6:
        return FeleletVálasztósKérdés(kérdés, helyes_válasz, adat.get('válaszlehetőségek', []))
    elif típus == 7:
        return SzökőévKérdés(kérdés)
    else:
        print(f'Ismeretlen kérdéstípus: {típus}')
        return None


try:
    with open('kérdések2.json', encoding='utf-8') as f:
        kérdés_adatok = json.load(f)
except FileNotFoundError as e:
    print(f'Hiba: nem található a fájl: {e.filename}')
    exit(1)

kérdések_száma = 0
pontszám = 0

kérdések = []
for adat in kérdés_adatok:
    kérdés = kérdés_gyár(adat)
    if kérdés is not None:
        kérdések.append(kérdés)

for kérdés in kérdések:
    kérdések_száma += 1
    pontszám_rész = kérdés.kérdést_feltesz()
    pontszám += pontszám_rész

print(f'Pontszám: {pontszám}/{kérdések_száma}.')
print(f'Eredmény: {100 * pontszám / kérdések_száma:.3g}%')

eredmény = {
    "dátum": datetime.datetime.now().isoformat(timespec='seconds'),
    "pontszám": pontszám,
    "max_pontszám": kérdések_száma,
    "százalék": round(100 * pontszám / kérdések_száma, 2)
}

try:
    with open('eredmenyek2.json', 'r', encoding='utf-8') as f:
        eddigi_eredmények = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    eddigi_eredmények = []

eddigi_eredmények.append(eredmény)

with open('eredmenyek2.json', 'w', encoding='utf-8') as f:
    json.dump(eddigi_eredmények, f, ensure_ascii=False, indent=2)

print('Eredmény mentve az "eredmenyek2.json" fájlba.')