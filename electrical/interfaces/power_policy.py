"""Executable requirements model, not EC firmware or a switching simulation."""
from dataclasses import dataclass
from enum import Enum
class Source(Enum):
    OFF='off'
    PD='pd'
    BAT='battery'

@dataclass(frozen=True)
class Sample:
    pd_voltage: float=0
    pd_current: float=0
    pd_contract_valid: bool=False
    battery_valid: bool=False   # Includes BMS allow-discharge, thermal and SoC gates.
    family_a: str=''
    family_b: str=''
    watts_requested: float=0
    minimum_watts: float=25
    battery_charge_ok: bool=False
    pgood12: bool=False

@dataclass(frozen=True)
class Result:
    source: Source
    budget_w: float
    charge_input_limit_w: float
    rail_enable: bool
    tray_power_enable: bool
    pd_fet_enable: bool=False
    battery_fet_enable: bool=False

def evaluate(sample: Sample, previous: Source=Source.OFF, holdoff_done: bool=True) -> Result:
    """First invalid/off state, then new source; validates caps against electrical intent."""
    # Design point only; replace efficiencies with measured curves before firmware use.
    pd_input=min(240.0, sample.pd_voltage*sample.pd_current)
    pd_full=sample.pd_contract_valid and sample.pd_voltage>=15 and .9*pd_input>=sample.minimum_watts
    goal=Source.PD if pd_full else Source.BAT if sample.battery_valid else Source.OFF
    if not holdoff_done or (previous not in {Source.OFF,goal}):
        return Result(Source.OFF,0,0,False,False)
    budget={Source.OFF:0,Source.PD:pd_input*.9,Source.BAT:100.0}[goal]
    charge_limit=(max(0.0,pd_input-sample.watts_requested/.9)
                  if goal==Source.PD and sample.battery_charge_ok and sample.pgood12 else 0.0)
    recognized=sample.family_a==sample.family_b and sample.family_a in {'M2','E1S'}
    on=goal!=Source.OFF and budget>=sample.minimum_watts
    tray=on and sample.pgood12 and recognized and sample.watts_requested<=budget
    return Result(goal,budget,charge_limit,on,tray,goal==Source.PD,goal==Source.BAT)
