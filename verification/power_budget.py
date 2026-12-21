"""Sizing calculations only; no hardware measurement implied."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Result:
    inlet_w: float
    bus12_a: float
    total_loss_w: float
    bank33_a: float

def budget(n: int, disk_w: float, cpu_w: float = 30, aux_w: float = 15,
           front_eff: float = .94, ssd_eff: float = .92, core_aux_eff: float = .90) -> Result:
    if n < 1 or min(disk_w, cpu_w, aux_w) < 0 or not all(0 < x <= 1 for x in (front_eff, ssd_eff, core_aux_eff)):
        raise ValueError('invalid load or efficiency')
    total12 = n * disk_w / ssd_eff + (cpu_w + aux_w) / core_aux_eff
    inlet = total12 / front_eff
    return Result(inlet, total12 / 12, inlet - (n * disk_w + cpu_w + aux_w), ((n+1)//2) * disk_w / 3.3)

if __name__ == '__main__':
    for n in (12,14):
        for w in (5,7,10):
            m = budget(n,w)
            print(f'{n} slots @ {w} W: PD {m.inlet_w:.2f} W, 12V {m.bus12_a:.2f} A, 3.3V larger bank {m.bank33_a:.2f} A, conversion loss {m.total_loss_w:.2f} W')
